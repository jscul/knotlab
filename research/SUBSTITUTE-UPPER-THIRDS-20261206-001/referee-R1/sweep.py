"""Claim 1 full sweep: every credited route of the three families recomputed with own SAT.
Run from the repository root under a memory cap:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/referee-R1/sweep.py
"""
import gzip
import json
from collections import Counter
from time import perf_counter

import nae
from checks import check, SRC

S = nae.STUDY
t0 = perf_counter()
rows = []
fails = []


def run(label, *a, **k):
    try:
        r = check(label, *a, **k)
    except AssertionError as e:
        r = {'label': label, 'error': str(e)}
    ok = 'error' not in r and r['allowed_before'] and r['absent_after'] and r.get('exact_pair_lost', True) and r['all_cuts_return']
    r['ok'] = ok
    if not ok:
        fails.append(r)
    rows.append({k: v for k, v in r.items() if k not in ('cuts', 'before_missing', 'after_missing')})


ledger = [json.loads(s) for s in (S / 'extensions/paid_panel/ledger.jsonl').read_text().splitlines() if s.strip()]
for r in ledger:
    if r['status'] != 'paid' or 'receipt' not in r:
        continue
    d = nae.read(S / 'extensions/paid_panel' / r['receipt'])
    tape = nae.tape_of(d['changed_upper'])
    iv = d['raw']['interventions']
    run('four:' + r['receipt'], d['n'], tape, len(tape), tuple(d['axes']), tuple(d['losses']),
        [v[0] for v in iv.values() if v[0] is not None], [v[1] for v in iv.values() if v[1] is not None], d['age'], d['z'])
print('four done', len(rows), round(perf_counter() - t0, 1), flush=True)

cred = nae.read(S / 'donors/credits.json')['rows']
bundles = {}
for q in cred:
    if not q['at_requested_depth']:
        continue
    for x in q['routes']:
        if x['highest_paid_depth'] < q['requested_depth']:
            continue
        b = x['bundle']
        if b not in bundles:
            bundles[b] = {json.loads(l)['file']: json.loads(l)['receipt'] for l in gzip.open(S / 'donors' / b).read().decode().splitlines()}
        rec = bundles[b][x['receipt_key']]
        tape = nae.tape_of(rec.get('physical_tape') or rec.get('entire_offered_tape') or rec.get('actual_tape'))
        for rd in x['readings']:
            if rd['depth'] < q['requested_depth']:
                continue
            run(f"donor_{x['route']}:{q['n']}/{q['age']}/{q['third']}@{rd['closing_birth']}", q['n'], tape, rd['closing_birth'],
                tuple(rd['axes']), tuple(rd['lost_words']), rd['lower_indices_zero_based'],
                rd['individually_returning_upper_births'], q['age'], q['third'])
print('donor done', len(rows), round(perf_counter() - t0, 1), flush=True)

sig = nae.read(S / 'replay/signed_index.json')['rows']
for r in sig:
    if r['state'] != 'causal_paid' or r['case']['intended']:
        continue
    n, a, z = (r['case'][k] for k in ('n', 'age', 'third'))
    src = SRC[n]
    tape = src[:a - 1] + ((src[a - 1][0], z, False),) + src[a:]
    seen = set()
    for e in r['end_causal_paid']:
        key = (tuple(e['axes']), tuple(e['losses']), tuple(e['original_cut_indices']), tuple(e['earlier_birth_cut_ages']))
        if key in seen or a not in e['earlier_birth_cut_ages']:
            continue
        seen.add(key)
        run(f'suffix:{n}/{a}/{z}', n, tape, len(tape), *key[:2], list(key[2]), list(key[3]), a, z)
print('suffix done', len(rows), round(perf_counter() - t0, 1), flush=True)

summary = {'checked_routes': len(rows), 'failures': len(fails),
           'by_family': Counter(r['label'].split(':')[0] for r in rows),
           'distinct_substitutes': len({(r.get('n'), r.get('age'), r.get('third')) for r in rows}),
           'r_by_family': {f: Counter(r['r_named_old_writes_after_substitute'] for r in rows if r['label'].startswith(f) and 'r_named_old_writes_after_substitute' in r)
                           for f in ('four', 'donor', 'suffix')},
           'r1_routes': sorted({(r['n'], r['age'], r['third'], r['label'].split(':')[0]) for r in rows if r.get('r_named_old_writes_after_substitute') == 1}),
           'seconds': round(perf_counter() - t0, 1)}
(nae.HERE / 'sweep.json').write_text(json.dumps({'summary': summary, 'failures': fails, 'rows': rows}, indent=1, default=str) + '\n')
print(json.dumps(summary, default=str))
