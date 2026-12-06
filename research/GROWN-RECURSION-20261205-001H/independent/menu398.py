"""Exact independent signed menu for every present post-64 holder."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
from itertools import combinations

from pysat.solvers import Glucose3

from source398 import RETAINED, ROUTES, W_PORTS, W_SLOT, W_WORDS, digest, native_pairs, require
from original_domain import originals
from relations370 import FLIP, Project, blocked, clauses, held, mask, obeys, word
from transfer381 import ORIGINALS, reverse_at


ALPHABET = tuple(f"{n:04b}" for n in range(16))
CUT_MAP = {"omit_use_two": "omit_second"}
CUT_BIRTHS = {"omit_64": 64, "omit_use_two": 62, "omit_mark": 60, "bare_K": 58, "omit_J": 20}
MAJOR = ("aligned_sign", "all_siblings", *(CUT_MAP.get(k, k) + "_only_aligned" for k in ROUTES),
         "omit_64_fixed_mate", "omit_second_fixed_mate", "omit_mark_fixed_mate")
GATES = (*MAJOR, "bare_K_fixed_mate")


def name(role):
    return CUT_MAP.get(role, role)


def target(h):
    return W_PORTS[:W_SLOT] + (h,) + W_PORTS[W_SLOT + 1:]


def pin_original(u):
    return held(ORIGINALS, word(u, ORIGINALS))


def cut_rosters(stage):
    indices = {k: 34 + age - 1 for k, age in CUT_BIRTHS.items()} | {"omit_D": 13}
    return {k: stage[:i] + stage[i + 1:] for k, i in indices.items()}


def source_status(stage, configuration):
    """Necessary return using only already existing names, even before a new holder."""
    evidence = {}
    for role, roster in cut_rosters(stage).items():
        mark = ROUTES[role]
        read = configuration["axes"][mark]
        evidence[name(role)] = {}
        with Project(roster) as board:
            for sign in W_WORDS:
                expected = configuration["alignment"][sign][mark]
                witness = board.obtain(RETAINED, sign[0] * 3, held(read, expected))
                evidence[name(role)][sign] = {"source_axes": read, "expected_source_word": expected, "live": witness is not None,
                                             "witness": None if witness is None else hex(witness)}
        values = list(evidence[name(role)].values())
        require(values[0]["live"] == values[1]["live"], "The literal causal route breaks global complement symmetry")
    return evidence


def linked(cut, intact, width):
    """Two states with one original input and disjoint grown values."""
    def shift(lit):
        return (abs(lit) + width) * (1 if lit > 0 else -1) if abs(lit) > len(ORIGINALS) else lit
    twin = Glucose3(bootstrap_with=clauses(cut) + [[shift(lit) for lit in constraint] for constraint in clauses(intact)])
    return twin, shift


def structural(stage, born, configuration, rosters, pair_index):
    """Conjoining a law can remove a target word only through two forced partners."""
    width = 1 + max(map(max, stage))
    outcome, rejected = defaultdict(set), Counter()
    with ExitStack() as stack:
        intact = stack.enter_context(Glucose3(bootstrap_with=clauses(stage)))
        boards = {k: stack.enter_context(Glucose3(bootstrap_with=clauses(v))) for k, v in rosters.items()}
        paired, shift = linked(rosters["omit_64"], stage, width)
        twin = stack.enter_context(paired)
        for h in sorted(born):
            axes = target(h)
            if not all(intact.solve(assumptions=held(axes, w)) for w in ALPHABET):
                rejected["restricted_before"] += 1
                continue
            for h_bit in "01":
                signs = (W_WORDS[0][0] + h_bit + W_WORDS[0][2:], W_WORDS[1][0] + h_bit.translate(FLIP) + W_WORDS[1][2:])
                paired_results = []
                for w, earliest in zip(signs, W_WORDS, strict=True):
                    units = held(axes, w)
                    route_live = all(b.solve(assumptions=units + held(configuration["axes"][ROUTES[k]], configuration["alignment"][earliest][ROUTES[k]]))
                                     for k, b in boards.items())
                    if not route_live:
                        paired_results.append(("missing_aligned_source_before", ()))
                        continue
                    other = held(axes, reverse_at(w, W_SLOT)) + held((47,), earliest[W_SLOT].translate(FLIP))
                    if not twin.solve(assumptions=units + held(W_PORTS, earliest) + list(map(shift, other))):
                        paired_results.append(("missing_newest_same_original_mate_before", ()))
                        continue
                    forced = tuple(v for v in range(width) if v != h and not intact.solve(assumptions=units + held((v,), w[W_SLOT].translate(FLIP))))
                    paired_results.append((None, forced))
                require(paired_results[0] == paired_results[1], "Complementary orientations disagree on exact old-name partners")
                failure, forced = paired_results[0]
                if failure:
                    rejected[failure] += 1
                    continue
                if len(forced) < 2:
                    rejected["fewer_than_two_forced_partners"] += 1
                for a, b in combinations(forced, 2):
                    law = tuple(sorted((a, b, h)))
                    require(law not in stage, "A present word violates a reportedly existing knot")
                    if any(p in pair_index for p in combinations(law, 2)):
                        outcome[law].add((h, signs[0]))
                    else:
                        rejected["no_held_payer"] += 1
    return dict(outcome), rejected


def cohort(roster, axes, sign):
    with Project(roster) as fresh:
        return originals(fresh, axes, sign)


def aligned_cohort(roster, axes, sign, old_axes, old_word):
    want = dict(zip(axes, sign, strict=True))
    for v, bit in zip(old_axes, old_word, strict=True):
        if want.setdefault(v, bit) != bit:
            return {}
    return cohort(roster, tuple(want), "".join(want.values()))


def fixed_mate(board, origins, units):
    return {u: v for u in origins if (v := board.obtain((), "", pin_original(u) + units)) is not None}


def read_loss(before, after, axes, words, config):
    removed = cut_rosters(after)
    results = {}
    with Project(before) as pre, Project(after) as post:
        for sign in words:
            retained_sign = sign[:W_SLOT] + sign[W_SLOT + 1:]
            alignment = next((w for w in W_WORDS if w[:W_SLOT] + w[W_SLOT + 1:] == retained_sign), None)
            expected = config["alignment"].get(alignment, {})
            old = cohort(before, axes, sign)
            sib = reverse_at(sign, W_SLOT)
            siblings = fixed_mate(post, old, held(axes, sib))
            gates = {"aligned_sign": alignment is not None, "all_siblings": bool(old) and old.keys() == siblings.keys()}
            restored, fixed = {}, {}
            for role, roster in removed.items():
                key = name(role)
                mark = ROUTES[role]
                basis, expected_word = config["axes"][mark], expected.get(mark)
                inputs = cohort(roster, axes, sign)
                with Project(roster, blocked(basis, (expected_word,)) if expected_word else ()) as filtered:
                    bypass = filtered.obtain(axes, sign) if expected_word else None
                only = bool(inputs) and expected_word is not None and bypass is None
                gates[key + "_only_aligned"] = only
                restored[key] = {"expected_source_word": expected_word, "only_aligned": only, "count": len(inputs),
                                 "originals": {hex(u): {"model": hex(v), "source_word": word(v, basis)} for u, v in sorted(inputs.items())},
                                 "bypass": None if bypass is None else hex(bypass)}
                if role not in config["movers"] and role != "omit_64":
                    continue
                aligned_inputs = {} if expected_word is None else inputs if only else aligned_cohort(roster, axes, sign, basis, expected_word)
                if role == "omit_64":
                    u47 = held((47,), alignment[W_SLOT].translate(FLIP)) if alignment is not None else ()
                    end = fixed_mate(post, aligned_inputs, held(axes, sib) + u47) if u47 else {}
                    early = fixed_mate(pre, aligned_inputs, held(axes, sign) + u47) if u47 else {}
                    gates[key + "_fixed_mate"] = bool(end)
                    gates[key + "_prewrite_same_h"] = bool(early)
                    fixed[key] = {"post_dual_reversal_count": len(end), "pre_same_h_count": len(early),
                                  "rows": {hex(u): {"restored": hex(aligned_inputs[u]), "post_both_reversed": hex(end[u]) if u in end else None,
                                                       "pre_same_h_reversed_47": hex(early[u]) if u in early else None} for u in sorted(aligned_inputs)}}
                else:
                    mate = reverse_at(sign, axes.index(config["movers"][role]))
                    reversed_old = fixed_mate(post, aligned_inputs, held(axes, mate))
                    gates[key + "_fixed_mate"] = bool(reversed_old)
                    fixed[key] = {"count": len(reversed_old), "rows": {hex(u): {"restored": hex(aligned_inputs[u]), "intact": hex(v)} for u, v in sorted(reversed_old.items())}}
            results[sign] = {"source_sign": alignment, "gates": gates, "restorations": restored, "fixed_mates": fixed,
                             "intact_siblings": {"cohort": len(old), "all_survive": gates["all_siblings"],
                                                 "identities": tuple(hex(u) for u in sorted(old)), "survivors": tuple(hex(u) for u in sorted(siblings))}}
    gate = {k: all(row["gates"][k] for row in results.values()) for k in (*GATES, "omit_64_prewrite_same_h")}
    primary = all(gate[g] for g in MAJOR)
    return {"axes": axes, "holder": axes[W_SLOT], "slot": W_SLOT, "words": words, "gates": gate, "signed": results,
            "raw_primary": primary, "raw_strongest": primary and gate["bare_K_fixed_mate"]}


def payable(arms, age, law, payer):
    copies = {k: a.clone() for k, a in arms.items()}
    votes = {k: a.write(age, law, payer, exact=True) for k, a in copies.items()}
    return {"physical": votes["physical"]["passes"], "all_twenty": all(v["passes"] for v in votes.values()), "roles": votes}, copies


def flags(row):
    return sum(row["gates"][k] for k in MAJOR)


def spelling(row):
    return tuple(row["knot"]), tuple(row["payer"]), row["third"]


def read_menu(stage, age, born, arms, config):
    held_now = native_pairs(stage)
    width = 1 + max(map(max, stage))
    options, rejections = structural(stage, born, config, cut_rosters(stage), held_now)
    counts = Counter()
    qualified, refused, nearest = [], [], None
    for law, nominated in sorted(options.items()):
        endpoint = stage + (law,)
        hits = []
        with Project(endpoint) as board:
            for h, w in sorted(nominated):
                words = tuple(sorted((w, w.translate(FLIP))))
                if set(board.table(target(h))) != set(ALPHABET) - set(words):
                    rejections["not_exact_target_loss"] += 1
                    continue
                row = read_loss(stage, endpoint, target(h), words, config)
                row.update(knot=law, holder_birth=born[h])
                counts.update(exact_panels=1, raw_primary=row["raw_primary"], raw_strongest=row["raw_strongest"])
                rejections.update(k for k in GATES if not row["gates"][k])
                if row["raw_primary"]:
                    hits.append(row)
                elif nearest is None or flags(row) > flags(nearest):
                    nearest = row
        if hits:
            for p in sorted(set(combinations(law, 2)) & held_now):
                receipt, _ = payable(arms, age, law, p)
                entry = {"knot": law, "payer": p, "third": next(v for v in law if v not in p), "panels": hits, **receipt}
                (qualified if receipt["all_twenty"] else refused).append(entry)
    probability = Fraction(9 * len(qualified), 10 * len(held_now) * width)
    return {"before_birth": age, "pre_stage_sha256": digest(stage), "width": width, "held_pairs": len(held_now), "eligible_holders": sorted(born),
            "structural_candidate_knots": len(options), "signed_counts": dict(counts), "rejections": dict(rejections),
            "nearest_signed_miss": nearest, "qualified": sorted(qualified, key=spelling), "raw_signed_but_unpaid": refused,
            "exact_raw_mass": (probability.numerator, probability.denominator)}
