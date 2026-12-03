"""summ.py: one table of every growth output.  CHECK-ABOVE-20261203-001.
Usage: summ.py [out/grow_*.json ...]  (default: every grow_*.json that is not an analysis file)"""
import sys, json, glob, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent


def rng(xs):
    xs = [x for x in xs if x is not None]
    return f'{min(xs)}–{max(xs)}' if xs else '—'


def main(files):
    groups = collections.defaultdict(list)
    for f in files:
        d = json.load(open(f)); a = d['argv']
        groups[tuple(a[:7])] += d['rows']
    lines = ['| births | pool | gate | cad | q | founder | thin | runs | finished | stuck | grown knots (finished) | '
             'thinned knots | strict after thinning | needed at the top (thinned) | knots off the crossings (thinned) | '
             'distinct thinned stages | distinct cover multisets | stuck size | states of P6 lost (thinned) |',
             '| ' + ' | '.join(['---'] * 19) + ' |']
    out = {}
    for key, rows in sorted(groups.items()):
        fin = [r for r in rows if r['stop'] in ('finished', 'bound')]
        th = [r['thinned'] for r in fin]
        stages = {tuple(sorted(tuple(k) for k in r['thinned list'])) for r in fin}
        covers = {tuple(sorted(r['thinned']['cover classes'])) for r in fin}
        strict = [t for t in th if t['strict']]
        row = {'runs': len(rows), 'finished': len(fin), 'stuck': sum(r['stop'] == 'stuck' for r in rows),
               'grown': rng([r['grown']['knots'] for r in fin]), 'thinned': rng([t['knots'] for t in th]),
               'strict': len(strict), 'needed': rng([t['knots needed at the top'] for t in th]),
               'off': rng([t['off the crossings'] for t in th]), 'stages': len(stages), 'covers': len(covers),
               'stuck size': rng([r['grown']['knots'] for r in rows if r['stop'] not in ('finished', 'bound')]),
               'lost': rng([t['states of P6 not realised'] for t in th])}
        out[' '.join(key)] = row
        lines.append('| ' + ' | '.join(key) + ' | ' + ' | '.join(str(row[k]) for k in
                     ['runs', 'finished', 'stuck', 'grown', 'thinned', 'strict', 'needed', 'off', 'stages', 'covers',
                      'stuck size', 'lost']) + ' |')
    print('\n'.join(lines))
    return out


if __name__ == '__main__':
    files = sys.argv[1:] or [f for f in sorted(glob.glob(str(HERE / 'out' / 'grow_*.json')))
                             if not f.endswith(('_dead.json', '_core.json', '_margin.json', '_cadence.json'))]
    out = main(files)
    (HERE / 'out' / 'summary.json').write_text(json.dumps(out, indent=1))
