"""Referee R1, claim 4 over more starts: every stored sample (seeds 0-15) at W = 100 and 200, every stretch meeting the
advisor's counts on the frozen lower; summary of legality, parts found and the last close's first failing step."""
from pathlib import Path
from collections import Counter
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import construct  # noqa: E402

summary = {}
allrecs = {}
for W in (100, 200):
    for seed in range(16):
        try:
            recs = construct.main(seed, W, max_stretches=10)
        except Exception as e:  # report, do not hide
            print('ERROR', seed, W, repr(e), flush=True)
            continue
        allrecs[f's{seed}_W{W}'] = recs
        summary[f's{seed}_W{W}'] = {
            'stretches': len(recs), 'all_legal': sum(all(r['legal']) and len(r['legal']) == 8 for r in recs),
            'both_parts': sum(bool(r.get('part_a')) and bool(r.get('part_b')) for r in recs),
            'last_close': dict(Counter(r.get('last_close') for r in recs if 'last_close' in r))}
        print('SUMMARY', seed, W, summary[f's{seed}_W{W}'], flush=True)
(HERE / 'results/construct_many.json').write_text(json.dumps({'summary': summary, 'records': allrecs}, indent=1, default=list) + '\n')
tot = Counter()
for v in summary.values():
    tot['stretches'] += v['stretches']; tot['all_legal'] += v['all_legal']; tot['both_parts'] += v['both_parts']
    for k, c in v['last_close'].items():
        tot['last:' + k] += c
print('TOTAL', dict(tot))
