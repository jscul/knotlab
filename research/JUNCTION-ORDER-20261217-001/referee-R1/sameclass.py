"""Six of the seven 20-name block-of-four states share one missing table up to renaming: full-word check of every
member against (1,2),(3,4),(9,15), the ring pairing's image, and witness-count histograms (any bijection of words)."""
import json
from rlaw import System
from rename import table_maps, full_check, hist_counts, block4, ring_pairing, show
from survey import DRAWS
ref = [(1, 2), (3, 4), (9, 15)]
Sr = System(ref); cr = Sr.counts(); hr = hist_counts(Sr, cr); rr = ring_pairing(Sr, block4(Sr))
for pairs in [[(1, 2), (9, 10), (3, 15)], [(1, 2), (3, 9), (4, 15)], [(1, 2), (3, 9), (10, 15)], DRAWS[2], DRAWS[3],
              [(1, 2), (3, 9), (4, 10)]]:
    S = System(pairs); c = S.counts()
    tm = table_maps(Sr, cr, S, c)
    fc = [full_check(Sr, S, s) for s in tm]
    rp = ring_pairing(S, block4(S))
    img = sorted({show(frozenset(frozenset(s[v] for v in part) for part in rr)) for s in tm})
    print(json.dumps(dict(state=pairs, same_missing_table_as_ref=bool(tm) and all(fc), maps=len(tm),
                          image_of_ref_ring_pairing=img, own_ring_pairing=show(rp),
                          witness_histogram_equal_to_ref=hist_counts(S, c) == hr)))
