"""Classify new-issuer accounts in each matched critical width-twenty row."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"compatible"))
from match import SIZES
from test import masks, missing


def sites(shape):
    return 1 + sum(map(sites, shape[3]))


def check_section(shape, a, b, native):
    sys.path.insert(0, str(HERE.parents[1]/"DELAYED-VISITS-20261213-001/bounds"))
    from one import root_tables
    full, high = masks(20)

    def flip(table, name):
        stride = 1<<name
        return ((table & high[name]) >> stride) | ((table & (full^high[name])) << stride)

    def survivors(table):
        return table & flip(flip(table,a),b)

    def meets(table,c,d):
        return table & flip(flip(table,c),d)

    actual = survivors(missing(shape, range(20)))
    lost = [(c,d) for c,d in combinations(range(20),2)
            if not {a,b}.intersection((c,d)) and not meets(actual,c,d)]
    answer = 0
    for i,both in enumerate(root_tables(shape)):
        choices = tuple(map(survivors,both))
        if any(meets(q,c,d) for q in choices for c,d in lost):
            answer |= 1<<i
    assert answer == native


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--ingress", action="store_true")
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()
    data = (HERE.parent/"compatible/matches.jsonl").read_text().splitlines()
    cases = []
    roles = set()
    for line in data:
        tag, old, intact, shape = json.loads(line)
        if tag in "FR" and intact < 1 + int(old >= 0):
            continue
        if args.ingress and old>=0:
            continue
        if args.pilot and tag in roles:
            continue
        roles.add(tag)
        cases.append((tag, old, shape))
    payload = bytearray()
    for tag, old, shape in cases:
        payload.append(old + 1)
        SIZES.append_shape(shape, payload)
        payload.extend(missing(shape, range(20)).to_bytes(1<<17, "little"))
    command = [args.executable.resolve()] + (["ingress"] if args.ingress else [])
    result = subprocess.run(command, input=payload, capture_output=True, check=True)
    outcomes = Counter()
    for (tag, _, shape), row in zip(cases, result.stdout.decode().splitlines(), strict=True):
        summary = Counter()
        entries = [Counter() for _ in range(sites(shape))]
        for index,item in enumerate(row.split()):
            if args.ingress:
                item, marker = item.split(":")
                a,b,possible = map(int,marker.split("/"))
                if args.literal and index == 0:
                    check_section(shape,a,b,possible)
            count, size, covered, live, n_pairs, *others = map(int, item.split("/"))
            assert live <= n_pairs == others.count(2) and sum(others) + size == 24
            key=size, tuple(others), covered, live
            summary[key] += count
            if args.ingress:
                for site,entry in enumerate(entries):
                    if possible & (1<<site):
                        entry[key] += count
        assert sum(summary.values()) == {"U":180, "V":84, "F":168, "R":72}[tag]
        if args.ingress:
            family=tuple(sorted({tuple(sorted(entry.items())) for entry in entries}))
            outcomes[tag, family] += 1
        else:
            outcomes[tag, tuple(sorted(summary.items()))] += 1
    print(json.dumps([{"account":tag, "descriptions":n, "nontrivial":counts}
                      for (tag, counts), n in sorted(outcomes.items())], separators=(",", ":")))


if __name__ == "__main__":
    main()
