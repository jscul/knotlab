"""run.py: what grows under the rules.  TIE-EVERY-20261203-001.

Stages (S2 = the 48-knot tied layer; S2' = its relabelling holding the founder; P6 the first cover):
- height 3: S2 (x) P6 (the written substitution: every knot lays the first cover; control), P6 (x) S2 (the paper's
  form: a copy of S2 under every law of the first cover, no new tie);
- height 4: S2 (x) S2 (rule B: every knot lays the tied layer beneath it) and S2 (x) S2' (rule B with the other labelling
  of the laid pattern, the scaffold's second choice).
Each is read: strict, the gate, shared-pair components; and whether the rest restricts named parts (rules.reach, exact
unless capped): the descendants of the first-level copies, of Q_0..Q_2 and of every height-2 knot (the copy of the laid
pattern beneath it), and, at height 4, the Q parts of the laid copy beneath three height-2 knots.
Usage: run.py STAGE   (STAGE: sub3 | paper3 | B4 | B4alt)"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules as RU, tieevery as TE
import controls
H, R, tied = TE.H, TE.R, TE.tied

if __name__ == '__main__':
    which = sys.argv[1]; t0 = time.time()
    S2 = R.advisor_stage()
    sw = {0: 2, 2: 0, 1: 1}
    def relabel(x):
        return sw[x] if x < 3 else (9 + sw[x - 9] if 9 <= x < 12 else x)
    S2b = sorted(tuple(sorted(relabel(x) for x in k)) for k in S2)
    cr2 = {1: tied.plain_crossings(H.T, 2)[1]}
    P6h1, _ = controls.stage(H.T, 1)
    if which == 'sub3':
        K, cr = RU.product(S2, 2, cr2, P6h1, 1, {}); h = 3; top, low = S2, P6h1; tb = 1
    elif which == 'paper3':
        K, cr = RU.product(P6h1, 1, {}, S2, 2, cr2); h = 3; top, low = P6h1, S2; tb = 2
    elif which == 'B4':
        K, cr = RU.product(S2, 2, cr2, S2, 2, cr2); h = 4; top, low = S2, S2; tb = 2
    else:
        K, cr = RU.product(S2, 2, cr2, S2b, 2, cr2); h = 4; top, low = S2, S2b; tb = 2
    res = {'stage': which}
    r = RU.strict_read(K, h, cr, gate=True); res.update(r)
    print(json.dumps(r), round(time.time() - t0), 's', flush=True)
    sa, sb = 3 ** (h - tb), 3 ** tb
    def comb(t, w):
        t = sorted(t); w = sorted(w)
        return tuple(g * sa * sb + (t[g] - g * sa) * sb + (w[g] - g * sb) for g in range(3))
    def beneath(Ptop):
        return sorted({comb(t, w) for t in Ptop for w in low})
    parts = {}
    if top is S2 or top is S2b:
        copies = [[k for k in top if H.blocks(k) == H.COPY_BLOCKS[ci]] for ci in range(H.NT)]
        for ci in range(H.NT):
            parts[f'beneath copy {list(H.T[ci])}'] = beneath(copies[ci])
        for i in range(3):
            parts[f'beneath Q_{i}'] = beneath([k for k in top if (k[1] - 9) // 3 == i])
        for k in top:
            parts[f'beneath knot {list(k)}'] = beneath([k])
    else:   # top is the first cover: the copies of S2 under each law, and their Q parts
        for t in top:
            parts[f'copy of S2 under {list(t)}'] = beneath([t])
            for i in range(3):
                parts[f'Q_{i} of the copy under {list(t)}'] = sorted({comb(t, w) for w in low if (w[1] - 9) // 3 == i})
    if h == 4:
        for t in top[:3]:
            for i in range(3):
                parts[f'Q_{i} of the copy beneath {list(t)}'] = sorted({comb(t, w) for w in low if (w[1] - 9) // 3 == i})
    verdict = {}
    for nm, P in parts.items():
        v, n = RU.reach(K, P, cap=50000)
        verdict[nm] = {'rest restricts it': v, 'states tried': n, 'knots': len(P)}
    res['parts'] = verdict
    print('never restricted:', [nm for nm, v in verdict.items() if v['rest restricts it'] is False])
    print('undecided:', [nm for nm, v in verdict.items() if v['rest restricts it'] is None])
    print('restricted:', sum(v['rest restricts it'] is True for v in verdict.values()), 'of', len(verdict), round(time.time() - t0), 's')
    json.dump(res, open(HERE / f'out/run_{which}.json', 'w'), indent=1)
