"""For every stage the exact search found: can the pair rule grow it, and what does the whole stage force? (Attachability of
the fewest-knot ordered stages is `attach_least.py`.)

- Pair-rule order (`PARITY-STAGE-20261208-001/orders.py`): the knots in an order from one start knot, each later knot holding
  a pair already held, its third old or fresh, every prefix passing the archived gate (cadence one).
- The forced space of the whole stage: the exclusive-ors constant on every state, by brute force (the global flip aside).
- Whether the knots are joined by shared pairs (a knot sharing no pair with the rest leaves no pair-rule order), and whether
  the stage is deletion-minimal (no single knot can go with the stage still faithful and of the class; read only in cells
  of at most 500 stages).
Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/check.py CELL.jsonl OUT.json [--part I/K]
(--part I/K checks the stages whose index is I modulo K.)
"""
from pathlib import Path
import json
import signal
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'research/PARITY-STAGE-20261208-001'))
import kind_sat as KS   # noqa: E402
from orders import grown_orders   # noqa: E402


class Timeout(Exception):
    pass


def alarm(_s, _f):
    raise Timeout


def with_cap(seconds, f, *a, **k):
    signal.signal(signal.SIGALRM, alarm); signal.alarm(seconds)
    try:
        return f(*a, **k), False
    except Timeout:
        return None, True
    finally:
        signal.alarm(0)


def forced_dim(n, knots):
    """Dimension of the space of exclusive-ors constant on every state (the all-names flip vector counted when constant)."""
    sol = KS.solutions(n, knots).astype(np.int64)
    rows = sol[1:] ^ sol[0]
    basis = []
    for r in {int(''.join(map(str, x)), 2) for x in rows}:
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
    return n - len(basis)


def pair_joined(kn):
    held = {}
    for i, k in enumerate(kn):
        for p in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2])):
            held.setdefault(p, []).append(i)
    seen = {0}; todo = [0]
    while todo:
        i = todo.pop(); k = kn[i]
        for p in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2])):
            for j in held[p]:
                if j not in seen:
                    seen.add(j); todo.append(j)
    return len(seen) == len(kn)


def deletion_minimal(n, kn, cls):
    want = sorted(KS.allowed_words(cls))
    for i in range(len(kn)):
        rest = kn[:i] + kn[i + 1:]
        if KS.faithful_brute(n, rest) and KS.projection(KS.solutions(n, rest), KS.S) == want:
            return False
    return True


def main():
    i_part, k_part = (int(x) for x in (sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == '--part' else '0/1').split('/'))
    out = []
    for line in Path(sys.argv[1]).read_text().splitlines():
        cell = json.loads(line)
        for i, st in enumerate(cell['stages']):
            if i % k_part != i_part:
                continue
            kn = [tuple(k) for k in st['knots']]
            names = sorted({v for k in kn for v in k})
            o, cut = with_cap(300, grown_orders, kn, limit=1)
            out.append({'class': cell['class'], 'n': cell['n'], 'stage': i, 'knots': len(kn), 'names': len(names),
                        'class_ok': st['class_ok'], 'brute_faithful': st['brute_faithful'],
                        'pair_rule_order': o[0] if o else None, 'order_search_cut': cut,
                        'forced_dim': forced_dim(cell['n'], kn), 'pair_joined': pair_joined(kn),
                        'deletion_minimal': deletion_minimal(cell['n'], kn, cell['class']) if cell['stage_count'] <= 500 else None,
                        'stage_knots': [list(k) for k in kn]})
    Path(sys.argv[2]).write_text(json.dumps(out) + '\n')
    print(cell['class'], cell['n'], i_part, len(out), sum(r['pair_rule_order'] is not None for r in out), flush=True)


if __name__ == '__main__':
    main()
