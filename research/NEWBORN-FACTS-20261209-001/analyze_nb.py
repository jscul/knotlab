"""Tally the newborn study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/NEWBORN-FACTS-20261209-001/analyze_nb.py [OUTDIR]
"""
from collections import Counter
from pathlib import Path
import json
import sys

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'out'
HORIZONS = (130, 100)                            # common finishing horizons for the window comparison (130 is the advisor's)


def label(s, n=5):
    if s['kind']:
        return 'kind'
    if s['allowed'] == 2 ** n:
        return 'free'
    if s['implied_knot']:
        return f"implied knot, {s['allowed']} words"
    return f"part constrained, {s['allowed']} words"


def route(e):
    """The route class of a kind from its first change (new kinds and the arm's)."""
    if not e['first_is_newborn']:
        return '(d) an old write first'
    if e['made_at'] == e['first_change']:
        if e.get('twin_of'):
            return '(a1) newborn, one write, follower twin'
        if e.get('parent_copy'):
            return '(a2) newborn, one write, parent copy'
        return '(b) newborn, one write, first naming'
    if e.get('weak_twin_of_newborns'):
        return '(c1) newborn first, weak twin of an earlier newborn'
    return '(c2) newborn first, other'


def windows(rows, horizon):
    """First-change events (history, first change) of kinds made within `horizon` births of it, per window, against the
    fresh births and old writes in the window: W1 = (b100, b150], W2 = (b150, 650 - horizon]."""
    res = {}
    for name in ('W1', 'W2'):
        ev_nb = ev_old = fresh = old = kinds_nb = kinds_old = 0
        for r in rows:
            lo, hi = (r['b100'], r['b150']) if name == 'W1' else (r['b150'], 650 - horizon)
            fr = {i for i in r['fresh_indices'] if lo < i <= hi}
            fresh += len(fr); old += (hi - lo) - len(fr)
            ks = r['kinds_150_routes'] + r['new_kinds']        # a kind the 150 read missed is still a kind
            ks = [k for k in ks if lo < k['first_change'] <= hi and k['made_at'] - k['first_change'] <= horizon]
            evs = {(k['first_change'], k['first_is_newborn']) for k in ks}
            ev_nb += sum(1 for _, b in evs if b); ev_old += sum(1 for _, b in evs if not b)
            kinds_nb += sum(k['first_is_newborn'] for k in ks); kinds_old += sum(not k['first_is_newborn'] for k in ks)
        res[name] = {'fresh_births': fresh, 'old_writes': old, 'events_begun_at_a_newborn': ev_nb, 'events_begun_by_an_old_write': ev_old,
                     'kinds_begun_at_a_newborn': kinds_nb, 'kinds_begun_by_an_old_write': kinds_old,
                     'events_per_fresh_birth': round(ev_nb / fresh, 5) if fresh else None,
                     'events_per_old_write': round(ev_old / old, 5) if old else None,
                     'newborn_share_of_events': round(ev_nb / (ev_nb + ev_old), 4) if ev_nb + ev_old else None}
    return res


