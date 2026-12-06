"""Independently census every present post-99 holder at saved prebirth stages."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "GROWN-RECURSION-20261205-001A"
SCIENCE = "47e9b9bc00743268ea4eabe4e521611ef6acf05d"
DESIGN = "5e574466449503db4b5decf645cfe4d7d7086d0c"
sys.path.insert(0, str(ROOT / "research" / PARENT / "independent"))

import attest391
import origin391
import read391
import source391
from clock391 import inherited, path
from origin391 import GROWN, GROUPS, MARK, SLOT, T, T_WORDS, array_prefix, digest, git_bytes, origin, require, scheduled
from read391 import THIRTEEN, exact_candidate, mask_of
from relations370 import FLIP, Project, clauses, held
from source391 import ALIGNED, READINGS, ROUTES, omit


END = MARK + 47
ORIGINAL_WIDTH = 27
PILOTS = ((6, 112), (7, 104))
WORDS = tuple(f"{i:04b}" for i in range(16))
EXPECTED_NEAR_MISSES = {(6, 112): (3, 4, 63), (7, 104): (3, 4, 60)}
FORCING_PAIRS = {(3, 4): (12, 23), (4, 25): (13, 29)}
CUT_LABELS = {"remove_99": "omit_99", "remove_65": "omit_65", "remove_58": "bare_K", "omit_D": "omit_D", "omit_J": "omit_J"}
SIGNED_GATES = {"all_intact_siblings": "all_siblings", "newest_only_T": "omit_99_only_aligned", "inherited_65_only_S": "omit_65_only_aligned",
                "older_58_only_R": "bare_K_only_aligned", "lower_only_Q": "omit_D_only_aligned", "introducing_only_Q": "omit_J_only_aligned",
                "fixed_99_mate": "omit_99_fixed_mate", "fixed_65_mate": "omit_65_fixed_mate", "fixed_58_mate": "bare_K_fixed_mate"}


def encoded(value):
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode("ascii")


def bytes_at(revision, locator):
    raw = git_bytes(revision, locator)
    return raw, {"revision": revision, "path": locator, "sha256": sha256(raw).hexdigest()}


def read_at(revision, locator):
    raw, reference = bytes_at(revision, locator)
    return json.loads(gzip.decompress(raw) if locator.endswith(".gz") else raw), reference


def switched(word, slot):
    return word[:slot] + word[slot].translate(FLIP) + word[slot + 1:]


def twice(stage, omission, width):
    """Two states sharing exactly the 27 original inputs, with disjoint grown values."""
    offset = width - ORIGINAL_WIDTH

    def shift(literal):
        index = abs(literal)
        return (index + offset) * (1 if literal > 0 else -1) if index > ORIGINAL_WIDTH else literal

    formula = clauses(omission) + [[shift(lit) for lit in clause] for clause in clauses(stage)]
    return Glucose3(bootstrap_with=formula), shift


def forced_partners(view, axes, label, names):
    """Query every existing name for the opposing value without a witness prefilter."""
    units = tuple(held(axes, label))
    require(view.solve(assumptions=units), "The nominated target word lacks a preceding state")
    bit = int(label[SLOT])
    holder = axes[SLOT]
    return tuple(v for v in names if v != holder and not view.solve(assumptions=units + ((v + 1) * (1 - 2 * bit),)))


def paired_viability(cuts, twins, routes, axes, label, t_sign):
    target = tuple(held(axes, label))
    pinned = {cut: target + tuple(held(READINGS[mark][0], ALIGNED[t_sign][mark])) for cut, mark in routes.items()}
    signs = tuple(name for name, board in cuts.items() if board.solve(assumptions=pinned[name]))
    mates = {}
    for name, (board, shift, mover) in twins.items():
        keep = switched(label, axes.index(mover))
        independent = tuple(shift(lit) for lit in held(axes, keep))
        mates[name] = board.solve(assumptions=pinned[name] + independent)
    return signs, mates


def shortlist(case, births, born, *, unpruned=False):
    """Return necessary legal-payer candidates and count unfunded structural alternatives."""
    stage, cuts = omit(case, births)
    names = tuple(sorted({v for law in stage for v in law}))
    require(names == tuple(range(len(names))) and all(MARK < age <= len(births) for age in born.values()),
            "A prospective holder is outside the reached physical roster")
    donors = {pair for law in stage for pair in combinations(law, 2)}
    panels, generated = [], defaultdict(list)
    tally = Counter(eligible_holders=len(born))
    prep = {name: cuts[name][0] for name in ROUTES}
    with ExitStack() as stack:
        intact = stack.enter_context(Glucose3(bootstrap_with=clauses(stage)))
        boards = {name: stack.enter_context(Glucose3(bootstrap_with=clauses(roster))) for name, roster in prep.items()}
        twins = {}
        for cut, mover in (("remove_99", 58), ("remove_65", 46), ("remove_58", 44)):
            board, shift = twice(stage, prep[cut], len(names))
            twins[cut] = stack.enter_context(board), shift, mover
        for h, introduced in sorted(born.items()):
            axes = (GROWN[0], h, *GROWN[1:])
            preceding = tuple(w for w in WORDS if intact.solve(assumptions=held(axes, w)))
            require({w.translate(FLIP) for w in preceding} == set(preceding), "The intact table breaks complement symmetry")
            panel = {"holder": h, "holder_birth": introduced, "slot": SLOT, "axes": axes,
                     "before_mask": mask_of(preceding), "orientations": []}
            panels.append(panel)
            if preceding != WORDS:
                continue
            tally["full_before"] += 1
            for label in ("0000", "0100"):
                other = label.translate(FLIP)
                yes, mates = paired_viability(boards, twins, ROUTES, axes, label, T_WORDS[0])
                reverse, reverse_mates = paired_viability(boards, twins, ROUTES, axes, other, T_WORDS[1])
                require((yes, mates) == (reverse, reverse_mates), "Complementary prebirth signs have different exact support")
                aligned = len(yes) == len(ROUTES)
                eligible = aligned and mates["remove_99"]
                tally.update(aligned_source_presence=aligned, source_compatible_orientations=eligible,
                             pre_65_mate_on_eligible=eligible and mates["remove_65"], pre_58_mate_on_eligible=eligible and mates["remove_58"])
                row = {"words": (label, other), "aligned_routes": yes, "pre_mates": mates, "eligible": eligible}
                panel["orientations"].append(row)
                if not eligible and not unpruned:
                    continue
                forced = forced_partners(intact, axes, label, names)
                require(forced_partners(intact, axes, other, names) == forced, "Complement changes the forced partner list")
                funded = []
                for p, q in combinations(forced, 2):
                    knot = tuple(sorted((h, p, q)))
                    require(knot not in stage, "A present signed state cannot violate an already written knot")
                    legal_pairs = sorted(set(combinations(knot, 2)) & donors)
                    tally.update(old_name_structural_choices=1, funded_panel_knots=bool(legal_pairs), unfunded_panel_knots=not legal_pairs)
                    if legal_pairs:
                        funded.append(knot)
                        generated[knot].append({"holder": h, "holder_birth": introduced, "axes": axes, "words": (label, other),
                                                "payers": legal_pairs, "eligible": eligible})
                row.update(forced=forced, funded_knots=funded)
    tally.update(funded_prefix_knots=len(generated),
                 funded_payer_choices=sum(len({p for row in panels for p in row["payers"]}) for panels in generated.values()))
    return panels, dict(generated), tally


def witness_counts(case):
    stage, cuts = omit(case, case["births"])
    need = {}
    for sign in T_WORDS:
        row = {}
        for key in ROUTES:
            result, proof = read391.restore(cuts[key], key, T, sign, sign)
            require(proof["only_aligned"], "A source cohort is unaligned at the fixed fork")
            row[key] = len(result)
        require(tuple(row[name] for name in ("remove_99", "remove_65", "remove_58", "omit_D", "omit_J")) == (91, 104, 12, 1, 1),
                "The fixed source original cohorts differ")
        need[sign] = row
    with Project(stage[:-1]) as a, Project(stage) as b:
        require(len(a.table(T)) == 16 and set(WORDS) - set(b.table(T)) == set(T_WORDS), "The fixed fork's four-name mark differs")
    return need


def structural_obstructions(case):
    """Verify the two source-local gate refusals for a distinct formal holder."""
    holder = 60
    checks = []
    for partners, shared in sorted(FORCING_PAIRS.items()):
        prior = tuple(tuple(sorted((*shared, v))) for v in partners)
        forbidden = tuple(sorted((*partners, holder)))
        pins = held((*shared, holder), "001")
        require(all(law in case["stage"] for law in prior) and all(holder not in law for law in case["stage"]),
                "A source-local obstruction uses an unwritten yielding knot or a previously constrained formal holder")
        for dropped in range(3):
            laws = prior + (forbidden,)
            with Glucose3(bootstrap_with=clauses(laws[:dropped] + laws[dropped + 1:])) as model:
                require(model.solve(assumptions=pins), "A supposed necessary knot can be dropped from a refusal certificate")
        with Glucose3(bootstrap_with=clauses(prior + (forbidden,))) as model:
            require(not model.solve(assumptions=pins), "A source-local missing required word is actually allowed")
        checks.append({"closing_partners": partners, "held_laws": prior, "required_word_on_shared_pair_and_holder": "001",
                       "shared_pair": shared, "formal_example_holder": holder, "all_three_laws_needed": True})
    return checks


def stage_window(case, group, count, *, complete=False):
    """Read no more than the chronological accepted prefix requested by the caller."""
    raw, reference = bytes_at(SCIENCE, path(group, "physical"))
    paid, paid_ref = bytes_at(SCIENCE, path(group, "readings"))
    data = raw.decode("ascii")
    laws = tuple(map(tuple, array_prefix(data, "births", count)))
    events = array_prefix(data, "accepted_events", count)
    steps = array_prefix(gzip.decompress(paid).decode("ascii"), "retained_steps", count)
    offers = array_prefix(data, "raw", events[-1]["raw_draw"]) if events else ()
    stop = None
    if complete:
        tape = json.loads(raw)
        stop, _ = read_at(SCIENCE, path(group, "stop"))
        inherited(case, tape)
        require(stop["seed"] == tape["seed"] == scheduled(group) and stop["winner"] is None and tape["decision"] is None
                and stop["end"] == tape["terminal_absolute_birth"] == END and stop["start"] == MARK
                and tape["starting_accepted_position"] == 0 and tape["requested_local_cap"] == count == stop["new_births"] == 47
                and tape["stop"] == "cap" and len(offers) == len(tape["raw"]) == stop["new_offers"]
                and digest(offers) == tape["raw_sha256"] and digest(case["stage"] + laws) == stop["stage_sha256"] == tape["stage_sha256"],
                "The finite census requires complete ordered negative stops on the original A seeds")
    return laws, events, steps, offers, {"physical": reference, "payments": paid_ref, "source_stop": stop}


def advance(case, births, arms, born, event, law, paid):
    age = len(births) + 1
    before = case["base"] + births
    payer = tuple(event["held_pair"])
    supporters = [i for i, knot in enumerate(before) if set(payer) < set(knot)]
    require(age == event["birth"] == event["absolute_birth"] == paid["birth"] and event["verdict"] == "accepted"
            and event["local_birth"] == age - MARK and tuple(event["knot"]) == tuple(paid["knot"]) == law
            and tuple(paid["payer"]) == payer and supporters == event["payer_roster_indices"] and supporters
            and tuple(sorted((*payer, event["third"]))) == law and event["stage_sha256"] == digest(before + (law,)),
            "A saved actual write, drawn payer or stage changes the chronological prefix")
    for issued_name, row in paid["arms"].items():
        arm = arms[attest391.role(issued_name)]
        if arm.first_failure is not None:
            require(row["reason"] == "already_stopped" and row["first_failure"]["birth"] == arm.first_failure["birth"],
                    "An earlier stopped comparison restarted")
            continue
        mapped, drawn = arm.arm.names(law), arm.arm.names(payer)
        donors = [i for i, knot in enumerate(arm.arm.paid) if set(drawn) < set(knot)]
        require(row["before_sha256"] == digest(arm.arm.paid) and tuple(row["mapped_knot"]) == mapped
                and tuple(row["required_payer"]) == drawn and bool(donors) == row["drawn_held"],
                "The actual paid roster, donor availability, or translated identity differs")
        if row["passes"]:
            require(donors and row["drawn_used"] and row["gate"]["passes"]
                    and row["gate"]["ordered_stage_sha256"] == digest(arm.arm.paid + (mapped,)), "An actual retained stage lacks its certified exact payer")
            arm.arm = arm.arm.append(law)
        else:
            arm.first_failure = row
    present = {v for knot in before for v in knot}
    born.update((v, age) for v in law if v not in present)
    return births + (law,)


def gate_outcomes(prebirth, law, payer, arms):
    copies = {key: arm.clone() for key, arm in arms.items()}
    moves = {key: arm.write(prebirth, law, payer, exact=True) for key, arm in copies.items()}
    physical = moves["physical"]["passes"]
    full = all(row["passes"] for row in moves.values())
    sensitivity = all(moves[key]["passes"] for key in THIRTEEN)
    return {"payer": payer, "physical": physical, "all_seventeen": full, "governing_thirteen": sensitivity, "roles": moves}, copies


def signed_summary(result):
    signs = {}
    for word, row in result["signed"].items():
        siblings = row["siblings"]
        cuts = {}
        for role, proof in row["restorations"].items():
            values = tuple(sorted(int(x, 16) for x in proof["originals"]))
            gates = {"returning_original_count": len(values)}
            if values:
                gates["returning_originals_sha256"] = digest(values)
            cuts[CUT_LABELS[role]] = gates
        signs[word] = {"gates": {issued: row["gates"][ref] for ref, issued in SIGNED_GATES.items()},
                       "pre_originals": siblings["cohort"], "sibling_originals": siblings["signed_counts"].get("sibling", 0), "cuts": cuts}
    return signs


def evaluate(case, group, births, born, arms, raw=(), *, unpruned=False, audit=False):
    started = perf_counter()
    age = len(births) + 1
    stage = case["base"] + births
    panels, choices, tally = shortlist(case, births, born, unpruned=unpruned)
    structural_seconds = perf_counter() - started
    score_started = perf_counter()
    checks, spellings, winners = [], [], []
    for law, supported in sorted(choices.items()):
        exacts, cores = [], []
        with Project(stage + (law,)) as post:
            for candidate in supported:
                axes, nominated = candidate["axes"], candidate["words"]
                words = set(post.table(axes))
                require(set(nominated).isdisjoint(words), "The forced-partner test failed to close both named target words")
                if len(words) != 14:
                    continue
                panel = {**{k: candidate[k] for k in ("holder", "holder_birth", "axes")}, "slot": SLOT, "words_lost": nominated,
                         "before_mask": 65535, "after_mask": mask_of(words), "exact_16_to_14": True}
                result = exact_candidate(case, births + (law,), panel, {}, False)
                require(not result["gates"]["raw_core"] or candidate["eligible"], "A prebirth pruning condition excludes a fully signed raw core")
                exact = {"holder": candidate["holder"], "words": nominated, "raw_gates": result["gates"]}
                if audit:
                    exact["signed"] = signed_summary(result)
                exacts.append(exact)
                tally["exact"] += 1
                tally.update({label: result["gates"][label] for label in ("raw_core", "raw_primary", "raw_strongest")})
                if result["gates"]["raw_core"]:
                    cores.append((candidate, panel, result))
        if not exacts:
            continue
        checks.append({"knot": law, "exacts": exacts})
        if not cores:
            continue
        payers = sorted({p for row, *_ in cores for p in row["payers"]})
        legal = fully_paid = False
        for payer in payers:
            receipt, copies = gate_outcomes(age, law, payer, arms)
            recorded = [row for row in raw if tuple(row[2]) == payer and tuple(row[4]) == law]
            require(all(row[5] == ("accepted" if receipt["physical"] else "rejected") for row in recorded),
                    "A real raw offer contradicts the referee's exact whole-stage gate")
            legal = legal or receipt["physical"]
            fully_paid = fully_paid or receipt["all_seventeen"]
            spellings.append({"knot": law, **receipt, "actual_raw_draws": [row[0] for row in recorded]})
            tally.update(raw_core_payers=1, physical_core_payers=receipt["physical"], all_paid_core_payers=receipt["all_seventeen"],
                         sensitivity_core_payers=receipt["governing_thirteen"], actual_raw_core_payers=bool(recorded))
            if receipt["all_seventeen"]:
                for _, panel, signed in cores:
                    if signed["gates"]["raw_primary"]:
                        require(not recorded, "A supposedly unoffered complete primary was drawn in the sealed negative sample")
                        certified = exact_candidate(case, births + (law,), panel, {k: a.arm for k, a in copies.items()}, True)
                        require(certified["gates"]["primary"], "A signed and legally funded candidate fails the paid projection verification")
                        winners.append({"holder": panel["holder"], "knot": law, "payer": payer, "actual_raw_draws": [row[0] for row in recorded],
                                        "signed_candidate": certified})
        tally.update(raw_core_knots=1, physical_core_knots=legal, all_paid_core_knots=fully_paid)
    return {"stream": group, "birth": age, "before_sha256": digest(stage), "counts": dict(tally), "panels": panels,
            "structural": [{"knot": law, "panels": rows} for law, rows in sorted(choices.items())],
            "exact": checks, "payments": spellings, "full_primary": winners}, {
                "structural_s": structural_seconds, "exact_and_paid_s": perf_counter() - score_started}


def raw_core_keys(result):
    return {(row["knot"], r["holder"], r["words"]) for row in result["exact"] for r in row["exacts"] if r["raw_gates"]["raw_core"]}


def placement(row):
    return row["holder"], tuple(row["knot"]), tuple(row["payer"]), tuple(row["words"])


def compare_payment(expected, issued, law, arms, require_equal):
    for name in ("physical", "all_seventeen", "governing_thirteen"):
        require_equal(issued[name], expected[name], f"each spelling's {name} gate")
    roles = {attest391.role(k): v for k, v in issued["arms"].items()}
    require_equal(roles.keys(), expected["roles"].keys(), "all 17 comparison spellings")
    reasons = {None: None, "drawn_pair_unavailable": "actual_payer_unavailable", "required_word_absent": "whole_stage_gate_failed"}
    for name, shown in roles.items():
        move = expected["roles"][name]
        layout = arms[name].arm
        mapped, payer = layout.names(law), layout.names(expected["payer"])
        donors = tuple(i for i, knot in enumerate(layout.paid) if set(payer) < set(knot))
        require_equal((tuple(shown["mapped_knot"]), tuple(shown["mapped_pair"]), tuple(shown["donors"]), shown["passes"]),
                      (mapped, payer, donors, move["passes"]), f"{name} mapped exact payer or whole-stage verdict")
        if "stopped_at" in move:
            require_equal((shown["reason"], shown["first_failure"]["birth"]), ("stopped_before_prefix", move["stopped_at"]), f"{name} stopped age")
        else:
            require_equal(shown["reason"], reasons[move["reason"]], f"{name} payment disposition")
        if shown.get("gate") and not shown["passes"]:
            stage = layout.paid + (mapped,)
            hole = tuple(shown["gate"]["missing_triple"])
            word = shown["gate"]["missing_word"]
            require_equal(set(hole) <= {v for knot in stage for v in knot} and (hole not in stage or len(set(word)) == 2), True,
                          f"{name} cited required word")
            with Project(stage) as board:
                require_equal(board.obtain(hole, word), None, f"{name} cited missing word")


def compare_site(own, issued, stage, arms, *, next_event=None):
    """Match the exact candidate, sign, payer, and tie sets without consulting them during scoring."""
    def equal(shown, expected, field):
        require(shown == expected, f"C stream {own['stream']} before {own['birth']} differs on {field}: {shown!r} vs {expected!r}")

    equal((issued["stream"], issued["before_birth"], issued["stage_sha256"]), (own["stream"], own["birth"], own["before_sha256"]), "site and physical stage")
    bound = 1 + max(map(max, stage))
    pairs = len({p for knot in stage for p in combinations(knot, 2)})
    equal((issued["width"], issued["held_pairs"]), (bound, pairs), "all present names and held pairs")
    equal({int(h): birth for h, birth in issued["post99_holders"].items()}, {p["holder"]: p["holder_birth"] for p in own["panels"]}, "all present post-99 holders")
    equal(set(map(attest391.role, issued["roles"])), set(arms), "whole comparison roster")
    equal(set(map(attest391.role, issued["governing_thirteen_roles"])), set(THIRTEEN), "thirteen-role sensitivity roster")
    equal(set(map(attest391.role, issued["prior_paid_stops"])), {n for n, a in arms.items() if a.first_failure is not None}, "permanently stopped branches")
    if next_event is not None:
        equal(issued["next_actual_offer"], next_event, "actual draw association")
    equal(issued.get("qualified_raw_matches", []), [], "unofferedness of complete alternatives")

    supported = {(row["knot"], p["holder"], p["words"][0]) for row in own["structural"] for p in row["panels"]}
    offered = {(tuple(row["knot"]), h, first) for row in issued["structural_candidates"] for h, first in row["holder_orientation"]}
    equal(offered, supported, "each forced, held structural candidate")

    def panels(rows, label):
        return {(tuple(row["knot"]), p["holder"], tuple(p["words"])): p for row in rows for p in row[label]}

    theirs, ours = panels(issued["exact_comparisons"], "panels"), panels(own["exact"], "exacts")
    equal(theirs.keys(), ours.keys(), "each exact complementary loss")
    for identity, panel in theirs.items():
        independent = ours[identity]
        for name in ("raw_core", "raw_primary", "raw_strongest"):
            equal(panel[name], independent["raw_gates"][name], f"{identity} {name}")
        for word, sign in panel["signed"].items():
            audited = independent["signed"][word]
            equal({k: sign[k] for k in ("gates", "pre_originals", "sibling_originals")},
                  {k: audited[k] for k in ("gates", "pre_originals", "sibling_originals")}, f"{identity} {word} signed sibling and source tests")
            equal(sign["cuts"].keys(), audited["cuts"].keys(), f"{identity} {word} all five literal cuts")
            for name, counts in audited["cuts"].items():
                equal({k: sign["cuts"][name].get(k) for k in counts}, counts, f"{identity} {word} originals in {name}")

    theirs = {(tuple(row["knot"]), tuple(p["payer"])): p for row in issued["exact_comparisons"] for p in row["spellings"]}
    ours = {(p["knot"], p["payer"]): p for p in own["payments"]}
    equal(theirs.keys(), ours.keys(), "all tested payer spellings of every raw-core knot")
    for key, proof in theirs.items():
        law, payer = key
        equal(proof["third"], next(v for v in law if v not in payer), "the payer spelling's third")
        compare_payment(ours[key], proof, law, arms, equal)

    primary = own["full_primary"]
    strongest = {r["knot"] for r in primary if r["signed_candidate"]["gates"]["strongest"]}
    counts = own["counts"]
    common = ("eligible_holders", "full_before", "source_compatible_orientations", "exact", "raw_core", "raw_primary", "raw_strongest")
    independent_tally = {k: counts.get(k, 0) for k in common} | {
        "orientations": 2 * counts.get("full_before", 0),
        "funded_orientations": sum(bool(o.get("funded_knots")) for p in own["panels"] for o in p["orientations"] if o["eligible"]),
        "structural_options": counts["funded_prefix_knots"], "structural_panels": len(supported), "checked_spellings": len(ours),
        "paid_core_options": counts.get("all_paid_core_knots", 0), "paid_primary_options": len({r["knot"] for r in primary}),
        "paid_strongest_options": len(strongest)}
    equal(issued["counts"], independent_tally, "every registered stage tally")
    qualified = {(row["knot"], row["payer"]) for row in primary}
    equal({(tuple(row["knot"]), tuple(row["payer"])) for row in issued["qualified"]}, qualified, "qualifying spellings")
    mass = Fraction(9 * len(qualified), 10 * pairs * bound)
    equal(tuple(issued["exact_raw_mass"]), (mass.numerator, mass.denominator), "exact mass under the held-pair proposer")
    ties = sorted(placement(row | {"words": row["signed_candidate"]["words"]}) for row in primary)
    equal([placement(r) for r in issued["ties"]], ties, "all complete ties in frozen order")
    equal(None if issued["first"] is None else placement(issued["first"]), ties[0] if ties else None, "ordered first primary at stage")


def calibration(issued=None):
    started = perf_counter()
    case = origin()
    source_counts = witness_counts(case)
    source, base_timing = evaluate(case, None, case["births"], {}, case["roots"], audit=issued is not None)
    require(not source["panels"], "There is no post-99 holder at the source")
    rows, clocks = [], []
    shown = {} if issued is None else {(r["stream"], r["before_birth"]): r for r in issued["rows"]}
    if issued is not None:
        require(shown.keys() == {(None, MARK + 1), *PILOTS}, "The comparison pilot contains an additional archive site")
        compare_site(source, shown[None, MARK + 1], case["stage"], case["roots"])
    for stream, age in PILOTS:
        arms = {n: a.clone() for n, a in case["roots"].items()}
        laws, events, paid, _, references = stage_window(case, stream, age - MARK - 1)
        births = case["births"]
        born = {}
        for law, event, step in zip(laws, events, paid, strict=True):
            births = advance(case, births, arms, born, event, law, step)
        row, times = evaluate(case, stream, births, born, arms, audit=issued is not None)
        if issued is not None:
            compare_site(row, shown[stream, age], case["base"] + births, arms)
        unpruned, brute_times = evaluate(case, stream, births, born, arms, unpruned=True)
        require(raw_core_keys(row) == raw_core_keys(unpruned), "The necessary prebirth cuts remove or add a complete raw-core candidate")
        nominee = EXPECTED_NEAR_MISSES[stream, age]
        matching = [pay for pay in row["payments"] if pay["knot"] == nominee]
        require(matching and all(not pay["physical"] for pay in matching)
                and any(x["knot"] == nominee and any(r["raw_gates"]["raw_primary"] for r in x["exacts"]) for x in row["exact"]),
                "The known literal signed positive does not reproduce its physical refusal")
        rows.append({**row, "references": references, "unpruned_raw_core_count": len(raw_core_keys(unpruned))})
        clocks.append({"stream": stream, "birth": age, **times, "unpruned_audit_s": sum(brute_times.values())})
    outcome = {"science": SCIENCE, "fixed99_originals": source_counts, "fixed99": source, "source_obstructions": structural_obstructions(case),
               "pilots": rows, "new_proposal_draws": 0}
    timing = {"fixed_99_read": base_timing, "pilots": clocks, "elapsed_s": perf_counter() - started}
    if issued is None:
        save_result("calibration", outcome, timing)
    else:
        outcome["reconciles_issued_pilot"] = True
        save_result("pilot_reconciliation", outcome, timing)
    return {"fixed99": source["counts"], "pilots": [{"stream": r["stream"], "birth": r["birth"], **r["counts"]} for r in rows]}, timing


def source_identity(a_closure):
    refs = []
    for item in (origin391, read391, source391, attest391):
        file = Path(item.__file__).absolute()
        rel = file.relative_to(ROOT).as_posix()
        raw, ref = bytes_at(a_closure, rel)
        require(raw == file.read_bytes(), f"The independent inherited method differs from the A closure: {rel}")
        refs.append(ref)
    return refs


def save_result(stem, evidence, timing):
    path = HERE / f"{stem}.json.gz"
    if path.exists():
        saved = json.loads(gzip.decompress(path.read_bytes()))
        require(encoded(saved["evidence"]) == encoded(evidence), "The independently audited census changes on replay")
    else:
        path.write_bytes(gzip.compress(encoded({"evidence": evidence, "timing": timing}) + b"\n", mtime=0))


def full(release, a_closure, issued, *, stream_only=None):
    """Run the finite census only after the C implementation and A closure are sealed."""
    started = perf_counter()
    program = HERE.parent.relative_to(ROOT).as_posix()
    plan = f"{program}/preregistration.md"
    preregistration, release_ref = bytes_at(release, plan)
    require(preregistration == git_bytes(DESIGN, plan), "The released result changes the frozen C registration")
    code_ref = {"path": Path(__file__).relative_to(ROOT).as_posix(), "sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
    official, issued_ref = read_at(release, issued)
    require((official["design_seal"], official["a_science_seal"], official["new_draws"], official["new_histories"]) == (DESIGN, SCIENCE, 0, 0),
            "The issued census changes the study or draws new material")
    offered_sites = [(r["stream"], r["before_birth"]) for r in official["rows"]]
    ordered_sites = [(g, birth) for g in GROUPS for birth in range(MARK + 1, END + 1)]
    require(offered_sites == ordered_sites[:official["stages_read"]] and offered_sites,
            "Issued stages fall outside the frozen order or repeat a prefix")
    by_site = dict(zip(offered_sites, official["rows"], strict=True))
    inputs = source_identity(a_closure)
    case = origin()
    scopes = GROUPS if stream_only is None else (stream_only,)
    result, totals, references = [], Counter(), []
    winners = []
    elapsed_scoring = elapsed_structural = 0.0
    for stream in scopes:
        births = case["births"]
        born = {}
        arms = {name: arm.clone() for name, arm in case["roots"].items()}
        laws, events, paid, raw, reference = stage_window(case, stream, END - MARK, complete=True)
        references.append(reference)
        by_age = defaultdict(list)
        for row in raw:
            by_age[MARK + row[1]].append(row)
        for law, event, step in zip(laws, events, paid, strict=True):
            result_row, elapsed = evaluate(case, stream, births, born, arms, by_age[event["birth"]], audit=True)
            index = stream, result_row["birth"]
            require(index in by_site, f"Issued census ends before the independent referee at {index}")
            compare_site(result_row, by_site[index], case["base"] + births, arms, next_event=event)
            result.append(result_row)
            totals.update(result_row["counts"])
            totals["prebirths"] += 1
            elapsed_scoring += elapsed["exact_and_paid_s"]
            elapsed_structural += elapsed["structural_s"]
            if result_row["full_primary"]:
                ties = sorted(result_row["full_primary"], key=lambda r: (r["holder"], r["knot"], r["payer"], r["signed_candidate"]["words"]))
                winners = [{"stream": stream, "birth": result_row["birth"], **winner} for winner in ties]
                break
            births = advance(case, births, arms, born, event, law, step)
        if winners:
            break
    require(winners or totals["prebirths"] == len(scopes) * 47, "The saved negative census does not cover all required prebirth stages")
    if stream_only is None:
        first = None if not winners else {"stream": winners[0]["stream"], "before_birth": winners[0]["birth"],
            "holder": winners[0]["holder"], "knot": winners[0]["knot"], "payer": winners[0]["payer"],
            "third": next(v for v in winners[0]["knot"] if v not in winners[0]["payer"]), "words": winners[0]["signed_candidate"]["words"]}
        require(totals["prebirths"] == official["stages_read"] and encoded(first) == encoded(None if official["first_legal"] is None else
                {k: official["first_legal"][k] for k in first or ()})
                and official["terminal"] == ("first_legal_stage" if winners else "exact_exhaustion"), "The overall census stop differs")
        aggregate = Counter()
        for r in official["rows"]:
            aggregate.update(r["counts"])
        require(dict(aggregate) == official["aggregate"], "The issued aggregate does not sum over the independent stage comparisons")
    evidence = {"science": SCIENCE, "design": DESIGN, "c_release": release_ref, "c_issued_output": issued_ref, "referee_code": code_ref, "a_closed": a_closure,
                "site_comparisons": len(result), "new_histories": 0, "pruning": {
                    "fresh_third": "Any prior assignment extends by choosing the fresh third opposite the first payer name.",
                    "old_names": "A new ternary knot excludes a signed target only if both other names equal its holder in all prior target states.",
                    "signed_sources": "Conjoining a law cannot create a signed support or a same-original mate absent before it."},
                "independent_inputs": inputs, "source_obstructions": structural_obstructions(case),
                "caps": references, "totals": dict(totals), "full_primary": winners, "rows": result, "new_proposal_draws": 0}
    timing = {"structural_s": elapsed_structural, "exact_and_paid_s": elapsed_scoring, "elapsed_s": perf_counter() - started}
    save_result("census" if stream_only is None else f"stream-{stream_only}", evidence, timing)
    return dict(totals) | {"primary": len(winners)}, timing


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--calibrate", action="store_true", help="Read only fixed99 and the two named closed prebirths")
    action.add_argument("--release", help="Frozen C output revision")
    parser.add_argument("--a-closure", help="Closed A revision carrying its independent controls")
    parser.add_argument("--issued", help="Repository-relative C result path in the output seal")
    parser.add_argument("--issued-pilot", type=Path, help="Compare calibration only to the three issued pilot records")
    parser.add_argument("--stream", type=int, choices=GROUPS, help="Optional single-stream subset of the sealed full census")
    args = parser.parse_args()
    if not args.calibrate:
        require(args.a_closure is not None and args.issued is not None, "Supply the A closure and C result to audit their finite records")
    if args.issued_pilot is not None:
        require(args.calibrate, "The issued pilot is restricted to calibration")
    pilot = None if args.issued_pilot is None else json.loads(args.issued_pilot.read_bytes())
    print(json.dumps(calibration(pilot) if args.calibrate else full(args.release, args.a_closure, args.issued, stream_only=args.stream), separators=(",", ":")))
