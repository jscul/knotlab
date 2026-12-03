"""Recount archived rows, retaining filters, denominators and source filenames."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
P6 = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
S6 = ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8))


def read(path):
    return json.loads(path.read_bytes())


def tally(rows, key):
    return dict(sorted(Counter(key(r) for r in rows).items()))


def summary(rows):
    strict = [r for r in rows if r['strict']]
    both = [r for r in strict if r['faithful']]
    return {
        'samples': len(rows),
        'strict': len(strict),
        'gate true': sum(r['faithful'] is True for r in rows),
        'gate untested or pool did not bind': sum(r['faithful'] is None or r.get('binds') is False for r in rows),
        'strict and gate': len(both),
        'groups all with a saved group reading': tally([r for r in rows if r.get('groups')], lambda r: len(r['groups'])),
        'groups strict and gate': tally(both, lambda r: len(r['groups'])),
        'groups strict': tally(strict, lambda r: len(r['groups'])),
    }


def children(parent, letters):
    return {tuple(3*x+(y%3) for x,y in zip(p,s)) for p in parent for s in letters}


def first(k):
    return tuple(v//3 for v in k)


def components(knots, threshold):
    waiting = set(knots)
    sizes = []
    while waiting:
        queue = [waiting.pop()]
        total = 0
        while queue:
            held = set(queue.pop())
            total += 1
            following = {k for k in waiting if len(held.intersection(k)) >= threshold}
            waiting.difference_update(following)
            queue.extend(following)
        sizes.append(total)
    return sorted(sizes)


def conditional_near(rows, cover):
    kept = [r for r in rows if r['joining kept']]
    passing = [r for r in kept if r['strict'] and r['faithful']]
    groups = [r for r in passing if len(r['groups']) == 1]
    whole = lambda r: sum(set(ks) <= set(map(tuple,r['knots list'])) for ks in originals)
    originals = [children([k], cover) for k in cover]
    return {'all': summary(rows), 'kept a joining knot': summary(kept),
            'whole copies per strict gate-passing sample keeping a joining knot': tally(passing, whole),
            'distinct strict one-group knot lists up to exact equality':
                len({frozenset(map(tuple,r['knots list'])) for r in groups})}


def pair_outcomes(rows):
    sub = {r: [row[r] for row in rows] for r in ('copy','write','write+tie')}
    ans = {k: summary(v) for k,v in sub.items()}
    for name, data in sub.items():
        bound = [r for r in data if r['top bound']]
        ans[name]['top bound'] = len(bound)
        ans[name]['both crossing layers bound'] = sum(all(c['bound'] == c['crossings'] for c in r['crossings'].values()) for r in data)
        ans[name]['top bound by failure mode'] = tally(bound,lambda r: f"all knots needed={r['knots needed']==r['knots']}, all crossings bound={all(c['bound']==c['crossings'] for c in r['crossings'].values())}")
        ans[name]['strict and gate group sizes'] = tally([r for r in data if r['strict'] and r['faithful']],lambda r: str(r['groups']))
    return ans


def near3(data):
    base = children(read(OUT/Path(data['source']).name)['rows'][data['row']]['knots list'], P6)
    kept, unchanged, repeated, log_mismatch = [], 0, 0, []
    log = (OUT/f"near3_J{data['J']}.log").read_text().splitlines()
    log_rows = [(json.JSONDecoder().raw_decode(line)[0]) for line in log if line.startswith('{')]
    assert len(log_rows) == len(data['rows'])
    for index, r in enumerate(data['rows']):
        knots = set(map(tuple,r['knots list']))
        if len(knots) != len(r['knots list']):
            repeated += 1
        assert len(knots-base) == r['new joining kept']
        if knots-base:
            kept.append(r)
        if knots == base:
            unchanged += 1
        if any(r[k]!=v for k,v in log_rows[index].items()):
            log_mismatch.append(index)
    return {'all':summary(data['rows']), 'new joining knot retained':summary(kept),
            'identical to substitution':unchanged, 'rows with duplicate knots':repeated,
            'rows differing from progress log':log_mismatch}


def joined_support(knots):
    holdings = [set(k) for k in knots]
    isolated = [list(k) for k,s in zip(knots,holdings) if all(len(s&t)<2 for t in holdings if t!=s)]
    # The unrestricted resampling in mix fixes two plain copies (one pair).
    # Even allowing the choice of which pair is fixed, a compatible list must
    # keep it exactly and use only the other two private slots in each group.
    compatible = []
    for i in range(3):
        fixed = children([p for p in P6 if p[0]==i],P6)
        left = set(knots)-fixed
        if fixed<=set(knots) and all(a//3!=i and b//3!=i+3 for a,b,c in left):
            compatible.append(i)
    return {'shared-distinction group sizes':components(knots,1),
            'shared-pair group sizes':components(knots,2),
            'knots sharing no pair with any other knot':isolated,
            'compatible choices of fixed pair in the two-pair pool':compatible}


def recount(pilot):
    files = sorted(OUT.glob('*.json'))
    data = {p.name:read(p) for p in files}
    ans = {'input files':list(data),'per file':{},'height 3 from pairs':{},'height 3 new offers':{},'joined source rows':[]}
    buckets = defaultdict(list)
    for name, record in data.items():
        rows = record.get('rows') if isinstance(record,dict) else None
        if not isinstance(rows,list):
            continue
        if 'samples' in record:
            assert len(rows) == record['samples']
        if pilot:
            rows=rows[:1]
        if name.startswith('height3_'):
            ans['height 3 from pairs'] = pair_outcomes(rows)
            continue
        if name.startswith('near3_'):
            if not pilot:
                ans['height 3 new offers'][name] = near3(record)
            continue
        stats=summary(rows)
        if name.startswith('near_'):
            buckets['touch' if record.get('touch') else record['pattern']].extend(rows)
        if name.startswith('layer_'):
            stats['crossings needing another copy'] = tally(rows,lambda r:r['copies tied'])
            stats['strict groups by count'] = tally([r for r in rows if r['strict']],lambda r:len(r['groups']))
        if name.startswith('mix_'):
            stats['kept a joining knot'] = sum(r['laws joining the pairs']>0 for r in rows)
        if name.startswith('pairtie_'):
            tied=[r for r in rows if any(any(p['tied']) for p in r['pairs'])]
            stats['cross-copy need in at least one pair'] = summary(tied)
            stats['both directions in sampled pair(s)'] = tally(rows, lambda r:sum(all(p['tied']) for p in r['pairs']))
        ans['per file'][name]=stats
    ans['joining by weighting']={k:conditional_near(v,S6 if k=='S6' else P6) for k,v in buckets.items()}
    for name, rows in data.items():
        if not name.startswith('joined_'):
            continue
        src=name.removeprefix('joined_')
        for r in (rows[:1] if pilot else rows):
            near=data[src]['rows'][r['row']]
            knots=list(map(tuple,near['knots list']))
            ans['joined source rows'].append({'source':src,'index':r['row'],'strict and gate':near['strict'] and near['faithful'],
                 'groups':near['groups'], **joined_support(knots)})
    return ans


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    args=parser.parse_args()
    start=perf_counter()
    result=recount(args.pilot)
    elapsed=perf_counter()-start
    result['seconds']=round(elapsed,4)
    (HERE/('recount_pilot.json' if args.pilot else 'recount.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(f'{elapsed:.3f} seconds')
