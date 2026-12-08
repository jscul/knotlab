"""Referee R1: compare the referee's own per-checkpoint listing (results/zero_check.json) with the author's probes/*.json.gz
(data only), and run the readiness steps on the two closes whose free name is an original (the definition excludes them;
run for information)."""
from pathlib import Path
import gzip, json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
mine = json.loads((HERE / 'results/zero_check.json').read_text())
diff = 0
for r in mine:
    for row in r['checkpoints']:
        f = HERE.parent / 'probes' / f"R_s{r['seed']}_W{r['W']}_cp{row['checkpoint']:02d}.json.gz"
        d = json.loads(gzip.decompress(f.read_bytes()))
        a = (d['births'], d['names'], d['offers'], d['closes'], d['tally'].get('parts'), d['tally'].get('live_parts'),
             d['closes_with_two_live_outputs'], d['tally'].get('close_part_pairs', 0), len(d['ready']))
        tested = sum(1 for p in row['pairs'] if p['g'] >= r['W'])
        b = (row['births'], row['names'], row['fresh_offers'] + row['closes'], row['closes'], row['parts'],
             row['live_parts'], row['closes_with_two_live_outputs'], tested,
             sum(p['deep_status'] == 'READY' for p in row['pairs']))
        if a != b:
            diff += 1
            print('DIFF', f.name, a, b)
print('checkpoints compared:', sum(len(r['checkpoints']) for r in mine), 'differences:', diff)
