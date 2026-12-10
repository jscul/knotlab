"""Find input orders and middle blocks that make a medium balanced; then read stream starts by closure."""
import sys
sys.path.insert(0, '../../MEET-STREAMS-20261210-001')
from medium import Medium
from itertools import combinations, product

def find_balanced(dirs, meets, W=6):
    for orders in product((0, 1), repeat=len(meets)):
        ms = tuple((g, a, b, c) if o == 0 else (g, b, a, c) for (g, a, b, c), o in zip(meets, orders))
        for k in range(0, len(dirs) + 1):
            for dbl in combinations(sorted(dirs), k):
                if Medium(W, dirs=dirs, double=dbl, meets=ms).balanced():
                    return ms, dbl
    return None, None

def starts(M, F, dirs):
    out = {}
    for T in dirs:
        blk = {(k[1], k[2]) for k in F if isinstance(k[0], str) and k[0] == T and len(k) == 3}
        di, dj = dirs[T]
        out[T] = sorted(b for b in blk if (b[0] - di, b[1] - dj) not in blk)
    return out
