"""Score the exact birth 348 relation on the complete source-only support roster."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
import subprocess

from all_supports import ANCHORS, FULL, OUT, ROOT, inclusion_minimal, names, projected_table, save

HISTORY = ROOT / "artifacts" / "FOLLOW-HOLDER-30-20261204-001" / "FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use" / "stream" / "terminal.json"
SOURCE_SEAL = "0059679afd7a2d854e832aabaab53f5dedece7f1"
MAX_TRIPLES = (1 << 8) - 1
MIXED = MAX_TRIPLES ^ 129


def signed_table(stage):
    words = {}
    for code in projected_table(stage, [*range(27), 30, 44, 74]):
        w, v = code & FULL, code >> 27
        triple = ((v & 1) << 2) | (v & 2) | ((v >> 2) & 1)
        words[w] = words.get(w, 0) | (1 << triple)
    for w, mask in words.items():
        assert words[FULL ^ w] == sum(1 << (7 - t) for t in range(8) if mask & (1 << t))
    return words


def bin_read(words, anchor, support):
    counts = [0] * 8
    matched = []
    for w, mask in words.items():
        if (w ^ anchor) & support:
            continue
        matched.append(w)
        for t in range(8):
            counts[t] += bool(mask & (1 << t))
    return {"original_words": len(matched), "counts_by_triple": counts,
            "mask": sum(1 << i for i, count in enumerate(counts) if count)}


def score(words, support):
    return [bin_read(words, anchor, support) for anchor in ANCHORS]


def compact_classes(read):
    return tuple(record["mask"] for record in read)


def broadest_allowed_refinements(pre, base):
    """Each required triple needs at least one full word that agrees with every retained pin."""
    differences = [0]
    for sign, anchor in enumerate(ANCHORS):
        for t in range(4 * sign, 4 * sign + 4):
            available = inclusion_minimal((w ^ anchor) for w, mask in pre.items()
                                          if mask & (1 << t) and not (w ^ anchor) & base)
            assert available
            differences = inclusion_minimal(d | w for d in differences for w in available)
    return sorted((FULL ^ d) for d in differences)


def count_intervals(intervals):
    """Count the union of Boolean intervals [required pins, allowed pins]."""
    @lru_cache(None)
    def count(free, spans):
        if not spans:
            return 0
        if (0, free) in spans:
            return 1 << free.bit_count()
        bit = free & -free
        assert bit
        rest = free ^ bit
        possible_absent = {(req & rest, cap & rest) for req, cap in spans if not req & bit}
        possible_present = {(req & rest, cap & rest) for req, cap in spans if cap & bit}
        return count(rest, tuple(sorted(possible_absent))) + count(rest, tuple(sorted(possible_present)))
    return count(FULL, tuple(sorted(intervals)))


def main():
    source_path = OUT / "source_roster.json"
    stored = subprocess.check_output(["git", "show", SOURCE_SEAL + ":" + str(source_path.relative_to(ROOT))], cwd=ROOT)
    assert stored == source_path.read_bytes()
    source = json.loads(stored)
    raw = HISTORY.read_bytes()
    assert sha256(raw).hexdigest() == "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
    h = json.loads(raw)
    assert h["births"][347] == [30, 44, 74] and all(30 not in k for k in h["births"][198:347])
    before = signed_table(h["base"] + h["births"][:347])
    after = signed_table(h["base"] + h["births"][:348])
    assert set(after) <= set(before)
    for w, mask in before.items():
        assert after.get(w, 0) == mask & MIXED
    raw_masks = [score(stage, 0)[0]["mask"] for stage in (before, after)]
    assert raw_masks == [MAX_TRIPLES, MIXED]

    rows, winners, intervals = [], [], []
    patterns = Counter()
    for rank, support in enumerate(source["ranked_minimal_masks"], 1):
        earlier, later = score(before, support), score(after, support)
        a, b = compact_classes(earlier), compact_classes(later)
        assert a[0] & 240 == 0 and a[1] & 15 == 0
        assert b == (a[0] & MIXED, a[1] & MIXED)
        eligible = a == (15, 240) and b == (14, 112)
        patterns[a + b] += 1
        rows.append({"rank": rank, "pin_mask": support, "pins": names(support), "before": earlier,
                     "after": later, "eligible": eligible})
        if eligible:
            winners.append(rank)
            for greatest in broadest_allowed_refinements(before, support):
                assert greatest & support == support
                assert compact_classes(score(before, greatest)) == a
                intervals.append((support, greatest))
    count = count_intervals(intervals)
    selected = rows[winners[0] - 1] if winners else None
    if selected:
        support = selected["pin_mask"]
        selected_changes = []
        for sign, anchor in enumerate(ANCHORS):
            for w in sorted(before):
                if (w ^ anchor) & support or before[w] == after.get(w, 0):
                    continue
                selected_changes.append([w, sign, before[w], after.get(w, 0)])
    else:
        selected_changes = []
    report = {"terminal_sha256":sha256(raw).hexdigest(), "source_roster_sha256":sha256(stored).hexdigest(),
              "source_seal":SOURCE_SEAL, "stage_before":347, "stage_after":348,"join":[30,44,74],
              "original_words_overall":[len(before),len(after)],
              "original_and_triple_rows_overall":[sum(m.bit_count() for m in d.values()) for d in (before,after)],
              "unconditioned_raw_triple_masks":raw_masks, "source_valid_pins":source["count_of_all_source_qualifying_supports"],
              "minimal_supports":len(rows),"eligible_minimal_ranks":winners,"total_eligible_pin_sets_including_refinements":count,
              "rank_one_based_selected":selected["rank"] if selected else None,
              "eligible_pin_intervals_inclusive":intervals,
              "interval_proof":"Each source-valid support contains a source minimum. Eligibility on a support implies eligibility on that minimum because all source signs there remain intact and loosening cannot remove a witnessed tuple. Above each eligible minimum, every required signed triple needs one feasible 347 input word agreeing on all retained pins. Minimal unions of witness differences give the maximal allowed pin masks. Boolean recursion counts the union of the resulting closed intervals without multiplicity.",
              "pattern_columns":["before_bin0","before_bin1","after_bin0","after_bin1","number_of_minima"],
              "pattern_counts":[[*k,n] for k,n in sorted(patterns.items())],
              "exact_anchor_pre_post_masks":[[w,before[w],after[w]] for w in ANCHORS],
              "selected_changes_columns":["original_word","bin","triple_mask_347","triple_mask_348"],
              "selected_original_words_losing_a_triple":selected_changes,"supports":rows}
    save(OUT / "all_bindings.json",report)
    print(json.dumps({k:report[k] for k in ("eligible_minimal_ranks","total_eligible_pin_sets_including_refinements","eligible_pin_intervals_inclusive","selected_original_words_losing_a_triple")}))
    print(json.dumps(selected))


if __name__ == "__main__":
    main()
