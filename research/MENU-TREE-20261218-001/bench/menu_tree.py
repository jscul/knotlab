"""Is the law's menu a function of its block tree, in closed form?

For every state and every candidate pair (two knots with living names; one representative name each) compare:
  law      words.py: paying the pair leaves a nonempty missing table;
  local    BEYOND-EIGHT's local tables on the state after the payment, solved exactly over the incidence bits;
  advisor  the advisor's closed form (see preregistration.md);
  forced   the generalisation with forced blocks.
"""
import sys, os, json, itertools, random, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
from fflib import state, blocks, law, P
from histories import histories


def network(pairs):
    R = len(pairs) + 1
    living = [8] + [6] * len(pairs)
    links = []
    for k, (x, y) in enumerate(pairs, 1):
        a, b = law.issue(x), law.issue(y)
        living[a] -= 1; living[b] -= 1
        links += [(a, k, None), (b, k, None)]
    return living, links


def block_data(R, links):
    bl = blocks(R, links)
    inc = []                                      # (knot, block index, links of the knot in the block)
    for bi, B in enumerate(bl):
        for v in B['rules']:
            m = sum(1 for e in B['links'] if v in links[e][:2])
            inc.append((v, bi, m))
    return bl, inc


def rule_rows(l, mask_y):
    """Incidence rows allowed at a rule with l living letters: some living letters make (x, y) even, not zero, not mask."""
    k = len(mask_y)
    allowed = set()
    for y in itertools.product((0, 1), repeat=k):
        sy = sum(y)
        for wx in range(l + 1):
            if (wx + sy) % 2:
                continue
            n_x = 1 if wx in (0, l) else 2          # at least two words of weight wx when 0 < wx < l
            excl = 0
            if wx == 0 and sy == 0:
                excl += 1
            if wx == l and tuple(y) == mask_y:
                excl += 1
            if l == 0:
                excl = min(excl, 1)
            if n_x - excl > 0:
                allowed.add(tuple(y)); break
    return allowed


def local_nonempty(living, links):
    """Exact: is BEYOND-EIGHT's local-table system satisfiable (missing table nonempty)?  Dynamic programme on the
    block-and-rule tree: each node returns the values of its parent incidence bit that its subtree can support."""
    R = len(living)
    bl, inc = block_data(R, links)
    rule_inc = {v: [k for k, (u, b, m) in enumerate(inc) if u == v] for v in range(R)}
    block_inc = {bi: [k for k, (u, b, m) in enumerate(inc) if b == bi] for bi in range(len(bl))}
    rows = {v: rule_rows(living[v], tuple(inc[k][2] % 2 for k in rule_inc[v])) for v in range(R)}
    sys.setrecursionlimit(100000)

    def rule_feasible(v, parent_k):
        child_sets = {}
        for k in rule_inc[v]:
            if k == parent_k:
                continue
            child_sets[k] = block_feasible(inc[k][1], k)
        out = set()
        for y in rows[v]:
            ok = True
            pv = None
            for i, k in enumerate(rule_inc[v]):
                if k == parent_k:
                    pv = y[i]
                elif y[i] not in child_sets[k]:
                    ok = False; break
            if ok:
                out.add(pv)
        return out

    def block_feasible(bi, parent_k):
        target = (len(bl[bi]['rules']) - 1) % 2
        free, fixed = False, 0
        for k in block_inc[bi]:
            if k == parent_k:
                continue
            fs = rule_feasible(inc[k][0], k)
            if not fs:
                return set()
            if len(fs) == 2:
                free = True
            else:
                fixed ^= next(iter(fs))
        if free:
            return {0, 1}
        return {target ^ fixed}

    return bool(rule_feasible(0, None))


def advisor_rule(living, links, generalised=False):
    R = len(living)
    bl, inc = block_data(R, links)
    nb = {v: [(b, m) for (u, b, m) in inc if u == v] for v in range(R)}
    forced = set()
    for v in range(R):
        if living[v] == 1 and len(nb[v]) == 1:
            return False
        if living[v] == 0:
            if len(nb[v]) == 1:
                return False
            if len(nb[v]) == 2:
                if all(m % 2 for b, m in nb[v]):
                    return False
                if all(m % 2 == 0 for b, m in nb[v]):
                    forced.add(v)
    if not generalised:
        for bi, B in enumerate(bl):
            if len(B['rules']) == 2 and all(v in forced for v in B['rules']):
                return False
        return True
    for bi, B in enumerate(bl):
        if all(v in forced for v in B['rules']):
            return False
    return True


