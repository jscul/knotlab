"""Claim 1: recount the substitution census from the raw ledgers (own code, no author modules).

Inputs (read only): the menu, extensions/paid_panel/ledger.jsonl and receipts, donors/credits.json
and receipt bundles, replay/signed_index.json, closing/two-cause-*.json.gz, the two 145
earlier readings, closing/terminal.json, closing/139-20-*.json.gz, renewed/cases.json.gz.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/referee-R1/census.py
"""
import gzip
import hashlib
import json
from collections import Counter, defaultdict

import nae

S = nae.STUDY
MENU = nae.ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json'
REQ = {47: 2, 139: 3}
out = {}

menu = nae.read(MENU)['rows']
out['menu_sha256'] = hashlib.sha256(MENU.read_bytes()).hexdigest()
legal = {}
for r in menu:
    n, a = r['lower_names'], r['age']
    zs = r['other_legal_old_thirds']
    assert len(zs) == r['L'] == len(set(zs)) and r['intended_old_third'] not in zs
    legal[(n, a)] = zs
keys = [(n, a, z) for (n, a), zs in legal.items() for z in zs]
assert len(keys) == len(set(keys))
out['legal_per_size'] = {n: sum(len(zs) for (m, a), zs in legal.items() if m == n) for n in (47, 139)}
out['upper_born_legal_per_birth'] = {f'{n}/{a}': sum(z >= n for z in zs) for (n, a), zs in legal.items()}
out['upper_born_legal_total'] = sum(z >= n for n, a, z in keys)

# --- source tapes: old births and the h-just-before hypothesis
base47, tape47, base139, tape139 = nae.lowers()
tapes = {47: tape47, 139: tape139}
old_ages = {n: [i for i, m in enumerate(t, 1) if not m[2]] for n, t in tapes.items()}
out['old_ages'] = old_ages
hyp = {}
for n, t in tapes.items():
    for a in old_ages[n]:
        (x0, h0), y, _ = t[a - 1]
        prev_pair, prev_z, prev_fresh = t[a - 2]
        hyp[f'{n}/{a}'] = prev_fresh and prev_z in (x0, h0) and ({x0, h0} - {prev_z}) <= set(prev_pair)
out['payer_second_name_born_just_before_on_a_pair_with_the_first'] = hyp

# --- at once, whole depth
terminal = nae.read(S / 'closing/terminal.json')
out['terminal'] = {f"{t['n_original']}/{t['age']}": {'S_all_payers': t['S_immediate_all_payers'],
                                                     'substitutes_immediate': t['substitutes_immediate_all_payers'],
                                                     'earlier_old_marks': t['earlier_old_marks_present'],
                                                     'needed': t['earlier_independent_old_mark_minimum'],
                                                     'G': t['G_eligible_fresh'], 'P': t['H_held']} for t in terminal}
# my own count of earlier old marks per birth
out['earlier_old_marks_recount'] = {f'{n}/{a}': sum(1 for b in old_ages[n] if b < a) for n in (47, 139) for a in old_ages[n]}

# --- four-write family
ledger = [json.loads(s) for s in (S / 'extensions/paid_panel/ledger.jsonl').read_text().splitlines() if s.strip()]
four = defaultdict(list)
status_by_key = defaultdict(dict)
for r in ledger:
    k = (r['n'], r['age'], r['z'])
    status_by_key[k]['wide' if r['wide'] else 'narrow'] = r['status']
    if r['status'] == 'paid':
        four[k].append(r)
assert set(status_by_key) == set(keys), 'four-write ledger keys differ from the menu'
out['four_write_paid_rows'] = sum(len(v) for v in four.values())
out['four_write_credited_substitutes'] = len(four)

# --- donor family
cred = nae.read(S / 'donors/credits.json')['rows']
assert {(q['n'], q['age'], q['third']) for q in cred} == set(keys)
donor = {}
donor_problems = []
for q in cred:
    k = (q['n'], q['age'], q['third'])
    routes = [x for x in q['routes'] if x['highest_paid_depth'] >= q['requested_depth']]
    if q['at_requested_depth'] != bool(routes):
        donor_problems.append(('flag_mismatch', k))
    if not routes:
        continue
    good = []
    for x in routes:
        deep = [rd for rd in x['readings'] if rd['depth'] >= REQ[q['n']]]
        sub_cut = [rd for rd in deep if q['age'] in rd['individually_returning_upper_births']]
        if not sub_cut:
            donor_problems.append(('substitute_birth_not_among_returning_births', k, x['route']))
        else:
            good.append({'route': x['route'], 'bundle': x['bundle'], 'receipt_key': x['receipt_key'],
                         'closing_births': sorted({rd['closing_birth'] for rd in sub_cut})})
    if good:
        donor[k] = good
