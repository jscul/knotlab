"""grown_blocks.py RULE OUT.jsonl [--chunk I/C] [--rounds R] [--upto F]: bound block triples on grown census stages.
ONE-RULE-20261130-001; README.md.

The stages are those of CHAIN-STEP-20261127-001's held-out sample (1,000 census starts, seed 20261131), regrown by
ordinary not-all-equal growth to round R; a stage is read when it has at most F distinctions (full enumeration).  On each
read stage of round 1 or later: every bound triple (blocks.py) and whether a birth's law is needed for it."""
import sys, json, random, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blocks as BK
RB = BK.RB

if __name__ == '__main__':
    rule, out = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    get = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
    R, F = get('--rounds', 3), get('--upto', 22)
    starts = RB.forbid.census(); allidx = list(range(len(starts)))
    pil = set(random.Random(1).sample(allidx, 10))
    ug = set(random.Random(20261128).sample([i for i in allidx if i not in pil], 1000))
    used = pil | ug | {420}
    fc = set(random.Random(20261130).sample([i for i in allidx if i not in used], 600))
    pool = [i for i in allidx if i not in used | fc]
    order = sorted(random.Random(20261131).sample(pool, 1000))       # CHAIN-STEP's sample
    if '--chunk' in args:
        ci, cn = map(int, args[args.index('--chunk') + 1].split('/')); order = order[ci::cn]
    with open(out, 'w') as f:
        for i in order:
            t0 = time.time(); S = RB.forbid.supports_of(starts[i]); rec = {'start': i, 'rounds': []}
            for t, (sup, born) in enumerate(RB.stages(S, 'nae', R)):
                n = len({x for k in sup for x in k}); row = {'round': t, 'knots': len(sup), 'distinctions': n}
                if t >= 1 and n <= F:
                    r = BK.bound_triples(sup, rule, n_start=len(S))
                    row.update({'read': True, 'bound triples': len(r['bound triples']),
                                'with a birth needed': sum(1 for x in r['bound triples'] if x['a birth needed']),
                                'examples': [x for x in r['bound triples'] if x['a birth needed']][:2]})
                rec['rounds'].append(row)
            rec['seconds'] = round(time.time() - t0, 1); f.write(json.dumps(rec) + '\n'); f.flush()
