"""ruleA_parts.py: under the advisor's rule (one T7-form cover beneath one knot), which parts stand apart at height 3.
TIE-EVERY-20261203-001.  For the special knot chosen as the least knot of S2, the least knot of each Q_i, and the
least knot outside every Q_i... (three choices): whether the rest restricts the descendants of each Q_i, of each
first-level copy and of each height-2 knot (rules.reach, exact).
Usage: ruleA_parts.py"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules as RU, tieevery as TE
H, R = TE.H, TE.R
S2 = R.advisor_stage()
Q = [[k for k in S2 if (k[1] - 9) // 3 == i] for i in range(3)]
copies = [[k for k in S2 if H.blocks(k) == H.COPY_BLOCKS[ci]] for ci in range(H.NT)]
named = {f'Q_{i}': Q[i] for i in range(3)}
named.update({f'copy {list(H.T[ci])}': copies[ci] for ci in range(H.NT)})
named.update({f'knot {list(k)}': [k] for k in S2})
out = []
for sp in [S2[0], Q[1][0], Q[2][-1]]:
    S3, pm = TE.lay(S2, 2, {sp})
    desc = TE.descendants(list(named.values()), [pm])
    v = {nm: RU.reach(S3, D, cap=50000)[0] for nm, D in zip(named, desc)}
    row = {'special': list(sp), 'never restricted': [k for k, x in v.items() if x is False],
           'restricted': [k for k, x in v.items() if x is True], 'undecided': [k for k, x in v.items() if x is None]}
    out.append(row)
    print(row['special'], 'restricted:', row['restricted'], '| never restricted:', len(row['never restricted']), [k for k in row['never restricted'] if not k.startswith('knot')], flush=True)
json.dump(out, open(HERE / 'out/ruleA_parts.json', 'w'), indent=1)
