"""Item 4 sensitivity (referee's extension, not the registered sampler): fill the D1 classes directly.

On each stage, two probe runs of the registered form, but with the start name and the probe's names drawn only from the
originals (run 'orig') or only from the upper-born names (run 'up'); a kept set is a subset of the probe's names, so it lies
wholly in the class. 20,000 probes each, seeds 5000 + index (orig) and 6000 + index (up). For original-only sets the bare
lower is read on the same names (the D2 split). Writes one JSON line per stage.
Run from the repository root, with stage indices as arguments:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check4_restricted.py 0 1 2 ...
"""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R   # noqa: E402
from check2b_sampler import probe_sets   # noqa: E402  (the referee's own sampler)

PROBES = 20000


def main():
    specs = R.stage_specs()
    outp = HERE / f'check4_restricted_{sys.argv[1]}.jsonl'
    for idx in map(int, sys.argv[1:]):
        arm, name, spec = specs[idx]
        t0 = time.time()
        V, base, stage, _ = R.load_spec(spec)
        rec = {'arm': arm, 'stage': name, 'index': idx, 'V': V}
        L = R.Board(base)
        for tag, pred, seed in (('orig', lambda v: v < V, 5000 + idx), ('up', lambda v: v >= V, 6000 + idx)):
            found, hits = probe_sets(stage, PROBES, seed, restrict=pred)
            rows = []
            for S, k in found.items():
                if not k or k['size'] < 4:
                    continue
                S = sorted(S)
                r = {'set': S, 'size': k['size'], 'pairs': k['pairs'], 'kind': k['kind'], 'hits': hits[S if False else frozenset(S)]}
                if tag == 'orig':
                    r['d2'] = 'lower' if L.missing(S) == k['missing'] else 'upper'
                rows.append(r)
            rec[tag] = rows
        L.close()
        rec['seconds'] = round(time.time() - t0, 1)
        with outp.open('a') as f:
            f.write(json.dumps(rec) + '\n')
        print(name, 'orig', len(rec['orig']), 'up', len(rec['up']), rec['seconds'], 's', flush=True)


if __name__ == '__main__':
    main()
