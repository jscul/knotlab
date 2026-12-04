"""Replay the sealed milestone, its alternative seed exclusions, and its immediate input relation."""

from collections import Counter
import gzip
from hashlib import sha256
import json
import subprocess

from endpoint import (ARTIFACT, FROZEN, HERE, INPUTS, OLD_DIR, ROOT, archive, atomic_record, compare_domains,
                      exact, projected_holder, projected_port, require, signed_twins)
from selection_audit import audit_fallback, audit_same_stream, match_trace_row
from stream import BASE_BIRTH, HOLDER, OLD_PARTNER, SHARED_SEED, Stream, first_milestone


MARK = ARTIFACT / "stream/milestone.json"
MARK_SHA = "47d6f228e4fc61e892a131358df0c6fb4f08492699ece41c7cd69d8044abcfdd"
MARK_COMMIT = "e6fa31a0c00d01502661da0e753a673a71068ed1"


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, cwd=ROOT).stdout


def checked_seal(path, commit, digest, compare_worktree=True):
    committed = git("show", f"{commit}:{path.relative_to(ROOT)}")
    require(sha256(committed).hexdigest() == digest and (not compare_worktree or committed == path.read_bytes()),
            f"The committed bytes fail their supplied seal: {path}")
    return committed


def check_ref(claim):
    path = ROOT / claim["file"]
    committed = checked_seal(path, MARK_COMMIT, claim["sha256"])
    return json.loads(gzip.decompress(committed) if path.name.endswith(".gz") else committed)


def scopes(reference_both, incumbent, before, after):
    initial = {row[0] for row in reference_both if row[1] == 3}
    retained = {word for word, mask in incumbent.items() if mask == 3}
    require(len(initial) == 326 and len(retained) == 230 and retained <= initial, "The two previously registered scopes changed identities")
    groups = {}
    for size, ids in ((326, initial), (230, retained)):
        stats = Counter((before.get(word, 0), after.get(word, 0)) for word in ids)
        groups[str(size)] = [[b, a, n] for (b, a), n in sorted(stats.items())]
    return groups


def historical_ledger():
    summary = json.loads((OLD_DIR / "inputs/summary.json").read_bytes())
    ledger = gzip.decompress((OLD_DIR / "inputs/all_inputs.json.gz").read_bytes())
    require(sha256(ledger).hexdigest() == summary["rows_uncompressed_sha256"], "The archived cohort ledger changed")
    return json.loads(ledger)


def cohort_from_875(history):
    index = {word: (0 if a is not None and a <= BASE_BIRTH else 1) + (0 if b is not None and b <= BASE_BIRTH else 2)
             for word, _, a, b, _ in history}
    return {word: mask for word, mask in index.items() if mask}


def load_milestone():
    git("merge-base", "--is-ancestor", FROZEN, MARK_COMMIT)
    marker = json.loads(checked_seal(MARK, MARK_COMMIT, MARK_SHA))
    for name, digest in marker["source_hashes"].items():
        checked_seal(ROOT / name, MARK_COMMIT, digest, compare_worktree=False)
    prior, base, births = archive()
    check_ref(marker["parent_history"])
    check_ref(marker["known_raw_offers"])
    marked = exact.raw_knots(marker["births"])
    require(exact.raw_knots(marker["base"]) == base and marked[:BASE_BIRTH] == births
            and marker["milestone_birth"] == len(marked) and marker["holder"] == HOLDER and marker["excluded_name"] == OLD_PARTNER
            and marker["natural_origin_after"] == 274 and marker["natural_seed"] == SHARED_SEED
            and marker["known_raw_draws_replayed"] == 2279 and marker["known_accepted_births_replayed"] == 601
            and marker["parent_stage_after_birth"] == BASE_BIRTH and marker["parent_stage_sha256"] == prior["stage_sha256"],
            "The marker changes the frozen incumbent, holder, seed, or raw clock")
    require((exact.stamp(base), exact.stamp(marked), exact.stamp(base + marked), exact.stamp(base + marked[:-1])) ==
            tuple(marker[k] for k in ("base_sha256", "births_sha256", "prefix_stage_sha256", "immediately_before_stage_sha256")),
            "At least one sealed absolute roster digest differs")
    return marker, base, marked


