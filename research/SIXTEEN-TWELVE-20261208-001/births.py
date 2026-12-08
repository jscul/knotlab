"""For every four-name implied knot missing two pairs in the stored kinds samples: its signed class, the knot at which each
missed pair fell, that knot's form, and whether both pairs fell at one knot with all four names present before it (a native
change of the set's reading from 16 words to 12 at one write).

Signed class, by the lesser weights of the two pairs' words: (0, 2) all-equal with one matching (B394's table, e.g. 0000 and
0011); (2, 2) two matchings; (1, 1) one equal pair with one unequal pair. Sources: the kinds study's frozen sample
(implied_knots.json) and the age-versus-layer study's restricted probes (out/*.json), distinct (stage, read, set) once.
The fall of a pair is the least prefix of the stage's knots (lower knots in their stored order, then births) on which its
word has no state; the fall knot is the last knot of that prefix. Every word must fall (asserted). The knot's form: how many
names of the set it holds, and whether each of its other names was already present (old) or born there (fresh).
Controls: the founder fixture (two falls) and the advisor's seven-knot stage (one fall, all names present).
Run from the repository root:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/births.py
"""
from collections import Counter
from pathlib import Path
import glob
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/KINDS-UP-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/READER-GUARD-20261208-001'))
import kinds as K   # noqa: E402
from guard import load   # noqa: E402

FLIP = str.maketrans('01', '10')


def signed(miss):
    reps = sorted({min(w, w.translate(FLIP)) for w in miss})
    return tuple(sorted(min(w.count('1'), 4 - w.count('1')) for w in reps)), reps


def stage_of(name, read):
    """(lower length, knots) for a kinds or age-layer stage name."""
    if name.startswith('l94_'):
        tape = ('research/SPARE-BITS-20261208-001/tapes/' if 'openc05' in name else 'research/MISSING-CELLS-20261208-001/tapes/') + name.replace('.json', '') + '.json'
        V, base, up = load(ROOT / tape)
        b = 400 if 'openc05' in name else 300
        return len(base), base + up[:b]
    hist = name.replace('.json.gz', '')
    if hist.startswith('A_c0.5'):
        path = ROOT / f'research/ONE-LAW-CHANCE-20261208-001/histories/{hist}_b1200.json.gz' if not hist.endswith('b1200') else ROOT / f'research/ONE-LAW-CHANCE-20261208-001/histories/{hist}.json.gz'
    else:
        s = hist.replace('A_c0.9_s', '').replace('A_s', '').replace('_b3000', '')
        path = ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz'
    h = json.loads(gzip.decompress(path.read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    first = next(i for i, k in enumerate(kn) if max(k) >= 100)
    last = next(i for i, k in enumerate(kn) if max(k) >= read)
    return first, kn[:last]


def fall(knots, S, w):
    a, b = 0, len(knots)
    while a < b:
        mid = (a + b) // 2
        st = K.Stage(knots[:mid + 1]); ok = st.sat(dict(zip(S, map(int, w)))); st.close()
        if ok:
            a = mid + 1
        else:
            b = mid
    assert a < len(knots), f'word {w} on {S} never falls'
    return a


def first_seen(knots):
    out = {}
    for i, k in enumerate(knots):
        for v in k:
            out.setdefault(v, i)
    return out


def read_set(knots, nlow, S, missing):
    cls, reps = signed(missing)
    first = first_seen(knots)
    rec = {'signed_class': list(cls), 'pair_words': reps, 'falls': {}}
    for w in reps:
        i = fall(knots, S, w)
        k = knots[i]
        rec['falls'][w] = {'index': i, 'knot': list(k), 'in_lower': i < nlow, 'shares': len(set(k) & set(S)),
                           'others': {str(v): ('old' if first[v] < i else 'fresh') for v in k if v not in S}}
    idx = sorted(f['index'] for f in rec['falls'].values())
    rec['one_knot'] = idx[0] == idx[1]
    rec['names_present_before'] = all(first[v] < idx[1] for v in S)
    rec['youngest_born_at_fall'] = max(first[v] for v in S) == idx[1]
    rec['falls_apart'] = idx[1] - idx[0]
    return rec


def population():
    seen, out = set(), []
    for r in json.loads((ROOT / 'research/KINDS-UP-20261208-001/implied_knots.json').read_text()):
        if r['size'] == 4 and r['pairs'] == 2:
            key = (r['stage'], 300, tuple(r['set']))
            if key not in seen:
                seen.add(key); out.append({'source': 'kinds', 'stage': r['stage'], 'read': 300, 'set': r['set'], 'missing': r['missing']})
    for f in sorted(glob.glob(str(ROOT / 'research/AGE-LAYER-20261208-001/out/*.json'))):
        for r in json.loads(Path(f).read_text())['rows']:
            if r['size'] == 4 and r['pairs'] == 2:
                key = (r['stage'], r['read'], tuple(r['set']))
                if key not in seen:
                    seen.add(key); out.append({'source': 'age-layer', 'stage': r['stage'], 'read': r['read'], 'set': r['set'], 'missing': r['missing']})
    return out


def controls():
    founder = [(0, 2, 4), (0, 3, 4), (1, 2, 4), (1, 3, 4)]
    seven = [(0, 1, 2), (0, 2, 3), (1, 2, 4), (2, 3, 4), (0, 2, 5), (0, 5, 6), (0, 4, 6)]
    out = {}
    for name, kn, S in (('founder', founder, [0, 1, 2, 3]), ('seven {0,1,3,6}', seven, [0, 1, 3, 6]), ('seven {1,3,4,6}', seven, [1, 3, 4, 6])):
        st = K.Stage(kn); miss = st.missing(S); st.close()
        out[name] = read_set(kn, 0, S, miss)
    assert not out['founder']['one_knot'], 'founder control must read as two knots'
    assert out['seven {0,1,3,6}']['one_knot'] and out['seven {0,1,3,6}']['names_present_before'], 'positive control must read as one knot'
    assert out['seven {1,3,4,6}']['one_knot'] and out['seven {1,3,4,6}']['names_present_before']
    return out


def main():
    ctl = controls()
    res, cache = [], {}
    for p in population():
        key = (p['stage'], p['read'])
        if key not in cache:
            cache[key] = stage_of(p['stage'], p['read'])
        nlow, knots = cache[key]
        res.append({**p, 'lower_knots': nlow, **read_set(knots, nlow, p['set'], p['missing'])})
    (HERE / 'births.json').write_text(json.dumps({'controls': ctl, 'sets': res}, indent=1) + '\n')
    print('controls', {k: (v['one_knot'], v['names_present_before']) for k, v in ctl.items()})
    print(len(res), Counter((tuple(r['signed_class']), r['one_knot'], r['names_present_before']) for r in res))


if __name__ == '__main__':
    main()
