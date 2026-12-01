"""Check the saved inventory against the raw population and recorded reads."""

import argparse
from collections import Counter, defaultdict, deque
import gzip
from hashlib import sha256
import json
from itertools import combinations, product
from pathlib import Path

from recount import FEED, HERE, raw_names


PAIR_FIELDS = ("sign_pairs", "sign_blocks", "pairs_sharing_one_block", "pairs_sharing_two_blocks")


def key(row):
    return row["form"], row["start"], row["round"]


def stages(path):
    with gzip.open(path, "rt") as stream:
        for line in stream:
            yield json.loads(line)


def unique_keyed(rows):
    result = {}
    for row in rows:
        if key(row) in result:
            raise ValueError(f"stage repeated: {key(row)}")
        result[key(row)] = row
    return result


def run_results(path):
    latest = {}
    if not path.exists() and path.with_suffix(path.suffix + ".gz").is_file():
        path = path.with_suffix(path.suffix + ".gz")
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as stream:
        for line in stream:
            if not line.endswith(b"\n"):
                break
            record = json.loads(line)
            latest[record["case"]] = record
    rows = unique_keyed(d["result"] for d in latest.values() if d["status"] == "ok")
    failures = {case: d["status"] for case, d in latest.items() if d["status"] != "ok"}
    return rows, failures


def normalize(triples):
    return sorted(tuple(sorted(tuple(sorted(b)) for b in triple)) for triple in triples)


def compare_one(current, archived):
    differences = {}
    for name in (*PAIR_FIELDS, "n_start", "origin"):
        if current[name] != archived[name]:
            differences[name] = [current[name], archived[name]]
    old = normalize(hit["blocks"] for hit in archived["hits"])
    new = normalize(current["triples"])
    if old != new:
        differences["missing_triples"] = sorted(set(old) - set(new))
        differences["extra_triples"] = sorted(set(new) - set(old))
    if current["excludes_equal"] != archived["zero_excluded"]:
        differences["zero_excluded"] = [current["excludes_equal"], archived["zero_excluded"]]
    return differences


def sign_profile(rows):
    return {"stages": len(rows), "strict_triples": sum(len(r["triples"]) for r in rows),
            "sign_stages": sum(bool(r["sign_pairs"]) for r in rows),
            "sign_pairs_total": sum(r["sign_pairs"] for r in rows),
            "positive_pair_count_histogram": dict(sorted(Counter(
                r["sign_pairs"] for r in rows if r["sign_pairs"]).items())),
            "positive_starts": sorted(r["start"] for r in rows if r["sign_pairs"])}


def sign_partition(row):
    triples = normalize(row["triples"])
    centers = [tuple(block) for block in row["sign_blocks"]]
    total = 0
    by_center = []
    for block in centers:
        others = [set(x for b in t if b != block for x in b) for t in triples if block in t]
        matches = defaultdict(set)
        for i, j in combinations(range(len(others)), 2):
            if not others[i] & others[j]:
                matches[i].add(j)
                matches[j].add(i)
        if not matches:
            raise AssertionError("a listed sign-bearing block has no pair")
        pairs = sum(map(len, matches.values())) // 2
        total += pairs
        color = {next(iter(matches)): 0}
        queue = deque(color)
        consistent = True
        while queue:
            i = queue.popleft()
            for j in matches[i]:
                if j not in color:
                    color[j] = 1 - color[i]
                    queue.append(j)
                elif color[i] == color[j]:
                    consistent = False
        fits = False
        classes = []
        misses = []
        if consistent and len(color) == len(matches):
            left = {i for i, c in color.items() if c == 0}
            right = set(color) - left
            if len(left) > len(right):
                left, right = right, left
            classes = [len(left), len(right)]
            misses = Counter(tuple(sorted(left - matches[j])) for j in right)
            k = row["round"] - 7
            if k == 1:
                fits = classes == [2, 2] and misses == {(): 2}
            elif k > 1:
                fits = classes == [k + 2, k * (k + 1)] and len(misses) == k and all(
                    len(omitted) == 1 and count == k + 1 for omitted, count in misses.items()
                )
        by_center.append({"block": block, "sign_pairs": pairs, "part_sizes": classes,
                          "omission_class_sizes": sorted(misses.values()) if misses else [],
                          "fits_round_pattern": fits})
    if total != row["sign_pairs"]:
        raise AssertionError("direct pair enumeration disagrees with the index")
    return {"key": key(row), "sign_pairs": total,
            "by_shared_block": by_center}


def sign_overlap(row):
    centers = list(map(set, row["sign_blocks"]))
    overlaps = Counter(len(a & b) for a, b in combinations(centers, 2))
    return {"key": key(row), "sign_bearing_blocks": len(centers),
            "distinctions_shared_by_all": sorted(set.intersection(*centers)),
            "pairwise_overlap_sizes": dict(sorted(overlaps.items())), "disjoint_pairs": overlaps[0]}


