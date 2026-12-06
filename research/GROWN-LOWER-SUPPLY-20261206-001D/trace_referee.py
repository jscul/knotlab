"""Independent physical and model replay of the fixed first-seed 51-name witness."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from gzip import decompress
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter, process_time

from pysat.solvers import Cadical195, Minisat22


ROOT = Path(__file__).resolve().parents[2]
EPIC = "GROWN-LOWER-SUPPLY-20261206-001"
D = Path("artifacts") / (EPIC + "D") / (EPIC + "D-E001_older_words")
B = Path("artifacts") / (EPIC + "B") / (EPIC + "B-E001_size_and_supply")
GROWTH = B / "growth-0.json"
GROWTH_REFEREE = Path("research") / EPIC / "referee" / "growth.json"
ENROLL = D / "sample_distance_stream-0-51-full-48006-113019.json.gz"
PAID = D / "paid_native" / "stream-0-51-48006-113019.json.gz"
ORIGINAL_SEAL = "b0cfd2abc9e2fbea4f3b1685924ed4118dd6a0de"
TRACE_SEAL = "2e1cc1c7b149c886bd3f9358ab1b278702b7a73c"
DESIGN_SEAL = "5278e374974556d8163f8da2cff7e3b8dac6f0b8"
REGISTRATION = Path("research") / (EPIC + "D") / "trace_51_design.md"


def check(test, message):
    if not test:
        raise ValueError(message)


def sealed(commit, path):
    blob = check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)
    meta = {"commit": commit, "path": str(path), "sha256": sha256(blob).hexdigest()}
    return json.loads(decompress(blob) if path.suffix == ".gz" else blob), meta


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def active(stage):
    return {u for row in stage for u in row}


def drop(stage, index):
    return stage[:index] + stage[index+1:]


def bits(state, names):
    return "".join(str((state >> u) & 1) for u in names)


def number(state):
    return int(state, 16)


def state_checks(code, stage):
    return all(bits(code, row) not in ("000", "111") for row in stage)


def literals(names, word):
    return tuple((u+1) * (2*int(b)-1) for u, b in zip(names, word, strict=True))


def lower_literals(n, original):
    return literals(range(n), bits(original, range(n)))


def clauses(stage):
    return [tuple(s * (u + 1) for u in row) for row in stage for s in (1, -1)]


def exists(stage, pins, extra=()):
    with Minisat22(bootstrap_with=[*clauses(stage), *extra]) as solver:
        return solver.solve(assumptions=pins)


@lru_cache(maxsize=2048)
def truth_table(rows, axes):
    width = len(axes)
    with Minisat22(bootstrap_with=clauses(rows)) as solver:
        return bytes(solver.solve(assumptions=literals(axes, f"{i:0{width}b}")) for i in range(1 << width))


def table(stage, axes):
    return truth_table(tuple(sorted(stage)), tuple(axes))


def absent(data, width):
    return tuple(f"{i:0{width}b}" for i, has in enumerate(data) if not has)


def projected(before, after, axes, losses, expected=None):
    pre, post = table(before, axes), table(after, axes)
    width = len(axes)
    # Remove the chosen bit while preserving the order of all remaining axes.
    for j in range(width):
        direct = {((i >> (j+1)) << j) | (i & ((1 << j)-1)) for i, has in enumerate(post) if has}
        check(len(direct) == 1 << (width-1), ("improper maximal projection", axes, j))
    before_missing, after_missing = absent(pre, width), absent(post, width)
    check(len(losses) == 2 and all(int(x) ^ int(y) == 1 for x, y in zip(*losses, strict=True))
          and set(after_missing)-set(before_missing) == set(losses) and 0 < sum(post) < len(post),
          ("losses", axes, before_missing, after_missing, losses))
    if expected is not None:
        check((before_missing, after_missing, sum(pre), sum(post)) == (tuple(expected["before_missing"]),
              tuple(expected["after_missing"]), expected["before_count"], expected["after_count"]), ("reported table", axes))
    return {"before": sum(pre), "after": sum(post), "forbidden": after_missing, "newly_lost": losses}


@dataclass(frozen=True)
class Offer:
    payer: tuple
    third: int
    fresh: bool

    @classmethod
    def from_receipt(cls, row):
        return cls(tuple(row[0]), row[1], row[2])

    @property
    def knot(self):
        return tuple(sorted((*self.payer, self.third)))

    def rename(self, remap):
        return Offer(tuple(sorted(map(remap, self.payer))), remap(self.third), self.fresh)


def shift(pivot):
    return lambda u: u+2 if u >= pivot else u


def stage_after(base, offers):
    return base + tuple(move.knot for move in offers)


def held(stage, pair):
    return [i for i, row in enumerate(stage) if all(u in row for u in pair)]


class Chronology:
    """Certify prefixes from complete terminal ternaries and prewrite monochromes."""

    def __init__(self, full):
        self.full = full
        self.tallies = Counter()
        self.terminals = set()
        self.prewrite = set()

    def terminal(self, stage):
        self.tallies["terminal_occurrences"] += 1
        if not self.full:
            return
        rows = set(stage)
        key = tuple(sorted(rows))
        if key in self.terminals:
            return
        self.terminals.add(key)
        self.tallies["distinct_terminal_stages"] += 1
        triples = 0
        with Cadical195(bootstrap_with=clauses(key)) as solver:
            for knot in combinations(sorted(active(stage)), 3):
                a, b, c = (u+1 for u in knot)
                negative_a = ((-a, b, c), (-a, b, -c), (-a, -b, c))
                if knot not in rows:
                    negative_a += ((-a, -b, -c),)
                for pins in negative_a:
                    check(solver.solve(assumptions=pins), ("terminal ternary word missing", len(stage), knot, pins))
                triples += 1
        self.tallies["terminal_triples_checked"] += triples
        self.tallies["terminal_sat_calls"] += 4*triples-len(rows)

    def offer(self, stage, age, move, recorded, role):
        if recorded is not None:
            observed = Offer(tuple(recorded["payer"]), recorded["third"], recorded["fresh"])
            check(observed == move and recorded["birth"] == age and recorded["role"] == role,
                  ("physical offer changed", age, move, observed, role, recorded["role"]))
        knot = move.knot
        names = active(stage)
        donors = held(stage, move.payer)
        typed = (move.third == max(names)+1) if move.fresh else (move.third in names)
        check(donors and typed and len(set(knot)) == 3 and knot not in stage, ("native payment refused", age, move, donors))
        after = stage + (knot,)
        if recorded is not None:
            check(list(knot) == recorded["knot"] and donors == recorded["payer_indices"] and digest(after) == recorded["stage_sha256"],
                  ("payer donor indices, knot, or chronological roster changed", age, role, knot))
        if not move.fresh and self.full:
            key = (tuple(sorted(stage)), knot)
            if key not in self.prewrite:
                with Cadical195(bootstrap_with=clauses(key[0])) as solver:
                    check(solver.solve(assumptions=literals(knot, "000")), ("the required old-name monochrome already disappeared", age, knot))
                self.prewrite.add(key)
                self.tallies["prewrite_monochrome_queries"] += 1
        self.tallies["chronological_offer_occurrences"] += 1
        return after

    def replay(self, base, annotated, receipt):
        stage = base
        for (age, move), row in zip(annotated, receipt, strict=True):
            stage = self.offer(stage, age, move, row, "retained_actual_offer")
        self.terminal(stage)
        return stage


class Lower:
    def __init__(self, at_age, old_names):
        self.physical = tuple(map(tuple, at_age))
        self.names = sorted(active(self.physical))
        self.n = len(self.names)
        self.original_labels = {v: i for i, v in enumerate(self.names)}
        self.old_names = old_names
        self.base = tuple(tuple(self.original_labels[v] for v in row) for row in self.physical)

    def recode(self, v):
        if v < len(self.old_names):
            return self.original_labels[self.old_names[v]]
        return self.n + v - len(self.old_names)

    def names_from_51(self, values):
        return tuple(map(self.recode, values))

    def offers(self, moves):
        return tuple(Offer.from_receipt(row).rename(self.recode) for row in moves)


def lift(code, fork):
    a, z = fork["lift_opposite_real_names"]
    p, q = fork["private"]
    lo = (1 << p) - 1
    return (code & lo) | ((code & ~lo) << 2) | (((code >> a & 1) ^ 1) << p) | (((code >> z & 1) ^ 1) << q)


def compare_fork(chron, ref, prefix, marked, age, future, axes, real, fork, archived, inherited=()):
    anchor = ref.names_from_51(archived["anchor"])
    payer = ref.names_from_51(archived["reinstall_payer"])
    p = max(active(prefix))+1
    q = p+1
    mapped = shift(p)
    coded = tuple(map(mapped, axes))
    check(tuple(fork["anchor"]) == anchor and tuple(fork["reinstall_payer"]) == payer == marked.payer,
          ("recorded physical original anchor or payer changed", age))
    check(tuple(fork["private"]) == (p, q) and fork["mark_age"] == age and tuple(fork["encoded_axes"]) == coded,
          ("wrong private names, clock or axes", age, fork["private"], (p, q)))
    check(not marked.fresh and max(anchor) < ref.n and set(anchor).isdisjoint({*axes, *marked.payer, marked.third}),
          ("illegal private anchor or replacement", age, anchor, marked, axes))
    check(tuple(fork["lift_opposite_real_names"]) == (anchor[0], marked.third), ("wrong lift operands", age))
    pair_for_q = (anchor[0], p)
    sponsor_moves = (Offer(anchor, p, True), Offer(pair_for_q, q, True))
    prepared = prefix
    for offer, row in zip(sponsor_moves, fork["sponsors"], strict=True):
        prepared = chron.offer(prepared, age, offer, row, "private_sponsor")
    neutral = Offer((p, q), marked.third, False)
    endpoints = {}
    for arm, replacement in (("true", marked), ("fresh", neutral)):
        recorded = fork["arms"][arm]
        first, *tail = recorded["trace"]
        current = chron.offer(prepared, age, replacement, first, arm)
        for (clock, real_offer), observed in zip(future, tail, strict=True):
            check(observed["actual_real_payer"] == list(real_offer.payer) and observed["actual_real_third"] == real_offer.third,
                  ("actual retained payer or third lost under the private encoding", age, clock))
            current = chron.offer(current, clock, real_offer.rename(mapped), observed, "retained_actual_offer")
        real_laws = {tuple(map(mapped, row)) for row in real[arm]}
        private_laws = {move.knot for move in sponsor_moves} | ({neutral.knot} if arm == "fresh" else set())
        check(set(current) == real_laws | private_laws and not real_laws & private_laws and len(current) == len(real_laws)+len(private_laws),
              ("the private decoding changed a retained real law", age, arm))
        comparison = recorded["comparison"]
        check(tuple(comparison["decoded_axes"]) == axes and tuple(comparison["encoded_axes"]) == coded,
              ("recorded decoded scope changed", age, arm))
        check(comparison["table"] == archived["arms"][arm]["comparison"]["table"], ("decoded table differs from the sealed 51 arm", age, arm))
        if chron.full:
            expected = table(real[arm], axes)
            actual = table(current, coded)
            check(expected == actual and sha256(actual).hexdigest() == comparison["table"], ("independent full decoded table differs", age, arm))
            chron.tallies["decoded_words_compared"] += len(actual)
        check(len(recorded["lifted"]) == 2, ("missing signed private lift", age, arm))
        for certificate in recorded["lifted"]:
            real_state = number(certificate["real"])
            state = real_state
            for frame in (*inherited, fork):
                state = lift(state, frame)
            common = (1 << ref.n)-1
            check(state == number(certificate["paid_state"]) and state & common == real_state & common == number(certificate["original"])
                  and state_checks(state, current) and bits(state, coded) == certificate["word"], ("invalid signed lift", age, arm))
        chron.terminal(current)
        chron.tallies["signed_lift_witnesses"] += len(recorded["lifted"])
        endpoints[arm] = current
    chron.tallies["matched_forks"] += 1
    return endpoints, coded


def verify_payment(chron, ref, moves, axes, interventions, raw_paid, original_paid):
    base = ref.base
    entire = tuple(enumerate(moves, 1))
    role_cuts = {"intact": (None, None), **interventions}
    literal = {}
    check(set(raw_paid["literal"]) == set(role_cuts) == set(raw_paid["final_forks"])
          and set(raw_paid["earlier_forks"]) == set(interventions)
          and set(raw_paid["nested_forks"]) == {f"{label}_{branch}" for label in interventions for branch in ("true", "fresh")},
          "the paid role roster is incomplete")
    for role, (erased_lower, erased_upper) in role_cuts.items():
        open_stage = base if erased_lower is None else drop(base, erased_lower)
        remainder = tuple((i, m) for i, m in entire if i != erased_upper)
        saved = raw_paid["literal"][role]
        finished = chron.replay(open_stage, remainder, saved["trace"])
        check(finished == tuple(map(tuple, saved["stage"])), ("literal terminal roster changed", role))
        literal[role] = finished
        chron.tallies["literal_histories"] += 1
        if role != "intact":
            absent_row = base[erased_lower] if erased_lower is not None else moves[erased_upper-1].knot
            certificate = saved["native_cut_justification"]
            cut_states = tuple(map(number, certificate["witnesses"]))
            check(absent_row not in finished and tuple(certificate["omitted"]) == absent_row
                  and {bits(s, absent_row) for s in cut_states} == {"000", "111"}
                  and all(state_checks(s, finished) for s in cut_states), ("invalid omitted-row native proof", role))
    last = len(moves)
    for role, stage in literal.items():
        check(stage[-1] == moves[-1].knot, ("literal final offer changed", role))
        compare_fork(chron, ref, stage[:-1], moves[-1], last, (), axes, {"true": stage, "fresh": stage[:-1]},
                     raw_paid["final_forks"][role], original_paid["final_forks"][role])
    for role, (erased_lower, erased_upper) in interventions.items():
        old = original_paid["earlier_forks"][role]
        new = raw_paid["earlier_forks"][role]
        if erased_lower is not None:
            age = 0
            prefix = drop(base, erased_lower)
            payer = ref.names_from_51(old["reinstall_payer"])
            third, = set(base[erased_lower]) - set(payer)
            replacement = Offer(payer, third, False)
            true_real = prefix + (base[erased_lower],) + literal["intact"][len(base):]
        else:
            age = erased_upper
            prefix = stage_after(base, moves[:age-1])
            replacement = moves[age-1]
            true_real = literal["intact"]
        ends, coded = compare_fork(chron, ref, prefix, replacement, age, entire[age:], axes,
                                  {"true": true_real, "fresh": literal[role]}, new, old)
        later_last = moves[-1].rename(shift(new["private"][0]))
        for arm, existing in ends.items():
            tag = f"{role}_{arm}"
            check(existing[-1] == later_last.knot, ("nested final write differs", tag))
            compare_fork(chron, ref, existing[:-1], later_last, last, (), coded, {"true": existing, "fresh": existing[:-1]},
                         raw_paid["nested_forks"][tag], original_paid["nested_forks"][tag], inherited=(new,))
    return literal


def verify_origin_sources(ref, actual):
    """Verify the two recorded donors locally, with their exact four cuts each."""
    original_checks = 0
    for parent in actual["parents"]:
        original = tuple((ref.recode(u)+1)*(2*bit-1) for u, bit in parent["old_original_pins"])
        check(exists(ref.base, original), ("nominated signed parent original is unavailable", parent["parent_id"]))
        feeds = tuple((ref.recode(row["measured"]), ref.recode(row["hidden"]), row["lower_index"])
                      for leaf in parent["first_joins"] for row in leaf["feeds"])
        for slot, (measured, own, cut) in enumerate(feeds):
            other_measure, other, _ = feeds[slot ^ 1]
            leaf = parent["first_joins"][slot//2]
            public = ref.names_from_51(leaf["public"])
            signature = literals(public, leaf["word"])
            plain = signature + literals((measured,), "1")
            cross = signature + literals((other_measure,), "1")
            cut_roster = drop(ref.base, cut)
            check(held(ref.base, public) and all(held(cut_roster, (m, h)) for m, h, _ in feeds),
                  ("recorded payer does not survive its earlier cut", parent["parent_id"], slot))
            check(exists(ref.base, plain+literals((own,), "1")) and not exists(ref.base, plain+literals((own,), "0"))
                  and exists(cut_roster, plain+cross+literals((own, other), "01"))
                  and not exists(cut_roster, cross+literals((other,), "0"))
                  and exists(cut_roster, original+literals((own, other), "01")),
                  ("recorded own lower cut does not reverse its feeder while retaining the other", parent["parent_id"], slot))
            original_checks += 1
    check(original_checks == 8, "expected eight distinct original roles")
    return original_checks


def fixed_siblings(ref, pre, post, axes, expected, moving):
    own = axes.index(moving)
    w = expected["word"]
    sibling = w[:own] + str(1-int(w[own])) + w[own+1:]
    check(sibling == expected["sibling_word"], ("wrong designated grown sibling", axes, w))
    original = number(expected["original"])
    low = (1 << ref.n)-1
    for stage, state, word in ((pre, expected["before"], w), (post, expected["after_sibling"], sibling)):
        s = number(state)
        check(s & low == original and state_checks(s, stage) and bits(s, axes) == word
              and exists(stage, lower_literals(ref.n, original)+literals(axes, word)),
              ("fixed-original sibling lost", axes, word, original))
    return original


def four_to_three(ref, pre, post, row, outputs, third, sign, shared, sibling_input):
    q = row["distinct_fixed_original_four_to_three"]
    common = number(q["complete_original"])
    check(common != sibling_input, "the separate four-to-three original merges with the earlier sibling input")
    pins = lower_literals(ref.n, common) + literals((shared[0], third), (shared[1], sign))
    for stage, key in ((pre, "before"), (post, "after")):
        with Minisat22(bootstrap_with=clauses(stage)) as solver:
            for i, j in product((0, 1), repeat=2):
                word = f"{i}{j}"
                permitted = key == "before" or word != f"{sign}{sign}"
                reported = q[key][word]
                check(solver.solve(assumptions=pins+literals(outputs, word)) == permitted
                      and (reported is not None) == permitted, ("fixed-original four-to-three failed", key, word, sign))
                if reported is not None:
                    state = number(reported)
                    check(state_checks(state, stage) and bits(state, outputs) == word
                          and state & ((1 << ref.n)-1) == common and bits(state, (third,)) == str(sign),
                          ("fixed-original four-to-three stored model failed", key, word))
    return hex(common)


def standalone_parts(ref, moves, branch, raw):
    checks = []
    for (start, stop, old_axes, words, cuts), claim in zip(branch["leaf_checks"], raw["first_joins"], strict=True):
        axes = ref.names_from_51(old_axes)
        leaf = stage_after(ref.base, moves[start:stop])
        obs = projected(leaf[:-1], leaf, axes, tuple(words), claim["table"])
        check(tuple(claim["axes"]) == axes and claim["stage"] == stop, ("standalone leaf reading changes axes or birth", stop))
        for cut in cuts:
            arm = drop(leaf, cut)
            for sign, receipt in zip(words, claim["returns"][str(cut)], strict=True):
                state = number(receipt)
                check(state_checks(state, arm) and not state_checks(state, (ref.base[cut],)) and bits(state, axes) == sign,
                      ("standalone first-join omitted original did not restore its sign", stop, cut, sign))
        checks.append(obs)
    old = None
    if branch["earlier_top"] is not None:
        stop, scope, words, old_third = branch["earlier_top"]
        native = stage_after(ref.base, moves[:stop])
        axes = ref.names_from_51(scope)
        old = projected(native[:-1], native, axes, tuple(words))
        for cut, (i, w) in product(branch["cuts"], enumerate(words)):
            pins = literals(axes, w) + literals((ref.recode(old_third),), (int(branch["losses"][0][-1]) ^ i,))
            check(exists(drop(native, cut), pins), ("the standalone earlier A closing lost a signed cut return", cut, w))
    return {"first_joins": checks, "carried_older_closing": old}


def signed_actual(ref, moves, axes, losses, raw, literal, moving, *, top=None, shared=None):
    pre = literal["intact"][:-1]
    post = literal["intact"]
    profile = projected(pre, post, axes, losses, raw["table"])
    check(tuple(s["word"] for s in raw["signs"]) == losses, ("different lost words in signed controls", axes))
    counts = Counter()
    four_to_three_originals = []
    for sign_number, row in enumerate(raw["signs"]):
        original = fixed_siblings(ref, pre, post, axes, row, moving)
        counts["same_original_siblings"] += 1
        word = row["word"]
        measured = literals(axes, word)
        check(set(row["cuts"]) == set(raw["interventions"]), ("signed cut omitted from main table", axes, word))
        if top is not None:
            outputs = ref.names_from_51(top["outputs"])
            sign = top["sign"] ^ sign_number
            separate = stage_after(ref.base, moves[:max(p["mark"] for p in top["parents"])])
            only_original = tuple(lit for lit in measured if abs(lit) <= ref.n)
            wanted = literals(outputs, (sign, sign))
            check(exists(separate, only_original+wanted) and all(not exists(separate, only_original+literals((v,), (sign ^ 1,)))
                                                                 for v in outputs) and exists(pre, measured+wanted),
                  ("the two standalone parent outputs are not held with the nominated sign", word))
            four_to_three_originals.append(four_to_three(ref, pre, post, row, outputs, moving, sign,
                                                         (shared[0], shared[1] ^ sign_number), original))
        for role, (low, high) in raw["interventions"].items():
            stage, signed = literal[role], row["cuts"][role]
            erased = ref.base[low] if low is not None else moves[high-1].knot
            model = number(signed["crossed"])
            check(erased not in stage and state_checks(model, stage) and not state_checks(model, (erased,)) and bits(model, axes) == word,
                  ("the literal omission does not restore the designated signed word", axes, role, word))
            if top is not None:
                side, = [i for i, p in enumerate(top["parents"]) if low in p["cuts"] or high == p["mark"]]
                parent = top["parents"][side]
                expected_outputs = tuple(sign ^ int(i == side) for i in range(2))
                restriction = tuple(tuple(-x for x in literals(ref.names_from_51(parent["axes"]), missing)) for missing in parent["losses"])
                check(tuple((model >> v) & 1 for v in outputs) == expected_outputs and signed["nominal_parent"] == side
                      and tuple(signed["removed"]) == erased and not exists(stage, measured, restriction)
                      and not exists(stage+(erased,), measured), ("a top source-only or actual reinstallation has a bypass", role, word))
                counts["source_only_and_actual_reinstatement_checks"] += 2
            if high is not None:
                fixed = number(signed["same_original"])
                prior = measured + lower_literals(ref.n, fixed)
                if top is not None:
                    prior += wanted
                check(model & ((1 << ref.n)-1) == fixed and exists(pre, prior), ("omitted older write needs a changed original", role, word))
                counts["same_original_earlier_returns"] += 1
            counts["signed_original_cuts" if low is not None else "signed_earlier_upper_cuts"] += 1
    return {"table": profile, "signed_checks": dict(counts), "separate_fixed_original_four_to_three": four_to_three_originals}


def interventions(branch, *, top=False):
    if top:
        return {label: pair for p in branch["parents"] for label, pair in (
            *((f"lower_{i}", (i, None)) for i in p["cuts"]), (f"birth_{p['mark']}", (None, p["mark"]))) }
    return {**{f"lower_{i}": (i, None) for i in branch["cuts"]}, **{f"birth_{i}": (None, i) for i in branch["ancestors"]}}


def verify_part(chron, ref, raw, original, branch, *, top=False, shared=None):
    offers = ref.offers(branch["tape" if top else "moves"])
    axes = ref.names_from_51(branch["axes"])
    losses = tuple(branch["losses"])
    roles = interventions(branch, top=top)
    check({label: tuple(row) for label, row in raw["raw"]["interventions"].items()} == roles,
          ("the registered lower or earlier upper interventions changed", axes))
    literal = verify_payment(chron, ref, offers, axes, roles, raw["paid"]["receipt"], original)
    moved = ref.recode(branch["third" if top else "output"])
    result = {"upper_births": len(offers), "axes": axes}
    share = (ref.recode(shared[0]), shared[1]) if top else None
    result.update(signed_actual(ref, offers, axes, losses, raw["raw"], literal, moved, top=branch if top else None, shared=share))
    if not top:
        result["standalone_parts"] = standalone_parts(ref, offers, branch, raw["raw"])
    return result


def marked_parts_provenance(sealed_winner, old_names):
    top = sealed_winner["proposal"]
    count = len(old_names)
    check(top["serial_order"] == [0, 1] and len(top["tape"]) == 24, "winner has a different upper layout")
    tape = tuple(map(Offer.from_receipt, top["tape"]))
    offset = grown = 0
    for original, embedded in zip(sealed_winner["both_paid_parents"], top["parents"], strict=True):
        branch = original["physical_parent"]
        moves = tuple(map(Offer.from_receipt, branch["moves"]))
        remap = lambda u: u+grown if u >= count else u
        check(len(moves) == 11 and tuple(move.rename(remap) for move in moves) == tape[offset:offset+len(moves)]
              and remap(branch["output"]) == embedded["output"] and branch["mark"]+offset == embedded["mark"]
              and tuple(map(remap, branch["axes"])) == tuple(embedded["axes"])
              and branch["losses"] == embedded["losses"] and branch["cuts"] == embedded["cuts"], "a standalone parent does not embed in the actual tape")
        offset += len(moves)
        grown += sum(m.fresh for m in moves)
    check(tape[-1].knot == tuple(sorted((*top["outputs"], top["third"]))) and tape[-2].third == top["third"]
          and tape[-2].fresh and not tape[-1].fresh, "the fresh introduction and actual closing are not the sealed roles")


def inputs():
    data, growth_ref = sealed(ORIGINAL_SEAL, GROWTH)
    source, chosen = sealed(ORIGINAL_SEAL, ENROLL)
    paid, witness_ref = sealed(ORIGINAL_SEAL, PAID)
    earlier, referee_ref = sealed(ORIGINAL_SEAL, GROWTH_REFEREE)
    enrolled = source["base_source"]
    independently_grown = earlier["0"]
    check(enrolled["sha256"] == growth_ref["sha256"] == independently_grown["stored_sha256"]
          == "3052bc6e17e1164e10a0fc76431247d2c7b88f098cac7734d50153c1eb833351"
          and witness_ref["sha256"] == "8f931cb2fbff02d01422ce4ceaddd02f7af985c27ad2dfdebc7a8e847ab18215",
          "the immutable origin or fixed paid 51-name tape has changed")
    check(data["seed"] == enrolled["seed"] == independently_grown["seed"]
          and data["proposals_sha256"] == independently_grown["proposal_sha256"]
          and data["total_proposals"] == independently_grown["proposals"], "the independent first lower seed replay disagrees")
    names = enrolled["physical_name_for_original_index"]
    snapshot, = [row for row in data["snapshots"] if 51 in row["target_sizes"]]
    physical = tuple(map(tuple, data["all_retained_raw_knots"][:152]))
    check(names == sorted(active(physical)) == snapshot["physical_name_for_original_index"]
          and len(names) == 51 and enrolled["birth_count"] == 152 and source["base"] == snapshot["roster"]
          and paid["source_receipt"] == enrolled and paid["base_sha256"] == digest(source["base"])
          and physical == tuple(tuple(names[v] for v in k) for k in source["base"])
          and digest(physical) == enrolled["physical_roster_sha256"], "the 152 original roster or compact map is not the fixed chronological prefix")
    nomination, = source["passing_candidates"]
    result, = paid["results"]
    winner = result["top"]["winner"]
    marked_parts_provenance(winner, names)
    witnesses = {growth_ref["path"]: growth_ref, chosen["path"]: chosen, witness_ref["path"]: witness_ref, referee_ref["path"]: referee_ref}
    frozen = check_output(["git", "show", f"{DESIGN_SEAL}:{REGISTRATION}"], cwd=ROOT)
    witnesses[str(REGISTRATION)] = {"commit": DESIGN_SEAL, "path": str(REGISTRATION), "sha256": sha256(frozen).hexdigest()}
    return physical, names, nomination, winner, data["seed"], witnesses


def earliest_bound(physical, names, case, main):
    cuts = tuple(feed["lower_index"] for p in case["parents"] for leaf in p["first_joins"] for feed in leaf["feeds"])
    check(len(set(cuts)) == len(cuts) == 8 and sorted(cuts) == sorted(i for p in main["parents"] for i in p["cuts"]),
          "purchase omits a different set of eight old written knots")
    last = max(cuts) + 1
    knot = physical[last-1]
    check(last == 140 and knot == (10, 40, 63) and knot not in physical[:last-1], "the last necessary original appears at another stage")
    operands = {u for raw in main["tape"] for u in (*raw[0], raw[1]) if u < len(names)}
    used = {names[u] for u in operands} | {names[u] for u in main["axes"] if u < len(names)}
    final_first_use = max(next(i for i, law in enumerate(physical, 1) if u in law) for u in used)
    return {"required_original_knots": [{"retained_birth": cut+1, "physical_knot": physical[cut]} for cut in sorted(cuts)],
            "last_necessary_original_knot_birth": last, "last_required_real_original_name_birth": final_first_use,
            "birth_139_distinctions": len(active(physical[:139])), "birth_140_distinctions": len(active(physical[:140])),
            "obstruction_all_prefixes_through_139": "required original (10,40,63) absent, so its removal changes no state"}


def audit_age(physical, names, case, winner, age, full):
    started = perf_counter()
    cpu = process_time()
    ref = Lower(physical[:age], names)
    path = D / "trace_51" / f"age-{age}.json.gz"
    report, source = sealed(TRACE_SEAL, path)
    check((report["lower_birth"], report["appearing"], report["physical_names"], report["compact_sha256"]) ==
          (age, ref.n, ref.names, digest(ref.base)), ("the traced prefix has changed physical identity", age))
    chron = Chronology(full)
    source_checks = verify_origin_sources(ref, case)
    parents = []
    for trace, released in zip(report["parents"], winner["both_paid_parents"], strict=True):
        parents.append(verify_part(chron, ref, trace, released["paid"], released["physical_parent"]))
    top = verify_part(chron, ref, {"raw": report["top_raw"], "paid": report["paid"]}, winner["paid"], winner["proposal"],
                      top=True, shared=case["shared_public"])
    check(chron.tallies["matched_forks"] == 99 and chron.tallies["literal_histories"] == 27, ("incomplete selected control bank", age))
    check(report["passes"] and report["archive_passes"] and report["status"] == "paid_witness", ("the production grade claimed a different result", age))
    return {"age": age, "original_names": ref.n, "original_roster_sha256": digest(ref.base), "sealed_trace": source,
            "nominal_signed_feeders_checked": source_checks, "standalone_parents": parents, "top": top,
            "direct_terminal_and_full_decoded_SAT": full, "counts": dict(chron.tallies),
            "elapsed_seconds": perf_counter()-started, "cpu_seconds": process_time()-cpu}


def rejection_controls():
    check(not exists(((0, 1, 2), (0, 1, 3), (2, 3, 4)), literals((0, 1, 4), "001")), "bad ternary controls should be impossible")
    tests = (
        (lambda: Chronology(True).terminal(((0, 1, 2), (0, 1, 3), (2, 3, 4))), "terminal ternary word missing"),
        (lambda: Chronology(False).offer(((0, 1, 2), (0, 1, 3)), 1, Offer((2, 3), 4, True), None, "retained_actual_offer"), "native payment refused"),
    )
    answers = []
    for trial, error in tests:
        try:
            trial()
        except ValueError as caught:
            check(error in str(caught), ("malformed input rejected by a different condition", error, str(caught)))
        else:
            raise ValueError(("a negative control passed", error))
        answers.append(error)
    return answers


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    physical, names, case, winner, seed, references = inputs()
    bound = earliest_bound(physical, names, case, winner["proposal"])
    controls = rejection_controls()
    if args.pilot:
        ref = Lower(physical, names)
        start = process_time()
        official = winner["proposal"]
        last = stage_after(ref.base, ref.offers(official["tape"]))
        replay = Chronology(True)
        replay.terminal(last)
        payload = {"pilot_cpu_seconds": process_time()-start, "counts": dict(replay.tallies), "bound": bound, "negative_controls": controls}
    else:
        verified = []
        for age in (152, *range(140, 152)):
            row = audit_age(physical, names, case, winner, age, age in (140, 152))
            print(json.dumps({"age": age, "full": row["direct_terminal_and_full_decoded_SAT"], "seconds": row["elapsed_seconds"],
                              "counts": row["counts"], "top_table": row["top"]["table"]}), flush=True)
            verified.append(row)
        payload = {"design": references, "first_seed": seed, "earliest": bound, "negative_controls": controls,
                   "audited_ages": sorted(verified, key=lambda row: row["age"]), "elapsed_seconds": perf_counter()-started,
                   "verifier_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
    final = json.dumps(payload, separators=(",", ":")) + "\n"
    if args.output:
        check(args.output.name.startswith("trace_referee"), "write only the assigned referee receipt")
        with args.output.open("x") as stream:
            stream.write(final)
    elif args.pilot:
        print(final, end="", flush=True)


if __name__ == "__main__":
    main()
