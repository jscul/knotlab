"""height3.py: the rule at height 3, for every choice of the special knot.  TIE-EVERY-20261203-001.

First the parts of the 48-knot layer (height 2) that the rest never restricts are found again: every nonempty proper
union of the six copies with every placement of the twelve joining knots (253,952 parts), read by the outside-autarky
test (sufficient), and the count compared with HELD-TIE's referee (12).  Then for each of the 48 knots as the special
knot, and for the plain substitution (no special knot, the control), height 3 is laid and read: strict, the gate,
shared-pair components; for the strict, gate-passing ones, whether the rest reaches the descendants of each copy, each
Q_i, each unrestricted height-2 part and each single height-2 knot.
Usage: height3.py"""
import sys, itertools, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tieevery as TE
H, R = TE.H, TE.R

if __name__ == '__main__':
    t0 = time.time(); res = {}
    S2 = R.advisor_stage()
    copies = [[k for k in S2 if H.blocks(k) == H.COPY_BLOCKS[ci]] for ci in range(H.NT)]
    J = [k for k in S2 if H.joins(k)]
    un2 = []
    for r_ in range(1, H.NT):
        for C in itertools.combinations(range(H.NT), r_):
            base = [k for ci in C for k in copies[ci]]
            for m in range(1 << len(J)):
                S = base + [J[i] for i in range(len(J)) if m >> i & 1]
                if TE.outside_autarky(S2, S):
                    un2.append({'copies': list(C), 'joining': [list(J[i]) for i in range(len(J)) if m >> i & 1], 'knots': len(S)})
    res['height-2 parts never restricted (outside autarky), of 253,952'] = len(un2)
    res['height-2 unrestricted parts'] = un2
    print('height 2: unrestricted parts by outside autarky:', len(un2), sorted(u['knots'] for u in un2), round(time.time() - t0), 's', flush=True)
    Q = [[k for k in S2 if (k[1] - 9) // 3 == i] for i in range(3)]
    named = {f'copy {list(H.T[ci])}': copies[ci] for ci in range(H.NT)}
    named.update({f'Q_{i}': Q[i] for i in range(3)})
    named.update({f'part {n} ({u["knots"]} knots)': [k for ci in u['copies'] for k in copies[ci]] + [tuple(j) for j in u['joining']]
                  for n, u in enumerate(un2)})
    named.update({f'knot {list(k)}': [k] for k in S2})
    rows = []
    for sp in [None] + S2:
        S3, pm = TE.lay(S2, 2, {sp} if sp else set())
        r = TE.read(S3, 3, {2: S2}, gate=True)
        r['special'] = list(sp) if sp else None
        if r['strict'] and r['gate']:
            desc = TE.descendants(list(named.values()), [pm])
            verdict = {nm: TE.rest_reaches(S3, D) for nm, D in zip(named, desc)}
            r['parts the rest never restricts'] = [nm for nm, v in verdict.items() if v is False]
            r['parts undecided'] = [nm for nm, v in verdict.items() if v is None]
        rows.append(r)
        print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 12 else f'{len(v)} items') for k, v in r.items()}), round(time.time() - t0), flush=True)
    res['rows'] = rows
    json.dump(res, open(HERE / 'out/height3.json', 'w'), indent=1)
