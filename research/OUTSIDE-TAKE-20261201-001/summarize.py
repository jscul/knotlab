"""summarize.py: counts per form from out/run/*.jsonl into out/summary.json.  OUTSIDE-TAKE-20261201-001.
Shares are of funded starts (a birth at round 1), each start counted once; an event counts for a start when it occurs
on any read stage of its first six rounds."""
import json, glob, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
out = {}
for form in ('MO', 'MN', 'MC', 'M1', 'N1'):
    R = [json.loads(l) for f in sorted(glob.glob(str(HERE / f'out/run/{form}_*.jsonl'))) for l in open(f)]
    c = collections.Counter(); hold = []
    ev = collections.defaultdict(set)
    zero_fresh_carriers = carriers_all = 0
    examples = {}
    for r in R:
        c['start records'] += 1
        rs = r['rounds']
        if rs and rs[0]['births']:
            c['funded at round 1'] += 1
        if r.get('outcome') == 'guard':
            c['guard'] += 1
        for x in rs:
            c['stages'] += 1
            hold.append(x['most holders'])
            if x.get('not read'):
                c['stages not read (time)'] += 1; continue
            c['stages read'] += 1
            s = x.get('two-layer screen')
            if s == 'time':
                c['screens over the time limit'] += 1
            elif isinstance(s, dict):
                c['screens unfinished (node budget)'] += not s['finished']
                if s['covering candidates']: ev['covering candidate'].add(r['start'])
                if s['Pasch candidates']: ev['Pasch candidate'].add(r['start'])
                if s.get('sign'): ev['cheap sign'].add(r['start'])
            if any(ch['check'].get('hit') for ch in x.get('two-layer checks', [])):
                ev['two-layer hit'].add(r['start'])
            if x.get('strict bound triples'): ev['strict bound triple'].add(r['start'])
            if x.get('with a birth needed'): ev['(a) a birth needed'].add(r['start'])
            if x.get('carriers bound alone, a birth in N'): ev['(b) carrier bound alone, a birth in N'].add(r['start'])
            if x.get('full carriers'): ev['full carrier'].add(r['start'])
            if x.get('born carriers'): ev["(b') born carrier"].add(r['start'])
            if x.get('with every law needed'): ev['every law of the stage needed'].add(r['start'])
            if x.get('laws failing the knot test'): ev['a needed law failing the knot test'].add(r['start'])
            for cr in x.get('carrier list', []):
                if cr['bound by N alone'] and cr['a birth in N']:
                    carriers_all += 1
                    zero_fresh_carriers += any(b[2] == 0 for b in cr['births in N'])
                    examples.setdefault(r['start'], {'round': x['round'], **cr})
    funded = c['funded at round 1']
    out[form] = {'counts': dict(c), 'most holders': max(hold) if hold else None,
                 'starts with': {k: len(v) for k, v in sorted(ev.items())},
                 'shares of funded starts': {k: round(len(v) / funded, 4) if funded else None for k, v in sorted(ev.items())},
                 'carrier occurrences (bound alone, a birth in N)': carriers_all,
                 'of which a needed birth has no fresh distinction': zero_fresh_carriers,
                 'starts': {k: sorted(v) for k, v in sorted(ev.items())},
                 'first examples': dict(list(examples.items())[:5])}
    print(form, json.dumps({k: out[form][k] for k in ('counts', 'most holders', 'starts with', 'shares of funded starts',
                                                      'carrier occurrences (bound alone, a birth in N)',
                                                      'of which a needed birth has no fresh distinction')}))
# starts shared between forms (the advisor: N1 reproduces MN's hits except zero-fresh joins)
b = '(b) carrier bound alone, a birth in N'
S = {f: set(out[f]['starts'].get(b, [])) for f in out}
out['overlap of (b) starts'] = {'MN and N1': len(S['MN'] & S['N1']), 'MN only': len(S['MN'] - S['N1']),
                                'N1 only': len(S['N1'] - S['MN']), 'MO and M1': len(S['MO'] & S['M1']),
                                'MO and MN': len(S['MO'] & S['MN'])}
print(out['overlap of (b) starts'])
(HERE / 'out/summary.json').write_text(json.dumps(out, indent=1, default=list))
