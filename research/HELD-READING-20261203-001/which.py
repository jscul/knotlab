"""which.py: which readings of the strict tower can be held, at every layer.  HELD-READING-20261203-001.

For P6^h and S6^h, h = 1, 2, 3, and every reading of every layer above the distinctions (layer 1 up to the top): hold it
alone by gadgets (with the readings beneath it), every birth through the gate, and record the first refused birth.
Then hold every A and B reading of every layer at once (the whole held-reading structure of the two groups), read the
gate on every prefix, and grow the next layer (P6^(h+1) with all of it on the copy under the first law).  Under the
swapped gate (`held.signed_gate`) the same for C readings.
Prediction (hand argument, `held.py` and TOWER-AMONG's Lemma T): A and B readings can be held at every layer; no C
reading can be held under the registered gate, by any arrangement, because two members of a C block share a cube.
Usage: which.py OUT.json"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held as hd
import among as am


def run_pattern(name, h):
    T = hd.PAT[name]
    laws, n = am.stage(h, T)
    out = {'pattern': name, 'h': h, 'readings': {}}
    for layer in range(1, h + 1):
        nr = n // 3 ** layer
        for i in range(nr):
            H = hd.Holder(n, n)
            births = H.hold(layer, i)
            ref = hd.prefixes_pass(list(laws), births)
            g = 'ABC'[hd.group_of(i, nr)]
            key = 'layer %d, reading %d (%s)' % (layer, i, g)
            d = {'births': len(births), 'first refused birth (registered)': ref}
            if ref is not None:
                d['refused because'] = am.why_refused(list(laws) + births[:ref])
                d['first refused birth (signed gate)'] = hd.prefixes_pass(list(laws), births, hd.signed_gate)
            out['readings'][key] = d
    # every A and B reading of every layer at once
    H = hd.Holder(n, 10 ** 6)
    births = []
    for layer in range(1, h + 1):
        nr = n // 3 ** layer
        for i in range(nr):
            if hd.group_of(i, nr) < 2:
                births += H.hold(layer, i)
    # rename the new distinctions compactly after n
    names = {}
    def nm(x):
        return x if x < n else names.setdefault(x, n + len(names))
    births = [tuple(sorted(nm(x) for x in t)) for t in births]
    out['all A and B readings'] = {'births': len(births), 'held distinctions': len(names),
                                   'first refused birth': hd.prefixes_pass(list(laws), births)}
    if out['all A and B readings']['first refused birth'] is None and h <= 2:
        laws_up, n_up, cps = am.copies(h, T); emb = am.embed(h, T)
        m = lambda x: emb[x] if x < n else x - n + n_up
        S = list(laws_up) + [tuple(sorted(m(x) for x in t)) for t in births]
        out['all A and B readings']['next layer grown (whole stage through the gate)'] = am.faithful(S)
    return out


if __name__ == '__main__':
    res = []
    for name in ('P6', 'S6'):
        for h in (1, 2, 3):
            t0 = time.time()
            r = run_pattern(name, h); r['seconds'] = round(time.time() - t0, 1)
            res.append(r)
            summ = {}
            for k, d in r['readings'].items():
                key = (k.split(',')[0], k[-2], d['first refused birth (registered)'] is None)
                summ[str(key)] = summ.get(str(key), 0) + 1
            print(name, h, summ, r['all A and B readings'], r['seconds'], flush=True)
    json.dump(res, open(HERE / sys.argv[1], 'w'), indent=1)
