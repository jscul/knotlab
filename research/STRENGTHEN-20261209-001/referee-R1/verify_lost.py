import sys, json
sys.path.insert(0, 'research/STRENGTHEN-20261209-001/referee-R1')
from ref_traj import regrow, add_knot
from pysat.solvers import Solver
rows = {}
import glob
for f in glob.glob('research/KIND-RATE-20261209-001/out/rate_A_*.json'):
    for r in json.load(open(f))['rows']:
        rows[r['seed']] = r
sd = 7000074
start, acc = regrow('A', sd)
b150 = rows[sd]['reads']['150']['births']
kn = start + acc[:b150]
K = (16, 22, 41)
d = json.load(open('research/STRENGTHEN-20261209-001/referee-R1/out/fwd_A.json'))
e = [x for r in d if r['seed'] == sd for x in r['sets'] if x.get('K') == list(K)][0]
lost = e['K_check']['scan_lost_patterns']
print('n lost', len(lost), 'P1', e['P1'], 'P2', e['P2'], 'set', e['set'])
sT = Solver(name='g4'); sTK = Solver(name='g4')
for k in kn: add_knot(sT, k); add_knot(sTK, k)
add_knot(sTK, K)
bad = 0
for (t, p) in lost:
    ass = [-(t[0]+1), (t[1]+1) if p & 2 else -(t[1]+1), (t[2]+1) if p & 1 else -(t[2]+1)]
    inT = sT.solve(assumptions=ass); inTK = sTK.solve(assumptions=ass)
    held = tuple(t) in set(tuple(sorted(k)) for k in kn)
    if inTK or (not inT and not (held and p == 0)):
        bad += 1
print('lost patterns verified with glucose: T allows, T+K refuses ->', len(lost) - bad, 'of', len(lost))
# under T: is a=b=c forced by the pattern (0,6,9)?
