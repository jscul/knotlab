"""(G)/(G4) summary: the flip-menu tapes against THIRD-KNOT's blind tapes (replayed here: same random calls, d recomputed).
usage: python -B summarize.py CAP FLIP_DIR > out/grow_summary_capCAP.json
"""
import sys, os, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('KNOT_W', '1,3,5,7')
import flip as F
from grow_flip import Shape

cap = int(sys.argv[1]); fdir = sys.argv[2]
bdir = os.path.join(F.TK, 'out', 'grow')


def load(p):
    rows, summ = [], None
    for l in open(p):
        r = json.loads(l)
        (rows.append(r) if not r.get('summary') else None)
        if r.get('summary'):
            summ = r
    return rows, summ


def blind_replay(seed, P=100):
    rng = random.Random(seed)
    s = Shape(cap)
    pairs, ds = [], []
    for _ in range(P):
        live = sorted(s.live)
        x = rng.choice(live)
        y = rng.choice([v for v in live if v != x])
        ds.append(F.pair_d(F.knot_adj(s.holders, s.births + 1), s.holders[x], s.holders[y]))
        pairs.append([x, y])
        s.birth(x, y)
    return pairs, ds


def shares(ds):
    n = len(ds); g = [d for d in ds if d >= 1]
    return dict(short=sum(d in (1, 2) for d in ds) / n, linked=sum(d == 1 for d in ds) / n, d0=sum(d == 0 for d in ds) / n,
                births_d_ge1=len(g), short_d_ge1=(sum(d in (1, 2) for d in g) / len(g)) if g else None,
                linked_d_ge1=(sum(d == 1 for d in g) / len(g)) if g else None)


out = dict(cap=cap, tapes=[])
above_short = above_linked = above_short_ge1 = 0
blind_match = 0
for seed in range(1, 17):
    fr, fs = load(os.path.join(fdir, f'cap{cap}_flip_s{seed}.jsonl'))
    br, bs = load(os.path.join(bdir, f'cap{cap}_blind_s{seed}.jsonl'))
    bp, bd = blind_replay(seed)
    same = bp == [r['pair'] for r in br] and bd == [r['d'] for r in br]
    blind_match += same
    fd = [r['d'] for r in fr]
    a, b = shares(fd), shares(bd)
    above_short += a['short'] > b['short']
    above_linked += a['linked'] > b['linked']
    above_short_ge1 += (a['short_d_ge1'] or 0) > (b['short_d_ge1'] or 0) if a['short_d_ge1'] is not None else 0
    out['tapes'].append(dict(seed=seed, births=fs['births'], stop=fs['stop'], blind_replay_matches=same,
                             flip=a, blind=b, flip_d_distribution=fs['d_distribution'],
                             max_legal_pairs_d_ge1=fs['max_legal_pairs_d_ge1'], states_I1_I2=fs['states_I1_I2'],
                             exact_states=fs['exact_states'], c_at_end=fs['c_at_end'],
                             syndrome_classes_at_end=fs['syndrome_classes_at_end'], spent=fs['spent_names'],
                             largest_hank_share=fs['largest_hank_share'],
                             mean_chance_short=fs.get('mean_chance_short'), mean_blind_chance_short=fs.get('mean_blind_short'),
                             mean_chance_linked=fs.get('mean_chance_linked'),
                             mean_blind_chance_linked=fs.get('mean_blind_linked')))
m = lambda side, k: sum(t[side][k] for t in out['tapes']) / 16
out.update(blind_replays_matching=blind_match, above_blind_short=above_short, above_blind_linked=above_linked,
           above_blind_short_d_ge1=above_short_ge1, stop_test='GO' if above_short >= 13 else 'STOP',
           mean_flip_short=m('flip', 'short'), mean_blind_short=m('blind', 'short'),
           mean_flip_linked=m('flip', 'linked'), mean_blind_linked=m('blind', 'linked'),
           flip_births_d_ge1=sum(t['flip']['births_d_ge1'] for t in out['tapes']),
           blind_births_d_ge1=sum(t['blind']['births_d_ge1'] for t in out['tapes']))
print(json.dumps(out, indent=1))
