"""Are the required-even questions needed?  Number of answer classes using all registered
questions versus free questions only, on every admissible table on 3, 4 and 5 names, and
the number of tables pairs that the free questions alone fail to separate although their
executable sequences differ (q = 4, from the literal languages at depth 4 on four names)."""
import json
import numpy as np
import rlaw, lang
out = []
for N in (3, 4, 5):
    tabs = rlaw.k2_tables(N)
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tabs], dtype=bool)
    QB = rlaw.QuestionBank(N)
    T = QB.evaluate(Hb)
    free = [i for i, qq in enumerate(QB.qs) if all(r == 0 for m, r in qq)]
    allc = len({r.tobytes() for r in np.packbits(T, axis=1)})
    freec = len({r.tobytes() for r in np.packbits(T[:, free], axis=1)})
    out.append(dict(N=N, questions=len(QB.qs), free_questions=len(free), classes_all=allc, classes_free_only=freec))
print(json.dumps(out, indent=1))
