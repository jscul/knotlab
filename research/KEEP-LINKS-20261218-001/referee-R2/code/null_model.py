"""The multigraph process with no table: each payment joins two living names drawn uniformly (no rule, no menu).
Same block, cut and distance code as grow_r2.  Seeds 1..T, 100 payments."""
import sys, os, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow_r2 import run
T = int(sys.argv[1]) if len(sys.argv) > 1 else 200
lb, ls, d0, spent, nb = [], [], [], [], []
snc_states = 0; spent_states = 0; tapes_with_snc = 0
for s in range(1, T + 1):
    out, summ = run((0, 1, 3, 5, 7, 8), 100, s, 'blind')
    lb.append(summ['largest_block_share']); ls.append(summ['linked_share'])
    d0.append(sum(r['distance'] == 0 for r in out) / len(out))
    spent.append(out[-1]['spent_knots']); nb.append(out[-1]['blocks'])
    snc_states += sum(1 for r in out if r['spent_not_cut']); spent_states += sum(1 for r in out if r['spent_knots'])
    tapes_with_snc += any(r['spent_not_cut'] for r in out)
    if s <= 16:
        print(json.dumps(dict(seed=s, largest_block_share=summ['largest_block_share'], linked_share=summ['linked_share'])))
q = lambda v: [round(min(v), 3), round(st.mean(v), 3), round(max(v), 3)]
print(json.dumps(dict(tapes=T, largest_block_share_min_mean_max=q(lb), linked_share_min_mean_max=q(ls),
                      same_knot_share_min_mean_max=q(d0), spent_knots_at_100=q(spent), blocks_at_100=q(nb),
                      first16_largest_block_mean=round(st.mean(lb[:16]), 3), first16_linked_mean=round(st.mean(ls[:16]), 3),
                      states_with_a_spent_knot=spent_states, states_with_a_spent_knot_not_cut=snc_states, tapes_with_one=tapes_with_snc)))
