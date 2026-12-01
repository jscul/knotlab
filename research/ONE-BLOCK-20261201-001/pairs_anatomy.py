"""pairs_anatomy.py: on every stage of the outside-take sample (the referee's complete reading,
research/OUTSIDE-TAKE-20261201-001/referee-R1/first_layer_stages.jsonl.gz), take each pair of strict bound triples
sharing exactly one whole block and record how their other blocks meet and whether their needed laws coincide or nest.
ONE-BLOCK-20261201-001."""
import gzip, json, itertools, collections
from pathlib import Path
REF = Path(__file__).resolve().parents[1] / 'OUTSIDE-TAKE-20261201-001/referee-R1'
c = collections.Counter(); ex = {}
with gzip.open(REF / 'first_layer_stages.jsonl.gz', 'rt') as f:
    for line in f:
        d = json.loads(line)
        H = [h for h in d['hits']]
        if len(H) < 2: continue
        T = [(tuple(sorted(tuple(sorted(b)) for b in h['blocks'])), frozenset(h['needed'])) for h in H]
        for (t1, n1), (t2, n2) in itertools.combinations(T, 2):
            common = set(t1) & set(t2)
            if len(common) != 1: continue
            X = next(iter(common))
            o1 = [b for b in t1 if b != X]; o2 = [b for b in t2 if b != X]
            shared = set().union(*o1) & set().union(*o2)
            # how the other blocks meet: each of t1's other blocks against each of t2's
            meet = tuple(sorted(len(set(a) & set(b)) for a in o1 for b in o2))
            rel = 'same N' if n1 == n2 else ('nested N' if n1 < n2 or n2 < n1 else 'different N')
            key = (rel, len(shared), meet)
            c[key] += 1
            ex.setdefault(key, {'form': d['form'], 'start': d['start'], 'round': d['round'], 't1': t1, 't2': t2,
                                'N1': sorted(n1), 'N2': sorted(n2)})
rows = [{'relation of needed laws': k[0], 'distinctions shared by the other blocks': k[1],
         'meetings of other blocks': k[2], 'pairs': v, 'example': ex[k]} for k, v in c.most_common()]
by_rel = collections.Counter(); by_shared = collections.Counter()
for k, v in c.items(): by_rel[k[0]] += v; by_shared[k[1]] += v
out = {'pairs sharing exactly one whole block': sum(c.values()), 'by relation of needed laws': dict(by_rel),
       'by distinctions shared by the other blocks': dict(sorted(by_shared.items())), 'kinds': rows[:40]}
(Path(__file__).parent / 'out/pairs_anatomy.json').write_text(json.dumps(out, indent=1, default=list))
print(json.dumps({k: out[k] for k in list(out)[:3]}, indent=1))
for r in rows[:12]: print(r['relation of needed laws'], r['distinctions shared by the other blocks'], r['meetings of other blocks'], r['pairs'])
