"""Direct finite checker for the frozen six-source helper-free two-write claim."""

from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = "5da35f97ad37d6e06f2198dadaa4f32ad27b3977"
PLAN_PATH = str((HERE / "plan.md").relative_to(ROOT))
PLAN_SHA = "e9410fc093bbecb7bd74134ac5326b556d33e5e41518c9c0ae5900fb69de5264"
sys.path.insert(0, str(ROOT / "research/GROWN-RECURSION-20261205-001/retiring_originals"))
from source66 import (EARLIER_HOLDER, INCOMING, I_FILE, I_SEAL, I_SHA, ORIGINAL_CEILING, READINGS, RETIRING, SOURCE_AXES,
                      SOURCE_WORDS, W, digest, gate, git_bytes, held, intro_payments, matched_N, native_pairs,
                      opening, origin, previous_positive, require, sealed_paths, spellings, word, Project)
from relations370 import mask, obeys


ALPHABET = tuple(f"{v:04b}" for v in range(16))
GROWN = frozenset(range(ORIGINAL_CEILING, INCOMING))
SETTINGS = tuple(product(READINGS, "01"))


def build_root(b64, item, old):
    before = b64["stage"]
    k0, k1 = list(map(tuple, item["physical_laws"]))
    incoming, closing = tuple(item["intro"]["pair"]), tuple(item["fully_checked_closing"]["payer"])
    payment = {name: arm.clone() for name, arm in b64["arms"].items()}
    stage65, stage66 = before + (k0,), before + (k0, k1)
    saved = item["fully_checked_closing"]["payments"]["physical"]
    require(digest(stage65) == saved["before_sha256"] and saved["passes"]
            and k1 == tuple(saved["law"]) and spellings(stage65)[closing] == saved["donors"],
            "An archived b65/b66 roster or actual paying support was changed")
    for birth, knot, payer in ((65, k0, incoming), (66, k1, closing)):
        require(all(a.write(birth, knot, payer, exact=True)["passes"] for a in payment.values()),
                "An already certified historical offer fails its exact replay")
    original = sorted({x for law in b64["base"] for x in law})
    require(original == list(range(ORIGINAL_CEILING)) and {x for law in stage66 for x in law} == set(range(INCOMING)),
            "The archived original/upper membership or next free name changed")
    match, prep = matched_N(stage65, k1, closing, old["source"], old["repeated"], SOURCE_AXES)
    require(match is not None and match["omit_N"].bare == match["fresh_null"].bare == stage65,
            "An archived 66 source differs from its deterministic true/neutral comparison")
    roles = {k: a.arm for k, a in payment.items()} | {"omit_66": match["omit_N"], "fresh_null_66": match["fresh_null"], "fresh_true_66": match["fresh_true"]}
    require(len(roles) == 23 and all(gate(a.paid)["passes"] for a in roles.values()), "One of the 23 existing controls is not faithful")
    require(roles["physical"].bare == stage66, "The complete real source roster changes")
    with Project(stage65) as pre, Project(stage66) as post:
        require(len(pre.table(SOURCE_AXES)) == 16 and sorted(set(ALPHABET) - post.table(SOURCE_AXES).keys()) == list(SOURCE_WORDS),
                "The archived birth 66 no longer forms exactly the required signed reading")
    trace = prep["first_success"]
    return {"stage": stage66, "bare": stage65, "roles": roles, "historical_intro": incoming, "historical_close": k1,
            "matched_66": {"rank": trace["rank"], "anchors": trace["anchors"], "third": trace["actual_third"]}}


def admits(board, retained, r, s, pairs, pins=()):
    """Query the old source under the two disjunctions with the fresh value fixed."""
    opposite = "1" if s == "0" else "0"
    for choice in product(*pairs):
        candidate = board.obtain(retained, r, list(pins) + held(choice, opposite * len(choice)))
        if candidate is not None:
            return candidate
    return None


def target(r, s, slot):
    return r[:slot] + s + r[slot:]


