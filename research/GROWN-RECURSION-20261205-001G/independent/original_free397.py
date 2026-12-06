"""An old-root necessary-condition audit of completely grown closing knots."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import resource
from time import perf_counter

from source397 import D_SEAL, digest, equal, load, names, native_pairs, origin, require, save, subtree
from pilot394 import fresh_obstruction
from relations370 import FLIP, Project, held, word
from retained_originals import gate
from third394 import reconstruct_62, examine_menu


ALL_WORDS = tuple(f"{i:04b}" for i in range(16))
PAID_ROOT_ROLES = 17


def setup(stage, retained, old_words, scope):
    """Return forced old values with and without an additional outside-name pin."""
    with Project(stage) as q:
        def fixed(v, pins=()):
            units = held(retained, v) + list(pins)
            if not q.sat.solve(assumptions=units):
                return None
            guess = q.sat.get_model()
            first_bits = {x - 1: "1" for x in guess if x > 0}
            groups = {"0": set(), "1": set()}
            for name in scope:
                letter = first_bits.get(name, "0")
                if not q.sat.solve(assumptions=units + held((name,), letter.translate(FLIP))):
                    groups[letter].add(name)
            return groups

        all_retained = {}
        for prefix in ("".join(p) for p in product("01", repeat=3)):
            if prefix[0] == "0":
                pair = fixed(prefix)
                all_retained[prefix] = pair
                all_retained[prefix.translate(FLIP)] = None if pair is None else {"0": pair["1"], "1": pair["0"]}
        conditional = {}
        for turn in "01":
            other = turn.translate(FLIP)
            conditional[turn] = {}
            for name in scope:
                if name in retained:
                    continue
                outcome = fixed(old_words, held((name,), other))
                conditional[turn][name] = None if outcome is None else outcome[turn]
    return all_retained, conditional


def forced_current(retained, old_word, new_value, conditional, outside_grown, payer):
    """Condition the old solver on the one actual new NAE with its fresh value fixed."""
    force = {v for v, bit in zip(retained, old_word, strict=True) if bit == new_value}
    for v in outside_grown:
        known = conditional[new_value][v]
        if known is None or payer <= known:
            force.add(v)
    return sorted(force)


def endpoint_audit(stage, marks, originals, *, cap=None, verify_forced=False):
    source = tuple(marks["axes"])
    last_slot, = (i for i, name in enumerate(source) if name in originals)
    retained = source[:last_slot] + source[last_slot + 1:]
    word0, word1 = marks["words"]
    require(word0.translate(FLIP) == word1 and all(v not in originals for v in retained),
            "A licensed root changes the registered complementary word or grown reading")
    forecast = word0[:last_slot] + word0[last_slot + 1:]
    scope = names(stage)
    h = len(scope)
    read = source[:last_slot] + (h,) + source[last_slot + 1:]
    old_grown = scope - set(originals)
    outside = old_grown - set(retained)
    pair_index = native_pairs(stage)
    pairs = sorted(pair_index)
    requested = pairs if cap is None else pairs[:cap]
    fixed, known = setup(stage, retained, forecast, scope)
    counts, residual = Counter(), []
    old_grown_both_inside = 0
    for rank, payer in enumerate(requested, 1):
        counts["introduction_spellings"] += 1
        if fresh_obstruction(stage, payer):
            counts["fresh_physical_refusals"] += 1
            continue
        counts["fresh_physically_legal"] += 1
        paid = set(payer)
        before = stage + ((*payer, h),)
        possible_target = all(row is not None and all(not paid <= v for v in row.values()) for row in fixed.values())
        if verify_forced:
            with Project(before) as q:
                equal(possible_target, len(q.table(read)) == 16, "the prebirth full-target criterion at the sealed pilot")
        if not possible_target:
            counts["no_full_target_before"] += 1
            continue
        counts["full_target_before"] += 1
        available = pair_index | {(payer[0], h), (payer[1], h)}
        for flip in "01":
            forced = forced_current(retained, forecast, flip, known, outside, paid)
            letter = forecast[:last_slot] + flip + forecast[last_slot:]
            if verify_forced:
                with Project(before) as q:
                    live = [v for v in sorted(old_grown) if q.obtain(read, letter, held((v,), flip.translate(FLIP))) is None]
                equal(forced, live, "the old-root forced all-grown partners at the sealed pilot")
            for a, b in combinations(forced, 2):
                law = tuple(sorted((a, b, h)))
                aliases = sorted(set(combinations(law, 2)) & available)
                if not aliases:
                    continue
                require(law not in before, "A full pretarget word violates an already written triple")
                counts["held_all_grown_lost_word_orientations"] += 1
                if a in retained and b in retained:
                    counts["written_triple_inside_read_gives_12"] += 1
                    old_grown_both_inside += len(aliases)
                    continue
                counts["outside_grown_partner_options"] += 1
                after = before + (law,)
                with Project(after) as q:
                    close = q.table(read)
                excluded_now = set(ALL_WORDS) - close.keys()
                mirror = letter.translate(FLIP)
                require({letter, mirror} <= excluded_now, "The conditional forced pair missed a potentially retained target word")
                if excluded_now != {letter, mirror}:
                    counts["outside_16_to_14_failure"] += 1
                    continue
                counts["all_grown_16_to_14_options"] += 1
                verdict = gate(after)
                if verdict["passes"]:
                    counts["all_grown_16_to_14_physical"] += 1
                    residual.append({"intro_rank": rank, "offer": law, "intro_payer": payer, "payable_pairs": aliases,
                                     "signed_words": sorted((letter, mirror)), "read": read})
                else:
                    missing, unknown = verdict["missing_triple"], verdict["missing_word"]
                    with Project(after) as q:
                        require(q.obtain(missing, unknown) is None, "An exact physically refused all-grown law has an issued mixed-word completion")
                    counts["all_grown_16_to_14_physical_refusal"] += 1
    return {"pre_root_sha256": digest(stage), "reading": read, "counts": counts, "all_measured_aliases_proved_noncanonical": old_grown_both_inside,
            "legally_writable_residual": residual}


def latest_source(receipt, path):
    f, s = path
    older = next(sample for sample in receipt["second"]
                 if tuple(sample["after_first_path"][0]) == f[0] and tuple(sample["after_first_path"][1][0]) == f[1][0]
                 and tuple(sample["after_first_path"][1][1]) == f[1][1] and sample["after_first_path"][1][2] == f[1][2])
    written = s[1]
    return next(mark["mark"] for row in older["sweep"]["rows"] if tuple(row["introduction"]["offer"]["held_pair"]) == s[0]
                for mark in row["mark_preparations"] if tuple(mark["choice"][0]) == written[0]
                and tuple(mark["choice"][1]) == written[1] and mark["choice"][2] == written[2])


def scientific_sweep(case, prior, order, original):
    start = perf_counter()
    totals, results, known = Counter(), [], {}
    monitored = []
    for rank, (key, first, second) in enumerate(order, 1):
        marks = latest_source(prior, (first, second))
        stage = subtree(case, first, second)
        identity = stage, tuple(marks["axes"]), tuple(marks["words"])
        if identity not in known:
            tick = perf_counter()
            known[identity] = endpoint_audit(stage, marks, original)
            if rank == 1:
                print(f"Benchmarked first root at {perf_counter() - tick:.2f} seconds.", flush=True)
        accepted = known[identity]
        results.append({"root_rank": rank, "raw_source_key": key, **accepted})
        totals.update(accepted["counts"])
        if not accepted["legally_writable_residual"]:
            continue
        rebuilt, roots, config, _, raw_mass = reconstruct_62(case, prior, first, second)
        require(rebuilt == stage and len(roots) == PAID_ROOT_ROLES, "A remaining all-grown case uses a different exact prepared root")
        for maybe in accepted["legally_writable_residual"]:
            intro = maybe["intro_payer"]
            fresh = (*intro, len(names(stage)))
            age = 63
            paid = {k: v.clone() for k, v in roots.items()}
            ok = {k: a.write(age, fresh, intro, exact=True)["passes"] for k, a in paid.items()}
            winners = []
            if all(ok.values()):
                menu = examine_menu(stage + (fresh,), paid, config, fresh[-1])
                winners = [{"law": k[0], "payer": k[1], "third": k[2], **score} for k, score in menu["paid"].items()
                           if k[0] == maybe["offer"] and set(k[0]).isdisjoint(original)]
            monitored.append({"root": rank, "intro": intro, "qualified": winners, "choice": maybe, "paid_introduction": ok})
    return {"prior_seal": D_SEAL, "new_raw_draws": 0, "distinct_physical_source_tests": len(known), "counts": totals,
            "raw_source_and_payer_rows": results, "fully_scored_residual": monitored,
            "seconds": perf_counter() - start}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--design", help="frozen campaign G design")
    p.add_argument("--pilot", action="store_true", help="replay only the already-scored last-root D prefix")
    args = p.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    require(bool(args.design) or args.pilot, "Use the campaign G freeze to run new independent scientific coverage")
    source = origin()
    originals = names(source["base"])
    require(originals == set(range(27)), "The original-versus-grown reference needs explicit physical identities")
    first, stop, ranked, _, _ = load()
    if args.pilot:
        _, a, b = ranked[-1]
        before = subtree(source, a, b)
        timer = perf_counter()
        scored = endpoint_audit(before, latest_source(first, (a, b)), originals, cap=16, verify_forced=True)
        print(save("all_grown_pilot.json", {"prior_seal": D_SEAL, "previously_scored_intro_ordinals": 16,
                                            "benchmark_seconds": perf_counter() - timer, "only_archived": scored}))
        print(dict(scored["counts"]))
    else:
        from source397 import G, git_bytes
        locator = f"research/{G}/preregistration.md"
        sealed = git_bytes(args.design, locator)
        require(sealed, "The stated design revision has no activation record")
        result = scientific_sweep(source, first, ranked, originals)
        result["preregistration_seal"] = args.design
        print(save("all_grown_root_referee.json.gz", result, compress=True))
        print(result["counts"], result["distinct_physical_source_tests"], len(result["fully_scored_residual"]))
