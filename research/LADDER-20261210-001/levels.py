"""Levels (the advisor's definitions): every stream is level 1; a stream is level k + 1 when infinitely many starts of
level-k streams rest on it. A start is made by a firing (a meeting at its index whose two inputs are made there) and
rests on the two input streams; a seeded start rests on nothing. Read on windows W: a stream counts as having
'infinitely many' children of a level when their number keeps growing as W doubles (reported per W).
Usage: levels.py DESIGN W1,W2,..."""
import json, sys
from collections import defaultdict
from gridclose import close
from ladder import DESIGNS

def stream_of(F, dirs, T, i, j):
    """the start of the stream of kind T holding (i, j): walk back along T's direction"""
    di, dj = dirs[T]
    while (i - di, j - dj) in F[T]: i, j = i - di, j - dj
    return (T, i, j)

def read(name, W):
    d = DESIGNS[name]; dirs = d['dirs']
    F = close(dirs, d['meets'], d['seeds'], W)
    seeds = {tuple(s) for s in d['seeds']}
    children = defaultdict(set)          # stream -> set of child stream starts resting on it
    for g, a, b, c in d['meets']:
        for (i, j) in F[c]:
            di, dj = dirs[c]
            if (i - di, j - dj) in F[c] or (c, i, j) in seeds: continue          # not a start, or seeded
            if (i, j) in F[a] and (i, j) in F[b]:
                child = (c, i, j)
                children[stream_of(F, dirs, a, i, j)].add(child)
                children[stream_of(F, dirs, b, i, j)].add(child)
    return children

if __name__ == '__main__':
    name = sys.argv[1]; Ws = [int(x) for x in sys.argv[2].split(',')]
    out = {}
    for W in Ws:
        ch = read(name, W)
        n_children = {str(s): len(c) for s, c in ch.items()}
        out[W] = ch
        print(W, 'streams with children', len(ch))
    # level-2 candidates: streams whose child count grows with W (compare the last two windows)
    a, b = out[Ws[-2]], out[Ws[-1]]
    lvl2 = {s for s in b if len(b[s]) > len(a.get(s, ())) }
    # level 3: streams with a growing number of level-2 children
    lvl3a = {s: len([c for c in a.get(s, ()) if c in lvl2]) for s in b}
    lvl3 = {s for s in b if len([c for c in b[s] if c in lvl2]) > lvl3a.get(s, 0)}
    summary = {'design': name, 'W': Ws, 'level2_by_kind': {}, 'level3': sorted(map(str, lvl3))}
    for s in lvl2: summary['level2_by_kind'][s[0]] = summary['level2_by_kind'].get(s[0], 0) + 1
    print(json.dumps(summary))