out['donor_credited'] = len(donor)
out['donor_problems'] = donor_problems

# --- unchanged suffix family
sig = nae.read(S / 'replay/signed_index.json')['rows']
suffix = {}
suffix_problems = []
for r in sig:
    c = r['case']
    if r['state'] != 'causal_paid' or c['intended']:
        continue
    k = (c['n'], c['age'], c['third'])
    ends = r['end_causal_paid']
    ok = [e for e in ends if c['age'] in e['earlier_birth_cut_ages']]
    if not ok:
        suffix_problems.append(('substitute_birth_not_cut', k))
    else:
        suffix[k] = ok
assert set((r['case']['n'], r['case']['age'], r['case']['third']) for r in sig if not r['case']['intended']) == set(keys)
out['suffix_credited'] = len(suffix)
out['suffix_problems'] = suffix_problems
out['suffix_causes'] = Counter(e['cause'] for v in suffix.values() for e in v)

# --- union and tables
earned = set(four) | set(donor) | set(suffix)
out['earned_total'] = len(earned)
out['earned_per_size'] = {n: sum(1 for k in earned if k[0] == n) for n in (47, 139)}
out['earned_upper_born'] = sorted(k for k in earned if k[2] >= k[0])
per_birth = {}
for (n, a), zs in legal.items():
    e = [z for z in zs if (n, a, z) in earned]
    per_birth[f'{n}/{a}'] = {'L': len(zs), 'earned_original': sum(z < n for z in e), 'earned_upper_born': sum(z >= n for z in e),
                             'four': sum((n, a, z) in four for z in zs), 'donor': sum((n, a, z) in donor for z in zs),
                             'suffix': sum((n, a, z) in suffix for z in zs)}
out['per_birth'] = per_birth
out['family_overlaps'] = Counter(('F' if k in four else '-') + ('D' if k in donor else '-') + ('S' if k in suffix else '-') for k in earned)

# --- upper-born: tested at requested depth vs skipped
ub = [k for k in keys if k[2] >= k[0]]
skip = [k for k in ub if set(status_by_key[k].values()) == {'separate_parent_uses_other_parents_grown_third'}]
out['upper_born'] = {'total': len(ub), 'skipped_without_test': len(skip),
                     'skipped_list': sorted(skip),
                     'tested': len(ub) - len(skip),
                     'tested_status_pairs': Counter((status_by_key[k].get('narrow'), status_by_key[k].get('wide'))
                                                    for k in ub if k not in skip),
                     'tested_by_birth': Counter(f'{k[0]}/{k[1]}' for k in ub if k not in skip),
                     'donor_tested_upper_born': sum(1 for q in cred if q['third'] >= q['n'] and q['tested_original_donor']),
                     'suffix_upper_born_states': Counter(r['state'] for r in sig if not r['case']['intended'] and r['case']['third'] >= r['case']['n'])}
# skip rule as written (enclosing.py lines 74-79): births 14,18,20 on 139 and z in [139,146)
rule = [k for k in ub if k[0] == 139 and k[1] in (14, 18, 20) and 139 <= k[2] < 146]
out['upper_born']['skip_rule_matches_ledger'] = sorted(rule) == sorted(skip)

# --- local depth at once
ELEM = [(47, 4), (47, 8), (139, 4), (139, 8), (139, 14), (139, 18)]
local = set()
local_rows = {}
for n, a in ELEM:
    rows = nae.read(S / f'closing/two-cause-{n}-{a}.json.gz')['rows']
    assert rows[0]['z'] not in legal[(n, a)]
    zs = {r['z'] for r in rows[1:]}
    assert zs == set(legal[(n, a)]), (n, a)
    paid = {(n, a, r['z']) for r in rows[1:] if r['counts'].get('paid_two_lower', 0) > 0}
    # each paid row should have at least one stored candidate
    nocand = [r['z'] for r in rows[1:] if r['counts'].get('paid_two_lower', 0) > 0 and not r['candidates']]
    local_rows[f'{n}/{a}'] = {'paid_two_lower': len(paid), 'original': sum(k[2] < n for k in paid),
                              'upper_born': sum(k[2] >= n for k in paid), 'paid_without_candidate': nocand}
    local |= paid
early145 = {}
for a in (14, 18):
    e = nae.read(S / f'closing/elementary-139-{a}-145-earlier-reading.json.gz')
    early145[a] = {'third': e['third'], 'raw_passes': e['raw']['passes'],
                   'paid_comparisons': e['paid'].get('decoded_comparisons'),
                   'already_in_two_cause': (139, a, 145) in local}
    local.add((139, a, 145))
