"""Counterexample search for Lemma A, Lemma B and the post hoc account.
(1) random variant histories (cap 3) whose draw prefers names with two holders (so knots lose their places), legal under
    the exact L1 menu, up to 7 knots;  (2) random general systems (not histories) with spent names of 2..4 holders and
    some available names with 2 holders.  At every state: Lemma A (two full knots) => complete; Lemma B (checks on rich
    knots of dimension >= 2) => complete; account: c >= 2 => complete, c == 1 => the parity rule."""
import sys, json, random, time
from collections import Counter
from eng import System, history_system

def evaluate(s):
    menu, ill, tot = s.menu()
    c = s.checks_dim()
    fk = s.full_knots()
    A = len(fk) >= 2
    B = s.checks_dim(s.rich()) >= 2
    res = dict(K=s.K, ill=ill, tot=tot, c=c, A=A, B=B)
    if c == 1:
        lam = s.check_basis()[0]
        par = {n: sum(lam[v] for v in s.holders[n]) % 2 for n in s.avail}
        cl = s.classes()
        res['parity_bad'] = sum(ok != (par[cl[A_][0]] == par[cl[B_][0]]) for (A_, B_), ok in menu.items())
    return res, menu

def hist_stress(n_tapes, births, p2, seed):
    rng = random.Random(seed)
    tally = Counter()
    bad = []
    for t in range(n_tapes):
        pairs = []
        for k in range(births + 1):
            s = history_system(pairs, 3)
            r, menu = evaluate(s)
            tally['states'] += 1
            tally[f"c={min(r['c'],2)}"] += 1
            if r['A'] and r['ill']: bad.append(('A', pairs, r))
            if r['B'] and r['ill']: bad.append(('B', pairs, r))
            if r['c'] >= 2 and r['ill']: bad.append(('c>=2', pairs, r))
            if r.get('parity_bad'): bad.append(('parity', pairs, r))
            tally['incomplete'] += r['ill'] > 0
            tally['A_or_B'] += r['A'] or r['B']
            if k == births:
                break
            cl = s.classes()
            legal = [(A_, B_) for (A_, B_), ok in menu.items() if ok]
            if not legal:
                tally['dead'] += 1
                break
            two = [(A_, B_) for (A_, B_) in legal if len(A_) == 2 or len(B_) == 2]
            pick = rng.choice(two) if (two and rng.random() < p2) else rng.choice(legal)
            A_, B_ = pick
            members = cl[A_]
            if A_ == B_:
                x, y = rng.sample(members, 2)
            else:
                x, y = rng.choice(cl[A_]), rng.choice(cl[B_])
            pairs.append((x, y))
    return tally, bad

def general_stress(n, seed):
    rng = random.Random(seed)
    tally = Counter(); bad = []
    for i in range(n):
        K = rng.randint(2, 6)
        knots = [[] for _ in range(K)]
        spent = set(); nm = 1000
        target = [rng.randint(0, 7) for _ in range(K)]  # spent places per knot (roughly)
        tries = 0
        while tries < 200:
            tries += 1
            r = rng.choice([2, 2, 3, 3, 4])
            if r > K: continue
            cand = [v for v in range(K) if sum(1 for n in knots[v] if n in spent) < target[v] and len(knots[v]) < 8]
            if len(cand) < r: break
            hs = rng.sample(cand, r)
            for v in hs: knots[v].append(nm)
            spent.add(nm); nm += 1
        # some shared available names (2 holders)
        for _ in range(rng.randint(0, 3)):
            cand = [v for v in range(K) if len(knots[v]) < 8]
            if len(cand) < 2: break
            hs = rng.sample(cand, 2)
            for v in hs: knots[v].append(nm)
            nm += 1
        for v in range(K):
            while len(knots[v]) < 8:
                knots[v].append(nm); nm += 1
        s = System(knots, spent)
        if len(s.avail) < 2: continue
        box = 1
        for x in s.shape: box *= x
        if box > 3_000_000: continue
        r, menu = evaluate(s)
        if s.n_missing() == 0:
            tally['empty table (skipped)'] += 1
            continue
        tally['systems'] += 1
        tally[f"c={min(r['c'],2)}"] += 1
        tally['incomplete'] += r['ill'] > 0
        if r['A'] and r['ill']: bad.append(('A', knots, sorted(spent), r))
        if r['B'] and r['ill']: bad.append(('B', knots, sorted(spent), r))
        if r['c'] >= 2 and r['ill']:
            tally['c>=2 incomplete'] += 1
            if len([b for b in bad if b[0]=='c>=2']) < 3: bad.append(('c>=2', knots, sorted(spent), r))
        if r.get('parity_bad'):
            tally['c=1 off parity rule'] += 1
            if len([b for b in bad if b[0]=='parity']) < 3: bad.append(('parity', knots, sorted(spent), r))
    return tally, bad

if __name__ == '__main__':
    t0 = time.time()
    which = sys.argv[1]
    if which == 'hist':
        tally, bad = hist_stress(int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]))
    else:
        tally, bad = general_stress(int(sys.argv[2]), int(sys.argv[3]))
    print(json.dumps(dict(which=which, args=sys.argv[2:], tally=tally, seconds=round(time.time() - t0, 1))))
    kinds = Counter(b[0] for b in bad)
    print('violations by kind', dict(kinds))
    for b in bad[:12]:
        print(json.dumps(b, default=str))
