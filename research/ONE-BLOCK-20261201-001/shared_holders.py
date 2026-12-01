"""shared_holders.py: for pairs of strict bound triples sharing exactly one whole block on the outside-take sample,
how many holders do the distinctions shared by their other blocks have, and are they start distinctions or born?
ONE-BLOCK-20261201-001."""
import gzip, json, itertools, collections
from pathlib import Path
REF = Path(__file__).resolve().parents[1] / 'OUTSIDE-TAKE-20261201-001/referee-R1'
stages = {}
with gzip.open(REF / 'stages.jsonl.gz', 'rt') as f:
    for line in f:
        d = json.loads(line); stages[(d['form'], d['start'], d['round'])] = (d['stage'], d['n_start'])
c = collections.Counter(); minhold = collections.Counter(); ex = {}
with gzip.open(REF / 'first_layer_stages.jsonl.gz', 'rt') as f:
    for line in f:
        d = json.loads(line)
        if len(d['hits']) < 2: continue
        stage, n_start = stages[(d['form'], d['start'], d['round'])]
        hold = collections.Counter(x for k in stage for x in k)
        start_names = {x for k in stage[:n_start] for x in k}
        T = [tuple(sorted(tuple(sorted(b)) for b in h['blocks'])) for h in d['hits']]
        for t1, t2 in itertools.combinations(T, 2):
            common = set(t1) & set(t2)
            if len(common) != 1: continue
            X = next(iter(common))
            shared = set().union(*[b for b in t1 if b != X]) & set().union(*[b for b in t2 if b != X])
            hs = sorted(hold[x] for x in shared)
            key = (len(shared), max(hs), all(x in start_names for x in shared if hold[x] == max(hs)))
            c[key] += 1; ex.setdefault(key, (d['form'], d['start'], d['round'], t1, t2, sorted(shared), hs))
by_max = collections.Counter()
for (n, m, s), v in c.items(): by_max[m] += v
out = {'pairs by the most holders among the shared distinctions': dict(sorted(by_max.items())),
       'kinds (shared count, most holders, that distinction from the start)': [[list(k), v, ex[k]] for k, v in c.most_common(30)]}
(Path(__file__).parent / 'out/shared_holders.json').write_text(json.dumps(out, indent=1, default=list))
print(out['pairs by the most holders among the shared distinctions'])
for k, v, e in out['kinds (shared count, most holders, that distinction from the start)'][:15]: print(k, v, e)
