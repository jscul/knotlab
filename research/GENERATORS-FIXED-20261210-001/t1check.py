from chain2 import analyse, build
from chainL import made_from
T1x = [(1, 4, 5), (2, 3, 5), (0, 3, 4)]
for L in range(3, 8):
    K = build([], T1x, 3, L); n = 3 * L
    r = analyse(K, n, 3, first_blocks=L)   # every unwritten triple of the chain as a candidate
    # does the last block's triple make the first block's? (the reverse direction)
    oo, made, ns = made_from(K, n, 3, (n - 3, n - 2, n - 1))
    back = sorted({min(u) // 3 for u in made})
    print(L, 'faithful', r['faithful'], 'states', r['states'], 'order-only additions', r['order_only'], 'of', r['cands'],
          'farthest', r['far'], '| last block triple order-only', oo, 'made', len(made), 'blocks reached', back)
