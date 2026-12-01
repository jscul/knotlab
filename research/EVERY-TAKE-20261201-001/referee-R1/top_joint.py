"""Check every top word after keeping the lower blocks from two jointly placeable signs."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import resource
from time import monotonic

from crossing import stage_crossings
from top_images import all_images, bitmask, draw_roster, initial_states, make_rng


def check(row):
    unions = Counter()
    def remember(used, pair_count):
        unions[used] += pair_count
    crossing = stage_crossings(row['triples'], on_joint_signs=remember)
    n_pairs = crossing['pairs_of_signs_with_distinct_focal_blocks']['jointly_placeable']
    assert sum(unions.values()) == n_pairs
    counts = Counter(stages=1, jointly_placeable_pairs=n_pairs, distinct_block_unions=len(unions))
    counts['stages_with_unions'] = int(bool(unions))
    sizes, words = Counter(), Counter()
    unresolved, constrained = [], []
    laws = row['stage']
    key = hashlib.sha1(json.dumps(sorted([sorted(l) for l in laws])).encode()).hexdigest()[:16]
    if unions:
        names = sorted({x for law in laws for x in law})
        meets = {x:0 for x in names}
        for law in laws:
            for x in law:
                meets[x] |= bitmask(law)
        bank = initial_states(laws,names,make_rng(key,'joint sign states'))
        for fixed in sorted(unions):
            sizes[len(fixed)] += 1
            assert len({x for b in fixed for x in b}) == 3*len(fixed) and len(fixed) <= 9
            any_draw = set()
            for name in ('uniform','concentrated'):
                rng = make_rng(key, f'{name}/{fixed}')
                drawn = set()
                for _ in range(8):
                    if len(drawn) >= 2 or (len(fixed) == 9 and drawn):
                        break
                    roster = draw_roster(names,meets,rng,name=='concentrated',fixed)
                    if roster is None or roster in drawn:
                        continue
                    drawn.add(roster)
                any_draw.update(drawn)
            if not any_draw:
                unresolved.append(fixed)
            for roster in sorted(any_draw):
                assert len({x for b in roster for x in b}) == 27
                assert all(len(set(b) & set(law)) <= 1 for b in roster for law in laws)
                images, queries, rejected, missing = all_images(laws,roster,bank)
                counts['complete_rosters'] += 1
                counts['groupings'] += sum(images.values())
                counts['upper_queries'] += queries
                counts['excluded_complementary_pairs'] += rejected
                words.update(images)
                if missing:
                    constrained.append(dict(fixed=fixed,roster=roster,groupings=missing))
    counts['unfilled_unions'] = len(unresolved)
    return dict(stage_hash=key,refs=row['refs'],counts=dict(counts),sizes=dict(sizes),
                top_image_masks=dict(words),unfilled=unresolved,constrained=constrained)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    start=monotonic()
    rows=[]
    counts, sizes, words=Counter(), Counter(), Counter()
    with gzip.open(args.inventory,'rt') as f:
        for line in f:
            row=json.loads(line)
            r=check(row)
            rows.append(r)
            counts.update(r['counts'])
            sizes.update(r['sizes'])
            words.update(r['top_image_masks'])
    out=dict(counts=dict(counts),block_union_sizes=dict(sorted(sizes.items())),
             top_image_masks=dict(sorted(words.items())),rows=rows,seconds=monotonic()-start,
             peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    args.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='rows'}))


if __name__=='__main__':
    main()
