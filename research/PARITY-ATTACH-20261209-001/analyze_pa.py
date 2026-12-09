"""Tallies of the attachment study, written to analysis.json. Run from the repository root after run.sh:
  .venv/bin/python -B research/PARITY-ATTACH-20261209-001/analyze_pa.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json

HERE = Path(__file__).resolve().parent


def main():
    res = {}
    att = json.loads((HERE / 'out/attach_all.json').read_text()) if (HERE / 'out/attach_all.json').exists() else json.loads((HERE / 'out/attach.json').read_text())
    res['part1'] = [{'stage': a['name'], 'knots': a['knots'], 'names': a['names'], 'attachable_pairs': len(a['attachable_pairs']),
                     'pairs': len(a['entrance_pairs']), 'incidence_ok_pairs': sum(e['incidence_ok'] for e in a['entrance_pairs'])} for a in att]
    P = defaultdict(Counter); lp = defaultdict(list)
    for f in sorted(glob.glob(str(HERE / 'out/plant/*_s*_b*.json'))):
        d = json.loads(Path(f).read_text()); law = d['law']
        P[law]['plants'] += 1; P[law]['all admitted'] += d['all_admitted']; P[law]['routes ok'] += d['routes_ok']
        P[law]['exactly the class fixed'] += d['exactly_the_class']; lp[law].append(d['log10_chance_lower_bound'])
    res['part2'] = {law: {**dict(c), 'log10_lower_bound_min': min(lp[law]), 'log10_lower_bound_max': max(lp[law])} for law, c in P.items()}
    S = defaultdict(Counter); hits = defaultdict(list)
    for f in sorted(glob.glob(str(HERE / 'out/sample/*.json'))):
        d = json.loads(Path(f).read_text()); law = d['law']
        S[law]['histories'] += d['stats']['histories']; S[law]['stalled'] += d['stats'].get('stalled', 0); S[law]['names'] += d['stats']['names']
        for h in d['hits']:
            stall = len(h['knots']) == 4 and len({v for k in h['knots'] for v in k}) == 4
            S[law]['stalled with the stall parity' if stall else 'growing with a fixed parity'] += 1
            if not stall:
                hits[law].append({'seed': h['seed'], 'forced': h['forced'], 'knots': len(h['knots'])})
    res['part3'] = {law: {**dict(c), 'mean_names': c['names'] / max(1, c['histories']), 'growing_hits': hits[law][:20]} for law, c in S.items()}
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1)[:4000])


if __name__ == '__main__':
    main()