def propagation_rule(living, links):
    """No empty local table, and unit propagation of forced incidence bits through rules and blocks finds no contradiction."""
    R = len(living)
    bl, inc = block_data(R, links)
    rule_inc = {v: [k for k, (u, b, m) in enumerate(inc) if u == v] for v in range(R)}
    block_inc = {bi: [k for k, (u, b, m) in enumerate(inc) if b == bi] for bi in range(len(bl))}
    rows = {v: rule_rows(living[v], tuple(inc[k][2] % 2 for k in rule_inc[v])) for v in range(R)}
    if any(not r for r in rows.values()):
        return False
    val = {}
    changed = True
    while changed:
        changed = False
        for v in range(R):
            ks = rule_inc[v]
            cand = [r for r in rows[v] if all(val.get(k, r[i]) == r[i] for i, k in enumerate(ks))]
            if not cand:
                return False
            for i, k in enumerate(ks):
                vals = {r[i] for r in cand}
                if len(vals) == 1 and k not in val:
                    val[k] = vals.pop(); changed = True
        for bi, ks in block_inc.items():
            target = (len(bl[bi]['rules']) - 1) % 2
            unknown = [k for k in ks if k not in val]
            s_ = sum(val[k] for k in ks if k in val) % 2
            if not unknown and s_ != target:
                return False
            if len(unknown) == 1:
                val[unknown[0]] = (target - s_) % 2; changed = True
    return True


def candidates(h, pairs):
    names = sorted(law.labels(h))
    by = {}
    for x in names:
        by.setdefault(law.issue(x), []).append(x)
    R = len(pairs) + 1
    out = []
    for a in range(R):
        for b in range(a, R):
            if a == b:
                if len(by.get(a, [])) >= 2:
                    out.append((by[a][0], by[a][1]))
            elif by.get(a) and by.get(b):
                out.append((by[a][0], by[b][0]))
    return out


SAMPLE = 40          # candidate pairs per state along a run (seeded sample; every pair in the five-payment census)


def check_state(pairs, h, tally, mism, rng):
    cands = candidates(h, pairs)
    if rng is not None and len(cands) > SAMPLE:
        cands = rng.sample(cands, SAMPLE)
    adj = law.menu(h)[0]
    for x, y in cands:
        lawv = bool(adj[x] >> y & 1)             # the law's menu: legal exactly when the payment leaves a nonempty table
        newp = list(pairs) + [(x, y)]
        living, links = network(newp)
        loc = local_nonempty(living, links)
        adv = advisor_rule(living, links)
        frc = advisor_rule(living, links, generalised=True)
        prp = propagation_rule(living, links)
        tally['propagation_agrees'] = tally.get('propagation_agrees', 0) + (prp == lawv)
        if prp != lawv and len(mism.setdefault('propagation', [])) < 8:
            mism['propagation'].append(dict(history=[list(p) for p in list(pairs) + [(x, y)]], law=lawv, rule=prp,
                                            living=living, links=[[a, b] for a, b, _ in links]))
        tally['pairs'] += 1
        tally['local_agrees'] += (loc == lawv)
        tally['advisor_agrees'] += (adv == lawv)
        tally['forced_agrees'] += (frc == lawv)
        tally['legal'] += lawv
        for name, v in (('local', loc), ('advisor', adv), ('forced', frc)):
            if v != lawv and len(mism[name]) < 8:
                mism[name].append(dict(history=[list(p) for p in newp], law=lawv, rule=v, living=living,
                                       links=[[a, b] for a, b, _ in links]))


def main(which):
    t0 = time.time()
    tally = dict(pairs=0, legal=0, local_agrees=0, advisor_agrees=0, forced_agrees=0, states=0)
    mism = {'local': [], 'advisor': [], 'forced': []}
    if which == 'five':
        seen = set()
        for hst in histories(5):
            if hst and hst[-1] == 'refused':
                continue
            for k in range(len(hst) + 1):
                pre = tuple(map(tuple, hst[:k]))
                if pre in seen:
                    continue
                seen.add(pre)
                h = state(list(pre))
                tally['states'] += 1
                check_state(list(pre), h, tally, mism, None)
    else:
        seed = int(which)
        rng = random.Random(seed)
        crng = random.Random(1000 + seed)
        h = law.seed(); pairs = []
        for k in range(1, 101):
            tally['states'] += 1
            check_state(pairs, h, tally, mism, crng)
            adj, deg, n, total = law.menu(h)
            elig = sorted(v for v in deg if deg[v])
            x = rng.choice(elig)
            y = rng.choice(sorted(law.positions(adj[x])))
            h = law.pay(h, x, y, 9 + 6 * (k - 1)); pairs.append((x, y))
    tally['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(dict(which=which, tally=tally, mismatches=mism)), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
