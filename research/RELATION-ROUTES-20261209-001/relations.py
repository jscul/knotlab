"""What do newborns and old writes add, counted by relations? The five-name kind read by relation instead of by set.

A kind "a = b (or a != b) forces x ^ y ^ z", every part free, has one pin (a, b) and one relation (rel 0: a = b, 1: a != b).
Under the pin, names whose exclusive-or with a is constant on every allowed state with the pin are forced, and names whose
exclusive-or with each other is constant are tied: they fall into classes. A relation is (pin, rel, a triple of classes)
whose parity is forced; its kinds are its member sets (one name from each class) with every part free. One relation can
hold many sets (a class of k names stands for k sets), so counting sets counts the classes' sizes as well as the facts.

For each of the rate sample's holding histories (146 law A, 41 walk law), regrown to 650 births:
- at the 150-name read and at 650 births, every pin of a kind on the stage (the rate study's kinds at 150 names; the newborn
  study's census at 650 births, each new kind's pin read from its words) is read exactly by the late-kinds study's pin reader
  (`pin_reader.read_pin`, copied here only to also return each relation's classes): the relations with a kind, their
  classes and member kinds. Every census kind must appear under its pin (a code check);
- each relation at 650 births is old when some kind at the 150-name read (ended or not) has its pin and one name in each
  of its classes, and new otherwise;
- each kind new since the 150-name read (the newborn study's list) is a founder of a new relation (made at the first birth
  at which any member of the relation is a kind) or a join (of an old relation, or of a new one after its founders). The
  write that made it (at its made birth) is a newborn's birth or an old write; for a newborn's birth, where the newborn
  sits: in the kind's pin, in one of its classes, or not in the kind;
- the relations at the 150-name read are founded the same way (their first-made members, from the strengthening study's
  trajectories), for the window comparison by relation.
Run from the repository root (one law per process):
  .venv/bin/python -B research/RELATION-ROUTES-20261209-001/relations.py LAW SEEDS OUT.json
"""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import random
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/LATE-KINDS-20261209-001'))
sys.path.insert(0, str(ROOT / 'research/NEWBORN-FACTS-20261209-001'))
import pin_reader as PR   # noqa: E402
import newborns as NB     # noqa: E402
TJ = NB.TJ
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'
NBOUT = ROOT / 'research/NEWBORN-FACTS-20261209-001/out'
lit = PR.lit


def rel_of(cls):
    return 0 if cls.startswith('eq') else 1