def choices(old_pairs, intro):
    """Enumerate all supported direct closing knots and every actual payer spelling."""
    for close in combinations(sorted(GROWN), 2):
        if close == intro:
            continue
        payers = [close] if close in old_pairs else []
        payers.extend((u, INCOMING) for u in close if u in intro)
        if payers:
            yield close, tuple(sorted(payers))


def certificate(model, stage, retained, r, s, intro, close, *, replaced):
    if model is None:
        return None
    require(obeys(model, tuple(map(mask, stage))) and word(model, retained) == r
            and word(model, intro) != s * 2 and word(model, close) != s * 2,
            "A direct restoration certificate does not obey the old roster and both stipulated free-holder constraints")
    return {"old_state_hex": hex(model), "new_holder_value": s, "source_66_word": word(model, SOURCE_AXES), "retiring_value": word(model, (replaced,))}


def read_cut(bare, stage, retained, slot, intro, close, s):
    replaced = SOURCE_AXES[slot]
    both = {}
    for r, value in (("000", s), ("111", "1" if s == "0" else "0")):
        bit = r[0]
        restore = admits(bare, retained, r, value, (intro, close), held((replaced,), bit))
        bypass = admits(bare, retained, r, value, (intro, close), held((replaced,), "1" if bit == "0" else "0"))
        any_return = admits(bare, retained, r, value, (intro, close))
        require((any_return is not None) == (restore is not None or bypass is not None),
                "The correct and incorrect outgoing-coordinate values do not cover the literal return")
        aligned_word = r[0] * 4
        correct = certificate(restore, stage, retained, r, value, intro, close, replaced=replaced)
        wrong = certificate(bypass, stage, retained, r, value, intro, close, replaced=replaced)
        require(correct is None or correct["source_66_word"] == aligned_word, "The alleged aligned return differs from its expected old word")
        require(wrong is None or wrong["source_66_word"] != aligned_word, "The wrong-word witness does not bypass its aligned older sign")
        both[target(r, value, slot)] = {"source_66_word": aligned_word, "any_return": any_return is not None,
                                        "aligned": correct, "wrong_word_same_target": wrong}
    first, second = both.values()
    require((first["any_return"], bool(first["aligned"]), bool(first["wrong_word_same_target"])) ==
            (second["any_return"], bool(second["aligned"]), bool(second["wrong_word_same_target"])),
            "One complementary signed sector differs from its exact opposite")
    return both


def incompatible_returns(bare, stage, retained, slot, intro, close, lost):
    both = {}
    for w in sorted(lost):
        retained_values, new_value = w[:slot] + w[slot + 1:], w[slot]
        require(len(set(retained_values)) > 1, "An orientation-compatible cut reached the incompatible branch")
        model = admits(bare, retained, retained_values, new_value, (intro, close))
        both[w] = certificate(model, stage, retained, retained_values, new_value, intro, close, replaced=SOURCE_AXES[slot])
        require(both[w] is None or both[w]["source_66_word"] not in SOURCE_WORDS,
                "A nonuniform retained word somehow returned through a uniform old missing word")
    require(len({v is not None for v in both.values()}) == 1, "Literal existence differs under complementation")
    return both


