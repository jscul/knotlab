"""HEIGHT-BOUND-20261218-001: regrow a THREE-FLIP tape past its stored length with THREE-FLIP's own engine and draws
(imported read-only), the same seed and the same random calls, so that the stored births are reproduced exactly and
the tape continues.

usage: python -B regrow.py STORED_TAPE.json.gz MAXBIRTHS OUT.json.gz
The births stored in THREE-FLIP's tape are compared with the regrown ones; any difference stops the run.
Only the births (x, y, origin of x, origin of y, source) are written; measures come from hb_tape.py.
"""
import sys, os, gzip, json, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'THREE-FLIP-20261218-001', 'bench')))
from engine3 import Engine, Drawer  # noqa: E402


def main():
    src, maxb, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    d = json.load(gzip.open(src, 'rt'))
    e = Engine(d['cap'])
    dr = Drawer(e, d['arm'], d['seed'], mode=d.get('mode', 'reject'), draw=d.get('draw', 'named'))
    rx, ry = d['rec']['x'], d['rec']['y']
    rec = dict(x=[], y=[], ox=[], oy=[], src=[])
    t0 = time.time()
    for k in range(1, maxb + 1):
        res = dr.next_pair()
        if res is None:
            print('menu empty at birth', k, flush=True)
            break
        x, y, s = res
        if k <= len(rx) and (x != rx[k - 1] or y != ry[k - 1]):
            raise RuntimeError(f'regrowth differs from the stored tape at birth {k}')
        rec['x'].append(x); rec['y'].append(y); rec['ox'].append(e.origin[x]); rec['oy'].append(e.origin[y])
        rec['src'].append(s)
        e.birth(x, y)
        if k % 1600 == 0:
            print(d['arm'], d['seed'], k, round(time.time() - t0, 1), flush=True)
    o = dict(arm=d['arm'], seed=d['seed'], cap=d['cap'], draw=d.get('draw'), mode=d.get('mode'), births=len(rec['x']),
             stored_births_matched=min(len(rx), len(rec['x'])), fallback_F=dr.fallback_F, rec=rec,
             source=os.path.basename(src), seconds=round(time.time() - t0, 1))
    tmp = out + '.tmp'
    with gzip.open(tmp, 'wt') as f:
        json.dump(o, f)
    os.replace(tmp, out)


if __name__ == '__main__':
    main()
