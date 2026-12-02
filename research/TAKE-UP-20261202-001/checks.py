"""checks.py: checks the advisor asked for before the claims were frozen.  TAKE-UP-20261202-001.

  t5     Theorem 5's extension: the nine middle readings of S_2 take exactly the allowed states of T7 (all 512 words).
  born   the born-law reading: in a history of the laying rule, for how many born laws j does the born set without j
         let the top be all equal?  (The states of the born set are the stage's; see proof.md, Theorem 1.)
  eight  is every implied knot of the recorded histories explained by eight-law sets alone (a set with seven held
         implies the eighth, repeated until nothing changes), and does each implied knot share a distinction with the
         birth that implied it?
  starts the robust sets against the starts and the backward searches: how many laws of the largest 1-robust set of S_3
         and 2-robust set of S_4 the copy of the stage one height lower holds (Lemma 4 needs at most |C| - k - 2), and
         whether every dead end of the second form's backward search at height 4 contains the 2-robust set.
Usage: checks.py t5 | born | eight | starts"""
import sys, json, itertools, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import tower, peel1
sys.argv = _argv


def majority_solver(laws, n):
    """SAT variables 1..n distinctions; block majorities layer by layer; a selector per law"""
    nxt = [n + 1]; cl = []
    def new():
        nxt[0] += 1; return nxt[0] - 1
    def maj(a, b, c):
        o = new()
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
        return o
    level = [x + 1 for x in range(n)]; layers = [level]
    while len(level) > 3:
        level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
        layers.append(level)
    sel = [new() for _ in laws]
    for s_, l in zip(sel, laws):
        cl.append([-s_] + [x + 1 for x in l]); cl.append([-s_] + [-(x + 1) for x in l])
    return Solver(name='g4', bootstrap_with=cl), layers, sel


def t5():
    laws, n = tower.stage(2)
    s, layers, sel = majority_solver(laws, n)
    mid = layers[1]
    words = {w for w in itertools.product((0, 1), repeat=9) if s.solve(assumptions=sel + [m if b else -m for m, b in zip(mid, w)])}
    t7 = {w for w in itertools.product((0, 1), repeat=9) if all(len({w[a], w[b], w[c]}) == 2 for a, b, c in tower.T7)}
    return {'middle words of S_2': len(words), 'allowed states of T7': len(t7), 'equal': words == t7}


def born_needed(h, born):
    laws, n = tower.stage(h)
    s, layers, sel = majority_solver(laws, n)
    top = layers[-1]
    act_all = [sel[i] for i in born]
    bound = not (s.solve(assumptions=act_all + [-t for t in top]) or s.solve(assumptions=act_all + list(top)))
    need = 0
    for j in born:
        act = [sel[i] for i in born if i != j]
        need += bool(s.solve(assumptions=act + [-t for t in top]) or s.solve(assumptions=act + list(top)))
    return {'born laws': len(born), 'top bound by the born laws': bound, 'born laws needed at the top': need}


def born():
    out = {}
    for name, h, f in [('height 2, breadth-first, from one knot', 2, 'reach_h2_take_knot_bfs_0.json'),
                       ('height 3, breadth-first, from one knot', 3, 'reach_h3_take_knot_bfs_0.json'),
                       ('height 3, at most one per birth, from one knot', 3, 'peel1_h3_knot_0.json')]:
        d = json.load(open(HERE / 'out' / f))
        start = d.get('start set', [0])
        b = list(start) + [j for j, _ in d['events']]
        out[name] = born_needed(h, b)
    return out


def eight():
    out = {}
    for name, h, f in [('height 3, breadth-first, from one knot', 3, 'reach_h3_take_knot_bfs_0.json'),
                       ('height 3, breadth-first, from the copy', 3, 'reach_h3_take_below_bfs_0.json'),
                       ('height 3, at most one per birth, from one knot', 3, 'peel1_h3_knot_0.json'),
                       ('height 4, breadth-first, from one knot', 4, 'reach_h4_take_knot_bfs_0.json')]:
        d = json.load(open(HERE / 'out' / f))
        laws, n = tower.stage(h)
        E = peel1.eight_sets(h)
        by = {}
        for e in E:
            for x in e:
                by.setdefault(x, []).append(e)
        held = set(d.get('start set', [0]))
        agree = 0; births = 0; implied = 0; share = 0; share_pair = 0
        for j, f in d['events']:
            births += 1
            held.add(j)
            new = set()
            changed = True
            cur = set(held)
            while changed:
                changed = False
                for e in E:
                    miss = [x for x in e if x not in cur]
                    if len(miss) == 1:
                        cur.add(miss[0]); new.add(miss[0]); changed = True
            agree += new == set(f)
            for t in f:
                implied += 1
                c = len(set(laws[t]) & set(laws[j]))
                share += c >= 1; share_pair += c >= 2
            held |= set(f)
        out[name] = {'births': births, 'births whose implied knots equal the eight-law-set closure': agree,
                     'implied knots': implied, 'sharing a distinction with the birth': share,
                     'sharing a pair with the birth': share_pair}
    return out


def starts():
    import glob
    out = {}
    for h, k in ((3, 0), (4, 1)):
        C = set(json.load(open(HERE / f'out/robust_h{h}_k{k}.json'))['set'])
        copy = {i for i in range(7 ** h) if i % 7 == 0}
        out[f'height {h}, largest {k + 1}-robust set'] = {'laws': len(C), 'held by the copy one height lower': len(C & copy),
                                                          'Lemma 4 allows at most': len(C) - k - 2}
    C = set(json.load(open(HERE / 'out/robust_h4_k1.json'))['set'])
    ends = []
    for f in sorted(glob.glob(str(HERE / 'out/peel1_h4_*.json'))):
        d = json.load(open(f))
        if d.get('left set'):
            ends.append({'file': Path(f).name, 'left': len(d['left set']), 'contains the 2-robust set': C <= set(d['left set'])})
    out['height-4 dead ends with the set stored'] = ends
    return out


if __name__ == '__main__':
    cmd = sys.argv[1]
    t0 = time.time()
    res = {'t5': t5, 'born': born, 'eight': eight, 'starts': starts}[cmd]()
    res['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(res, indent=1))
    json.dump(res, open(HERE / f'out/check_{cmd}.json', 'w'), indent=1)
