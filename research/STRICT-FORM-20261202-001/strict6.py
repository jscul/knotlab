"""strict6.py: list strict two-layer stages of the 189-law pool, without asking for connection, and read each one's
closure under reading d.  STRICT-FORM-20261202-001.

The solver of strict5.py (every law needed at the top by witnesses; member exchanges within a block broken), with the
connection encoding left out.  Each proposal is checked only for binding all seven crossings (clauses as in strict4.py);
a stage that binds them is strict.  It is recorded and excluded ("not all of these laws": a stage containing a strict
stage and more has a law that is not needed, so nothing strict is lost), and the solver is asked again.
For each strict stage: connected by shared pairs?  faithful (registered)?  its extra bonds; when all are exactly
not-all-equal, the closed stage (closure.py) and whether it is faithful and connected (reading d's candidates).
Stops after MAX stages or when none is left (then the list is complete up to member exchanges).
Usage: strict6.py MAX   (writes out/strict6.json)"""
import sys, json, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import strict5 as S5, closure
from strict2 import POOL, SEL, MID, CROSS, IN, P
from sample2 import connected
import strict2 as S2

src = open(HERE / 'strict5.py').read()


def clauses():
    # strict5's witness clauses without the connection block: rebuild by running strict5's function with a flag
    cl = S5.witness_clauses('strict')
    return cl


if __name__ == '__main__':
    MAX = int(sys.argv[1])
    t0 = time.time()
    cl = clauses()
    # drop the connection part: the founder clause is the only clause made solely of root variables; strict5 builds the
    # reachability block between the C1 clauses and the symmetry block, so it is removed by its variables
    outer = Solver(name='cd19', bootstrap_with=[c for c in cl if not S5.IS_CONN(c)])
    outer.set_phases([-s_ for s_ in SEL])
    found = []; rounds = 0
    while len(found) < MAX:
        if not outer.solve():
            break
        m = set(v for v in outer.get_model() if v > 0)
        S = [i for i in range(P) if SEL[i] in m]
        sel = [SEL[i] for i in S]; Ss = set(S)
        rounds += 1
        bad = False
        for (a, b, c) in CROSS:
            if IN.solve(assumptions=sel + [-MID[a], -MID[b], -MID[c]]):
                outer.add_clause([SEL[i] for i in S5.fewest_broken(Ss, (a, b, c))]); bad = True
        if bad:
            continue
        laws = [POOL[i] for i in S]
        eb, _ = closure.extra_bonds(laws)
        r = {'laws': len(S), 'connected': connected(S), 'faithful': S2.order2.registered(laws), 'extra bonds': len(eb),
             'all not-all-equal': all(set(mm) == {(0, 0, 0), (1, 1, 1)} for _, mm in eb), 'round': rounds,
             'seconds': round(time.time() - t0, 1)}
        if r['all not-all-equal']:
            closed = laws + [t for t, _ in eb]
            r['closed laws'] = len(closed)
            r['closed faithful'] = S2.order2.registered(closed)
            r['closed connected'], r['closed part from the first law'] = closure.connected(closed)
        r['stage'] = S
        found.append(r)
        print(json.dumps({k: v for k, v in r.items() if k != 'stage'}), flush=True)
        outer.add_clause([-SEL[i] for i in S])
        json.dump({'complete': False, 'stages': found}, open(HERE / 'out/strict6.json', 'w'))
    complete = len(found) < MAX
    json.dump({'complete': complete, 'rounds': rounds, 'stages': found}, open(HERE / 'out/strict6.json', 'w'))
    print(json.dumps({'strict stages': len(found), 'complete': complete, 'connected': sum(r['connected'] for r in found),
                      'closed connected': sum(bool(r.get('closed connected')) for r in found),
                      'closed faithful': sum(bool(r.get('closed faithful')) for r in found),
                      'seconds': round(time.time() - t0, 1)}), flush=True)
