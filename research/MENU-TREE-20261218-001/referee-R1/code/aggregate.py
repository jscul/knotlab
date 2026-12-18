import json, glob, os, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
def load(pat):
    res = []
    for f in sorted(glob.glob(os.path.join(OUT, pat))):
        try:
            res.append((os.path.basename(f), json.load(open(f))))
        except Exception as e:
            res.append((os.path.basename(f), None))
    return res
def summ(rows, key='tally', rk='rounds_to_contradiction'):
    tot = {}; rounds = {}; mism = []
    for name, d in rows:
        if d is None:
            print('  unfinished/failed:', name); continue
        for k, v in d[key].items():
            if isinstance(v, (int, float)) and k not in ('seconds', 'maxrss_MB', 'stopped_at', 'forced_max', 'sat_rounds_max', 'levels_checked', 'prefixes'):
                tot[k] = tot.get(k, 0) + v
        for k, v in d.get(rk, d.get('rounds', {})).items():
            rounds[k] = rounds.get(k, 0) + v
        mism += d.get('mismatches', [])
    return tot, rounds, mism
for label, pat in [('census6', 'census6_*.json'), ('reps', 'rep_*.json'), ('full keep', 'full_*_keep.json'),
                   ('full biased', 'full_*_[kbs]*.json'), ('deep', 'deep_*.json'), ('relay', 'relay_*.json')]:
    rows = load(pat)
    if not rows: continue
    tot, rounds, mism = summ(rows)
    print(label, len(rows), 'files'); print('  ', tot); print('   rounds', rounds, 'mismatches', len(mism), mism[:2])
