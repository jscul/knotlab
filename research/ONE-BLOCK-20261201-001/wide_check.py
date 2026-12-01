"""wide_check.py: the widened reader against the original on stages of at most 63 distinctions (same strict bound
triples, needed laws and sign counts), then timing on wider stages.  ONE-BLOCK-20261201-001."""
import sys, gzip, json, time, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import reader as R64, wide_reader as RW
rows = [json.loads(l) for l in gzip.open(Path(__file__).parent / 'out/later_stages.jsonl.gz', 'rt')]
small = [r for r in rows if len({x for k in r['stage'] for x in k}) <= 63]
big = [r for r in rows if len({x for k in r['stage'] for x in k}) > 63]
random.Random(1).shuffle(small)
agree = 0; checked = 0
for r in small[:60]:
    st = tuple(tuple(sorted(k)) for k in r['stage'])
    a = R64.read_stage(st, r['n_start']); b = RW.read_stage(st, r['n_start'])
    key = lambda d: (sorted((tuple(map(tuple, h['blocks'])), tuple(h['needed'])) for h in d['hits']), d['sign_pairs'])
    agree += key(a) == key(b); checked += 1
print('agree', agree, 'of', checked, flush=True)
big.sort(key=lambda r: len({x for k in r['stage'] for x in k}))
out = {'agree': agree, 'checked': checked, 'wide timings': []}
for r in big[:6] + big[-2:]:
    st = tuple(tuple(sorted(k)) for k in r['stage']); n = len({x for k in st for x in k})
    t0 = time.time(); b = RW.read_stage(st, r['n_start']); dt = round(time.time() - t0, 1)
    out['wide timings'].append([r['form'], r['start'], r['round'], n, len(b['hits']), b['sign_pairs'], dt])
    print(out['wide timings'][-1], flush=True)
(Path(__file__).parent / 'out/wide_check.json').write_text(json.dumps(out, indent=1))
