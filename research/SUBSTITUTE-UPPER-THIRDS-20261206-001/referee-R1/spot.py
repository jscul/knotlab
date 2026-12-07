"""Claim 1 spot checks: recompute credited receipts of each family with own SAT on literal stages.

For each receipt: the lost words are allowed before the closing birth and absent after it, the
whole measured table is full before and loses exactly that pair after, every named lower knot
and earlier birth (including the substitute's own birth) returns both words when omitted, and a
birth omission does so at a complete original common with the preclosing realization.
Run from the repository root under a memory cap:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/referee-R1/spot.py
"""
import gzip
import json
from itertools import product
from time import perf_counter

import nae
from nae import Stage, stage, lits, common_original

S = nae.STUDY
base47, tape47, base139, tape139 = nae.lowers()
BASE = {47: base47, 139: base139}
SRC = {47: tape47, 139: tape139}


def check(label, n, tape, cb, axes, words, lower_cuts, birth_cuts, age, z, full_table=True):
    t0 = perf_counter()
    base = BASE[n]
    assert tape[age - 1][1] == z and not tape[age - 1][2], 'substitute not at its birth'
    assert age in birth_cuts, 'substitute birth not among the cuts'
    before, after = stage(base, tape[:cb - 1]), stage(base, tape[:cb])
    res = {'label': label, 'n': n, 'age': age, 'third': z, 'closing_birth': cb, 'width': len(axes)}
    with Stage(before) as b, Stage(after) as a:
        res['allowed_before'] = all(b.allowed(axes, w) for w in words)
        res['absent_after'] = all(not a.allowed(axes, w) for w in words)
        if full_table:
            allw = [''.join(p) for p in product('01', repeat=len(axes))]
            res['before_missing'] = [w for w in allw if not b.allowed(axes, w)]
            res['after_missing'] = sorted(w for w in allw if not a.allowed(axes, w))
            res['exact_pair_lost'] = res['before_missing'] == [] and res['after_missing'] == sorted(words)
    cuts = {}
    for i in lower_cuts:
        with Stage(stage(base, tape[:cb], drop_lower=i)) as e:
            cuts[f'lower_{i}'] = all(e.allowed(axes, w) for w in words)
    for j in birth_cuts:
        erased = stage(base, tape[:cb], drop_birth=j)
        with Stage(erased) as e:
            plain = all(e.allowed(axes, w) for w in words)
        common = all(common_original(n, before, lits(axes, w), erased, lits(axes, w)) is not None for w in words)
        cuts[f'birth_{j}'] = {'returns': plain, 'at_common_original': common}
    res['cuts'] = cuts
    sub = cuts[f'birth_{age}']
    res['substitute_omission_returns_both'] = sub['returns'] and sub['at_common_original']
    res['all_cuts_return'] = all(v if isinstance(v, bool) else (v['returns'] and v['at_common_original']) for v in cuts.values())
    res['r_named_old_writes_after_substitute'] = sum(1 for m in tape[age:cb] if not m[2])
    res['seconds'] = round(perf_counter() - t0, 2)
    print(json.dumps({k: v for k, v in res.items() if k not in ('cuts', 'before_missing', 'after_missing')}), flush=True)
    return res


results = []

# ---- four-write family
for f in ['n47_t4_z12_w19_narrow.json.gz', 'n47_t8_z13_w21_narrow.json.gz', 'n47_t10_z15_w3_wide.json.gz',
          'n139_t10_z0_w4_wide.json.gz', 'n139_t22_z1_w57_wide.json.gz']:
    p = S / 'extensions/paid_panel' / f
    if not p.exists():
        print('missing', f)
        continue
    d = nae.read(p)
    assert d['status'] == 'paid'
    tape = nae.tape_of(d['changed_upper'])
    iv = d['raw']['interventions']
    lower = [v[0] for k, v in iv.items() if v[0] is not None]
    births = [v[1] for k, v in iv.items() if v[1] is not None]
    results.append(check('four_write:' + f, d['n'], tape, len(tape), tuple(d['axes']), tuple(d['losses']),
                         lower, births, d['age'], d['z']))

# ---- donor family
cred = nae.read(S / 'donors/credits.json')['rows']
bundles = {}


def receipt(bundle, key):
    if bundle not in bundles:
        bundles[bundle] = {json.loads(l)['file']: json.loads(l)['receipt']
                           for l in gzip.open(S / 'donors' / bundle).read().decode().splitlines()}
    return bundles[bundle][key]


picks = [(47, 4, 5, 'alternate'), (47, 8, None, 'cases'), (139, 4, 0, 'cases'), (139, 4, 65, 'transported'),
         (139, 18, None, 'cases')]
for n, a, z, route in picks:
    rows = [q for q in cred if q['n'] == n and q['age'] == a and q['at_requested_depth'] and (z is None or q['third'] == z)
            and any(x['route'] == route and x['highest_paid_depth'] >= q['requested_depth'] for x in q['routes'])]
    if not rows:
        rows = [q for q in cred if q['n'] == n and q['age'] == a and q['at_requested_depth'] and (z is None or q['third'] == z)]
        route = [x for x in rows[0]['routes'] if x['highest_paid_depth'] >= rows[0]['requested_depth']][0]['route']
    q = rows[0]
    x = [x for x in q['routes'] if x['route'] == route and x['highest_paid_depth'] >= q['requested_depth']][0]
    rd = [r for r in x['readings'] if r['depth'] >= q['requested_depth']][0]
    rec = receipt(x['bundle'], x['receipt_key'])
    tape = nae.tape_of(rec.get('physical_tape') or rec.get('entire_offered_tape') or rec.get('actual_tape'))
    results.append(check(f"donor_{route}:{n}/{a}/{q['third']}", n, tape, rd['closing_birth'], tuple(rd['axes']),
                         tuple(rd['lost_words']), rd['lower_indices_zero_based'], rd['individually_returning_upper_births'],
                         a, q['third']))

# ---- unchanged-suffix family
sig = nae.read(S / 'replay/signed_index.json')['rows']
suf = [r for r in sig if r['state'] == 'causal_paid' and not r['case']['intended']]
want = [(47, 4, 12), (47, 8, 0)] + [tuple(r['case'][k] for k in ('n', 'age', 'third')) for r in suf if r['case']['n'] == 139][:2]
for key in want:
    r = [r for r in suf if (r['case']['n'], r['case']['age'], r['case']['third']) == key][0]
    n, a, z = key
    src = SRC[n]
    tape = src[:a - 1] + ((src[a - 1][0], z, False),) + src[a:]
    e = [e for e in r['end_causal_paid'] if a in e['earlier_birth_cut_ages']][0]
    results.append(check(f'suffix:{n}/{a}/{z}', n, tape, len(tape), tuple(e['axes']), tuple(e['losses']),
                         e['original_cut_indices'], e['earlier_birth_cut_ages'], a, z))

(nae.HERE / 'spot.json').write_text(json.dumps(results, indent=1) + '\n')
print('all pass:', all(r['allowed_before'] and r['absent_after'] and r.get('exact_pair_lost', True) and r['all_cuts_return']
                       for r in results))
