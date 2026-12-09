"""Part 1: is a stage attachable in the sense of the walk-law recurrence result (SELF-LAYER-LAW proof, part 2)?

A finite sequence H of writes on an entrance pair (y, z) is attachable when
  (i) every prefix of H is faithful as a stage by itself (`growth.faithful`);
  (ii) no pair of names other than y and z has knots with both y and z written in H;
  (iii) each write pays a pair held at its turn in H, or the entrance pair, and has a fresh third, or an old third reached
        from a name of its pair by a route of partners through names of H already present (y and z included).
For a stage, every entrance pair and every order is searched (depth first, the dead knot sets remembered). The names of the
stage other than y and z must each be born fresh, at most one per write.
Run from the repository root:
  .venv/bin/python -B research/PARITY-ATTACH-20261209-001/attach.py STAGES.json OUT
STAGES.json is a list of {"name": ..., "knots": [[a,b,c], ...]}.
"""
from collections import deque
from itertools import combinations
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402


def incidence_ok(knots, y, z):
    have = set(knots)
    names = sorted({v for k in knots for v in k} - {y, z})
    return not any(tuple(sorted((i, j, y))) in have and tuple(sorted((i, j, z))) in have for i, j in combinations(names, 2))


def routed(prefix, pair, third, present):
    nb = {}
    for k in prefix:
        for v in k:
            nb.setdefault(v, set()).update(u for u in k if u != v)
    start = [v for v in pair if v in present]
    seen = set(start); dq = deque(start)
    while dq:
        v = dq.popleft()
        for w in nb.get(v, ()):
            if w == third:
                return True
            if w not in seen and w in present:
                seen.add(w); dq.append(w)
    return False


def orders(knots, y, z, limit=1):
    knots = [tuple(sorted(k)) for k in knots]
    if not incidence_ok(knots, y, z):
        return []
    found = []; dead = set(); faith = {}

    def ok(prefix):
        key = frozenset(prefix)
        if key not in faith:
            faith[key] = growth.faithful(sorted(prefix))
        return faith[key]

    def dfs(prefix, present, rest):
        if len(found) >= limit:
            return
        if not rest:
            found.append(list(prefix)); return
        key = frozenset(prefix)
        if key in dead:
            return
        before = len(found)
        held = {frozenset(p) for k in prefix for p in combinations(k, 2)} | {frozenset((y, z))}
        for k in sorted(rest):
            new = [v for v in k if v not in present]
            if len(new) > 1:
                continue
            pays = [p for p in combinations(k, 2) if frozenset(p) in held and not (set(p) & set(new))]
            if not pays:
                continue
            if not new and not any(routed(prefix, p, next(v for v in k if v not in p), present) for p in pays):
                continue
            if not ok(prefix + (k,)):
                continue
            dfs(prefix + (k,), present | set(k), rest - {k})
        if len(found) == before:
            dead.add(key)

    dfs((), frozenset((y, z)), frozenset(knots))
    return found


def main():
    stages = json.loads(Path(sys.argv[1]).read_text())
    out = []
    for st in stages:
        kn = [tuple(sorted(k)) for k in st['knots']]
        names = sorted({v for k in kn for v in k})
        rec = {'name': st['name'], 'knots': len(kn), 'names': len(names), 'entrance_pairs': []}
        for y, z in combinations(names, 2):
            inc = incidence_ok(kn, y, z)
            o = orders(kn, y, z) if inc else []
            rec['entrance_pairs'].append({'pair': [y, z], 'incidence_ok': inc, 'attachable': bool(o), 'order': [list(k) for k in o[0]] if o else None})
        rec['attachable_pairs'] = [e['pair'] for e in rec['entrance_pairs'] if e['attachable']]
        out.append(rec)
        print(st['name'], len(kn), 'knots; attachable on', len(rec['attachable_pairs']), 'of', len(rec['entrance_pairs']), 'entrance pairs', rec['attachable_pairs'][:6], flush=True)
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
