import json, glob, math, statistics as st
for arm in ('FTpair', 'TFpair'):
    rows = []
    slopes = []
    for f in sorted(glob.glob(f'out/flow/{arm}_s*.json'), key=lambda p: int(p.split('_s')[-1][:-5])):
        d = json.load(open(f)); r = {x['n']: x for x in d['res']}
        if 25600 not in r: continue
        rows.append([round(r[n]['Cstar'], 2) for n in (400, 1600, 6400, 25600)])
        xs = [math.log(n) for n in (400, 1600, 6400, 25600)]; ys = [math.log(r[n]['Cstar']) for n in (400, 1600, 6400, 25600)]
        mx, my = sum(xs)/4, sum(ys)/4
        slopes.append(sum((a-mx)*(b-my) for a, b in zip(xs, ys)) / sum((a-mx)**2 for a in xs))
    if not rows: continue
    print(arm, 'tapes', len(rows))
    for i, n in enumerate((400, 1600, 6400, 25600)):
        col = [r[i] for r in rows]
        print(f'  n={n}: C* median {st.median(col):.2f} [{min(col):.2f}, {max(col):.2f}]  T* median {st.median([json.load(open(f))["res"][i]["Tstar"] for f in sorted(glob.glob(f"out/flow/{arm}_s*.json")) if len(json.load(open(f))["res"])==4]):.0f}')
    m = st.mean(slopes); se = st.stdev(slopes) / math.sqrt(len(slopes)) if len(slopes) > 1 else float('nan')
    print(f'  exponent of C* (per-tape least squares, 400 on): mean {m:.3f} [{m-2*se:.3f}, {m+2*se:.3f}]; per tape {[round(s,3) for s in slopes]}')
    print('  rows', rows)