def abstract_controls():
    laws = list(product(range(3), repeat=3))
    single_ones = list(product(range(-1, 3), repeat=3))
    values = [sum(int(any(a == b for a, b in zip(law, word))
                      and not all(a == b for a, b in zip(law, word))) << i
                  for i, word in enumerate(single_ones)) for law in laws]
    allowed = (1 << len(single_ones)) - 1
    profile = Counter()

    def grow(selected, mask, sign_seen, start):
        profile["only_at_fixed_block" if sign_seen else "no_sign"] += 1
        if not mask:
            raise AssertionError(f"abstract family excludes equal top: {selected}")
        for i in range(start, len(laws)):
            x = laws[i]
            equal_places = [tuple(j for j in range(3) if x[j] == y[j]) for y in selected]
            sharing = [same[0] for same in equal_places if len(same) == 1]
            if any(j != 0 or x[0] != 0 for j in sharing):
                continue
            grow([*selected, x], mask & values[i], sign_seen or bool(sharing), i + 1)

    grow([], allowed, False, 0)
    return dict(profile)


def main():
    argp = argparse.ArgumentParser(description=__doc__)
    argp.add_argument("--run", type=Path, default=HERE / "recount_run/results.jsonl")
    argp.add_argument("--output", type=Path, default=HERE / "recount_triples.jsonl.gz")
    argp.add_argument("--wide-output", type=Path, default=HERE / "recount_wide.jsonl.gz")
    argp.add_argument("--summary", type=Path, default=HERE / "recount_summary.json")
    argp.add_argument("--allow-partial", action="store_true")
    args = argp.parse_args()
    feed = unique_keyed(stages(FEED))
    recorded = unique_keyed(row for path in sorted((FEED.parent / "later").glob("read_*.jsonl.gz"))
                            for row in stages(path))
    observed, failures = run_results(args.run)
    width = {k: len(raw_names(row["stage"])) for k, row in feed.items()}
    if set(recorded) != {k for k, n in width.items() if n <= 63}:
        raise AssertionError("saved read population differs from raw stages of size at most 63")
    if set(observed) - set(feed):
        raise AssertionError("result outside the registered population")
    missing = sorted(set(feed) - set(observed))
    if (missing or failures) and not args.allow_partial:
        raise AssertionError(f"{len(missing)} raw stages without a result, failures {failures}")
    for k, row in observed.items():
        if (row["n_distinctions"] != width[k] or row["n_laws"] != len(feed[k]["stage"])
            or any(row[name] != feed[k][name] for name in ("origin", "n_start"))):
            raise AssertionError(f"raw population metadata differs at {k}")

    compared = set(recorded) & set(observed)
    disagreements = {}
    for k in sorted(compared):
        fields = compare_one(observed[k], recorded[k])
        if fields:
            disagreements[":".join(map(str, k))] = fields
    groups = {}
    for form, round_number in sorted({(a, c) for a, b, c in feed}):
        keys = {k for k in feed if (k[0], k[2]) == (form, round_number)}
        read = [observed[k] for k in keys if k in observed]
        groups[f"{form}:{round_number}"] = {
            "raw_stages": len(keys), "not_run": len(keys) - len(read), "all": sign_profile(read),
            "narrow": sign_profile([r for r in read if r["n_distinctions"] <= 63]),
            "wide": sign_profile([r for r in read if r["n_distinctions"] > 63]),
        }
    signs = sorted((r["form"], r["start"], r["round"], r["n_distinctions"], r["sign_pairs"])
                   for r in observed.values() if r["sign_pairs"])
    sign_partitions = [sign_partition(observed[tuple(k[:3])]) for k in signs if k[0] == "MN"]
    sign_overlaps = [sign_overlap(observed[tuple(k[:3])]) for k in signs]
    stats = {
        "source": FEED.relative_to(HERE.parent).as_posix(),
        "source_sha256": sha256(FEED.read_bytes()).hexdigest(),
        "raw_stage_occurrences_by_law_arity": dict(sorted(Counter(
            arity for row in feed.values() for arity in {len(law) for law in row["stage"]}
        ).items())),
        "raw_stages": len(feed), "read_stages": len(observed),
        "wide_stages": sum(n > 63 for n in width.values()),
        "wide_stages_read": sum(r["n_distinctions"] > 63 for r in observed.values()),
        "archive_stages": len(recorded), "stages_compared_to_archive": len(compared),
        "stage_disagreements": disagreements,
        "strict_triples": sum(len(r["triples"]) for r in observed.values()),
        "excludes_equal": sum(r["excludes_equal"] for r in observed.values()),
        "rejected": {k: sum(r["rejected"][k] for r in observed.values())
                     for k in ("missing_unequal", "determined_by_one_law")},
        "count_by_round": groups, "sign_stages": signs,
        "sign_partition_MN": sign_partitions, "sign_bearing_block_overlaps": sign_overlaps,
        "abstract_sign_controls": abstract_controls(),
        "not_run": missing, "failures": failures,
    }
    output_temp = args.output.with_name(args.output.name + ".tmp")
    wide_temp = args.wide_output.with_name(args.wide_output.name + ".tmp")
    with (gzip.open(output_temp, "wt", compresslevel=3) as stream,
          gzip.open(wide_temp, "wt", compresslevel=3) as wide):
        for k in feed:
            if k in observed:
                line = json.dumps(observed[k], separators=(",", ":")) + "\n"
                stream.write(line)
                if width[k] > 63:
                    wide.write(line)
    output_temp.replace(args.output)
    wide_temp.replace(args.wide_output)
    args.summary.write_text(json.dumps(stats, indent=2) + "\n")
    for name in ("raw_stages", "read_stages", "wide_stages_read", "stages_compared_to_archive", "strict_triples"):
        print(name, stats[name])
    print("disagreements", len(disagreements), "sign stages", len(signs), "not run", len(missing))
    if disagreements:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
