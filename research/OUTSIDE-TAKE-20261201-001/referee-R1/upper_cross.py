"""Enumerate all possibly binding crossing families from every admissible pair of strict triples."""
import argparse
import json
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
from time import perf_counter
from upper_controls import RawReader, laws_for_control
from upper_patterns import ALL_ZERO, ZERO_ALLOWED

HERE=Path(__file__).resolve().parent


def number(b):
    return sum(1 << v for v in b)


def crossing(hits):
    triples=tuple(sorted({tuple(sorted(number(b) for b in h['blocks'])) for h in hits}))
    support=[a|b|c for a,b,c in triples]
    seeds=[]
    for i,j in combinations(range(len(triples)),2):
        common=set(triples[i])&set(triples[j])
        if len(common)==1 and support[i]&support[j] in common:
            seeds.append((i,j))
    seen=set();counts=Counter();hist=Counter();examples=[]
    def visit(grouping):
        g=tuple(sorted(tuple(sorted(s)) for s in grouping))
        if g in seen: return
        seen.add(g); loc={b:(i,j) for i,part in enumerate(g) for j,b in enumerate(part)}
        used=0
        for b in loc: used |= b
        free=ALL_ZERO;sum_laws=0;used_blocks=set();extensions=[]
        for t in triples:
            existing=[v for v in t if v in loc]
            colors={loc[v][0] for v in existing}
            if len(colors)!=len(existing): continue
            new=[v for v in t if v not in loc]
            if not new:
                law=sorted(loc[v] for v in t)
                free &= ZERO_ALLOWED[9*law[0][1]+3*law[1][1]+law[2][1]]
                sum_laws+=1;used_blocks.update(t);continue
            if any(v&used for v in new): continue
            colors_left=[i for i in range(3) if i not in colors and len(g[i])<3]
            for which in permutations(colors_left,len(new)):
                ext=[list(part) for part in g]
                for c,b in zip(which,new):ext[c].append(b)
                extensions.append(ext)
        hist[sum_laws]+=1
        if not free:
            counts['binding_groupings_including_partial']+=1
            if len(used_blocks)==9:counts['covering']+=1
            if len(used_blocks)==6 and sum_laws==4:counts['four_on_six']+=1
            if len(examples)<3:examples.append({'blocks_as_bitsets':g,'crossing_laws':sum_laws,'blocks_held':len(used_blocks)})
        for e in extensions:visit(e)
    seeded_blocks=set()
    for i,j in seeds:
        a,b=triples[i],triples[j]; shared=next(iter(set(a)&set(b)));seeded_blocks.add(shared)
        first=[[v] for v in a]; common=a.index(shared); rest=sorted(set(b)-{shared}); colors=[k for k in range(3) if k!=common]
        for pair in (rest,rest[::-1]):
            g=[s.copy() for s in first]
            for c,v in zip(colors,pair):g[c].append(v)
            visit(g)
    return {'strict_triples':len(triples),'seed_pairs':len(seeds),'sign_blocks':len(seeded_blocks),'admissible_groupings_from_seeds':len(seen),
            'by_number_of_crossing_laws':hist,'binding_groupings':counts,'examples':examples}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--control',action='store_true');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    began=perf_counter()
    if a.control:
        lower=[tuple(range(i,i+3)) for i in range(0,27,3)]
        r=RawReader(laws_for_control('six')); mids=[r.block(b) for b in lower]
        hits=[{'blocks':[lower[i] for i in t]} for t in combinations(range(9),3) if set(r.words([mids[i] for i in t]))==set(range(1,7))];r.close()
        result={'built_named_nine':crossing(hits)}
        assert result['built_named_nine']['binding_groupings']['covering']==4
    else:
        cases=json.loads((HERE/'law_sign.json').read_text())['cases'];result={'grown_hold':[]}
        for e in cases:result['grown_hold'].append(crossing(e['hits']))
    result['seconds']=round(perf_counter()-began,3);a.output.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
