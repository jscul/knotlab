"""Actual completion prices: the free fifth pair and then each of the six named later draws, every
draw repriced on the literal menu.  Checks the authors' grouped records (pooling.json) pair by
pair for each representative, then re-derives the groups by birth origins and checks a seeded
sample of further members.  Also the six-name explanation under changed suffixes."""
import sys, json, time, random
from fractions import Fraction as Q
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from opening import World, prepare, SUFFIX, SIXTH, SEVENTH, suffix_outcome
from bdd import pair_menu

HERE = Path(__file__).resolve().parent


def issue(x):
    return 0 if x <= 8 else (x - 9) // 6 + 1


def completion_price(w, h, names, p):
    # pair_menu agrees with the pairwise literal menu (World.menu) on every state compared
    adj = pair_menu(w.dd, h, names)
    pr = World.price(adj, *p)
    if not pr:
        return Q(0), []
    h, names = w.pay(h, names, p[0], p[1], 81)
    w.dd.clear_memos()
    steps = [str(pr)]
    for k, (a, b) in enumerate(SUFFIX, 6):
        if a not in names or b not in names:
            return Q(0), steps
        adj = pair_menu(w.dd, h, names)
        x = World.price(adj, a, b)
        steps.append(str(x))
        if not x:
            return Q(0), steps
        pr *= x
        h, names = w.pay(h, names, a, b, 51 + 6 * k)
        w.dd.clear_memos()
    return pr, steps


def run(branch, sample_per_group=2, seed=20261216, pilot=False):
    t0 = time.time()
    auth = json.loads((HERE.parent / 'pooling.json').read_text())[branch]
    w = World()
    h, names, _, _ = prepare(w, branch, with_prices=False)
    adj = w.menu(h, names)
    legal = sorted((a, b) for a in adj for b in adj[a] if a < b)

    def conflict(p):
        return 'spent6' if set(p) & SIXTH else 'spent7' if set(p) & SEVENTH else ''
    groups = defaultdict(list)
    for p in legal:
        groups[(tuple(sorted(map(issue, p))), conflict(p))].append(p)
    rng = random.Random(seed)
    rows = []
    total = Q(0)
    records = auth['records'][:3] if pilot else auth['records']
    mismatch = []
    for rec in records:
        p = tuple(rec['pair'])
        key = (tuple(sorted(map(issue, p))), conflict(p))
        members = groups[key]
        price, steps = completion_price(w, h, names, p)
        ok_rep = price == Q(rec['price'])
        ok_slots = len(members) == rec['slots']
        others = [m for m in members if m != p]
        checked = rng.sample(others, min(sample_per_group, len(others)))
        same = all(completion_price(w, h, names, m)[0] == price for m in checked)
        if not (ok_rep and ok_slots and same):
            mismatch.append(dict(pair=p, rep=ok_rep, slots=ok_slots, sample=same))
        total += price * len(members)
        rows.append(dict(pair=p, slots=len(members), price=str(price), sampled=[list(m) for m in checked]))
    out = dict(branch=branch, groups=len(groups), records=len(records), mismatches=mismatch,
               total=str(total), authors_total=auth['costs']['all'],
               total_matches=(total == Q(auth['costs']['all'])) if not pilot else None,
               seconds=round(time.time() - t0, 1))
    return out


def six_name_variants():
    """Change the later payer 65 (local 15, in B) to another living name outside the six and see
    whether the count explanation moves with it."""
    import opening
    res = {}
    variants = {'65->66 (B)': 66, '65->70 (C)': 70, '65->76 (D)': 76, '65->3 (outside)': 3}
    for branch in ('clear', 'copy'):
        w = World()
        h, names, _, _ = prepare(w, branch, with_prices=False)
        adj = w.menu(h, names)
        legal = sorted((a, b) for a in adj for b in adj[a] if a < b)
        for lab, x in variants.items():
            suffix = [(59, x)] + SUFFIX[1:]
            sixth = {59, x}
            six = {58, 59, 60, 61, 62, x}
            bad = []
            counts = defaultdict(int)
            for p in legal:
                o, _ = suffix_outcome(w, h, names, p, suffix=suffix, sixth=sixth)
                counts[o] += 1
                pred = (not set(p) & six) or set(p) == {58, 62}
                if (o == 'yes') != pred:
                    bad.append((p, o))
                w.dd.clear_memos()
            res[f'{branch} {lab}'] = dict(counts=dict(counts), rule_violations=len(bad), first=bad[:5])
    return res


if __name__ == '__main__':
    pilot = '--pilot' in sys.argv
    what = sys.argv[1]
    if what == 'variants':
        print(json.dumps(six_name_variants(), indent=1, default=str))
    else:
        print(json.dumps(run(what, pilot=pilot), indent=1, default=str))