r20 = {}
for z in (141, 144, 145):
    e = nae.read(S / f'closing/139-20-{z}.json.gz')
    r20[z] = {k: e.get(k) for k in ('status',) if k in e} | {'keys': list(e)[:12]}
    if z in (141, 144):
        local.add((139, 20, z))
out['local_two_cause'] = local_rows
out['local_145_earlier'] = early145
out['local_139_20'] = r20
out['local_total'] = len(local)
out['local_by_birth'] = Counter(f'{k[0]}/{k[1]}' for k in local)
out['local_upper_born'] = sorted(k for k in local if k[2] >= k[0])

# --- possible without credit
ren = {(c['n'], c['age'], c['third']): c for c in nae.read(S / 'renewed/cases.json.gz')['cases']}
assert set(ren) == set(keys)
poss = {k for k, c in ren.items() if any(isinstance(x, list) and isinstance(x[1], dict) and x[1].get('passes') for x in c['attempts'])}
out['possible_without_credit'] = len(poss)

# --- r per credited route: named old writes after the substitute up to the credited closing
four_r = {}
for k, rows in four.items():
    rs = []
    for r in rows:
        name = r.get('receipt')
        if name is None:
            continue
        rec = nae.read(S / 'extensions/paid_panel' / name)
        t = nae.tape_of(rec['changed_upper'])
        a = k[1]
        assert t[a - 1][1] == k[2] and not t[a - 1][2], (k, t[a - 1])
        rs.append(sum(1 for m in t[a:] if not m[2]))
    four_r[k] = min(rs) if rs else None
bundles = {}
donor_r = {}
for k, routes in donor.items():
    rs = []
    for x in routes:
        b = x['bundle']
        if b not in bundles:
            bundles[b] = {}
            for line in gzip.open(S / 'donors' / b).read().decode().splitlines():
                d = json.loads(line)
                bundles[b][d['file']] = d['receipt']
        rec = bundles[b][x['receipt_key']]
        t = nae.tape_of(rec.get('physical_tape') or rec.get('entire_offered_tape') or rec.get('actual_tape'))
        a = k[1]
        assert t[a - 1][1] == k[2] and not t[a - 1][2], (k, t[a - 1])
        for cb in x['closing_births']:
            rs.append(sum(1 for m in t[a:cb] if not m[2]))
    donor_r[k] = min(rs)
suffix_r = {}
for k in suffix:
    n, a, z = k
    t = tapes[n]
    suffix_r[k] = sum(1 for m in t[a:] if not m[2])
minr = {}
for k in earned:
    cand = [d[k] for d in (four_r, donor_r, suffix_r) if k in d and d[k] is not None]
    minr[k] = min(cand)
out['min_r_counter'] = Counter(minr.values())
out['r1_credits'] = sorted(k for k, v in minr.items() if v == 1)
out['any_route_r1'] = sorted({k for d in (four_r, donor_r, suffix_r) for k, v in d.items() if v == 1})
out['r_by_family'] = {'four': Counter(four_r.values()), 'donor': Counter(donor_r.values()), 'suffix': Counter(suffix_r.values())}
out['r0_routes'] = sorted({k for d in (four_r, donor_r, suffix_r) for k, v in d.items() if v == 0})

# compare with the author's verdict file
ver = nae.read(S / 'verdicts/verdicts.json')
mine = {k for k in earned}
theirs = {(s['n'], s['age'], s['third']) for s in ver['substitutes'] if s['earned_later']}
out['verdict_file_earned_agrees'] = mine == theirs
out['verdict_file_local_agrees'] = local == {(s['n'], s['age'], s['third']) for s in ver['substitutes'] if s['at_once_local']}
out['verdict_file_per_birth'] = [(r['n'], r['age'], r['earned_later_original'], r['earned_later_grown'], r['at_once_local'])
                                 for r in ver['per_birth']]

def clean(o):
    if isinstance(o, dict):
        return {(k if isinstance(k, (str, int)) else str(k)): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [clean(v) for v in o]
    return o


out = clean(out)
(nae.HERE / 'census.json').write_text(json.dumps(out, indent=1) + '\n')
for k, v in out.items():
    if k in ('upper_born',):
        print(k, json.dumps({a: (dict(b) if isinstance(b, Counter) else b) for a, b in v.items()}, default=str))
    else:
        print(k, json.dumps(v, default=lambda o: {str(a): b for a, b in o.items()} if isinstance(o, Counter) else str(o))[:1500])
