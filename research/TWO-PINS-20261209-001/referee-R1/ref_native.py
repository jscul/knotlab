"""Referee R1, Part 2: the native census recomputed with own forced-space code and own readers.

For one history at read 200:
- the native five-name sets (FIVE-LEAST out/native.json, read as data) are re-read (24 words, the class, parts free);
- kinds in a row: pin-triple rows (the study's rule) and also triple-triple rows (the second's pinned pair inside the
  first's triple) and same-pin rows, each seven-name set read exactly;
- for chosen pin pairs (the study's own recorded seeded and control pairs), the exact forced spaces under P1, P2 and
  both (ref_lib.ForcedSpace, Minisat22), the new rank, a check of every stored label (forced, value, independent modulo
  the single-pin span), whether any weight-2 or weight-4 forced vector was left unlabelled, and an exhaustive search of
  every forced four-name parity with exactly one pinned name and three other names (pin-triple form) or, for overlapping
  pins, with no pinned name (triple-triple form), lying in neither single-pin space, each set read exactly;
- B394-type tallies: units u ^ a = 1 (a = P1's first name, u not pinned) above the single-pin span under two equal pins.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/TWO-PINS-20261209-001/referee-R1/ref_native.py HISTORY NSEED NCTRL OUT.json [--overlap]
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref_lib as R      # noqa: E402

ROOT = HERE.parents[2]
FL = ROOT / 'research/FIVE-LEAST-20261209-001'
H = {f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)}
H.update({f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10)})
MISS = {
    'eq_same': lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) != w[0],
    'eq_opp': lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) == w[0],
    'neq': lambda w: w[0] != w[1] and (w[2] ^ w[3] ^ w[4]) != w[0],
}


def stage_at(name, read=200):
    h = json.loads(gzip.decompress((ROOT / H[name]).read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    cut = next(i for i, k in enumerate(kn) if max(k) >= read)
    return kn[:cut]


class Census:
    def __init__(self, knots, seed=5):
        self.knots = knots
        self.rd = R.Reader(knots)
        self.rng = random.Random(seed)
        self.cache = {}

    def space(self, pins):
        key = tuple(sorted(pins))
        if key not in self.cache:
            self.cache[key] = R.ForcedSpace(self.knots, list(pins), self.rng)
        return self.cache[key]

    def two_pin(self, P1, P2, labels=None, overlap=False, min_size=5):
        V1, V2, V12 = self.space([P1]), self.space([P2]), self.space([P1, P2])
        base = {}
        for v in V1.V:
            R.insert(v, base)
        for v in V2.V:
            R.insert(v, base)
        # V1 and V2 vectors are over the same name index (same stage) -> comparable
        assert V1.names == V12.names == V2.names
        new_rank = V12.dim - len(base)
        assert all(V12.forced([V12.names[i] for i in range(V12.n) if v >> i & 1]) for v in base.values()), 'base not in V12'
        pinned = {P1[0], P1[1], P2[0], P2[1]}
        res = {'new_rank': new_rank, 'dim1': V1.dim, 'dim2': V2.dim, 'dim12': V12.dim}
        names = V12.names
        sig = V12.sig
        # all forced ties and four-name parities (exact, from signatures)
        bysig = {}
        for v in names:
            bysig.setdefault(sig[v], []).append(v)
        ties = [tuple(p) for vs in bysig.values() for p in combinations(vs, 2)]
        pair_by = {}
        for u, v in combinations(names, 2):
            pair_by.setdefault(sig[u] ^ sig[v], []).append((u, v))
        # rank of the span of base + every forced weight-2 and weight-4 vector, above base
        span = dict(base)
        for t in ties:
            R.insert(V12.vec(t), span)
        n4 = 0
        for key, prs in pair_by.items():
            if key == 0 or len(span) - len(base) >= new_rank:
                continue
            for (u, v), (w, z) in combinations(prs, 2):
                if len({u, v, w, z}) == 4:
                    n4 += 1
                    R.insert(V12.vec((u, v, w, z)), span)
                    if len(span) - len(base) >= new_rank:
                        break
        res['labelable_rank'] = len(span) - len(base)
        # check the study's labels
        if labels is not None:
            lb = dict(base); ok_forced = ok_value = indep = 0
            for f in labels['facts']:
                nm = f['names']
                if V12.forced(nm):
                    ok_forced += 1
                if V12.value(nm) == f['value']:
                    ok_value += 1
                if R.insert(V12.vec(nm), lb):
                    indep += 1
            res['labels'] = {'n': len(labels['facts']), 'forced': ok_forced, 'value_ok': ok_value, 'independent': indep,
                             'unlabelled_study': labels['unlabelled'], 'new_rank_study': labels['new_rank']}
        # exhaustive: every forced four-name parity T (any number of pinned names) in neither single-pin space whose set
        # S = pinned names + T carries exactly three independent forced conditions under both pins (the two pins and T:
        # |S| - rank of the names' signatures over S == 3, an exact necessary condition for the three-condition form);
        # each such S is then read exactly on the unpinned stage (words, every part with one name fewer).
        found = []
        targets = set()
        for key, prs in pair_by.items():
            if key == 0 or len(prs) < 2:
                continue
            for (u, v), (w, z) in combinations(prs, 2):
                if len({u, v, w, z}) == 4:
                    targets.add(tuple(sorted((u, v, w, z))))
        res['forced_4'] = len(targets)
        cand = [T for T in targets if not V1.forced(T) and not V2.forced(T) and not set(T) <= pinned]
        res['forced_4_not_single'] = len(cand)

        def srank(S):
            b = {}
            for x in S:
                R.insert(sig[x], b)
            return len(b)
        sets = {}
        for T in cand:
            S = tuple(sorted(pinned | set(T)))
            if len(S) < min_size:
                continue
            if S in sets:
                sets[S].append(T); continue
            if len(S) - srank(S) == 3:
                sets[S] = [T]
        res['three_condition_sets'] = len(sets)
        hits = []
        for S, Ts in sets.items():
            n, free, parts = self.rd.implied(list(S))
            found.append((len(S), n, free))
            if free and n == 2 ** len(S) - 2 ** (len(S) - 3):
                # is the missed set exactly {both pins hold, T at the other value}?
                T0 = Ts[0]; val = V12.value(T0)
                miss = R.full_words(S) - self.rd.words(list(S))
                pos = {x: i for i, x in enumerate(S)}
                exact = all((int(w[pos[P1[0]]]) ^ int(w[pos[P1[1]]])) == P1[2] and (int(w[pos[P2[0]]]) ^ int(w[pos[P2[1]]])) == P2[2]
                            and (sum(int(w[pos[x]]) for x in T0) & 1) != val for w in miss)
                hits.append({'set': list(S), 'size': len(S), 'allowed': n, 'exact_form': exact, 'value': val,
                             'parities': [list(T) for T in Ts],
                             'pinned_in_parity': [len(set(T) & pinned) for T in Ts],
                             'in_base': [R.reduce(V12.vec(T), dict(base)) == 0 for T in Ts]})
        res['three_condition_read'] = dict(Counter(f'{a} names, {b} words, parts free {c}' for a, b, c in found))
        for h in hits:
            h['free_in_parity'] = 4 - min(h['pinned_in_parity'])
        res['implied'] = hits
        res['implied_by_form'] = dict(Counter(f"{h['size']} names, {h['free_in_parity']} free in parity" for h in hits))
        # B394-type units
        a = P1[0]
        units = [u for u in names if u not in pinned and V12.forced((a, u)) and V12.value((a, u)) == 1
                 and R.reduce(V12.vec((a, u)), dict(base)) != 0]
        ub = dict(base); urank = 0
        for u in units:
            urank += R.insert(V12.vec((a, u)), ub)
        eq = P1[2] == 0 and P2[2] == 0
        res['units'] = units
        res['unit_rank'] = urank
        res['b394_pair'] = eq and urank >= 2
        kset = {tuple(sorted(k)) for k in self.knots}
        uset = set(units)
        res['b394_carrier_any'] = eq and urank >= 2 and any(len(set(k) & uset) >= 2 for k in kset)
        return res


def kinds_of(hist, rd):
    nat = [r for r in json.loads((FL / 'out/native.json').read_text()) if r['history'] == hist]
    out = []
    for r in nat:
        cls, a, b = r['classes'][0]
        tri = [v for v in r['set'] if v not in (a, b)]
        S = [a, b] + tri
        w = rd.words(S)
        want = {''.join(map(str, x)) for x in product((0, 1), repeat=5) if not MISS[cls](x)}
        parts = [len(rd.words([u for u in S if u != x])) for x in S]
        out.append({'set': r['set'], 'class': cls, 'pair': [a, b], 'triple': tri, 'class_ok': w == want,
                    'parts_free': all(p == 16 for p in parts)})
    return out


def in_a_row(kinds, rd):
    rows = []
    seen = set()
    for i, K1 in enumerate(kinds):
        for j, K2 in enumerate(kinds):
            if i == j:
                continue
            P2 = set(K2['pair'])
            forms = []
            for p in K1['pair']:
                for q in K1['triple']:
                    if P2 == {p, q}:
                        forms.append(('pin-triple', q, K1['pair'] + [v for v in K1['triple'] if v != q]))
            if P2 <= set(K1['triple']):
                for q in sorted(P2):
                    forms.append(('triple-triple', q, [v for v in K1['pair'] + K1['triple'] if v != q]))
            if P2 == set(K1['pair']):
                forms.append(('same-pin', None, None))
            for kind, q, first5 in forms:
                rec = {'form': kind, 'first': K1['set'], 'second': K2['set'], 'classes': [K1['class'], K2['class']], 'middle': q}
                if kind == 'same-pin':
                    rows.append(rec); continue
                S7 = first5 + K2['triple']
                if len(set(S7)) < 7:
                    rec['overlapping'] = True; rows.append(rec); continue
                key = (kind, tuple(sorted(S7)))
                if key in seen:
                    continue
                seen.add(key)
                n, free, parts = rd.implied(S7)
                rec.update(seven=S7, allowed=n, parts_free=free, parts=parts)
                rows.append(rec)
    return rows


def main():
    hist, nseed, nctrl, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    overlap_arm = '--overlap' in sys.argv
    min_size = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--min-size=')), 5))
    t0 = time.time()
    kn = stage_at(hist)
    C = Census(kn)
    res = {'history': hist, 'knots': len(kn), 'names': len({v for k in kn for v in k})}
    kinds = kinds_of(hist, C.rd)
    res['kinds'] = len(kinds); res['kinds_class_ok'] = sum(k['class_ok'] and k['parts_free'] for k in kinds)
    res['in_a_row'] = in_a_row(kinds, C.rd)
    print(hist, 'kinds', len(kinds), 'ok', res['kinds_class_ok'], 'rows', Counter(r['form'] for r in res['in_a_row']),
          round(time.time() - t0, 1), flush=True)
    study = json.loads((ROOT / f'research/TWO-PINS-20261209-001/out/native_{hist}.json').read_text())
    # the study's seeded list, recomputed by the referee's own rule, compared with the stored one
    mine = set()
    for K in kinds:
        P1 = (min(K['pair']), max(K['pair']), 0 if K['class'] != 'neq' else 1)
        for x, y in combinations(K['triple'], 2):
            for s2 in (0, 1):
                mine.add((P1, (x, y, s2)))
    theirs = {(tuple(r['P1']), tuple(r['P2'])) for r in study['seeded']}
    res['seeded_list_equal'] = mine == theirs
    res['seeded_count'] = len(theirs)
    rng = random.Random(20261209)
    seeded = study['seeded'] if nseed >= len(study['seeded']) else rng.sample(study['seeded'], nseed)
    control = study['control'] if nctrl >= len(study['control']) else rng.sample(study['control'], nctrl)
    res['seeded'] = []; res['control'] = []
    for part, rows in (('seeded', seeded), ('control', control)):
        for r in rows:
            P1, P2 = tuple(r['P1']), tuple(r['P2'])
            x = C.two_pin(P1, P2, labels=r['facts'], min_size=min_size)
            x.update(P1=list(P1), P2=list(P2), study_b394=r['facts'].get('b394_pair'),
                     study_b394_carrier=r['facts'].get('b394_pair_with_carrier'))
            # re-read a sample of the study's labelled facts' sets
            reread = []
            for f in r['facts']['facts'][:6]:
                if 'allowed' in f:
                    n, free, _ = C.rd.implied(f['set'])
                    reread.append([f['allowed'] == n, f['implied_knot'] == free])
            x['reread_ok'] = sum(a and b for a, b in reread); x['reread_n'] = len(reread)
            res[part].append(x)
            print(part, P1, P2, {k: x[k] for k in ('new_rank', 'labelable_rank', 'labels', 'forced_4',
                                                     'forced_4_not_single', 'three_condition_sets', 'implied_by_form',
                                                     'unit_rank', 'b394_pair', 'study_b394')},
                  round(time.time() - t0, 1), flush=True)
    if overlap_arm:
        res['overlap'] = []
        kmax = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--overlap-kinds=')), 10 ** 6))
        okinds = kinds if len(kinds) <= kmax else random.Random(11).sample(kinds, kmax)
        rg = next((a.split('=')[1] for a in sys.argv if a.startswith('--overlap-range=')), None)
        if rg:
            i, j = map(int, rg.split(':'))
            okinds = kinds[i:j]
        res['overlap_kinds'] = len(okinds)
        for K in okinds:
            P1 = (min(K['pair']), max(K['pair']), 0 if K['class'] != 'neq' else 1)
            a = P1[0]
            for t in K['triple']:
                for s2 in (0, 1):
                    P2 = (min(a, t), max(a, t), s2)
                    x = C.two_pin(P1, P2, overlap=True, min_size=min_size)
                    x.update(P1=list(P1), P2=list(P2), kind=K['set'])
                    res['overlap'].append(x)
                    print('overlap', P1, P2, {k: x[k] for k in ('new_rank', 'forced_4', 'forced_4_not_single',
                                                                  'three_condition_sets', 'implied_by_form')},
                          round(time.time() - t0, 1), flush=True)
    res['seconds'] = round(time.time() - t0, 1)
    C.rd.close()
    Path(outp).write_text(json.dumps(res) + '\n')
    print('done', res['seconds'])


if __name__ == '__main__':
    main()