def classify(root, slot, opening_status, actual_choices):
    stage, omission = root["stage"], root["bare"]
    axes = SOURCE_AXES[:slot] + (INCOMING,) + SOURCE_AXES[slot + 1:]
    retained = SOURCE_AXES[:slot] + SOURCE_AXES[slot + 1:]
    retired = SOURCE_AXES[slot]
    final_counts = ("raw_exact_shapes", "raw_exact_spellings", "incompatible_exact_shapes", "incompatible_literal_return",
                    "incompatible_no_literal_return", "exact_sign_compatible_shapes", "exact_shape_spellings",
                    "zero_literal_return", "compatible_only_wrong_word", "aligned_and_bypass", "first_signed_cut_pass")
    counts, cases, unaligned, openings = Counter(dict.fromkeys(final_counts, 0)), [], [], []
    bare_pairs = native_pairs(omission)
    with ExitStack() as stack:
        intact = stack.enter_context(Project(stage))
        bare = stack.enter_context(Project(omission))
        if retired == RETIRING:
            for r in ("000", "111"):
                require(bare.obtain(retained, r) is not None
                        and bare.obtain(retained, r, held((EARLIER_HOLDER,), "1" if r[0] == "0" else "0")) is None,
                        "The older 47 forcing in the intact birth-64 relation must persist on omission of birth 66")
        for pair, choices_at_close in actual_choices.items():
            passing = all(v["passes"] for v in opening_status[pair].values())
            counts.update(held_grown_intro_pairs=1, intro_omits_retiring=retired not in pair, all_23_intro_payable=passing,
                          distinct_supported_closing_knots=len(choices_at_close), distinct_supported_closing_spellings=sum(len(p) for _, p in choices_at_close))
            words_before = {target(r, s, slot) for r, s in SETTINGS if admits(intact, retained, r, s, (pair,)) is not None}
            openings.append({"intro": pair, "preclose_word_count": len(words_before), "all_23_payable": passing,
                             "missing_before": sorted(set(ALPHABET) - words_before), "closing_spellings": sum(len(ps) for _, ps in choices_at_close)})
            if len(words_before) != 16:
                continue
            counts.update(full_before=1, full_before_all_23_intro_payable=passing)
            for close, pairs in choices_at_close:
                lost = tuple(sorted(target(r, x, slot) for r, x in SETTINGS if admits(intact, retained, r, x, (pair, close)) is None))
                if len(lost) != 2:
                    continue
                require(lost[0].translate(str.maketrans("01", "10")) == lost[1],
                        "A two-word loss is not a complementary pair")
                counts.update(raw_exact_shapes=1, raw_exact_spellings=len(pairs))
                shape = {"intro_payer": pair, "closing_partners": close, "closing_payers": pairs, "lost": lost}
                zero_sector = [w for w in lost if w[:slot] + w[slot + 1:] == "000"]
                if not zero_sector:
                    rejected = incompatible_returns(bare, omission, retained, slot, pair, close, lost)
                    with_literal_return = any(v is not None for v in rejected.values())
                    counts.update(incompatible_exact_shapes=1, incompatible_literal_return=with_literal_return,
                                  incompatible_no_literal_return=not with_literal_return)
                    unaligned.append(shape | {"literal_returns_on_unaligned_66_sign": rejected})
                    continue
                candidate_word, = zero_sector
                s = candidate_word[slot]
                signs = read_cut(bare, omission, retained, slot, pair, close, s)
                aligned, bypass = bool(next(iter(signs.values()))["aligned"]), bool(next(iter(signs.values()))["wrong_word_same_target"])
                closed = all(not line["any_return"] for line in signs.values())
                counts.update(exact_sign_compatible_shapes=1, exact_shape_spellings=len(pairs), exact_shapes_all_23_intro_payable=passing,
                              exact_shapes_intro_omits_retiring=retired not in pair,
                              zero_literal_return=closed, compatible_only_wrong_word=bypass and not aligned, aligned_and_bypass=aligned and bypass,
                              first_signed_cut_pass=aligned and not bypass)
                if retired == RETIRING:
                    require(s == "0" and EARLIER_HOLDER in close and len(set(retained) & set(close)) == 1 and closed,
                            "A youngest-replacement shape escapes the old-holder forcing proof")
                else:
                    require(s == "1" and close == tuple(sorted((retired, EARLIER_HOLDER))) and aligned and bypass,
                            "A different outgoing-holder shape escapes the same-sign bypass proof")
                in_latest = {p for p in pairs if p in bare_pairs or INCOMING in p and any(x in pair for x in p if x != INCOMING)}
                both_payable_on_old_pairs = bool(opening_status[pair]["omit_66"]["passes"])
                cases.append(shape | {"source_signed_66": signs, "same_closing_payers_available_on_omit_66":
                                      sorted(in_latest) if both_payable_on_old_pairs else []})
    require(counts["raw_exact_shapes"] == counts["incompatible_exact_shapes"] + counts["exact_sign_compatible_shapes"],
            "The raw shape count does not separate the possible and impossible alignments")
    return {"retired": retired, "target": axes, "counts": dict(counts), "opening_tables": openings,
            "compatible_exact_shapes": cases, "incompatible_exact_shapes": unaligned}


