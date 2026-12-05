"""Fixed-original comparisons on three named published births. No growth or candidate search."""

from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "PAID-AND-DEEP-REUSE-20261205-001"
ART = Path("artifacts") / OLD / (OLD + "-E001_two_arms")
SEAL = "1f7b1cbd88e3e185bf86fdcb40225ba75e9b4747"
ORIGINALS = tuple(range(27))
MASK = (1 << 27) - 1
TRIPLES = tuple(map("".join, product("01", repeat=3)))
QUARTETS = tuple(map("".join, product("01", repeat=4)))


def check(flag, why):
    if not flag:
        raise ValueError(why)


def stored(path):
    data = subprocess.check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(data) if str(path).endswith(".gz") else data), sha256(data).hexdigest()


def pins(names, w):
    return [n + 1 if c == "1" else -n - 1 for n, c in zip(names, w, strict=True)]


def bits(state, axes):
    return "".join(str((state >> k) & 1) for k in axes)


def fits(state, law):
    return len({(state >> k) & 1 for k in law}) == 2


def formula(stage):
    return [tuple(sign * (v + 1) for v in k) for k in stage for sign in (1, -1)]


def solve(solver, assumptions, stage=None):
    if not solver.solve(assumptions=assumptions):
        return None
    v = sum(1 << (u - 1) for u in solver.get_model() if u > 0)
    check(all(((v >> (abs(lit) - 1)) & 1) == (lit > 0) for lit in assumptions), "signed witness differs")
    if stage is not None:
        check(all(fits(v, law) for law in stage), "full-state witness breaks a retained law")
    return v


def cohort(pre, axes, sign):
    result = {}
    with Minisat22(bootstrap_with=formula(pre)) as query:
        restriction = pins(axes, sign)
        while (state := solve(query, restriction, pre)) is not None:
            original = state & MASK
            check(original not in result, "repeated original input")
            result[original] = state
            query.add_clause([-lit for lit in pins(ORIGINALS, bits(state, ORIGINALS))])
    return result


