"""Verify the reported denominator, intervention and link arithmetic."""
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_bytes())


for draw, expected in [('first', (252, 167, 301, 606)), ('pairs', (130, 41, 36, 36))]:
    totals = load(f'narrowing_{draw}.json')
    raw = load('counts.json')['census'][draw]
    assert totals['seeds'] == 200 and totals['steps'] == 1600
    assert totals['full_predicate_prefixes_verified'] == 20
    for band, n, row in zip((200, 400, 800, 1600), expected, raw, strict=True):
        corrected = totals['windows'][str(band)]
        recorded = sum(v for k, v in row['counts'].items() if k.startswith('local,'))
        assert (corrected['other inside'], corrected['missing or late other inside']) == (n, n - recorded)

rows = [row for event in load('matched_results.json')['events'] for row in event['keeper_comparisons']
        if len(row['all_keepers']) == 2]
assert len(rows) == 10
for band, expected in [('primary', (31, 21, 17)), ('exact', (5, 2, 2)),
                       ('twenty_percent', (54, 38, 31)), ('outside_all_keeper_omissions', (22, 12, 8))]:
    stats = tuple(sum(r['bands'][band][k] for r in rows) for k in ('tried','legal_both_available','return'))
    assert stats == expected, (band, stats)

positives = [(event, p) for event in load('counts_replay.json')['events'] for p in event['positive_pairs']]
assert Counter(p['focal_birth_retained_by_keeper_count'] for _,p in positives) == {0:10,1:6,2:3}
assert sum(p['omit_only_shared_births']['after_meets'] for _,p in positives) == 14
assert Counter((e['draw'], e['seed'], e['birth']) for e,p in positives
               if p['focal_birth_retained_by_keeper_count'] == 2) == {('first',60,273):1, ('pairs',54,119):2}
assert all(p['omit_only_shared_births']['legal'] for _,p in positives)

report = (HERE / 'report.md').read_text()
for target in re.findall(r'\]\(([^)]+)\)', report):
    path = HERE / target.partition('#')[0]
    assert path.is_file(), path
print('Verified census totals, controls, retained-birth counts, shared omissions, and report links.')
