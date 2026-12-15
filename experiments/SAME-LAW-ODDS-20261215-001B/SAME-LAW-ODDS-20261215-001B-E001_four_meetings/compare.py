"""Price the matched openings, never privately selected moves."""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from census import BASE, ROOT, validate_sources
sys.path.insert(0, str(ROOT/'research'/'SAME-LAW-ODDS-20261215-001'/'pricing'))
from price import price_records, probability, event_D


def compare(r, F, a, b):
    def draw(h, length):
        data = price_records(r, F, h, horizon=length)
        assert sum(data.values()) == 1
        return data
    D = [probability(draw(h, 2), event_D) for h in (a,b)]
    if D[0] != D[1]:
        return dict(reuse=list(map(str, D)), separation='two')
    left, right = draw(a, 3), draw(b, 3)
    assert [probability(d, event_D) for d in (left,right)] == D
    tapes = [[x, str(left.get(x,0)), str(right.get(x,0))]
             for x in sorted(set(left) | set(right), key=repr)]
    return dict(reuse=list(map(str, D)), separation='three' if left != right else None,
                records=tapes)


def examine(lines):
    earlier = json.loads((BASE/'cases/cross.json').read_text())['coverage']
    cells = [(e['arity'],e['missing_weights'],j) for e in earlier for j in range(5)]
    rows = []
    for (r, f, j), level in zip(cells, lines, strict=True):
        assert (level['r'],level['F'],level['rank']) == (r, f, j)
        entries = level['classes']
        def key(o): return json.dumps(o, separators=(',',':'))
        assert len({key(x['relation']) for x in entries}) == len(entries)
        same = {(i,j) for i,j in combinations(range(len(entries)), 2)
                if entries[i]['reading'] == entries[j]['reading']}
        assert sorted(same) == sorted(tuple(pair['openings']) for pair in level['matches'])
        assert level['readings'] == len({key(x['reading']) for x in entries})
        ties = []
        for i,k in sorted(same):
            answer = compare(r, f, entries[i]['history'], entries[k]['history'])
            ties.append(dict(i=i,k=k,**answer))
        rows.append(dict(r=r,F=f,rank=j,states=len(entries),readings=level['readings'],
                         aggregate_patterns=len({tuple(a['totals']) for a in entries}),
                         pairs=len(entries)*(len(entries)-1)//2,paths=level['paths'],
                         stopped=sum(a['paths'] for a in entries if not a['offered']),
                         targets=ties))
    return rows


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError('assertions are required')
    validate_sources()
    out = Path(sys.argv[1])
    levels = examine(map(json.loads,(out/'levels.jsonl').read_text().splitlines()))
    with (out/'comparison.json').open('x') as f:
        json.dump(levels, f, indent=2)
        print(file=f)
    for i in range(5):
        part = levels[i::5]
        print('rank', i, {k:sum(u[k] for u in part)
                          for k in ('states','readings','aggregate_patterns','pairs','paths','stopped')},
              'matches',sum(len(u['targets']) for u in part))
