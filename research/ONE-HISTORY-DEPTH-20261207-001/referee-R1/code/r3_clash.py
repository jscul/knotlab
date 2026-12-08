"""Referee R1, claim 3: for the joins of two earlier credited closings' readings that are impossible before the write
(r3_search part A, 'joined_reading_dead'), where does the joint reading first become impossible: on the prefix lower
alone, by the stage just after the later of the two closings, or only through births after both closings?"""
import json, sys
from collections import Counter
from pathlib import Path
from pysat.solvers import Solver
sys.path.insert(0, str(Path(__file__).resolve().parent))
from satstage import STUDY, load, prefix_split, tape
OUT = Path(__file__).resolve().parents[1] / 'results'
def lit(v, b): return (v + 1) if b else -(v + 1)
def sat(knots, lits):
    with Solver(name='m22', bootstrap_with=[[sg * (v + 1) for v in k] for k in knots for sg in (1, -1)]) as s:
        return s.solve(assumptions=lits)
law, seed, W = 'A', 2, 100
run = load(STUDY / 'runs' / f'{law}_s{seed}_W{W}_frozen.json.gz')
cl = {c['after_prefix']: c for c in run['closings']}
start, births = tape(law, seed)
knots, first = prefix_split(start, births, W)
d = json.loads((OUT / 'r3_search_A_s2_W100_to3W.json').read_text())
tally = Counter(); rows = []
for r in d['partA']:
    if r['result'] != 'joined_reading_dead':
        continue
    cp, cq = cl[r['closing_p']], cl[r['closing_q']]
    Tp = [lit(v, int(b)) for v, b in zip(cp['axes'][:-1], cp['word'][:-1])]; vp = 1 - int(cp['word'][-1])
    Tq = [lit(v, int(b)) for v, b in zip(cq['axes'][:-1], cq['word'][:-1])]; vq = 1 - int(cq['word'][-1])
    if vq != vp:
        Tq = [-x for x in Tq]
    T = sorted(set(Tp) | set(Tq), key=abs)
    later = max(cp['after_prefix'], cq['after_prefix'])
    on_lower = sat(knots[:first], T)
    at_later = sat(knots[:first + later], T)
    kind = 'impossible_on_lower' if not on_lower else 'impossible_by_later_closing' if not at_later else 'made_impossible_by_later_births'
    tally[kind] += 1
    rows.append([r['write_after_prefix'], r['closing_p'], r['closing_q'], kind])
print(dict(tally))
(OUT / 'r3_clash.json').write_text(json.dumps({'tally': dict(tally), 'rows': rows}, indent=1) + '\n')
