"""strict7.py: decide the strict form where each crossing is bound by the laws under it (the built tower's form), the
advisor's direction 1 after this study's first draft.  STRICT-FORM-20261202-001.

Binding each of T7's seven crossings by the laws under it alone is 64 fixed clauses per crossing (strict5.py, option
direct): for each state of the crossing's nine distinctions with all three block majorities 0, some chosen law under
it is broken there (complement symmetry covers majorities 1).  With the witness clauses (every chosen law needed at
the top), the static clauses decide direct binding and individual top necessity up to member relabelling, with
connection when requested; faithfulness is checked afterward (referee R1).  With connection off, a gate refusal adds
only faithfulness clauses (no component clauses, which could discard valid stages); all four saved runs accepted their
first proposal.
Options: connection by shared pairs (reachability from one founder, exact: 188 steps), and the registered gate (when
on, a model that the gate refuses adds strict2's faithfulness clauses and the solver is asked again).
Usage: strict7.py CONN GATE   CONN, GATE in on, off   (writes out/strict7_CONN_GATE.json)"""
import sys, json, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import strict5 as S5, strict2 as S2
from strict2 import POOL, SEL, P

if __name__ == '__main__':
    conn, gate = sys.argv[1] == 'on', sys.argv[2] == 'on'
    t0 = time.time()
    outer = Solver(name='cd19', bootstrap_with=S5.witness_clauses('strict', conn=conn, depth=188, direct=True))
    res = {'connection': conn, 'gate': gate, 'rounds': 0, 'faithfulness clauses': 0}
    while True:
        ok = outer.solve()
        res['rounds'] += 1
        if not ok:
            res['found'] = False
            break
        m = set(v for v in outer.get_model() if v > 0)
        S = [i for i in range(P) if SEL[i] in m]
        faithful = S2.order2.registered([POOL[i] for i in S])
        if gate and not faithful:
            cls = S5.check(S, [], 'strict', conn=conn)
            if not cls:
                res['found'] = None; res['note'] = 'gate refused but no clause found'; res['stage'] = S
                break
            for c in cls:
                outer.add_clause(c)
            res['faithfulness clauses'] += len(cls)
            if res['rounds'] % 10 == 0:
                print(json.dumps({k: v for k, v in res.items() if k != 'stage'} | {'seconds': round(time.time() - t0, 1)}), flush=True)
            continue
        res['found'] = True
        res['laws'] = len(S); res['faithful'] = faithful
        res['connected'] = __import__('sample2').connected(S)
        res['per crossing'] = [sum(1 for i in S if i // 27 == c) for c in range(7)]
        res['stage'] = S
        if faithful and res['connected']:
            res.update(S2.grow(S))
        break
    res['seconds'] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in res.items() if k not in ('stage', 'birth order')}), flush=True)
    json.dump(res, open(HERE / ('out/strict7_%s_%s.json' % (sys.argv[1], sys.argv[2])), 'w'))
