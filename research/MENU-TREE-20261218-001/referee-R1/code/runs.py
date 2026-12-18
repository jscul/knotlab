"""Runs of the law.  Usage:
  runs.py rep SEED            replicate the study's tape SEED and its seeded sample of 40 pairs per state
  runs.py full SEED POLICY    a new run, every candidate pair at every state (POLICY: keep | knotpair | small | block)
Legality of every pair: the law's menu (words.py menu, whose step() asserts permit == nonempty pay); confirmed by pay()
itself, with the count of missing words against the sum-product count, on up to 3 pairs per state (illegal first)."""
import sys, time, json, random, resource
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
from reflib import *
from menu_tree import propagation_rule

mode = sys.argv[1]; seed = int(sys.argv[2]); policy = sys.argv[3] if len(sys.argv) > 3 else 'keep'
STEPS = int(sys.argv[4]) if len(sys.argv) > 4 else 100
rng = random.Random(seed)
crng = random.Random(1000 + seed)
tally = dict(states=0, pairs=0, legal=0, gac_eq=0, exact_eq=0, built_eq=0, study_prop_eq=0, adv3_eq=0, adv4_eq=0,
             empty_table=0, illegal_by_propagation=0, knot_relay_illegal=0, pay_checked=0, pay_eq_menu=0, count_eq=0,
             legal_with_forced=0, forced_bits_total=0, adv_miss_illegal_by_prop=0)
rounds_hist = {}
mism = []
adv_miss = []
t0 = time.time()
h = law.seed(); pairs = []


def draw(h, pairs):
    adj, deg, n, total = law.menu(h)
    if not n:
        return None
    if policy == 'keep':
        elig = sorted(v for v in deg if deg[v])
        x = rng.choice(elig)
        y = rng.choice(sorted(law.positions(adj[x])))
        return x, y
    living, links = net(pairs)
    legal = [(x, y) for (x, y) in candidates(h) if adj[x] >> y & 1]
    if not legal:
        return None
    if policy == 'knotpair':
        return rng.choice(legal)
    if policy == 'small':
        if rng.random() < 0.8:
            key = lambda p: living[law.issue(p[0])] + living[law.issue(p[1])]
            m = min(key(p) for p in legal)
            return rng.choice([p for p in legal if key(p) == m])
        return rng.choice(legal)
    if policy == 'block':
        if rng.random() < 0.8 and len(pairs) > 0:
            T = Tree(living, links)
            share = {}
            for (v, b, m) in T.inc:
                share.setdefault(v, set()).add(b)
            near = [p for p in legal if law.issue(p[0]) == law.issue(p[1]) or
                    share.get(law.issue(p[0]), set()) & share.get(law.issue(p[1]), set())]
            if near:
                return rng.choice(near)
        return rng.choice(legal)
    raise ValueError(policy)


for k in range(1, STEPS + 1):
    tally['states'] += 1
    adj = law.menu(h)[0]
    cands = candidates(h)
    if mode == 'rep' and len(cands) > 40:
        cands = crng.sample(cands, 40)
    rows = []
    for (x, y) in cands:
        legal = bool(adj[x] >> y & 1)
        newp = pairs + [(x, y)]
        living, links = net(newp)
        T = Tree(living, links)
        ec = exact_count(T)
        cons, dom, info = gac(T)
        bl = (build_solution(T, dom) is not None) if cons else False
        r3, r4 = advisor_rules(T)
        sp = propagation_rule(living, [(a, b, None) for a, b in links])
        tally['pairs'] += 1; tally['legal'] += legal
        tally['gac_eq'] += (cons == legal); tally['exact_eq'] += ((ec > 0) == legal); tally['built_eq'] += (bl == legal)
        tally['study_prop_eq'] += (sp == legal); tally['adv3_eq'] += (r3 == legal); tally['adv4_eq'] += (r4 == legal)
        deep = False
        if not legal:
            tally['empty_table'] += info['empty_table']
            if not info['empty_table']:
                deep = True
                tally['illegal_by_propagation'] += 1
                ok, rnd = rounds_to_decide(T)
                rounds_hist[rnd] = rounds_hist.get(rnd, 0) + 1
                tally['knot_relay_illegal'] += (info['knot_relays'] > 0)
                if r3:
                    tally['adv_miss_illegal_by_prop'] += 1
        else:
            nf = sum(1 for d in dom if len(d) == 1)
            tally['legal_with_forced'] += (nf > 0); tally['forced_bits_total'] += nf
        if r3 != legal and len(adv_miss) < 3:
            adv_miss.append(dict(pairs=newp, legal=legal, r3=r3, r4=r4))
        if (cons != legal or (ec > 0) != legal or bl != legal or sp != legal) and len(mism) < 10:
            mism.append(dict(pairs=newp, legal=legal, gac=cons, exact=ec > 0, built=bl, sp=sp))
        rows.append(((0 if deep else (1 if not legal else 2)), x, y, ec))
    # confirm the menu by pay() itself on up to 3 pairs, illegal-by-propagation first
    rows.sort(key=lambda r: r[0])
    for kind, x, y, ec in rows[:2] + [r for r in rows if r[0] == 2][:1]:
        nxt = law.pay(h, x, y, first(k))
        tally['pay_checked'] += 1
        tally['pay_eq_menu'] += (bool(nxt) == bool(adj[x] >> y & 1))
        tally['count_eq'] += ((law_count(nxt) if nxt else 0) == ec)
    d = draw(h, pairs)
    if d is None:
        tally['stopped_at'] = k
        break
    x, y = d
    h = law.pay(h, x, y, first(k)); pairs.append((x, y))
    assert h
tally['seconds'] = round(time.time() - t0, 1)
tally['maxrss_MB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
print(json.dumps(dict(mode=mode, seed=seed, policy=policy, tally=tally, rounds_to_contradiction=rounds_hist,
                      mismatches=mism, advisor_misses=adv_miss, history=pairs)))
