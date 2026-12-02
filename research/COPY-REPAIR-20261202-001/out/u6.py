# The class repair laid at round 3 in cls:106, arm B, seed 7, told as a first cover to the copying rule (strict check).
import sys, json
sys.path.insert(0, '/home/jscul/p-vs-np-contact-first/research/COPY-COVER-20261202-001'); sys.argv = ['x']
import copycover as CC
U6 = [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 7)]
C, rows = CC.run(U6, 3, 1)
for r in rows:
    print(json.dumps({k: r.get(k) for k in ('round', 'births', 'prefixes read', 'prefixes faithful', 'first refusal', 'knots', 'equals R^r under the record')}))
print(json.dumps({'readings': CC.readings(C, 3)}))
