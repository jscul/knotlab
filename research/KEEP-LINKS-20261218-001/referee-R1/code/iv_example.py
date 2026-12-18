"""(iv) one payment after the depth-5 example: A1 = A + (1,1).  Under W, is a linked pair (1,4) legal while the unlinked
pair (1,5) is not, although the renaming 4<->5 fixes the W0 table?  (Incremental count-level engine; D engine for W0
cross-check at the 28-name state.)"""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import SEED, legal, wmask, wset
from reach_growth import pay_count

PATH = [(0, 0), (0, 0), (0, 0), (0, 1), (0, 2), (1, 1)]


def grow(W, path):
    T = np.array([bool(W >> t & 1) for t in range(9)])
    l = (8,)
    for a, b in path:
        T, l = pay_count(T, l, a, b, W)
    return T, l


p = [0, 1, 2, 3, 5, 4, 6]
for Wl in ([0, 1, 3, 5, 7, 8], [0, 2, 4, 6, 7], [0, 1, 3, 5, 7], [1, 2, 4, 6, 8]):
    W = wmask(Wl)
    T, l = grow(W, PATH)
    X = ~T
    lg = legal(X, l)
    T14, l14 = pay_count(T, l, 1, 4, W); T15, _ = pay_count(T, l, 1, 5, W)
    print('W', Wl, 'living', l, '| table fixed by 4<->5:', bool(np.array_equal(np.transpose(X, p), X)),
          '| legal (1,4) linked:', bool(lg[1, 4]), '(1,5) unlinked:', bool(lg[1, 5]), '(2,4):', bool(lg[2, 4]), '(2,5):', bool(lg[2, 5]),
          '| table nonempty after paying (1,4):', bool((~T14).any()), 'after (1,5):', bool((~T15).any()), flush=True)
# cross-check the incremental engine against the D engine at the 28-name state for these rules
st = SEED
for a, b in PATH[:5]:
    st = st.pay(a, b)
M = st.masks()
for Wl in ([0, 1, 3, 5, 7, 8], [0, 2, 4, 6, 7], [0, 1, 3, 5, 7], [1, 2, 4, 6, 8]):
    T, l = grow(wmask(Wl), PATH[:5])
    print('28-name state, W', Wl, 'incremental == D engine:', bool(np.array_equal(T, st.allowed_direct(wmask(Wl), M))))
