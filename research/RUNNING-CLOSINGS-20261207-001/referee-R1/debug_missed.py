"""Debug: why the referee search misses a reader credit (positive control)."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stage import Stage, load_base47, load_tape, L, STUDY
from missed import Book, V
stem, target = sys.argv[1], int(sys.argv[2])
K = int(sys.argv[3]) if len(sys.argv) > 3 else 24
base = load_base47(); acc = load_tape(stem)
cen = json.loads((STUDY / f'census/{stem}.json').read_text())
credited = {r['birth']: r for r in cen['closings']}
r = credited[target]
print('reader', r)
book = Book(base, K)
for j, (knot, fresh) in enumerate(acc, 1):
    if j == target: break
    if fresh:
        z = max(knot); p, q = [v for v in knot if v != z]; book.add_derivation(z, p, q, ('b', j))
    elif j in credited:
        rr = credited[j]; book.add_derivation(rr['free'], *rr['operands'], ('c', j), bonus=rr['depth'])
p, q = r['operands']; s = int(r['word'][-1]); f = r['free']
S = frozenset(zip(r['axes'][:-1], map(int, r['word'][:-1])))
print('sizes', len(book.sup[(p, s)]), len(book.sup[(q, s)]))
for (Sp, lp), (up, d) in book.sup[(p, s)].items():
    if Sp <= S: print('p sup', sorted(Sp), sorted(lp), up, d)
for (Sq, lq), (up, d) in book.sup[(q, s)].items():
    if Sq <= S: print('q sup', sorted(Sq), sorted(lq), up, d)
if len(sys.argv) > 4:
    lit = (int(sys.argv[4]), int(sys.argv[5]))
    items = sorted(book.sup[lit].items(), key=lambda kv: (-kv[1][1], len(kv[0][0])))
    print('bucket', lit, len(items), 'distinct S', len({k[0] for k, _ in items}))
    for (S_, l_), (u_, d_) in items[:60]:
        print(d_, sorted(S_), sorted(l_), sorted(u_))
    for o in (23, 24):
        print('orig', o, [(sorted(S_), sorted(l_)) for (S_, l_) in book.sup[(o, 1)] if len(S_) <= 2][:20])
