"""Referee R1: cells and shares on my independent samples (my numpy draws, seeds 101..116), and the scaffold spot
checks against the study's raw scaffold tapes.  usage: python -B r_analyze_mine.py OUT.json
"""
import sys, os, json, glob, gzip
from statistics import mean, median
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r_analyze import load, tape_cells, pooled, pooled_ext, older_half, slope, LINE, SIZES, EXT
R1 = os.path.join(HERE, '..')
BENCH = os.path.join(R1, '..', 'bench', 'out')


def main():
    out = {}
    for arm in ('FT', 'TF'):
        rows = []
        for p in sorted(glob.glob(os.path.join(R1, 'out', 'tapes_mine', f'{arm}_s*.json*'))):
            d = load(p)
            meas = d['measures']
            c = tape_cells(meas)
            g6 = meas['6400']['groups']
            row = dict(seed=d['seed'], births=d['births'], beta=c['beta'], flat=c['flat'], gclass=c['gclass'],
                       count6400=c['parts']['count6400'], persist=c['parts']['persist'],
                       count25600=c['parts']['count25600'] if '25600' in meas else None,
                       one6400=g6['2']['large'] == 1 and g6['3']['large'] == 1,
                       incr=c['incr'], incr_ext=c.get('incr_ext'), beta_ext=c.get('beta_ext'),
                       u3={n: c['u'][n]['3'] for n in c['u']}, u2={n: c['u'][n]['2'] for n in c['u']},
                       older=older_half(d['rec'], 3200, 6400), T1=d['T1'], fallback=d['fallback'],
                       scratch_ok=all(s['same_partition'] for s in d['scratch']),
                       mean_apart_6400=meas['6400']['mean_apart'])
            rows.append(row)
        A = dict(n=len(rows), flat=sum(r['flat'] for r in rows),
                 count6400=sum(r['count6400'] for r in rows), persist=sum(r['persist'] for r in rows),
                 one6400=sum(r['one6400'] for r in rows),
                 several_with_25600=sum(1 for r in rows if r['count25600'] is not None and r['count6400'] and r['persist'] and r['count25600']),
                 n_25600=sum(1 for r in rows if r['count25600'] is not None),
                 beta_median=median(r['beta'] for r in rows if r['beta'] is not None),
                 pooled=pooled([r['incr'] for r in rows], B=4000, study_protocol=False) if len(rows) >= 8 else None,
                 incr_mean=list(np.mean([r['incr'] for r in rows], axis=0)),
                 mean_apart_6400=mean(r['mean_apart_6400'] for r in rows),
                 older_6400={k: mean(r['older'][k] for r in rows) for k in rows[0]['older']},
                 T1_bad=sum(sum(v for k, v in r['T1'].items() if k.startswith('bad')) for r in rows),
                 scratch_ok=all(r['scratch_ok'] for r in rows), fallback=[r['fallback'] for r in rows],
                 u3_mean={n: mean(r['u3'][n] for r in rows if n in r['u3']) for n in ('1600', '6400')},
                 u2_mean={n: mean(r['u2'][n] for r in rows if n in r['u2']) for n in ('1600', '6400')})
        ext = [r for r in rows if r['incr_ext']]
        if ext:
            A['ext_n'] = len(ext)
            A['beta_ext'] = [r['beta_ext'] for r in ext]
            A['incr_ext_mean'] = list(np.mean([r['incr_ext'] for r in ext], axis=0))
            A['u3_25600'] = [r['u3'].get('25600') for r in ext]
            A['u2_25600'] = [r['u2'].get('25600') for r in ext]
        A['tapes'] = rows
        out[arm] = A
        print(arm, {k: v for k, v in A.items() if k != 'tapes'}, flush=True)
    sc = {}
    names = {'FTcap4_s1': ('FTcap4', 1), 'TFcap4_s2': ('TFcap4', 2), 'FTwitness_s1': ('FTw', 1), 'TFwitness_s2': ('TFw', 2),
             'FTpair_s1': ('FTpair', 1), 'TFpair_s2': ('TFpair', 2)}
    for tag, (lab, seed) in names.items():
        p = os.path.join(R1, 'out', 'tapes_scaf', tag + '.json.gz')
        if not os.path.exists(p):
            continue
        d = load(p)
        st = json.load(gzip.open(os.path.join(BENCH, 'grow', f'{lab}_s{seed}.json.gz'), 'rt'))
        nb = d['births']
        same = all(d['rec'][k] == st['rec'][k][:nb] for k in ('x', 'y', 'd', 'src'))
        mm = all(abs(d['measures'][n]['mean_apart'] - st['measures'][n]['mean_apart']) < 6e-5 and
                 all(d['measures'][n]['groups'][R]['large'] == st['measures'][n]['groups'][R]['large'] for R in ('2', '3'))
                 for n in d['measures'])
        sc[tag] = dict(births=nb, same_tape=same, same_measures=mm, T1_bad=sum(v for k, v in d['T1'].items() if k.startswith('bad')))
        print(tag, sc[tag])
    out['scaffold_spot_checks'] = sc
    json.dump(out, open(sys.argv[1], 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
