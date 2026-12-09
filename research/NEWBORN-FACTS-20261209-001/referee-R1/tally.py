"""Referee R1: my own tallies from the study's out/*.json (no import of analyze_nb.py), with clustering by history.
Usage: tally.py OUT.json"""
from collections import Counter, defaultdict
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parent / 'out'
res = {}


def cls(e):
    if not e['first_is_newborn']:
        return 'd'
    if e['made_at'] == e['first_change']:
        return 'a1' if e.get('twin_of') else 'a2' if e.get('parent_copy') else 'b'
    return 'c1' if e.get('weak_twin_of_newborns') else 'c2'


def boot(rows, stat, B=4000, seed=1):
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        smp = [rows[rng.randrange(len(rows))] for _ in rows]
        v = stat(smp)
        if v is not None:
            vals.append(v)
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)]


for law in ('A', 'walk'):
    rows = [r for f in sorted(D.glob(f'nb_{law}_*.json')) for r in json.loads(f.read_text())]
    out = {'histories': len(rows)}
    made = [(r['seed'], m) for r in rows for m in r['made']]
    out['made'] = len(made)
    out['made_one_write'] = sum(m['writes_to_150'] == 1 for _, m in made)
    # one-write kinds: events and histories
    ow = [(sd, m['birth'], tuple(x for x in m['set'] if x != m['newborn'])) for sd, m in made if m['writes_to_150'] == 1]
    out['one_write_150'] = {'kinds': len(ow), 'events': len({(a, b) for a, b, _ in ow}), 'histories': len({a for a, _, _ in ow}),
                            'distinct_O': len({(a, o) for a, _, o in ow})}
    new = [(r['seed'], e) for r in rows for e in r['new_kinds'] if not e['missed_at_150']]
    c = Counter(cls(e) for _, e in new)
    out['new_routes'] = dict(c)
    a1 = [(sd, e['first_change'], tuple(x for x in e['set'] if x != e['newborn'])) for sd, e in new if cls(e) in ('a1', 'a2', 'b')]
    out['one_write_new'] = {'kinds': len(a1), 'events': len({(a, b) for a, b, _ in a1}), 'histories': len({a for a, _, _ in a1}),
                            'distinct_O': len({(a, o) for a, _, o in a1}),
                            'per_history': dict(Counter(a for a, _, _ in a1))}
    # paying pairs: realized vs compensator, split at the 150-name read
    first = {}
    for sd, m in made:
        k = (sd, tuple(m['pair']))
        if k not in first or m['birth'] < first[k]['birth']:
            first[k] = m
    b150 = {r['seed']: r['b150'] for r in rows}
    real_pre = sum(sum(1 for l in {(l['newborn'], l['birth']) for l in m['later_newborns_on_pair']} if l[1] <= b150[k[0]]) for k, m in first.items())
    real_post = sum(sum(1 for l in {(l['newborn'], l['birth']) for l in m['later_newborns_on_pair']} if l[1] > b150[k[0]]) for k, m in first.items())
    out['paying'] = {'pairs': len(first), 'realized': real_pre + real_post, 'realized_by_150': real_pre, 'realized_after_150': real_post,
                     'compensator': round(sum(m['compensator_after_birth'] for m in first.values()), 3),
                     'later_sets_kind_at_birth': sum(l['at_birth']['kind'] for m in first.values() for l in m['later_newborns_on_pair']),
                     'later_sets_kind_at_birth_all_made_rows': sum(l['at_birth']['kind'] for _, m in made for l in m['later_newborns_on_pair']),
                     'later_sets_all_made_rows': sum(len(m['later_newborns_on_pair']) for _, m in made)}
    # open offers at 150 and 650: concentration
    opn = [(r['seed'], o) for r in rows for o in r['offers'] if not o['refused']]
    out['open150'] = {'offers': len(opn), 'pairs': len({(sd, tuple(o['pair'])) for sd, o in opn}),
                      'histories': len({sd for sd, _ in opn}),
                      'kinds_per_pair': sorted(Counter((sd, tuple(o['pair'])) for sd, o in opn).values(), reverse=True)}
    oe = [(r['seed'], o) for r in rows for o in r['offers_end'] if not o['refused']]
    out['open650'] = {'offers': len(oe), 'pairs': len({(sd, tuple(o['pair'])) for sd, o in oe}),
                      'histories': len({sd for sd, _ in oe}),
                      'pairs_per_history': sorted(Counter(sd for sd in {(sd, tuple(o['pair'])) for sd, o in oe}).values(), reverse=True)[:10]}
    out['open650']['pairs_per_history'] = sorted(Counter(k[0] for k in {(sd, tuple(o['pair'])) for sd, o in oe}).values(), reverse=True)[:10]
    out['kinds'] = {'150': sum(r['kinds_150'] for r in rows), '650': sum(r['kinds_end'] for r in rows)}
    # events: at 150 and new
    ev150 = {(r['seed'], k['first_change']): k['first_is_newborn'] for r in rows for k in r['kinds_150_routes']}
    evn = {(sd, e['first_change']): e['first_is_newborn'] for sd, e in new}
    out['events'] = {'150': [sum(ev150.values()), len(ev150)], 'new': [sum(evn.values()), len(evn)],
                     'overlap_150_new': len(set(ev150) & set(evn))}
    # windows, per history, for a bootstrap over histories
    def win(r, lo, hi, hz):
        fr = [i for i in r['fresh_indices'] if lo < i <= hi]
        ks = [k for k in r['kinds_150_routes'] + [e for e in r['new_kinds'] if not e['missed_at_150']]
              if lo < k['first_change'] <= hi and k['made_at'] - k['first_change'] <= hz]
        ev = {(k['first_change'], k['first_is_newborn']) for k in ks}
        return {'fresh': len(fr), 'old': (hi - lo) - len(fr), 'nb': sum(1 for _, b in ev if b), 'ow': sum(1 for _, b in ev if not b)}
    W = {}
    for hz in (130, 100):
        per = [(win(r, r['b100'], r['b150'], hz), win(r, r['b150'], 650 - hz, hz)) for r in rows]
        tot = lambda smp, j, k: sum(x[j][k] for x in smp)
        share = lambda smp, j: (tot(smp, j, 'nb') / (tot(smp, j, 'nb') + tot(smp, j, 'ow'))) if tot(smp, j, 'nb') + tot(smp, j, 'ow') else None
        W[hz] = {'W1': {k: tot(per, 0, k) for k in ('fresh', 'old', 'nb', 'ow')}, 'W2': {k: tot(per, 1, k) for k in ('fresh', 'old', 'nb', 'ow')},
                 'share_W1_ci': boot(per, lambda s: share(s, 0)), 'share_W2_ci': boot(per, lambda s: share(s, 1)),
                 'share_diff_ci': boot(per, lambda s: (share(s, 1) - share(s, 0)) if share(s, 0) is not None and share(s, 1) is not None else None),
                 'nb_rate_ratio_ci': boot(per, lambda s: ((tot(s, 1, 'nb') / tot(s, 1, 'fresh')) / (tot(s, 0, 'nb') / tot(s, 0, 'fresh'))) if tot(s, 0, 'nb') and tot(s, 1, 'fresh') else None),
                 'ow_rate_ratio_ci': boot(per, lambda s: ((tot(s, 1, 'ow') / tot(s, 1, 'old')) / (tot(s, 0, 'ow') / tot(s, 0, 'old'))) if tot(s, 0, 'ow') and tot(s, 1, 'old') else None),
                 'histories_with_events_W1': sum(1 for a, b in per if a['nb'] + a['ow']), 'histories_with_events_W2': sum(1 for a, b in per if b['nb'] + b['ow'])}
    out['windows'] = W
    # share of kinds begun at a newborn: at 150 and new; bootstrap over histories
    def sh150(smp):
        a = sum(sum(k['first_is_newborn'] for k in r['kinds_150_routes']) for r in smp); b = sum(len(r['kinds_150_routes']) for r in smp)
        return a / b if b else None
    def shnew(smp):
        ks = [e for r in smp for e in r['new_kinds'] if not e['missed_at_150']]
        return sum(e['first_is_newborn'] for e in ks) / len(ks) if ks else None
    out['share_kinds'] = {'150': sh150(rows), '150_ci': boot(rows, sh150), 'new': shnew(rows), 'new_ci': boot(rows, shnew)}
    # fresh births share of all births in the windows
    out['fresh_share_W1'] = round(W[130]['W1']['fresh'] / (W[130]['W1']['fresh'] + W[130]['W1']['old']), 3)
    # deletion test
    out['delete'] = {'150_nb': [sum(k['kind_without_first_knot_150'] for r in rows for k in r['kinds_150_routes'] if k['first_is_newborn']),
                                sum(k['first_is_newborn'] for r in rows for k in r['kinds_150_routes'])],
                     'new_nb': [sum(e['kind_without_first_knot_end'] for _, e in new if e['first_is_newborn']), sum(e['first_is_newborn'] for _, e in new)],
                     'new_nb_no_later_write_on_newborn': sum(1 for _, e in new if e['first_is_newborn'] and e['made_at'] != e['first_change'] and not e['later_writes_hold_newborn'])}
    # largest groups and their share of new kinds
    g = Counter((sd, e['made_at']) for sd, e in new)
    out['groups'] = {'top10_kinds': sum(v for _, v in g.most_common(10)), 'new': len(new), 'events_made': len(g)}
    # new kinds per history concentration
    per = sorted(Counter(sd for sd, _ in new).values(), reverse=True)
    out['new_per_history_top10'] = per[:10]
    out['new_share_top10_histories'] = round(sum(per[:10]) / len(new), 3)
    res[law] = out

arm = {}
for name in ('0.8', '0.9', 'w0.9'):
    rs = [r for f in sorted(D.glob(f'arm_{name}_*.json')) for r in json.loads(f.read_text())]
    grown = [r for r in rs if r['stalled_after_births'] is None]
    arm[name] = {'per_history': [(r['seed'], len(r['kinds']), sum(k['first_is_newborn'] for k in r['kinds'])) for r in grown if r['kinds']],
                 'stalled_at': Counter(r['stalled_after_births'] for r in rs if r['stalled_after_births'] is not None)}
    arm[name]['stalled_at'] = dict(arm[name]['stalled_at'])
res['arm'] = arm
Path(sys.argv[1]).write_text(json.dumps(res, indent=1, default=str) + '\n')
print(json.dumps(res, indent=1, default=str))
