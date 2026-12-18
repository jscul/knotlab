"""MEMORY-LIFETIME-20261218-001, added after the freeze (a deviation, recorded): the urn's step draw by
draw.  For every descendant draw of every main run, rebuilt from the draw log (the new six of draw t
is named from birth k0 + t - 1): which starting part the pair lay in, and the share of each starting
part just before.  Tests that a draw lands in a starting part with chance equal to its share among the
descendant names (the step of the literature's Polya urn).  Writes out/urncheck.json."""
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as C  # noqa: E402

w0, s = C.world_S()
res = {}
for b, pair in ((1, (490, 514)), (2, (490, 538))):
    wb = w0.pay(*pair)
    start = {}
    sizes = []
    for i, f in enumerate(wb.factors):
        names = list(wb.menus()[i][0])
        if names[0] in wb.lineage and wb.lineage[names[0]] in C.ISS:
            for x in names:
                start[x] = len(sizes)
            sizes.append(len(names))
    j = max(range(len(sizes)), key=lambda i: sizes[i])
    k0 = wb.k
    zsum = vsum = 0.0
    early = [0.0, 0.0, 0]
    bins = {}
    runs = []
    for seed in range(1, 17):
        d = json.loads((HERE / 'out' / ('cont_b%d_s%d.json' % (b, seed))).read_text())
        st = dict(start)
        sz = list(sizes)
        nd = 0
        rz = rv = 0.0
        for r in d['draws']:
            x, y = r['pair']
            z0 = C.first_name(k0 + r['t'] - 1)
            if not r['descendants']:
                continue
            assert x in st and y in st and st[x] == st[y]
            p = sz[j] / sum(sz)
            hit = st[x] == j
            rz += hit - p
            rv += p * (1 - p)
            if nd < 30:
                early[0] += hit - p
                early[1] += p * (1 - p)
                early[2] += 1
            bkey = min(int(p * 20), 19) / 20
            bins.setdefault(bkey, [0, 0, 0.0, 0.0])
            bins[bkey][0] += hit
            bins[bkey][1] += 1
            bins[bkey][2] += p
            bins[bkey][3] += p * (1 - p)
            part = st[x]
            for v in (x, y):
                del st[v]
            for z in range(z0, z0 + 6):
                st[z] = part
            sz[part] += 4
            nd += 1
        runs.append(dict(seed=seed, z=round(rz / rv ** 0.5, 2), final_share=round(sz[j] / sum(sz), 4), descendant_draws=nd))
        zsum += rz
        vsum += rv
    res['branch %d' % b] = dict(starting_parts=sizes, largest=sizes[j], z_all=round(zsum / vsum ** 0.5, 2),
                                z_first_30_descendant_draws=round(early[0] / early[1] ** 0.5, 2), runs=runs,
                                by_share=[dict(share_from=k, share_to=round(k + 0.05, 2), draws=v[1], hit_rate=round(v[0] / v[1], 4),
                                               mean_share=round(v[2] / v[1], 4), z=round((v[0] - v[2]) / v[3] ** 0.5, 2))
                                          for k, v in sorted(bins.items()) if v[1] >= 20],
                                final_share_sd=round((sum((r['final_share'] - sum(q['final_share'] for q in runs) / 16) ** 2 for r in runs) / 15) ** 0.5, 4))
    print(b, {k: v for k, v in res['branch %d' % b].items() if k != 'runs'})
(HERE / 'out' / 'urncheck.json').write_text(json.dumps(res, indent=1))
