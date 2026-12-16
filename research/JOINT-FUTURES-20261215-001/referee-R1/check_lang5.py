"""Equal answers => equal executable sequences, on every admissible table on five names,
q = 4, depth 2 (literal languages); pairwise inclusion over all ordered pairs is not run
at this size (6.5e10 pairs)."""
import json, time
import numpy as np
import rlaw, lang
t0 = time.time()
N, q, d = 5, 4, 2
tables = rlaw.k2_tables(N)
Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tables], dtype=bool)
Qp = np.packbits(rlaw.QuestionBank(N).evaluate(Hb), axis=1)
IN = rlaw.incoming(q)
classes = {}
for k in range(len(tables)):
    L = np.packbits(lang.language(Hb[k], N, q, d, IN)).tobytes()
    classes.setdefault(Qp[k].tobytes(), set()).add(L)
viol = sum(1 for v in classes.values() if len(v) > 1)
allL = set().union(*classes.values())
print(json.dumps(dict(N=N, q=q, depth=d, tables=len(tables), answer_classes=len(classes),
                      distinct_sequence_sets=len(allL),
                      answer_classes_with_two_or_more_sequence_sets=viol,
                      seconds=round(time.time() - t0, 1)), indent=1))
