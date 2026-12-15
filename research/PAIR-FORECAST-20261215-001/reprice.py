"""Replay every allegedly distinct opening pair in the nine-meeting certificate."""
import json
from collections import Counter
from words import ROOT, replay
from fractions import Fraction


def components(matrix):
    blocks = {tuple(sorted([x]+[z for y,z in matrix if x==y and matrix[x,z]]))
              for x,y in matrix}
    assert sum(map(len,blocks))==44
    return sorted(map(len,blocks))


def check():
    results = []
    cache = {}
    for i,row in enumerate((ROOT/'census'/'collisions-nine.jsonl').read_text().splitlines(),1):
        item=json.loads(row)
        if not item.get('collision'):
            continue
        pair = []
        for j,tape in enumerate(item['tapes']):
            key=tuple(map(tuple,tape))
            if key not in cache:
                cache[key]=replay(tape)
            fields,raw,offers,extra=cache[key]
            assert components(offers)==item['sizes'][j]
            assert fields['D']==item['odds'][j][0]
            assert {str(k):v for k,v in fields['prices'].items()}==item['odds'][j][1]
            assert (1<<44)-fields['prefix_allowed'][-1]==item['missing_totals'][j]
            pair.append((raw,extra))
        f={int(x):y for x,y in item['correspondence'].items()}
        assert len(f)==len(set(f.values()))==44
        a,b = pair
        assert all(a[0][x,y] == b[0][f[x],f[y]] for x,y in a[0])
        assert any(a[1][x,y] != b[1][f[x],f[y]] for x,y in a[1])
        results.append(dict(line=i, sizes_equal=item['equal_sizes'],
                            same_exchange_histogram=Counter(a[1].values())==Counter(b[1].values()),
                            probability_difference=str(Fraction(item['odds'][0][0])-Fraction(item['odds'][1][0]))))
    return dict(tapes=len(cache), verified=results)


if __name__=='__main__':
    print(json.dumps(check(),indent=2))
