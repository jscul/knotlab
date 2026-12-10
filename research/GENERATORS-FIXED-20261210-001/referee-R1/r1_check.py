"""R1: part readings one layer up on three-part draws and on density sets (own code)."""
import json, sys, random, collections
from itertools import product
import numpy as np
from g3lib import enumerate_states
BASE = '/home/jscul/p-vs-np-contact-first/research/FAMILY-SHAPE-20261210-001/runs/files/'
GF = '/home/jscul/p-vs-np-contact-first/research/GENERATORS-FIXED-20261210-001/'

def readings(K, n, parts):
    S = enumerate_states(K, n)
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.int8)
    sums = np.stack([bits[:, P].sum(1) for P in parts], 1); sizes = np.array([len(P) for P in parts])
    maj = np.where(2 * sums > sizes, 1, np.where(2 * sums < sizes, 0, -1)); ok = (maj >= 0).all(1)
    mw = collections.Counter(tuple(r) for r in maj[ok])
    uni = ((sums == 0) | (sums == sizes)).all(1)
    uw = {tuple((sums[i] > 0).astype(int)) for i in np.flatnonzero(uni)}
    pw = {tuple(r) for r in (sums % 2)}
    return {'states': int(len(S)), 'majority_words': len(mw), 'majority_mono_share': (mw[(0,0,0)] + mw[(1,1,1)]) / max(1, ok.sum()),
            'majority_ties': int((~ok).sum()), 'unanimity_words': len(uw), 'unanimity_is_six_mixed': uw == {w for w in product((0,1), repeat=3) if len(set(w)) > 1},
            'parity_words': len(pw)}

if __name__ == '__main__':
    out = {'draws': [], 'density': []}
    for tag in ['21_4', '21_5', '21_8', '27_4', '27_5', '27_6']:
        d = json.load(open(BASE + f'draw_{tag}.json')); sp = json.load(open(BASE + f'split_{tag}.json'))['splits']; n = d['n']
        src = GF + ('pilot/' if tag.startswith('21') else 'runs/') + f'top_{tag}.jsonl'
        theirs = [json.loads(l) for l in open(src)]
        k = 0
        for j, K in enumerate(d['stages']):
            if sp[j]['missing_knots'] != 0: continue
            part = sp[j]['split']; parts = [[v for v in range(n) if part[v] == c] for c in range(3)]
            r = readings(K, n, parts); r.update({'tag': tag, 'member': j})
            th = theirs[k] if k < len(theirs) else None; k += 1
            r['theirs_states'] = th['states'] if th else None; r['theirs_majority_words'] = th['majority_words'] if th else None
            r['theirs_parity_words'] = len(th['parity_words']) if th else None
            r['theirs_majority_one_colour_share'] = th['majority_one_colour_share'] if th else None
            out['draws'].append(r)
    # density: recompute a sample with the authors' sampling rule
    for sizes, counts, fn in [((7,7,7), (29,58,87), 'density_777.jsonl'), ((9,9,9), (50,100,150), 'density_999.jsonl')]:
        n = sum(sizes); parts = []; o = 0
        for s in sizes: parts.append(list(range(o, o + s))); o += s
        cross = [tuple(sorted(t)) for t in product(*parts)]
        theirs = {(r['knots'], r['seed']): r for r in map(json.loads, open(GF + 'runs/' + fn))}
        for m in counts:
            for sd in range(0, 10, 3):
                K = random.Random(1000 * m + sd).sample(cross, m)
                r = readings(K, n, parts); th = theirs.get((m, sd))
                r.update({'sizes': sizes, 'knots': m, 'seed': sd, 'theirs': {k: th[k] for k in ('states', 'majority_words', 'unanimity_words', 'parity_words')} if th else None})
                out['density'].append(r)
    json.dump(out, open('r1_check.json', 'w'), indent=1)
    agree = sum(1 for r in out['draws'] if r['states'] == r['theirs_states'] and r['majority_words'] == r['theirs_majority_words'])
    print('draws', len(out['draws']), 'agree with theirs (states, majority words)', agree)
    print('majority six-mixed', sum(1 for r in out['draws'] if r['majority_words'] == 6 and r['majority_mono_share'] == 0),
          'unanimity six-mixed', sum(r['unanimity_is_six_mixed'] for r in out['draws']), 'parity all eight', sum(r['parity_words'] == 8 for r in out['draws']))
    print('max mono share', max(r['majority_mono_share'] for r in out['draws']))
    for r in out['density']: print(r['sizes'], r['knots'], r['seed'], r['states'], r['majority_words'], round(r['majority_mono_share'], 4), r['unanimity_words'], r['parity_words'], '| theirs', r['theirs'])
