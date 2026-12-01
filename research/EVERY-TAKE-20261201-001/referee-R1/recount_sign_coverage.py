"""Compare the supplied sign-stage stream with the sign stream of a full census."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path


def inventory(path):
    stream_hash = hashlib.sha256()
    rows = {}
    with gzip.open(path, "rb") as stream:
        for line in stream:
            stream_hash.update(line)
            row = json.loads(line)
            for roster in row["triples"]:
                roster.sort()
            row["triples"].sort()
            row["refs"].sort()
            row["sign_blocks"].sort()
            packed = json.dumps(row, separators=(",", ":"), sort_keys=True).encode()
            fingerprint = hashlib.sha256(packed).hexdigest()
            for ref in row["refs"]:
                ref = tuple(ref)
                assert ref not in rows and row["sign_pairs"] > 0
                rows[ref] = (fingerprint, row["sign_pairs"])
    unordered_hash = hashlib.sha256()
    for ref, value in sorted(rows.items()):
        unordered_hash.update(json.dumps([ref, value], separators=(",", ":")).encode())
        unordered_hash.update(b"\n")
    return rows, stream_hash.hexdigest(), unordered_hash.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("supplied", type=Path)
    parser.add_argument("complete", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    summary = json.loads(args.summary.read_text())
    assert not summary["remaining_appearances"]
    first, first_hash, first_rows = inventory(args.supplied)
    final, final_hash, final_rows = inventory(args.complete)
    changed = [r for r in first.keys() & final.keys() if first[r] != final[r]]
    extra = sorted(final.keys()-first.keys())
    removed = sorted(first.keys()-final.keys())
    out = dict(complete_scheduled_stage_appearances=summary["checked_appearances"],
               complete_distinct_stages=summary["distinct_checked_stages"],
               complete_sign_stage_appearances=len(final),
               complete_zero_sign_stage_appearances=summary["checked_appearances"]-len(final),
               complete_sign_pairs=sum(count for _,count in final.values()),
               added_sign_stage_refs=extra, removed_sign_stage_refs=removed,
               changed_sign_stage_contents=sorted(changed),
               supplied_uncompressed_sha256=first_hash,
               complete_uncompressed_sha256=final_hash,
               supplied_stage_sha256_by_ordered_ref=first_rows,
               complete_stage_sha256_by_ordered_ref=final_rows)
    args.output.write_text(json.dumps(out, indent=1)+"\n")
    if extra or removed or changed:
        raise SystemExit("The sign-stage stream changed in the full census.")


if __name__ == "__main__":
    main()