def replay_marker():
    marker, base, marked = load_milestone()
    record = check_ref(marker["natural_search"])
    require(record["seed"] == SHARED_SEED and record["raw_offset"] == 2279 and record["rng_started_after_birth"] == 274
            and record["last_preceding_accepted_birth"] == BASE_BIRTH and record["raw_sha256_compact_json"] == exact.stamp(record["rows"]),
            "The sealed natural search has the wrong origin, seed or raw disposition order")
    rows = record["rows"]
    laws = tuple(tuple(row[4]) for row in rows if row[5] == "accepted")
    require(BASE_BIRTH + len(laws) == marker["natural_search_end"] == 1475 and first_milestone(laws, BASE_BIRTH) is None,
            "Fallback was authorized without the full recorded natural exclusion")
    report, _ = audit_same_stream(laws, rows)

    require(marker["branch"] == "conditioned_first_draw" and marker["branch_rng_started_after"] == BASE_BIRTH
            and len(marked) == BASE_BIRTH + 1 and first_milestone(marked[BASE_BIRTH:], BASE_BIRTH) == (len(marked), marked[-1]),
            "The winning branch did not fork from 875 with exactly its qualifying first draw")
    summary = marker["fallback_selection"]
    ranks = check_ref(marker["fallback_ranks"])
    require(sha256(checked_seal(ROOT / marker["fallback_producer"]["file"], MARK_COMMIT,
                              marker["fallback_producer"]["sha256"], compare_worktree=False)).hexdigest() == ranks["code_sha256"]["ranker"],
            "The fallback ranker differs from the archived source")
    reference = base + marked[:BASE_BIRTH]
    suffix_record, _ = audit_fallback(reference, summary["seed_index"], tuple(summary["offer"]), ranks, summary)
    require(summary["seed"] == marker["branch_seed"] and tuple(marker["milestone_knot"]) == marked[-1] == tuple(summary["offer"]),
            "The sealed candidate is not the earliest legal first draw")
    one_draw = check_ref(marker["fallback_winning_draw"])
    stream = Stream(reference, marker["branch_seed"])
    drawn = stream.draw()
    require(one_draw["raw_offset"] == 0 and len(one_draw["rows"]) == 1 and not drawn.repeat and drawn.omits_27_at_126,
            "The selected stream did not consume exactly one eligible new draw")
    match_trace_row(1, len(marked), drawn, "accepted", one_draw["rows"][0])
    stream.accept(drawn)
    require(tuple(stream.roster) == base + marked, "The recorded winning RNG and sampled law construct a different milestone")
    return marker, base, marked, report, suffix_record, stream


def milestone_domains(base, marked):
    before_stage, after_stage = base + marked[:-1], base + marked
    before = projected_holder(before_stage, HOLDER)
    after = projected_holder(after_stage, HOLDER)
    incumbent_ledger = historical_ledger()
    incumbent = cohort_from_875(incumbent_ledger)
    require(before == incumbent, "The selected first draw does not start with the same 644 original-word identities and signs")
    witnesses = [exact.reading_disagreement(stage, INPUTS, HOLDER) for stage in (before_stage, after_stage)]
    for witness, stage in zip(witnesses, (before_stage, after_stage), strict=True):
        if witness is not None:
            signed_twins(witness, stage, HOLDER)
    old_port, new_port = projected_port(before_stage, marked[-1]), projected_port(after_stage, marked[-1])
    require(tuple(old_port) == exact.ALL3 and tuple(new_port) == exact.NAE3, "The sealed marker does not have the raw 8-to-6 relation")
    words = [[word, mask, after.get(word, 0)] for word, mask in sorted(before.items())]
    return {"domains": compare_domains(before, after), "count_cohorts_by_raw_value_mask": scopes(incumbent_ledger, incumbent, before, after),
            "earlier_determination": witnesses[0] is None, "at_marker_determination": witnesses[1] is None,
            "opposing_full_states": witnesses, "raw_port_witnesses": {"before": old_port, "after": new_port}, "exact_original_words": words}


def main():
    marker, base, marked, natural, fallback, _ = replay_marker()
    output = {"marker_sha256": MARK_SHA, "marker_commit": MARK_COMMIT, "natural": natural, "fallback": fallback,
              "selected_birth": marker["milestone_birth"], "selected_offer": marker["milestone_knot"], "after_selected": milestone_domains(base, marked)}
    atomic_record(HERE / "milestone.json", output)
    print(HERE / "milestone.json")


if __name__ == "__main__":
    main()
