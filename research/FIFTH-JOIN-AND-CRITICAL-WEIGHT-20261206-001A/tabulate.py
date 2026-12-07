"""Write the two compact human-readable tables from verified results."""
import gzip,json
from math import isclose
from statistics import median
from analysis import OUT, WEIGHTS, PRIMARY, FINE, ENDS


def number(v):
    return f'{v:,.0f}' if v==int(v) else f'{v:,.1f}'


def fmt(stat):
    if not stat['n']:return '— (0)'
    return f"{stat['median']:.2f} ({stat['n']})"


def slope(row):
    return row['slope']['summary']['median']


def main():
    with gzip.open(OUT/'measurements.json.gz','rt') as f:tabs=json.load(f)
    decisions=json.loads((OUT/'decisions.json').read_text())
    sealed=json.loads((OUT/'discovery_prediction.json').read_text())
    for family in ('primary','fine'):
        for key in ('two','four','free','free_distinct'):
            a=decisions['models'][family][key];b=sealed[family][key]
            assert a['discovery_height_pass']==b['all_discovery_height_pass']
            if a['discovery_nominee'] is None:assert b['nominee'] is None;continue
            assert a['discovery_nominee']==b['nominee']['weight_thousandths']
            r=a['per_weight'][str(a['discovery_nominee'])]
            assert isclose(r['predicted_fourfold_height_ratio'],b['nominee']['validation_fourfold_height_ratio_prediction'])
    lines=['# Fine weights across the two independent cohorts','',
           'Each row has 16 independently seeded tapes in discovery and 16 different tapes in validation. The eleven even thousandths are primary. Odd thousandths are the previously specified refinement. α is the median per-tape slope of log height against log name count. The final two sizes are held out from discovery. Square brackets contain pointwise 97.87% median intervals. The current and historical-peak selvages are separate medians at 16M names.','',
           '| λ | Discovery α, through 250k / 1M / 4M | Validation α, 1M→4M | Validation α, 4M→16M | H at 16M | Current selvage | Historical peak | Closed mean | Closed at four |',
           '| ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |']
    for w in sorted(WEIGHTS):
        d=tabs['discovery'][str(w)]['sizes'];v=tabs['validation'][str(w)]['sizes'];last=v['16000000'];m=last['metrics'];a=last['slope']['summary']
        early=' / '.join(f'{slope(d[str(n)]):.3f}'for n in ENDS[:3])
        lines.append(f"| {w/1000:.3f} | {early} | {slope(v['4000000']):.3f} | {a['median']:.3f} [{a['ci'][0]:.3f}, {a['ci'][1]:.3f}] | {number(m['height']['median'])} | {number(m['selvage']['median'])} | {number(m['peak_selvage']['median'])} | {m['closed_mean']['median']:.4f} | {100*m['closed_four']['median']:.2f}% |")
    lines+=['','## Independent local readings at 16M names','',
            'Each cell gives a median effective power from protected, unsaturated ordinary step balls, then its number of eligible tapes. Grown names are sampled by fixed hash rank. Seed names form a single set. The 4M and discovery readings required by the actual decision rule also remain in the full measurement file.','',
            '| λ | Grown 32→64 | Grown 64→128 | Seed 32→64 | Seed 64→128 |',
            '| ---: | ---: | ---: | ---: | ---: |']
    for w in sorted(WEIGHTS):
        lo=tabs['validation'][str(w)]['sizes']['16000000']['local']
        vals=[fmt(lo[g].get(str(r),{}).get('strict',{'n':0}))for g in ('grown','seed')for r in (32,64)]
        lines.append('| '+f'{w/1000:.3f}'+' | '+' | '.join(vals)+' |')
    (OUT/'grid.md').write_text('\n'.join(lines)+'\n')
    print('all eight preregistered best-weight nominations matched the sealed discovery-only predictions')


if __name__=='__main__':main()
