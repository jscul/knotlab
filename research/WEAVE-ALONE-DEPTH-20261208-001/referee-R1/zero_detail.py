"""Referee R1, claim 3 detail: the one pair of parts that reached the name checks on seed 0, W = 200, at checkpoint 5 to 8:
both signs, joined reading on the lower alone and on the whole stage, and why (the parents of the outputs)."""
from pathlib import Path
import gzip, json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from zero_check import Oracle, part, oriented, deep, name_checks
from census_check import load_sample, frozen, lit
from a454 import Stage

c = json.loads(gzip.decompress((HERE.parent / 'parts/R_s0_W200.json.gz').read_bytes()))
knots = load_sample(0)
first, lower, upper = frozen(knots, 200, c['ratio_stop'])
parts = {p['birth']: p for p in map(part, c['closings'])}
P, Q = parts[81], parts[403]
print('P', P)
print('Q', Q)
for hi in (604, 967):
    O = Oracle(lower)
    base = Oracle(lower)
    parents = {}
    st = Stage(lower)
    for k in upper[:hi]:
        if k[2] >= st.names:
            parents[k[2]] = (k[0], k[1])
        O.add(k); st.add(k)
    print('checkpoint births', hi, 'parents 227', parents.get(227), 'parents 320', parents.get(320), 'name checks', name_checks(P, Q, parents))
    for s in (0, 1):
        J = sorted({**dict(oriented(P, s)), **dict(oriented(Q, s))}.items())
        L = [lit(o, b) for o, b in J]
        print('  sign', s, 'J', J, 'state on whole stage', O.sat(L), 'on lower alone', base.sat(L),
              'P reading alone', O.sat([lit(o, b) for o, b in oriented(P, s)] + [lit(P['out'], s)]),
              'Q reading alone', O.sat([lit(o, b) for o, b in oriented(Q, s)] + [lit(Q['out'], s)]))
        print('  deep', deep(O, P, Q, 629, s)[0])
# where 227 and 320 sit, and the knots holding them
print('knots on 227 or 320 in the window:', [(j + 1, k) for j, k in enumerate(upper[:967]) if 227 in k or 320 in k])
