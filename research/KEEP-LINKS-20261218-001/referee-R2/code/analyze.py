"""Claims 2 and 3 from R2's own runs (runs/), and a record-by-record comparison with the study's (bench/grow/)."""
import json, os, statistics as st
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
MINE = os.path.join(HERE, '..', 'runs')
THEIRS = os.path.join(HERE, '..', '..', 'bench', 'grow')
FIELDS = ['pair', 'knots', 'distance', 'eligible_before', 'names', 'no_partner', 'legal_name_pairs', 'largest_block',
          'blocks', 'cut_knots', 'spent_knots', 'spent_not_cut', 'spent_block_counts']


def load(d, tag, s):
    rows = [json.loads(l) for l in open(os.path.join(d, f'{tag}_s{s}.jsonl'))]
    return [r for r in rows if 'payment' in r and 'names' in r], [r for r in rows if r.get('summary')][0], \
        [r for r in rows if 'stop' in r and not r.get('summary')]


summ = {}
for tag in ['W013578', 'W01357', 'W13578', 'W02467', 'W024678', 'control']:
    lb, ls, nop, d = [], [], [], Counter()
    stops, snc, spent_states, mism, recs_n = [], 0, 0, 0, 0
    spent100, blocks100, legal_complete = [], [], 0
    for s in range(1, 17):
        mine, ms, _ = load(MINE, tag, s)
        theirs, ts, tstop = load(THEIRS, tag, s)
        # record-by-record
        if len(mine) != len(theirs):
            mism += 1
        for a, b in zip(mine, theirs):
            recs_n += 1
            for f in FIELDS:
                if f == 'eligible_before' and tag == 'control':
                    continue
                if f in ('no_partner', 'legal_name_pairs') and tag == 'control':
                    continue
                if a.get(f) != b.get(f):
                    mism += 1
                    break
        lb.append(ms['largest_block_share']); ls.append(ms['linked_share'])
        if ms['stop']:
            stops.append((s, ms['stop'][0], ms['stop'][1]))
        for r in mine:
            d[min(r['distance'], 2)] += 1
            if r['spent_knots']:
                spent_states += 1
            if r['spent_not_cut']:
                snc += 1
            if tag != 'control':
                nop.append(r['no_partner'] / r['names'])
        spent100.append(mine[-1]['spent_knots']); blocks100.append(mine[-1]['blocks'])
    tot = sum(d.values())
    summ[tag] = dict(lb=lb, ls=ls)
    print(json.dumps(dict(rule=tag, records_compared=recs_n, records_or_lengths_differing_from_study=mism,
                          payments=[min(len(load(MINE, tag, s)[0]) for s in range(1, 17)),
                                    max(len(load(MINE, tag, s)[0]) for s in range(1, 17))],
                          largest_block_share_mean=round(st.mean(lb), 3), range=[round(min(lb), 2), round(max(lb), 2)],
                          linked_share_mean=round(st.mean(ls), 3),
                          same_knot_share=round(d[0] / tot, 3),
                          no_partner_share=round(st.mean(nop), 4) if nop else None,
                          stops=stops, states_with_spent_knot=spent_states, states_with_spent_not_cut=snc,
                          spent_knots_at_end_mean=round(st.mean(spent100), 2), blocks_at_end_mean=round(st.mean(blocks100), 2))))
# stop test: some one-sided rule beats W0 on >= 13 of 16 matched tapes in both measures
for tag in ['W01357', 'W13578', 'W02467', 'W024678']:
    bl = sum(summ[tag]['lb'][i] > summ['W013578']['lb'][i] for i in range(16))
    li = sum(summ[tag]['ls'][i] > summ['W013578']['ls'][i] for i in range(16))
    ties = sum(summ[tag]['ls'][i] == summ['W013578']['ls'][i] for i in range(16))
    both = sum(summ[tag]['lb'][i] > summ['W013578']['lb'][i] and summ[tag]['ls'][i] > summ['W013578']['ls'][i]
               for i in range(16))
    print(f'{tag}: beats W0 on largest block {bl}/16, on linked share {li}/16 (ties {ties}), on both {both}/16; '
          f'passes = {bl >= 13 and li >= 13}')
