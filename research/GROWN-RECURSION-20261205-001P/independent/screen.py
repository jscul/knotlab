"""Independent explicit-new-variable SAT screen on the six closed I rosters."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import resource
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
I = "GROWN-RECURSION-20261205-001I"
I_SEAL = "b97c22714f9bca3ce21ad3002ac3813fc74168d2"
P_DESIGN = "5da35f97ad37d6e06f2198dadaa4f32ad27b3977"
PRIOR = Path("research") / I / "independent"
DESIGN = Path("proofs/GROWN-RECURSION-20261205-001P/GROWN-RECURSION-20261205-001P-P001_original_helpers/plan.md")
AXES = (45, 48, 44, 46)
EXCLUDED = ("0000", "1111")
PRIMARY = AXES.index(48)
SLOTS = tuple(range(4))
WORDS = tuple("".join(row) for row in product("01", repeat=4))
FLIP = str.maketrans("01", "10")


def need(test, message):
    if not test:
        raise ValueError(message)


def file_at(commit, rel):
    raw = check_output(["git", "show", f"{commit}:{rel.as_posix()}"], cwd=ROOT)
    ref = {"commit": commit, "path": rel.as_posix(), "sha256": sha256(raw).hexdigest()}
    return raw, ref


def archived(rel):
    raw, ref = file_at(I_SEAL, rel)
    return json.loads(gzip.decompress(raw) if rel.suffix == ".gz" else raw), ref


def stage_sha(stage):
    return sha256(json.dumps(stage, separators=(",", ":")).encode()).hexdigest()


def pair_index(stage):
    held = {}
    for i, knot in enumerate(stage):
        for pair in combinations(knot, 2):
            held.setdefault(pair, []).append(i)
    return held


def names(stage):
    return {p for knot in stage for p in knot}


def clauses(law):
    v = [i + 1 for i in law]
    return v, [-x for x in v]


def pins(axes, word):
    return tuple(name + 1 if bit == "1" else -name - 1 for name, bit in zip(axes, word, strict=True))


def full_cnf(stage):
    return [c for knot in stage for c in clauses(knot)]


@contextmanager
def solver(stage, additions=()):
    with Glucose3(bootstrap_with=full_cnf(stage) + list(additions)) as board:
        yield board


def table(board, axes):
    return tuple(word for word in WORDS if board.solve(assumptions=pins(axes, word)))


def read_state(board, units=()):
    if not board.solve(assumptions=units):
        return None
    return sum(1 << (lit - 1) for lit in board.get_model() if lit > 0)


def word_of(state, axes):
    return "".join(str((state >> k) & 1) for k in axes)


def holds(stage, state):
    return all(len({(state >> v) & 1 for v in law}) == 2 for law in stage)


def restore_inputs(stage, axes, word):
    result = {}
    with solver(stage) as board:
        input_bits = tuple(range(27))
        while (state := read_state(board, pins(axes, word))) is not None:
            u = state & ((1 << 27) - 1)
            need(u not in result and holds(stage, state) and word_of(state, axes) == word,
                 "A complete original must have one faithful counted model")
            result[u] = state
            board.add_clause([-literal for literal in pins(input_bits, word_of(u, input_bits))])
    return result


def forced_as_holder(before, axes, word, h, grown):
    """Two explicit SAT assumptions per operand decide whether NAE can kill the word."""
    units = pins(axes, word)
    bit = word[axes.index(h)]
    witness = read_state(before, units)
    need(witness is not None, "A cofactor from a complete target table must be feasible")
    result = set()
    opposite = h + 1 if bit == "0" else -h - 1
    for name in grown:
        if name == h:
            continue
        # The initial full model is a positive witness whenever its value differs.
        initial = (witness >> name) & 1
        if initial == int(bit):
            test = (name + 1 if opposite > 0 else -name - 1)
            if not before.solve(assumptions=units + (test,)):
                result.add(name)
    return result


def ensure_exact_old_sources(mode):
    lower, lower_ref = archived(PRIOR / "source64_referee.json.gz")
    reported, original_ref = archived(PRIOR / "census66_referee.json.gz")
    source = lower["source"]
    base, upper64 = tuple(map(tuple, source["base"])), tuple(map(tuple, source["births"]))
    stage64 = tuple(map(tuple, source["stage"]))
    need(base + upper64 == stage64 and len(upper64) == 64 and names(base) == set(range(27))
         and len(names(stage64)) == 48 and stage_sha(stage64) == reported["source_stage_sha256"],
         "The anchored I origin differs from its independently sealed physical state")
    all_rows = reported["qualified"]
    need(len(all_rows) == 6 and all(not row["observed_draw"] for row in all_rows), "The source roster must be the six closed finite I cases")
    candidates = all_rows[:1] if mode == "pilot" else all_rows
    for rank, row in enumerate(candidates, 1):
        first, second = tuple(map(tuple, row["physical_laws"]))
        closure = row["fully_checked_closing"]
        first_pair, second_pair = tuple(row["intro"]["pair"]), tuple(closure["payer"])
        stage65, stage66 = stage64 + (first,), stage64 + (first, second)
        need(first_pair in pair_index(stage64) and set(first_pair) < set(first) and 48 in first
             and second_pair in pair_index(stage65) and set(second_pair) < set(second)
             and row["all_grown_closing_knot"] and tuple(closure["panels"][0]["axes"]) == AXES
             and tuple(closure["panels"][0]["words"]) == EXCLUDED and len(names(stage66)) == 49,
             "Saved I case has a different fixed paying chronology or signed reading")
        with solver(stage65) as pre, solver(stage66) as post:
            need(table(pre, AXES) == WORDS and set(table(post, AXES)) == set(WORDS) - set(EXCLUDED),
                 "The sealed I certificate differs under literal SAT before and after b66")
        yield {"rank": rank, "base": base, "stage": stage66, "prior_pair": first_pair, "prior_close": second,
               "prior_closing_pair": second_pair, "stage_sha256": stage_sha(stage66), "references": [lower_ref, original_ref]}


def shared_partner_test(stage, pair):
    """Exact fresh faithfulness test from the already audited uniform F lemma."""
    x,z = pair
    thirds = {}
    for law in stage:
        for uv in combinations(law, 2):
            third, = set(law) - set(uv)
            thirds.setdefault(uv, set()).add(third)
    return [uv for uv, out in sorted(thirds.items()) if x in out and z in out]


def closure_inventory(after_intro, grown, h):
    indexed = pair_index(after_intro)
    rows = {}
    for pair in combinations(sorted(grown), 2):
        law = (*pair, h)
        if law in after_intro:
            continue
        keys = [p for p in combinations(law, 2) if p in indexed]
        if keys:
            rows[law] = {"closing": law, "payers": keys,
                         "from_new_introduction_only": [p for p in keys if all(i==len(after_intro)-1 for i in indexed[p])]}
    return rows


def immediate_return(raw_cut, after_intro, closure, axes, words, slot):
    """Check each exact lost word with both writes retained and only b66 erased."""
    branch = raw_cut + (after_intro[-1], closure)
    signed = {}
    with solver(branch) as board:
        for word in words:
            state = read_state(board, pins(axes, word))
            aligned = [u for u in EXCLUDED if all(u[i] == word[i] for i in SLOTS if i != slot)]
            need(len(aligned) <= 1, "A complementary source sign must have unique retained values")
            expected = aligned[0] if aligned else None
            only_aligned, bypass = False, None
            if state is not None and expected is not None:
                tests = pins(AXES, expected)
                for fact in tests:
                    bypass = read_state(board, pins(axes, word) + (-fact,))
                    if bypass is not None:
                        break
                only_aligned = bypass is None
            signed[word] = {"returns": state is not None, "expected_b66_word": expected,
                            "restoration_state_hex": hex(state) if state is not None else None,
                            "only_aligned": only_aligned, "bypass_state_hex": hex(bypass) if bypass is not None else None}
    return signed


def evidence(stage_before, law, axes, words):
    """Direct explicit-child SAT check on each 16→14 candidate after cofactor pruning."""
    after = stage_before + (law,)
    with solver(after) as b:
        actual = table(b, axes)
    need(set(actual) == set(WORDS) - set(words), "An exact lost word disagrees with complete post-close SAT")
    with solver(stage_before) as b:
        examples = {w: read_state(b, pins(axes, w)) for w in words}
    need(all(holds(stage_before, state) and word_of(state, axes) == w and not holds((law,), state) for w, state in examples.items()),
         "A direct predecessor witness does not lose exactly by the nominated close")
    return {word: hex(state) for word, state in examples.items()}


def source_run(source):
    time = perf_counter()
    stage = source["stage"]
    grown = names(stage) - names(source["base"])
    h = 1 + max(names(stage))
    need(grown == set(range(27, h)) and len(grown) == 22, "Incorrect grown participant universe")
    introductory = [p for p in sorted(pair_index(stage)) if set(p) <= grown]
    stats, slot_counts, near, passed = Counter(), {i: Counter() for i in SLOTS}, [], []
    for pair in introductory:
        blockers = shared_partner_test(stage, pair)
        first = (*pair, h)
        starting = stage + (first,)
        options = closure_inventory(starting, grown, h)
        counts = {"intro": first, "payer": pair, "physical_fresh_legal": not blockers, "shared_pair_obstructions": blockers,
                  "closing_laws_with_payer": len(options), "closing_spells": sum(len(x["payers"]) for x in options.values()),
                  "closing_aliases_newly_paid": sum(len(x["from_new_introduction_only"]) for x in options.values()), "slots": {}}
        near.append(counts)
        stats.update(grown_held_intro_pairs=1, physical_fresh_introductions=not blockers,
                     gross_closing_law_paths=counts["closing_laws_with_payer"], gross_closing_spelling_paths=counts["closing_spells"],
                     gross_new_payer_aliases=counts["closing_aliases_newly_paid"])
        if blockers:
            continue
        stats.update(legal_intro_closing_law_paths=counts["closing_laws_with_payer"],
                     legal_intro_closing_spelling_paths=counts["closing_spells"],
                     legal_intro_new_payer_aliases=counts["closing_aliases_newly_paid"])
        with solver(starting) as pre:
            for slot in SLOTS:
                axes = AXES[:slot] + (h,) + AXES[slot + 1:]
                t = table(pre, axes)
                receipt = {"pre_word_count": len(t), "pre_words_missing": sorted(set(WORDS) - set(t)),
                           "exact_then_immediate": [], "closure_loss_pair_counts": {}}
                counts["slots"][slot] = receipt
                slot_counts[slot].update(eligible_intros=1, fully_open_intros=len(t)==16)
                if len(t) != 16:
                    continue
                lost = {law: [] for law in options}
                for word in WORDS[:8]:
                    pinned = forced_as_holder(pre, axes, word, h, grown)
                    for (a,z) in combinations(sorted(pinned), 2):
                        closing = (a,z,h)
                        if closing in lost:
                            lost[closing].append(word)
                receipt["closure_loss_pair_counts"] = dict(Counter(map(len, lost.values())))
                slot_counts[slot].update(fully_open_intro_closing_law_paths=len(options),
                                         fully_open_intro_closing_spelling_paths=counts["closing_spells"])
                for closing, removed in sorted(lost.items()):
                    if len(removed) != 1:
                        continue
                    words = (removed[0], removed[0].translate(FLIP))
                    before_examples = evidence(starting, closing, axes, words)
                    signature = immediate_return(stage[:-1], starting, closing, axes, words, slot)
                    both = all(sign["returns"] for sign in signature.values())
                    aligned = all(sign["only_aligned"] for sign in signature.values())
                    n_aliases = len(options[closing]["payers"])
                    slot_counts[slot].update(exact_closing_law_paths=1, exact_closing_spelling_paths=n_aliases,
                                             exact_and_raw_both_returns=both, exact_and_aligned_returns=aligned)
                    row = {**options[closing], "axes": axes, "lost": words, "pre_accept_examples_hex": before_examples,
                           "omit66": signature, "both_return": both, "only_aligned": aligned}
                    receipt["exact_then_immediate"].append(row)
                    if aligned:
                        passed.append({"intro": first, "slot": slot, **row})
    return {"rank": source["rank"], "source_stage_sha256": source["stage_sha256"], "closed_intro_payer": source["prior_pair"],
            "closed_b66_knot": source["prior_close"], "held_pairs": len(pair_index(stage)),
            "width_before_67": h, "references": source["references"], "totals": dict(stats),
            "by_slot": {i: dict(d) for i,d in slot_counts.items()}, "details": near,
            "survived_necessary_test": passed, "seconds": perf_counter() - time}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("pilot", "all"))
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    _, frozen = file_at(P_DESIGN, DESIGN)
    start = perf_counter()
    scopes = [source_run(s) for s in ensure_exact_old_sources(args.mode)]
    record = {"mode": args.mode, "frozen_plan": frozen, "sources": scopes, "new_draws": 0, "seconds": perf_counter() - start}
    raw = (json.dumps(record, separators=(",", ":"), sort_keys=True) + "\n").encode()
    with args.output.open("xb") as handle:
        handle.write(gzip.compress(raw, mtime=0))
    print([(r["rank"], r["totals"], {i:v for i,v in r["by_slot"].items()}, len(r["survived_necessary_test"])) for r in scopes])
    print("seconds", record["seconds"])


if __name__ == "__main__":
    main()