def read_pin_classes(st, a, b, rel, names, minrows=64):
    """`pin_reader.read_pin` line for line, also returning each relation's three classes (lists of names)."""
    rng = st.rng
    R = st.X[(st.X[:, a] ^ st.X[:, b]) == rel]
    extra, t = [], 0
    while len(R) + len(extra) < minrows and t < 4 * minrows:
        va = t % 2; t += 1
        if st.solve([lit(a, va), lit(b, va ^ rel)] + [lit(v, rng.random() < 0.5) for v in rng.sample(st.names, 6)]):
            extra.append(st.model())
    if not extra and len(R) == 0:
        if st.solve([lit(a, 0), lit(b, rel)]):
            extra.append(st.model())
    if extra:
        R = np.vstack([R, np.array(extra)]) if len(R) else np.array(extra)
    if len(R) == 0:
        return None
    band = np.array([v for v in names if v != a and v != b], dtype=np.int64)

    def pin(va):
        return [lit(a, va), lit(b, va ^ rel)]

    while True:
        D = R[:, band] ^ R[:, [a]]
        c0 = D[0].copy()
        D ^= D[0]
        groups = {}
        for j in range(len(band)):
            groups.setdefault(D[:, j].tobytes(), []).append(j)
        zero = bytes(len(R))
        new_row = None
        for key, js in groups.items():
            if key == zero:
                for j in js:
                    if st.solve(pin(0) + [lit(int(band[j]), int(c0[j]) ^ 1)]):
                        new_row = st.model()
                        break
            elif len(js) > 1:
                r = js[0]
                for j in js[1:]:
                    c = int(c0[j] ^ c0[r])
                    for vr in (0, 1):
                        if st.solve(pin(0) + [lit(int(band[r]), vr), lit(int(band[j]), vr ^ c ^ 1)]):
                            new_row = st.model(); break
                    if new_row is not None:
                        break
            if new_row is not None:
                break
        if new_row is None:
            break
        R = np.vstack([R, new_row[None, :]])
    reps = [js for key, js in groups.items() if key != zero]
    m = len(R)
    cols = np.array([D[:, js[0]] for js in reps], dtype=np.uint8).reshape(len(reps), m)
    h = np.bitwise_xor.reduce(np.where(cols.astype(bool), st.R64[None, :m], np.uint64(0)), axis=1) \
        if len(reps) else np.zeros(0, dtype=np.uint64)
    o = np.argsort(h, kind='stable'); hs = h[o]
    trip = []
    for i in range(len(reps)):
        tgt = h[i] ^ h[i + 1:]
        pos = np.searchsorted(hs, tgt)
        inside = pos < len(hs)
        hit = np.flatnonzero(inside & (hs[np.where(inside, pos, 0)] == tgt))
        for jj in hit.tolist():
            j = i + 1 + jj
            p = int(pos[jj])
            while p < len(hs) and hs[p] == tgt[jj]:
                k = int(o[p])
                if k > j and np.array_equal(cols[i] ^ cols[j], cols[k]):
                    trip.append((i, j, k))
                p += 1
    relations = []
    for i, j, k in trip:
        kinds, forced_here = [], False
        for x, y, z in product(reps[i], reps[j], reps[k]):
            S = [a, b, int(band[x]), int(band[y]), int(band[z])]
            w = st.words(S)
            par = {int(u[0]) ^ int(u[2]) ^ int(u[3]) ^ int(u[4]) for u in w if (int(u[0]) ^ int(u[1])) == rel}
            if len(par) != 1:
                continue
            forced_here = True
            hit = PR.kind_of(w, S, rel)
            if hit:
                kinds.append(sorted(S))
        if kinds:
            relations.append({'pin': [a, b, rel], 'classes': [sorted(int(band[q]) for q in reps[c]) for c in (i, j, k)],
                              'kinds': sorted(kinds)})
    return {'forced': len(groups.get(zero, [])), 'tied': sum(len(js) * (len(js) - 1) // 2 for js in reps),
            'relations': relations}


def census(st, pins):
    """Every relation with a kind under each pin: {key: relation}, the key being (a, b, rel, the classes' least names)."""
    out, per_pin = {}, {}
    for a, b, rel in sorted(pins):
        res = read_pin_classes(st, a, b, rel, st.names)
        if res is None:
            per_pin[(a, b, rel)] = None
            continue
        per_pin[(a, b, rel)] = {'forced': res['forced'], 'tied': res['tied'], 'relations': len(res['relations'])}
        for r in res['relations']:
            key = (a, b, rel) + tuple(sorted(c[0] for c in r['classes']))
            out[key] = r
    return out, per_pin


def holds(r, S, pin):
    """Does the kind S with this pin have one name in each of the relation's classes?"""
    if tuple(r['pin'][:3]) != tuple(pin):
        return False
    rest = sorted(set(S) - set(pin[:2]))
    cl = [set(c) for c in r['classes']]
    return len(rest) == 3 and any(all(x in c for x, c in zip(perm, cl))
                                  for perm in ((rest[0], rest[1], rest[2]), (rest[0], rest[2], rest[1]), (rest[1], rest[0], rest[2]),
                                               (rest[1], rest[2], rest[0]), (rest[2], rest[0], rest[1]), (rest[2], rest[1], rest[0])))


def norm_pin(pair, cls):
    a, b = sorted(pair)
    return (a, b, rel_of(cls))


def arm_main():
    """The newborn study's scaffold arm (histories at another chance or law, not selected for holding the kind): every kind
    at 650 births grouped into relations, each relation founded by its first-made members. Usage: relations.py arm NAME SEED OUT"""
    name, sd, outp = sys.argv[2], int(sys.argv[3]), sys.argv[4]
    arm = json.loads((NBOUT / f'arm_{name}_{sd}.json').read_text())[0]
    rec = {'arm': name, 'seed': sd, 'stalled_after_births': arm['stalled_after_births']}
    if arm['stalled_after_births'] is None:
        walk = name.startswith('w')
        chance = float(name.lstrip('w'))
        if walk:
            sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
            import grow_walk
            h = grow_walk.grow(sd, 650, chance, 0.5)
        else:
            sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
            import grow_chance
            h = grow_chance.grow(sd, 650, chance)
        start, acc = [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]
        seen = {v for k in start for v in k}
        fresh = set()
        for i, k in enumerate(acc, 1):
            if any(v not in seen for v in k):
                fresh.add(i); seen |= set(k)
        stE = PR.Stage(start + acc, random.Random(sd + 1))
        kinds = arm['kinds']
        pinned = []
        for e in kinds:
            g = NB.grade5(e['set'], {tuple(int(c) for c in w) for w in stE.words(e['set'])})
            pinned.append((tuple(e['set']), norm_pin(g['pair'], g['class'])))
        relE, _ = census(stE, {p for _, p in pinned})
        stE.close()
        made = {tuple(e['set']): e for e in kinds}
        rs = []
        for key, r in relE.items():
            f = founder([made[tuple(S)] for S in r['kinds'] if tuple(S) in made])
            rs.append({'relation': list(key), 'kinds': len(r['kinds']), 'class_sizes': [len(c) for c in r['classes']],
                       'made_at': f['made_at'], 'made_by': 'newborn' if f['made_at'] in fresh else 'old write',
                       'begun_at_a_newborn': f['first_is_newborn']})
        memberE = {tuple(S) for r in relE.values() for S in map(tuple, r['kinds'])}
        rec.update(kinds=len(kinds), relations=rs,
                   defects={'kind not under its pin': sum(S not in memberE for S, _ in pinned),
                            'relation member not a census kind': len(memberE - {S for S, _ in pinned})})
    Path(outp).write_text(json.dumps([rec]) + '\n')
    print(name, sd, len(rec.get('relations', [])), rec.get('defects'), flush=True)


def founder(ms):
    """A relation's founding member: made first, and among those the one with the earliest first change."""
    m0 = min(x['made_at'] for x in ms)
    return min((x for x in ms if x['made_at'] == m0), key=lambda x: x['first_change'])


def parity_forced(s, a, b, rel, x, y, z):
    """Under the pin (a = 0, b = rel; the global flip leaves the parity with a unchanged), is x ^ y ^ z one value on every
    allowed state? None when the pin's relation is not allowed."""
    if not s.solve(assumptions=[lit(a, 0), lit(b, rel)]):
        return None
    m = s.get_model()
    c = int(m[x] > 0) ^ int(m[y] > 0) ^ int(m[z] > 0)
    for bx, by in product((0, 1), repeat=2):
        if s.solve(assumptions=[lit(a, 0), lit(b, rel), lit(x, bx), lit(y, by), lit(z, c ^ 1 ^ bx ^ by)]):
            return False
    return True


def forced_at(stP, m, r):
    """Is the relation's parity forced after the first m births on some triple of its classes' names present then?"""
    a, b, rel = r['pin']
    if not (stP.present(m, a) and stP.present(m, b)):
        return False
    s = stP.solver(m)
    cls = [[v for v in c if stP.present(m, v)] for c in r['classes']]
    return any(parity_forced(s, a, b, rel, x, y, z) for x, y, z in product(*cls))


def first_forced(stP, r, hi):
    """The first birth at which the relation's parity is forced on some triple of its classes (forced stays forced)."""
    if forced_at(stP, 0, r):
        return 0
    L, R = 0, hi
    while R - L > 1:
        mid = (L + R) // 2
        if forced_at(stP, mid, r):
            R = mid
        else:
            L = mid
    return R


def rank(vecs):
    """Rank over two values of bit vectors given as ints."""
    basis = []
    for v in vecs:
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
    return len(basis)


def main():
    if sys.argv[1] == 'arm':
        return arm_main()
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    out = []
    for sd in seeds:
        t0 = time.time()
        nb = json.loads((NBOUT / f'nb_{law}_{sd}.json').read_text())[0]
        start, acc = TJ.regrow(law, sd)
        assert len(acc) == 650
        b150, end = nb['b150'], len(acc)
        fresh = set(nb['fresh_indices'])
        seen = {v for k in start for v in k}
        born = {}
        for i, k in enumerate(acc, 1):
            for v in k:
                if v not in seen:
                    born[i] = v; seen.add(v)
        k150 = rows[sd]['reads']['150']['sets']
        assert rows[sd]['reads']['150']['births'] == b150
        st150 = PR.Stage(start + acc[:b150], random.Random(sd))
        rel150, pins150 = census(st150, {norm_pin(x['pair'], x['class']) for x in k150})
        st150.close()
        # every kind at 650 births with its pin: the kinds at 150 that last (stored pins), and the new ones (pins from words)
        stE = PR.Stage(start + acc, random.Random(sd + 1))
        ended = {tuple(S) for S in nb['kinds_150_not_at_end']}
        pinned_end = [(tuple(x['set']), norm_pin(x['pair'], x['class'])) for x in k150 if tuple(x['set']) not in ended]
        new = nb['new_kinds']
        for e in new:
            ws = {tuple(int(c) for c in w) for w in stE.words(e['set'])}
            g = NB.grade5(e['set'], ws)
            e['pin'] = norm_pin(g['pair'], g['class'])
            pinned_end.append((tuple(e['set']), e['pin']))
        # the pins of the kinds at 650 births and of those at 150 names (for the 150 relations' fates)
        relE, pinsE = census(stE, {p for _, p in pinned_end} | set(pins150))
        stE.close()
        defects = Counter()
        member150 = {tuple(S) for r in rel150.values() for S in map(tuple, r['kinds'])}
        memberE = {tuple(S) for r in relE.values() for S in map(tuple, r['kinds'])}
        defects['kind at 150 not under its pin'] += sum(tuple(x['set']) not in member150 for x in k150)
        defects['relation member at 150 not a census kind'] += len(member150 - {tuple(x['set']) for x in k150})
        defects['kind at 650 not under its pin'] += sum(S not in memberE for S, _ in pinned_end)
        defects['relation member at 650 not a census kind'] += len(memberE - {S for S, _ in pinned_end})
        of = {S: key for key, r in relE.items() for S in map(tuple, r['kinds'])}
        # old or new: some kind at 150 (ended or not) under the same pin with a name in each class
        old = {key: any(holds(r, x['set'], norm_pin(x['pair'], x['class'])) for x in k150) for key, r in relE.items()}
        made = {tuple(e['set']): e for e in new}
        routes150 = {tuple(k['set']): k for k in nb['kinds_150_routes']}
        nbmade150 = {tuple(m['set']): m for m in nb['made']}
        parents = {i: sorted(set(acc[i - 1]) - {n}) for i, n in born.items()}
        stP = NB.Stage(start, acc)

        def describe(key, r, ms):
            """A relation's founder, the write that made it, and the first birth its parity was forced."""
            f = founder(ms)
            m0 = f['made_at']
            F = first_forced(stP, r, end)
            d = {'made_at': m0, 'first_change': f['first_change'], 'made_by': 'newborn' if m0 in fresh else 'old write',
                 'begun_at_a_newborn': f['first_is_newborn'], 'first_forced': F,
                 'forced_by': 'newborn' if F in fresh else ('start' if F == 0 else 'old write')}
            if m0 in fresh:
                n = born[m0]
                d['newborn_in_pin'] = n in key[:2]
                d['copy'] = bool(f.get('twin_of')) or bool(f.get('parent_copy'))
            if F in fresh:
                n = born[F]
                d['forced_newborn_place'] = 'pin' if n in key[:2] else ('class' if any(n in c for c in r['classes']) else 'neither')
                if d['forced_newborn_place'] != 'pin':
                    defects['parity first forced at a newborn birth without the newborn in its pin'] += 1
            if F > m0:
                defects['parity first forced after a kind of it'] += 1
            return d
        # relations at 150: founders by their first-made members (the strengthening study's trajectories)
        r150 = []
        for key, r in rel150.items():
            ms = [dict(routes150[tuple(S)], **nbmade150.get(tuple(S), {})) for S in r['kinds'] if tuple(S) in routes150]
            if not ms:
                defects['relation at 150 with no routed member'] += 1
                continue
            d = describe(key, r, ms)
            # its fate at 650 births: the relations under the same pin holding one of its kinds' triples
            hit = sorted({k2 for k2, r2 in relE.items() for S in r['kinds'] if holds(r2, S, key[:3])})
            d.update(relation=list(key), kinds=len(r['kinds']), class_sizes=[len(c) for c in r['classes']], end_relations=[list(h) for h in hit])
            r150.append(d)
        maps_to = Counter(tuple(h) for d in r150 for h in d['end_relations'])
        for d in r150:
            hs = [tuple(h) for h in d['end_relations']]
            d['fate'] = 'no kind at 650' if not hs else ('split' if len(hs) > 1 else ('merged' if maps_to[hs[0]] > 1 else 'continues'))
            defects['150 relation split'] += d['fate'] == 'split'
        rE = []
        for key, r in relE.items():
            ms = [made[tuple(S)] for S in r['kinds'] if tuple(S) in made]
            rec_r = {'relation': list(key), 'kinds': len(r['kinds']), 'class_sizes': [len(c) for c in r['classes']],
                     'old': old[key], 'new_members': len(ms)}
            if not old[key] and ms:
                rec_r.update(describe(key, r, ms))
                rec_r['parity_at_150'] = rec_r['first_forced'] <= b150
            elif not old[key]:
                defects['new relation with no new member'] += 1
            rE.append(rec_r)
        # rank of the relations under each pin (as sets of classes), and how much the new ones add
        by_pin = {}
        for key, r in relE.items():
            ids = {c[0]: i for i, c in enumerate(sorted({tuple(c) for r2 in relE.values() if r2['pin'] == r['pin'] for c in r2['classes']}))}
            v = sum(1 << ids[c[0]] for c in r['classes'])
            by_pin.setdefault(key[:3], []).append((old[key], v))
        ranks = {'relations': len(relE), 'rank': sum(rank([v for _, v in vs]) for vs in by_pin.values()),
                 'rank_old': sum(rank([v for o, v in vs if o]) for vs in by_pin.values())}
        for e in new:
            S = tuple(e['set'])
            key = of.get(S)
            e['relation'] = list(key) if key else None
            if key is None:
                e['role'] = 'no relation found'
            elif old[key]:
                e['role'] = 'join, old relation'
            elif e['made_at'] == next(x for x in rE if tuple(x['relation']) == key)['made_at']:
                e['role'] = 'founder, new relation'
            else:
                e['role'] = 'join, new relation'
            e['made_by'] = 'newborn' if e['made_at'] in fresh else 'old write'
            if e['made_by'] == 'newborn' and not e['missed_at_150']:
                n = born[e['made_at']]
                p_, q_ = parents[e['made_at']]
                e['newborn_at_made'] = n
                e['newborn_place'] = ('pin' if n in e['pin'][:2] else 'class') if n in e['set'] else 'not in the kind'
                defects['made at a newborn birth, newborn not in the kind'] += e['newborn_place'] == 'not in the kind'
                if e['newborn_place'] == 'class' and key:
                    cl = next(c for c in relE[key]['classes'] if n in c)
                    defects['newborn in a class without both parents in it'] += not (p_ in cl and q_ in cl)
                if e['newborn_place'] == 'pin':
                    other = [v for v in e['pin'][:2] if v != n][0]
                    defects['a parent and the newborn pinned unequal'] += other in (p_, q_) and e['pin'][2] == 1
                e['copy'] = bool(e.get('twin_of')) or bool(e.get('parent_copy'))
            e['class_sizes'] = [len(c) for c in relE[key]['classes']] if key else None
        rec = {'law': law, 'seed': sd, 'b100': nb['b100'], 'b150': b150, 'fresh_indices': nb['fresh_indices'],
               'kinds_150': len(k150), 'kinds_end': len(pinned_end), 'relations_150': r150, 'relations_end': rE,
               'pins_150': len(pins150), 'pins_end': len(pinsE), 'ranks_end': ranks,
               'new_kinds': [{k: e[k] for k in ('set', 'pin', 'relation', 'role', 'made_by', 'made_at', 'first_change',
                                                 'first_is_newborn', 'class_sizes', 'newborn_at_made', 'newborn_place', 'copy') if k in e}
                             for e in new if not e['missed_at_150']],
               'defects': dict(defects), 'seconds': round(time.time() - t0, 1)}
        for sv in stP.solvers.values():
            sv.delete()
        out.append(rec)
        print(sd, len(rel150), len(relE), dict(defects), rec['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
