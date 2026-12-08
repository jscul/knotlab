"""The one set the referee's exact census finds and perwrite's list lacks: A_c0.9_s16, upper index 161, {2, 28, 54, 65}.
Recheck it by definition (own MiniSat stage) and measure how often c and d take each value in random-phase CaDiCaL samples
of Q, the step perwrite uses to pick candidates. Also run perwrite.py as a black box with other sample seeds and counts.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/missed_row.py
"""
from pathlib import Path
import json
import random
import sys

from pysat.solvers import Cadical195

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import Stage, all_words, parts_free, signed_class, two_pairs, lit, nae, load_history   # noqa: E402

HERE = Path(__file__).resolve().parent
base, upper = load_history('research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s16_b3000.json.gz')
i, S = 161, [2, 28, 54, 65]
K = upper[i]
st = Stage(base + upper[:i])
names = set(st.names)
res = {'write': list(K), 'old_write': set(K) <= names, 'set': S}
before = st.words(S)
a, b = sorted(set(S) & set(K))
t = next(v for v in K if v not in (a, b))
c, d = [v for v in S if v not in (a, b)]
q = [lit(a, 0), lit(b, 0), lit(t, 1)]
res.update(pair=[a, b], third=t, c=c, d=d,
           q_forces_c_xor_d=[x for x in (0, 1) if not st.s.solve(assumptions=q + [lit(c, 0), lit(d, 1 - x)]) and not st.s.solve(assumptions=q + [lit(c, 1), lit(d, x)])],
           q_c_values=[st.s.solve(assumptions=q + [lit(c, x)]) for x in (0, 1)], q_d_values=[st.s.solve(assumptions=q + [lit(d, x)]) for x in (0, 1)])
st.add(K)
after = st.words(S)
miss = sorted(all_words(4) - after)
res.update(before=len(before), after=len(after), missing=miss, two_pairs=two_pairs(miss), parts_free=parts_free(after), cls=list(signed_class(miss)))
st.close()
# CaDiCaL random-phase samples of Q, as perwrite draws them
cad = Cadical195(bootstrap_with=[cl for k in base + upper[:i] for cl in nae(k)])
pool = sorted(names - set(K))
rng = random.Random(5)
counts = {c: [0, 0], d: [0, 0]}
N = 4000
for _ in range(N):
    cad.set_phases([lit(v, rng.random() < 0.5) for v in pool])
    assert cad.solve(assumptions=q)
    m = cad.get_model()
    for v in (c, d):
        counts[v][1 if m[v] > 0 else 0] += 1
cad.delete()
res['cadical_samples'] = N
res['value_counts_in_samples'] = {str(v): counts[v] for v in (c, d)}
(HERE / 'missed_row.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
