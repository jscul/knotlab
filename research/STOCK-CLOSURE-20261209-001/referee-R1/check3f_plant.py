"""Check 3f: planted control for check 3c. The ancestral pattern of a set (check3c_ancestral_all.json) is planted on a stored
walk-law exterior after the self-layering study's launch, and the whole stage is read after every write.
  exterior: a walk-law history's stage at name READ (seeds 1, 3, 4);
  launch: the last write of the exterior that bore a fresh name x pays (a, c); write (a, c, y) with y fresh, then (a, y, z);
  plant: the pattern's entrance pair -> (y, z), its other names -> fresh names in their birth order, its writes in order;
  checks: the whole stage is faithful after every write (the archived reader, which is the gate's reader); at the end the
  image of S misses exactly the image of the eight words on the whole stage, with every four-name part free.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3f_plant.py OUT.json READ IDX...
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R   # noqa: E402
sys.path.insert(0, str(R.ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402

pats = {r['index']: r for r in json.loads((HERE / 'check3c_ancestral_all.json').read_text())}
sets = json.loads(R.SETS.read_text())
read = int(sys.argv[2])
res = []
for idx in [int(x) for x in sys.argv[3:]]:
    pr = pats[idx]
    H = [tuple(t) for t in pr['pattern']]
    y0, z0 = next(tuple(map(int, k.split(','))) for k, e in pr['entrances'].items() if e['incidence_violations'] == 0 and e['pays_and_routes'])
    for seed in (1, 3, 4):
        E = R.stage(f'W_s{seed}', read)
        seen = set(); last = None
        for t in E:
            new = [v for v in t if v not in seen]
            if len(new) == 1:
                last = (tuple(v for v in t if v != new[0]), new[0])
            seen |= set(t)
        (a, c), _ = last
        nxt = max(seen) + 1
        y, z = nxt, nxt + 1; nxt += 2
        stage = list(E) + [tuple(sorted((a, c, y))), tuple(sorted((a, y, z)))]
        ok_launch = growth.faithful(stage[:-1]) and growth.faithful(stage)
        m = {y0: y, z0: z}
        admitted = []
        for t in H:
            for v in t:
                if v not in m:
                    m[v] = nxt; nxt += 1
            stage.append(tuple(sorted(m[v] for v in t)))
            admitted.append(growth.faithful(stage))
        S = [m[v] for v in sets[idx]['set']]
        miss = sorted(sets[idx]['missing'])
        rec = {'index': idx, 'exterior': f'W_s{seed}@{read}', 'entrance': [y0, z0], 'launch_admitted': ok_launch,
               'writes_admitted': sum(admitted), 'writes': len(H), 'image_misses_exactly_eight': R.missing_words(stage, S) == miss,
               'parts_free_on_whole': R.parts_free(stage, S), 'whole_stage_knots': len(stage)}
        res.append(rec)
        print(rec, flush=True)
Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + '\n')
