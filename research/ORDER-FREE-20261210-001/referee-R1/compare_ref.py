"""Referee R1: compare own refusal classes (out/ref_*.json) with the study's runs/gate `ref:` records (latest per case),
and pool the study's records (own reader of results.jsonl)."""
from collections import Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
GATE = HERE.parent / 'runs/gate/results.jsonl'


def latest(path):
    out = {}
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        out[r['case']] = r
    return out


def classes(tally):
    c = Counter()
    for k, v in tally.items():
        c[k.split('|')[2]] += v
    return c


G = latest(GATE)
rows = {}
for p in sorted((HERE / 'out').glob('ref_*.json')):
    mine = json.loads(p.read_text())
    case = f"ref:{mine['law']}_{mine['seed']}"
    theirs = G.get(case, {}).get('result')
    rows[case] = {'mine_tally': mine['tally'], 'theirs_tally': theirs and theirs['tally'],
                  'identical_tally': theirs is not None and mine['tally'] == theirs['tally'],
                  'mine_classes': dict(classes(mine['tally'])), 'theirs_classes': theirs and dict(classes(theirs['tally'])),
                  'mine_implied': mine['implied_per_order_only'], 'theirs_implied': theirs and theirs['implied_per_order_only'],
                  'births_mine': mine['births'], 'births_theirs': theirs and theirs['births'],
                  'same_as_stored_mine': mine['same_as_stored'], 'same_as_stored_theirs': theirs and theirs['same_as_stored'],
                  'gate_vs_reader_disagreements': len(mine['gate_vs_reader_disagreements']), 'seconds': mine['seconds']}
# pooled from the study's records
pool = {}
for law in ('A', 'W'):
    tot = Counter(); per = []; same = 0; n = 0
    for c, r in G.items():
        if c.startswith(f'ref:{law}_') and r['status'] == 'ok':
            n += 1
            cl = classes(r['result']['tally'])
            tot += cl
            s = sum(cl.values())
            per.append(cl['order_only'] / s)
            same += r['result']['same_as_stored']
    s = sum(tot.values())
    pool[law] = {'histories': n, 'refused': s, 'classes': dict(tot), 'order_only_pooled': tot['order_only'] / s if s else None,
                 'under_10pct': sum(1 for x in per if x < 0.10), 'max': max(per) if per else None, 'same_as_stored': same}
print(json.dumps({'per_history': rows, 'study_pooled': pool}, indent=1))
