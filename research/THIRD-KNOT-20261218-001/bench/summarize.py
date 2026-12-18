"""Summary of (c): the variant's growth tapes against the blind tapes, sixteen seeds; writes out/grow_summary.json.
usage: python -B summarize.py [MENU_DIR] [BLIND_DIR] [CAP]
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
mdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out', 'growB')
bdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'grow')
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 3


def load(path):
    rows, summ = [], None
    for line in open(path):
        r = json.loads(line)
        if r.get('summary'):
            summ = r
        else:
            rows.append(r)
    return rows, summ


out = dict(cap=cap, tapes=[])
wins_short = wins_linked = identical = 0
for s in range(1, 17):
    mr, ms = load(os.path.join(mdir, f'cap{cap}_menu_s{s}.jsonl'))
    br, bs = load(os.path.join(bdir, f'cap{cap}_blind_s{s}.jsonl'))
    same = [r['pair'] for r in mr] == [r['pair'] for r in br[:len(mr)]] and len(mr) == len(br)
    identical += same
    ws = ms['short_share'] > bs['short_share']
    wl = ms['linked_share'] > bs['linked_share']
    wins_short += ws; wins_linked += wl
    uncert = [r['birth'] for r in mr if not r['certified']]
    exact_incomplete = [r['birth'] for r in mr if r.get('menu_from') == 'exact' and r.get('illegal_pairs', 0) > 0]
    out['tapes'].append(dict(seed=s, births=ms['births'], stop=ms['stop'], identical_to_blind=same,
                             menu_short=ms['short_share'], blind_short=bs['short_share'],
                             menu_linked=ms['linked_share'], blind_linked=bs['linked_share'],
                             menu_d0=ms['d0_share'], blind_d0=bs['d0_share'],
                             names_spent=ms['spent_names'], full_knots_at_end=ms['full_knots_at_end'],
                             largest_hank_share=ms['largest_hank_share'],
                             states_not_certified=uncert, states_with_illegal_pairs=exact_incomplete,
                             mean_chance_short=round(ms.get('mean_chance_short', float('nan')), 4),
                             mean_blind_chance_short=round(ms.get('mean_blind_short', float('nan')), 4),
                             mean_chance_linked=round(ms.get('mean_chance_linked', float('nan')), 4),
                             mean_blind_chance_linked=round(ms.get('mean_blind_linked', float('nan')), 4)))
out.update(identical_tapes=identical, wins_short=wins_short, wins_linked=wins_linked,
           stop_test='pass' if wins_short >= 13 else 'fail')
mean = lambda k: sum(t[k] for t in out['tapes']) / 16
out.update(mean_menu_short=round(mean('menu_short'), 4), mean_blind_short=round(mean('blind_short'), 4),
           mean_menu_linked=round(mean('menu_linked'), 4), mean_blind_linked=round(mean('blind_linked'), 4))
json.dump(out, open(os.path.join(HERE, 'out', f'grow_summary_cap{cap}.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'tapes'}))
for t in out['tapes']:
    print(json.dumps(t))