def main():
    res = {}
    for law in ('A', 'walk'):
        rows = [r for f in sorted(D.glob(f'nb_{law}_*.json')) for r in json.loads(f.read_text())]
        if not rows:
            continue
        defects = Counter()
        # Part 1
        made = [dict(m, seed=r['seed']) for r in rows for m in r['made']]
        multi = [m for m in made if m['writes_to_150'] > 1]
        first_by_pair = {}
        for m in made:
            key = (m['seed'], tuple(m['pair']))
            if key not in first_by_pair or m['birth'] < first_by_pair[key]['birth']:
                first_by_pair[key] = m
        p1 = {'kinds_made_by_a_newborn': len(made),
              'newborns': len({(m['seed'], m['newborn']) for m in made}),
              'paying_pairs': len(first_by_pair),
              'knot_names_in_set': dict(Counter(m['knot_names_in_set'] for m in made)),
              'before_by_knot_names': {k: dict(Counter(label(m['before'], m['before_names']) for m in made if m['knot_names_in_set'] == k))
                                       for k in (1, 2)},
              'parents_sets_before': dict(Counter(label(x['state']) for m in made for x in m['parents'])),
              'after_birth': dict(Counter(label(m['after_birth']) for m in made)),
              'made_in_one_write': sum(m['writes_to_150'] == 1 for m in made),
              'one_write_parent_copy': sum(m['writes_to_150'] == 1 and m['parent_copy'] for m in made),
              'one_write_follower_twin': sum(m['writes_to_150'] == 1 and bool(m['twin_of']) for m in made),
              'weak_twin_of_an_earlier_newborn': sum(bool(m['weak_twin_of_newborns']) for m in made),
              'later_writes_hold_newborn': dict(Counter(str(m['later_writes_hold_newborn']) for m in multi)),
              'stored_on_parents_150': sum(m['stored_on_parents_150'] for m in made),
              'stored_on_parents_end': sum(m['stored_on_parents_end'] for m in made),
              'kind_at_end': sum(m['state_end']['kind'] for m in made),
              'paying_pairs_later_newborns': sum(len({l['newborn'] for l in m['later_newborns_on_pair']}) for m in first_by_pair.values()),
              'paying_pairs_compensator': round(sum(m['compensator_after_birth'] for m in first_by_pair.values()), 3)}
        lat = [l for m in made for l in m['later_newborns_on_pair']]
        p1['later_newborn_sets_at_birth'] = dict(Counter(label(l['at_birth']) for l in lat))
        p1['later_newborn_sets_at_end'] = dict(Counter(label(l['at_end']) for l in lat))
        defects['birth not f'] += sum(not m['check_birth'] for m in made)
        defects['later newborn not f'] += sum(not l['check'] for l in lat)
        defects['neither parent in S yet O+pq an implied knot'] += sum(m['knot_names_in_set'] == 1 and m['before']['implied_knot'] for m in made)
        defects['newborn kind not stored on parents at 150 though made in one write'] += sum(
            m['writes_to_150'] == 1 and not m['stored_on_parents_150'] for m in made)
        r150 = [k for r in rows for k in r['kinds_150_routes']]
        p1['kinds_150_survive_deleting_first_write'] = {
            'begun at a newborn': f"{sum(k['kind_without_first_knot_150'] for k in r150 if k['first_is_newborn'])} of {sum(k['first_is_newborn'] for k in r150)}",
            'begun by an old write': f"{sum(k['kind_without_first_knot_150'] for k in r150 if not k['first_is_newborn'])} of {sum(not k['first_is_newborn'] for k in r150)}"}
        res[law] = {'histories': len(rows), 'part1': p1}
        # Part 2
        offers = [dict(o, seed=r['seed']) for r in rows for o in r['offers']]
        opn = [o for o in offers if not o['refused']]
        pairs_open = {(o['seed'], tuple(o['pair'])): o['compensator_150_to_end'] for o in opn}
        twins = {}
        for o in opn:
            for t in o['newborns_150_to_end']:
                twins[(o['seed'], tuple(t['set']))] = t
        realized = {(o['seed'], t['newborn']) for o in opn for t in o['newborns_150_to_end']}
        oe = [dict(o, seed=r['seed']) for r in rows for o in r['offers_end']]
        res[law]['part2'] = {
            'kinds_150': sum(r['kinds_150'] for r in rows),
            'follower_triples_examined_150': sum(r['follower_triples_examined_150'] for r in rows),
            'follower_triples_refused_150': sum(r['follower_triples_refused_150'] for r in rows),
            'held_pairs_150': sum(r['held_pairs_150'] for r in rows), 'admissible_pairs_150': sum(r['admissible_pairs_150'] for r in rows),
            'held_pairs_end': sum(r['held_pairs_end'] for r in rows), 'admissible_pairs_end': sum(r['admissible_pairs_end'] for r in rows),
            'offers_150': len(offers), 'offers_150_refused_by_gate': len(offers) - len(opn), 'open_offers_150': len(opn),
            'kinds_with_an_open_offer_150': len({(o['seed'], tuple(o['set'])) for o in opn}),
            'distinct_open_offer_pairs_150': len(pairs_open),
            'compensator_on_open_pairs_150_to_end': round(sum(pairs_open.values()), 3),
            'realized_newborns_on_open_pairs_150_to_end': len(realized),
            'twin_sets': len(twins), 'twins_at_birth': dict(Counter(label(t['at_birth']) for t in twins.values())),
            'twins_at_end': dict(Counter(label(t['at_end']) for t in twins.values())),
            'open_offer_pairs_refused_by_end': len({(o['seed'], tuple(o['pair'])) for o in opn if o['refused_by_end']}),
            'open_offers_end': sum(not o['refused'] for o in oe), 'offers_end_refused_by_gate': sum(o['refused'] for o in oe),
            'kinds_with_an_open_offer_end': len({(o['seed'], tuple(o['set'])) for o in oe if not o['refused']}),
            'distinct_open_offer_pairs_end': len({(o['seed'], tuple(o['pair'])) for o in oe if not o['refused']}),
            'compensator_per_admitted_pair_150_to_end_mean': round(sum(r['compensator_per_admitted_pair_150_to_end'] for r in rows) / len(rows), 4),
            'compensator_per_admitted_pair_100_to_150_mean': round(sum(r['compensator_per_admitted_pair_100_to_150'] for r in rows) / len(rows), 4),
            'fresh_births_after_150_mean': round(sum(r['fresh_after_150'] for r in rows) / len(rows), 1),
        }
        p2 = res[law]['part2']
        p2['open_pairs_per_admitted_pair_150'] = round(p2['distinct_open_offer_pairs_150'] / p2['admissible_pairs_150'], 6)
        p2['open_pairs_per_admitted_pair_end'] = round(p2['distinct_open_offer_pairs_end'] / p2['admissible_pairs_end'], 6)
        defects['twin not f'] += sum(not t['check'] for t in twins.values())
        defects['twin of a kind not a kind at birth'] += sum(t['kind_still_at_birth_before'] and not t['at_birth']['kind'] for t in twins.values())
        defects['refused-pair lemma violations at end'] += sum(r['refused_lemma_violations_end'] for r in rows)
        # Part 3
        new_all = [dict(e, seed=r['seed']) for r in rows for e in r['new_kinds']]
        missed = [e for e in new_all if e['missed_at_150']]
        new = [e for e in new_all if not e['missed_at_150']]
        events = {(e['seed'], e['first_change']): e['first_is_newborn'] for e in new}
        groups = Counter(Counter((e['seed'], e['made_at']) for e in new).values())
        ended = {(r['seed'], tuple(S)) for r in rows for S in r['kinds_150_not_at_end']}
        nb150 = sum(1 for m in made if (m['seed'], tuple(m['set'])) not in ended)
        res[law]['part3'] = {
            'kinds_150': sum(r['kinds_150'] for r in rows), 'kinds_end': sum(r['kinds_end'] for r in rows),
            'kinds_150_ended': len(ended), 'missed_by_the_150_read': len(missed),
            'new_kinds': len(new), 'new_kinds_per_history': round(len(new) / len(rows), 2),
            'routes': dict(sorted(Counter(route(e) for e in new).items())),
            'later_writes_hold_newborn_in_c': dict(Counter(str(e['later_writes_hold_newborn']) for e in new
                                                           if e['first_is_newborn'] and e['made_at'] != e['first_change'])),
            'new_kinds_begun_before_150': sum(e['first_change'] <= r_b150 for e in new
                                              for r_b150 in [next(r['b150'] for r in rows if r['seed'] == e['seed'])]),
            'first_change_events': len(events), 'first_change_events_at_a_newborn': sum(events.values()),
            'kinds_made_by_one_write_group_sizes': dict(sorted(groups.items())),
            'first_state_of_new': dict(Counter(e['first_state'] for e in new)),
            'new_survive_deleting_first_write': {
                'begun at a newborn': f"{sum(e['kind_without_first_knot_end'] for e in new if e['first_is_newborn'])} of {sum(e['first_is_newborn'] for e in new)}",
                'begun by an old write': f"{sum(e['kind_without_first_knot_end'] for e in new if not e['first_is_newborn'])} of {sum(not e['first_is_newborn'] for e in new)}"},
            'all_kinds_end_begun_at_a_newborn': nb150 + sum(e['first_is_newborn'] for e in new_all),
            'windows': {f'horizon {h}': windows(rows, h) for h in HORIZONS},
            'census_unclassed': sum(r['census_unclassed'] for r in rows),
        }
        defects['150 kind missing at end yet a kind by direct read'] += sum(sum(r['kinds_150_not_at_end_direct']) for r in rows)
        defects['census unclassed kind'] += sum(r['census_unclassed'] for r in rows)
        res[law]['defects'] = dict(defects)
    for name in ('0.8', '0.9', 'w0.9'):
        arm = [r for f in sorted(D.glob(f'arm_{name}_*.json')) for r in json.loads(f.read_text())]
        if not arm:
            continue
        grown = [r for r in arm if r['stalled_after_births'] is None]
        ks = [k for r in grown for k in r['kinds']]
        res[f'arm_{name}'] = {
            'histories': len(arm), 'stalled': len(arm) - len(grown), 'holding_at_650': sum(1 for r in grown if r['kinds']),
            'names_mean': round(sum(r['names'] for r in grown) / max(1, len(grown)), 1), 'kinds': len(ks),
            'begun_at_a_newborn': sum(k['first_is_newborn'] for k in ks),
            'one_write': sum(k['made_at'] == k['first_change'] for k in ks),
            'begun_at_a_newborn_later_writes_hold_it': sum(k['first_is_newborn'] and k['later_writes_hold_newborn'] for k in ks),
            'first_change_events': len({(r['seed'], k['first_change']) for r in grown for k in r['kinds']}),
            'first_change_events_at_a_newborn': len({(r['seed'], k['first_change']) for r in grown for k in r['kinds'] if k['first_is_newborn']}),
            'survive_deleting_first_write': {
                'begun at a newborn': f"{sum(k['kind_without_first_knot_end'] for k in ks if k['first_is_newborn'])} of {sum(k['first_is_newborn'] for k in ks)}",
                'begun by an old write': f"{sum(k['kind_without_first_knot_end'] for k in ks if not k['first_is_newborn'])} of {sum(not k['first_is_newborn'] for k in ks)}"},
        }
    (D.parent / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