def run():
    start = perf_counter()
    require(sha256(git_bytes(PLAN, PLAN_PATH)).hexdigest() == PLAN_SHA, "The registered class or verification scope was changed")
    ideal, source = sealed_paths(), opening()
    source_sec = perf_counter() - start
    origin58 = origin()
    results, totals = [], (Counter(), Counter())
    for i, member in enumerate(ideal, 1):
        case = build_root(source, member, origin58)
        stage = case["stage"]
        mates = native_pairs(stage)
        intropairs = sorted(x for x in mates if set(x) <= GROWN)
        payments = {p: intro_payments(case["roles"], p) for p in intropairs}
        nominated = {p: list(choices(mates, p)) for p in intropairs}
        require(all(sum(len(ps) for _, ps in v) == len(intropairs) - 1 + 2 * (len(GROWN) - 2) for v in nominated.values()),
                "An old pair or introduction-created payer spelling has been omitted")
        tested = [classify(case, slot, payments, nominated) for slot in range(4)]
        for row in tested:
            totals[row["retired"] != RETIRING].update(row["counts"])
        result = {"case": i, "stage_sha256": digest(stage), "archived_introduction_payer": case["historical_intro"],
                  "archived_closing_knot": case["historical_close"], "actual_held_pairs": len(mates),
                  "grown_intropayers": len(intropairs), "physically_legal_grown_intro_pairs": sum(v["physical"]["passes"] for v in payments.values()),
                  "matched_66_source_roles": case["matched_66"], "intro_payments": [{"payer": p, "roles": q} for p, q in payments.items()], "positions": tested}
        results.append(result)
        print(json.dumps({"case": i, "raw_and_compatible_by_retiring": {row["retired"]: (row["counts"]["raw_exact_shapes"],
                                                                                        row["counts"]["exact_sign_compatible_shapes"])
                                                                    for row in tested}}, separators=(",", ":")), flush=True)
    require(not any(q["first_signed_cut_pass"] for q in totals), "A signed survivor would need every later registered comparison")
    historical = tuple(map(tuple, ideal[0]["physical_laws"]))
    old_control = previous_positive(source, historical)
    return {"authority": {"design": PLAN, "design_path": PLAN_PATH, "design_sha256": PLAN_SHA,
                          "archived_sources": I_SEAL, "archived_path": I_FILE, "archived_sha256": I_SHA},
            "prior_positive_control": old_control,
            "new_candidate_knots_written": 0, "new_random_draws": 0, "cases": results,
            "primary_replace_48": dict(totals[0]), "secondary_replace_45_44_46": dict(totals[1]),
            "runtime": {"inherited_b64_reconstruction_s": source_sec, "elapsed_s": perf_counter() - start}}


if __name__ == "__main__":
    result = run()
    to = HERE / "result.json.gz"
    data = json.dumps(result, separators=(",", ":"), allow_nan=False).encode("ascii") + b"\n"
    if to.exists():
        old = json.loads(gzip.decompress(to.read_bytes()))
        require({k: v for k, v in old.items() if k != "runtime"} ==
                {k: v for k, v in json.loads(data).items() if k != "runtime"}, "Reproduction changes the existing scientific content")
    else:
        temp = to.with_suffix(".tmp")
        temp.write_bytes(gzip.compress(data, mtime=0))
        temp.replace(to)
    print(json.dumps({"path": str(to), "sha256": sha256(to.read_bytes()).hexdigest(), "primary": result["primary_replace_48"],
                      "secondary": result["secondary_replace_45_44_46"], "runtime": result["runtime"]}, separators=(",", ":")), flush=True)
