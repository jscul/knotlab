"""Recount the published records, with matched starts and explicit opportunity counts."""
import argparse
import json
from collections import Counter
from itertools import islice
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORMS = ('MO', 'MN', 'MC', 'M1', 'N1')
EVENTS = {'any': 'strict bound triples', 'birth': 'with a birth needed',
          'sufficient birth': 'carriers bound alone, a birth in N',
          'born': 'born carriers', 'full': 'full carriers', 'whole': 'with every law needed'}


def archives(limit=None):
    records = {}
    for f in FORMS:
        rows = {}
        for path in sorted((HERE.parent / 'out/run').glob(f + '_*.jsonl')):
            with path.open() as stream:
                for line in islice(stream, limit):
                    start = json.loads(line)
                    assert start['start'] not in rows
                    rows[start['start']] = start['rounds']
        records[f] = rows
    return records


def found(stages, field):
    return any(row.get(field, 0) for row in stages)


def pair(a, b, field, common):
    counts = Counter()
    for i in sorted(common):
        r, s = a[i], b[i]
        right = {t['round']: t for t in s}
        ok = lambda t: 'not read' not in t
        joint = [(t, right[t['round']]) for t in r if t['round'] in right and ok(t) and ok(right[t['round']])]
        ever = (found(r, field), found(s, field))
        same_rounds = tuple(any(t[j].get(field, 0) for t in joint) for j in (0, 1))
        complete = all(map(ok, r)) and all(map(ok, s))
        for name, flags in [('all paired funded records', ever), ('comparable rounds', same_rounds),
                            ('both complete', ever) if complete else ('at least one timeout', ever)]:
            counts[(name, ''.join(str(int(bit)) for bit in flags))] += 1
    return {name: {cell: counts[name, cell] for cell in ('00', '01', '10', '11')}
            for name, _ in sorted(counts)}


def summarize(records):
    report = {}
    for form, rows in records.items():
        c, first, whole = Counter(), Counter(), []
        timed_starts, hit_starts, eligible_starts, incomplete = set(), set(), set(), set()
        for i, rr in rows.items():
            c['start records'] += 1
            c['funded'] += bool(rr and rr[0]['births'])
            for name, field in EVENTS.items():
                c['starts with ' + name] += found(rr, field)
            if found(rr, EVENTS['sufficient birth']):
                hit_starts.add(i)
                first[min(x['round'] for x in rr if x.get(EVENTS['sufficient birth']))] += 1
            for s in rr:
                c['round records'] += 1
                c['birthless final stages'] += s['births'] == 0
                origin = 'timeout' if s.get('not read') else 'read'
                c[origin] += 1
                n = s['distinctions']
                c[origin + ' with at least 27 distinctions'] += n >= 27
                if origin == 'timeout':
                    timed_starts.add(i)
                    continue
                if s['eligible']:
                    eligible_starts.add(i)
                t = s['strict bound triples']
                c['eligible read stages'] += s['eligible']
                for threshold in (1, 2, 4, 5):
                    c[f'read stages with at least {threshold} triples'] += t >= threshold
                for size, threshold in ((15, 2), (18, 4), (27, 4), (27, 5)):
                    c[f'read, at least {size} distinctions and {threshold} triples'] += n >= size and t >= threshold
                c['bound triples'] += t
                c['birth-needed triples'] += s['with a birth needed']
                c['whole-stage triples'] += s['with every law needed']
                if s['with every law needed']:
                    whole.append([i, s['round'], s['knots'], n, s['with every law needed']])
                c['sufficient birth-containing sets'] += s['carriers bound alone, a birth in N']
                c['all needed sets'] += s['carriers']
                c['archived distinct sets'] += len(s['carrier list'])
                c['full sets, per first example'] += s['full carriers']
                c['born sufficient sets'] += s['born carriers']
                c['recorded law projection failures'] += len(s.get('laws failing the knot test', []))
                screen = s.get('two-layer screen')
                if isinstance(screen, dict):
                    assert screen['triples'] == t
                    for key in ('sign', 'covering candidates', 'Pasch candidates'):
                        c['sum of ' + key] += screen[key]
                    if not screen['finished']:
                        incomplete.add((i, s['round'], n, t))
                else:
                    c['missing screen'] += 1
        c['starts with a timeout'] = len(timed_starts)
        c['timeout starts lacking a positive read'] = len(timed_starts - hit_starts)
        c['starts with eligible read'] = len(eligible_starts)
        report[form] = {'counts': c, 'first sufficient birth by round': first, 'whole stage': whole,
                        'unfinished screens with start round size triples': sorted(incomplete)}
    for f, g in [('MN','N1'), ('MO','M1'), ('MO','MN'), ('MO','MC'), ('MC','MN')]:
        funded = {i for i in records[f].keys() & records[g].keys()
                  if records[f][i] and records[f][i][0]['births'] and records[g][i] and records[g][i][0]['births']}
        report[f + ' vs ' + g] = pair(records[f], records[g], EVENTS['sufficient birth'], funded)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true', help='First start record per chunk')
    args = p.parse_args()
    result = summarize(archives(1 if args.pilot else None))
    if args.pilot:
        print({k: result[k]['counts']['round records'] for k in FORMS})
        return
    (HERE / 'archive_counts.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