def case(tag, age, holder, s):
    donor, fd = stored(ART / "donors" / (tag + ".json"))
    later, fl = stored(ART / "later" / (tag + ".json"))
    read, fr = stored(ART / "later-readings" / (tag + ".json.gz"))
    hit = next(entry for entry in read["readings"] if entry["birth"] == age)
    eligible = [w for w in hit["losses"] if w["holder"] == holder and w["word"] == s]
    check(len(eligible) == 1, "historical fixture selection differs")
    w = eligible[0]
    base, births = tuple(map(tuple, donor["base"])), tuple(map(tuple, later["births"][:age]))
    axes, q, hole = tuple(w["axes"]), tuple(w["old_quartet"]), set(w["old_excluded"])
    pre, post, n = base + births[:-1], base + births, births[-1]
    slot = axes.index(holder)
    check(len(axes) == 4 and slot == w["replaced_slot"] and all(v in ORIGINALS for v in axes if v != holder)
          and tuple(w["knot"]) == n and tuple(w["offer"]["knot"]) == n, "mismatched fixed reading")
    cut = {"M": len(base) + w["source_birth"] - 1, "D": w["starting_index"]}
    if tag.startswith("deep"):
        cut["J"] = len(base) + read["summary"]["selected"]["founder"]["founder_birth"] - 1
    signed = {}
    cohorts = []
    with ExitStack() as stack:
        make = lambda clauses: stack.enter_context(Minisat22(bootstrap_with=clauses))
        before, after = make(formula(pre)), make(formula(post))
        toggle = lambda clause: tuple(-lit if abs(lit) == holder + 1 else lit for lit in clause)
        solo = make(formula(pre) + [toggle(clause) for clause in formula(post)])
        cut_rows = {name: make(formula(post[:idx] + post[idx + 1:])) for name, idx in cut.items()}
        for sign in (s, w["complement"]):
            old = cohort(pre, axes, sign)
            cohorts.append(set(old))
            t = sign[slot]
            other = str(1 - int(t))
            sibling = sign[:slot] + other + sign[slot + 1:]
            lost, kept = pins(axes, sign), pins(axes, sibling)
            check(solve(after, lost) is None, "historical signed loss failed")
            cut_details = {}
            for arm, query in cut_rows.items():
                values = [v for v in QUARTETS if solve(query, lost + pins(q, v)) is not None]
                fixed = [u for u in old if solve(query, lost + pins(ORIGINALS, bits(u, ORIGINALS))) is not None]
                allowed = [v for v in values if v not in hole]
                sample = solve(query, lost + pins(q, allowed[0]), post[:cut[arm]] + post[cut[arm] + 1:]) if allowed else None
                cut_details[arm] = {
                    "restores": bool(values), "restored_original_quartet_words": values,
                    "source_forbidden_words_reached": sorted(hole.intersection(values)),
                    "persist_after_Q_reimposition": allowed, "exclusive": bool(values) and not allowed,
                    "same_previously_supporting_originals_restored": len(fixed),
                    "bypass_example": None if sample is None else {"full": hex(sample), "original": hex(sample & MASK),
                                                                  "target_word": sign, "Q_word": bits(sample, q)}}
            classes = Counter()
            solo_inputs = every_solo = survivors = 0
            examples = {}
            for u, prior in sorted(old.items()):
                original_pins = pins(ORIGINALS, bits(u, ORIGINALS))
                pre_ports = [v for v in TRIPLES if solve(before, original_pins + lost + pins(n, v)) is not None]
                post_ports = [v for v in TRIPLES if solve(after, original_pins + kept + pins(n, v)) is not None]
                check(set(pre_ports) <= {"000", "111"} and bool(pre_ports), "a mixed before state would survive N")
                if holder in n:
                    check(pre_ports == [t * 3], "direct singleton signed word mismatch")
                survivors += bool(post_ports)
                classes[(",".join(pre_ports), ",".join(post_ports))] += 1
                twin = solve(solo, original_pins + lost, pre)
                if twin is not None:
                    solo_inputs += 1
                    after_flip = twin ^ (1 << holder)
                    check(all(fits(after_flip, law) for law in post) and (after_flip & MASK) == u, "bad solo flip")
                    examples.setdefault("solo", {"u": hex(u), "before": hex(twin), "after": hex(after_flip)})
                # A before state fails a solo flip iff one of the older incident laws
                # then becomes constant, or the new law excludes its flipped state.
                bad = None
                if holder in n:
                    for k in pre:
                        if holder in k:
                            mates = tuple(v for v in k if v != holder)
                            bad = solve(before, original_pins + lost + pins(mates, other * 2))
                            if bad is not None:
                                break
                else:
                    bad = prior
                if bad is None:
                    every_solo += 1
                else:
                    check(any(not fits(bad ^ (1 << holder), k) for k in post), "counterexample to solo freedom invalid")
                    survivor = solve(after, original_pins + kept, post)
                    examples.setdefault("non_solo", {"u": hex(u), "before": hex(bad),
                        "after_same_input": hex(survivor) if survivor is not None else None,
                        "violated_by_flipping_h_alone": [k for k in post if not fits(bad ^ (1 << holder), k)]})
            archived = next(r for r in w["original_supports"] if r["word"] == sign)
            check((len(old), survivors) == (archived["before_lost"], archived["after_sibling_on_same_original"]),
                  "original-input census differs from sealed reading")
            signed[sign] = {"sibling": sibling, "old_originals": len(old), "survivors": survivors,
                            "has_at_least_one_solo_witness": solo_inputs, "all_losing_completions_flip_solo": every_solo,
                            "before_lost_and_post_sibling_N_words": [{"before_lost": a.split(","),
                                "after_sibling": b.split(",") if b else [], "original_count": count}
                                for (a, b), count in sorted(classes.items())],
                            "signed_cuts": cut_details, "examples": examples}
        check({MASK ^ v for v in cohorts[0]} == cohorts[1], "signed input cohorts violate complementation")
    return {"archived_group": tag, "birth": age, "target_axes": axes, "source_Q": q, "excluded_source_Q": sorted(hole),
            "target_before_after_counts": [len(w["before_words"]), len(w["after_words"])], "holder": holder,
            "N_and_port_order": n, "h_in_N": holder in n, "drawn_payer": w["offer"]["held_pair"],
            "third": w["offer"]["third"], "cuts": {k: post[i] for k, i in cut.items()},
            "signed": signed, "receipt_sha256": {"donor": fd, "history": fl, "readings": fr}}


def run():
    checked, receipt = stored(Path("research") / OLD / "actual_payment/receipt.json.gz")
    check(checked["passes"] and checked["birth"] == 101 and checked["first_failure"] is None,
          "known-history funded comparison differs")
    return {"label": "pre-run calibration solely on named archived births", "archive_seal": SEAL,
            "birth_101_retrospective_paid_comparison": {"sha256": receipt, "passes": True,
                                                        "common_actual_payer": checked["common_actual_payer"]},
            "cases": [case("deep-7", 29, 30, "0100"), case("deep-7", 101, 35, "0101"), case("paid-3", 92, 46, "0001")]}


if __name__ == "__main__":
    output = run()
    data = (json.dumps(output, separators=(",", ":")) + "\n").encode()
    path = HERE / "fixed_ports.json"
    if path.exists():
        check(path.read_bytes() == data, "calibration replay changed")
    else:
        with path.open("xb") as f:
            f.write(data)
    print(path.name, sha256(data).hexdigest())
