"""Change which older name is observed and which physical input is used."""
import argparse
from functools import cache
from itertools import product
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
prev = run_path(str(HERE.parent / 'PRODUCT-HELPER-20261211-001/referee/replay.py'))
Trace, selected = prev['Trace'], prev['selected']


@cache
def canonical(width, missing):
    if not missing:
        return False
    names = ['x'+str(i) for i in range(width)]
    assert len(missing) == 2 and all(a != b for a, b in zip(*missing, strict=True))
    cnf = ';'.join(' '.join(('~' if c == '1' else '')+n for c, n in zip(w, names, strict=True)) for w in missing)
    ans = json.loads(subprocess.check_output(
        [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', cnf, '--loops', *names[:-1],
         '--contact', names[-1], '--json']))
    assert ans['is_knot'] and ans['minimum_width'] == width
    assert len(ans['allowed']) == (1 << width)-2 and not (set(ans['allowed']) & set(missing))
    return True


def table(sat, names, expected=None):
    assert len(names) == len(set(names))
    bad = []
    for w in product('01', repeat=len(names)):
        lits = [n if c == '1' else -n for n, c in zip(names, w, strict=True)]
        if not sat.solve(assumptions=lits):
            bad.append(''.join(w))
    if expected is not None:
        assert expected == canonical(len(names), tuple(bad)), (names, bad)
    return bad


def case(core, T):
    tr = Trace(cyclic=core == 5).line(T.bit_length())
    name = tr.name
    xt = lambda t: selected(t)[2]
    r = lambda t, i: ('R'+str(selected(t)[0]), t+i, selected(t)[1]*(t-i)//t)
    v = lambda t: ('V', t, selected(t)[1])
    x = xt(4)
    guide, arrival = tr.birth[x].inputs
    prior = tr.birth[arrival].inputs[0]
    before_v = tr.birth[guide].inputs[0]
    first = tr.advance(x)  # include this single extra advance when T is 4
    assert tr.birth[first].inputs == (x, arrival)
    if core == 5:
        assert list(map(name, [guide, arrival, prior])) == [125, 87, 85]
    tail = [('H', T+1, 0), r(T, 1), ('H', T+2, 0)]
    intervals = [1 << i for i in range(T.bit_length()-1)]
    interiors = [r(t, j) for t in intervals if t >= 4 for j in (1, 2)]
    long = list(map(name, [('H', 1, 0), ('A', 1, 5), v(1), v(2), v(4), r(2, 1), *interiors, *tail]))
    out = dict(core=core, T=T, long=long, copies={})
    # Scores for this observed list refer to the original names in every copy.
    for label in ('A', 'B', 'C', 'V'):
        rows = set(tr.raw)
        changes = []
        def replace(target, old, new):
            a, b, d = tr.birth[target].knots[0]
            assert name(old) in (a, b) and name(new) not in (a,b) and name(new) < d
            q = tuple(name(new) if u == name(old) else u for u in (a,b,d))
            rows.remove((a,b,d))
            assert q not in rows
            changes.append([list((a,b,d)), list(q)])
            rows.add(q)
        if label in ('B', 'C'):
            replace(x, arrival, prior)
        if label == 'C':
            replace(first, arrival, prior)
        if label == 'V':
            replace(x, guide, before_v)
        assert len(rows) == len(tr.raw)
        info = dict(changes=changes)
        with Solver(name='minisat22', bootstrap_with=[tuple(sign*n for n in row)
                                                     for row in rows for sign in (-1, 1)]) as sat:
            if label == 'V':
                # Once both formerly forbidden words extend all other words are
                # separately verified too. A change of observed guide is a control.
                info['missing'] = table(sat, long, False)
                renamed = [name(before_v) if n == name(guide) else n for n in long]
                info['shifted_missing'] = table(sat, renamed, True)
            else:
                for key, target in [('arrival', arrival), ('earlier', prior)]:
                    quartet = [tr.a, name(guide), name(target), name(first)]
                    restart = list(map(name, [('H',4,0), guide, target, *interiors, *tail]))
                    works = (key, label) in [('arrival','A'), ('earlier','C')]
                    four = table(sat, quartet, works)
                    # At 4 the later advance has no role in making H5 itself.
                    here = works or (T == 4 and key == 'earlier' and label == 'B')
                    restarted = table(sat, restart, here)
                    info[key] = dict(four=quartet, missing=four, restarted=restart, restart_missing=restarted)
        out['copies'][label] = info
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    tests = [(5, 4)] if args.pilot else product((5, 6), (4, 8, 16))
    results = []
    for core, T in tests:
        record = case(core, T)
        results.append(record)
        print(core, T, {key:[len(v[z]['restart_missing']) for z in ('arrival', 'earlier')]
                        for key,v in record['copies'].items() if key != 'V'})
    if not args.pilot:
        (HERE/'controls.json').write_text(json.dumps(results, indent=2)+'\n')
