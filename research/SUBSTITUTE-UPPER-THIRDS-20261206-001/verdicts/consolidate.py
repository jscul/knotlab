"""One verdict per legal substitute old third, read from the study's finished records.

Grades, strongest first, for the 1,110 legal substitutes at the ten recorded births:
  at_once_whole   pays the requested whole depth at its own write (closing/terminal.json)
  at_once_local   pays its own local depth at its own write (elementary marks, 139/20)
  earned_later    a credited paid continuation reaches the requested depth: omitting the
                  substitute restores the same lost word and its complement under every control
                  (four-write family extensions/paid_panel, donor family donors/credits.json,
                  unchanged-suffix family replay/signed_index.json)
  possible_only   a later paid join exists with the displaced knot absent, without credit
                  (renewed/cases.json.gz)
Run from the repository root: .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/verdicts/consolidate.py
"""
import gzip
import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

R = Path('research/SUBSTITUTE-UPPER-THIRDS-20261206-001')
MENU = Path('research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json')
ELEMENTARY = {(47, 4), (47, 8), (139, 4), (139, 8), (139, 14), (139, 18)}
LOCAL_TWO_AT_20 = {141, 144}  # closing/finding.md, both full receipts 139-20-141/144


def read(p):
    p = Path(p)
    raw = p.read_bytes()
    return json.loads(gzip.decompress(raw) if p.suffix == '.gz' else raw)


def main():
    assert hashlib.sha256(MENU.read_bytes()).hexdigest() == '5ed5ec435c0ea1ae54624ba6b1fa7d08498c82603999301138a31f99530c5858'
    menu = read(MENU)['rows']
    terminal = read(R / 'closing/terminal.json')
    ledger = [json.loads(s) for s in (R / 'extensions/paid_panel/ledger.jsonl').read_text().splitlines() if s]
    assert len(ledger) == 2220 and Counter(r['wide'] for r in ledger) == Counter({False: 1110, True: 1110})
    credits = read(R / 'donors/credits.json')['rows']
    renewed = {(c['n'], c['age'], c['third']): c for c in read(R / 'renewed/cases.json.gz')['cases']}

    four = {}
    for r in ledger:
        if r['status'] == 'paid':
            four.setdefault((r['n'], r['age'], r['z']), []).append({'reading': 'wide' if r['wide'] else 'narrow',
                                                                     'width': r.get('width'), 'arms': r.get('arms'),
                                                                     'receipt': r.get('receipt')})
    donor = {(q['n'], q['age'], q['third']): [x['route'] for x in q['routes'] if x['highest_paid_depth'] >= q['requested_depth']]
             for q in credits if q['at_requested_depth']}
    suffix = {}
    for r in read(R / 'replay/signed_index.json')['rows']:
        c = r['case']
        if r['state'] == 'causal_paid' and not c['intended']:
            suffix[(c['n'], c['age'], c['third'])] = sorted({e['cause'] for e in r['end_causal_paid']})
    local = set()
    for n, a in ELEMENTARY:
        rows = read(R / f'closing/two-cause-{n}-{a}.json.gz')['rows']
        local |= {(n, a, r['z']) for r in rows[1:] if r['counts'].get('paid_two_lower', 0) > 0}
    for a in (14, 18):  # the earlier-constituent reading of third 145
        e = read(R / f'closing/elementary-139-{a}-145-earlier-reading.json.gz')
        assert e['third'] == 145
        local.add((139, a, 145))
    local |= {(139, 20, z) for z in LOCAL_TWO_AT_20}

    out, table = [], []
    for row, t in zip(menu, terminal, strict=True):
        n, a = row['lower_names'], row['age']
        assert (t['n_original'], t['age']) == (n, a) and t['substitutes_immediate_all_payers'] == 0
        counts = Counter()
        for z in row['other_legal_old_thirds']:
            key = (n, a, z)
            kind = 'original' if z < n else 'grown'
            case = renewed[key]
            possible = any(att[1].get('passes') for att in case['attempts'] if isinstance(att, list) and isinstance(att[1], dict))
            grade = ('at_once_local' if key in local else
                     'earned_later' if key in four or key in donor or key in suffix else
                     'possible_only' if possible else 'no_verdict')
            later = key in four or key in donor or key in suffix
            out.append({'n': n, 'age': a, 'third': z, 'kind': kind, 'at_once_whole': False,
                        'at_once_local': key in local, 'earned_later': later,
                        'four_write': four.get(key, []), 'donor_routes': donor.get(key, []),
                        'unchanged_suffix': suffix.get(key, []),
                        'possible_later_without_credit': possible, 'grade': grade})
            counts[(kind, 'local')] += key in local
            counts[(kind, 'later')] += later
            counts[(kind, 'legal')] += 1
            counts[(kind, 'possible')] += possible
        L = len(row['other_legal_old_thirds'])
        table.append({'n': n, 'age': a, 'present': row['current_names'], 'L': L,
                      'grown_L': counts[('grown', 'legal')],
                      'at_once_whole': 0, 'at_once_local': counts[('original', 'local')] + counts[('grown', 'local')],
                      'earned_later_original': counts[('original', 'later')], 'earned_later_grown': counts[('grown', 'later')],
                      'possible_without_credit': counts[('original', 'possible')] + counts[('grown', 'possible')],
                      'earned_over_L': str(Fraction(counts[('original', 'later')] + counts[('grown', 'later')], L)),
                      'earned_over_present': str(Fraction(counts[('original', 'later')] + counts[('grown', 'later')], row['current_names']))})
    sizes = {}
    for n in (47, 139):
        rs = [r for r in table if r['n'] == n]
        e = sum(r['earned_later_original'] + r['earned_later_grown'] for r in rs)
        sizes[n] = {'legal': sum(r['L'] for r in rs), 'earned_later': e,
                    'earned_later_grown': sum(r['earned_later_grown'] for r in rs),
                    'grown_legal': sum(r['grown_L'] for r in rs),
                    'at_once_whole': 0, 'at_once_local': sum(r['at_once_local'] for r in rs),
                    'share_of_L': str(Fraction(e, sum(r['L'] for r in rs)))}
    result = {'source_menu_sha256': hashlib.sha256(MENU.read_bytes()).hexdigest(), 'per_birth': table,
              'per_size': sizes, 'substitutes': out}
    (R / 'verdicts/verdicts.json').write_text(json.dumps(result, indent=1) + '\n')
    for r in table:
        print(r)
    print(json.dumps(sizes, indent=1))
    print(Counter(s['grade'] for s in out))


if __name__ == '__main__':
    main()
