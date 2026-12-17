"""Claim 4: recount from the authors' result files and from an own enumeration."""
import sys, json
from itertools import permutations, combinations
from collections import Counter
from pathlib import Path
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from core import *

HERE = Path(__file__).resolve().parent


def attainable_q2(f):
    """Least set of questions on four slots closed under one payment (q = 2 keeps four names)."""
    names = (1, 2, 3, 4)
    reached = {frozenset()}
    while True:
        add = set()
        for a, b in combinations(names, 2):
            surv = [x for x in names if x not in (a, b)]
            fresh = (5, 6)
            succ = surv + list(fresh)
            for Qs in reached:
                for perm in permutations(succ):
                    mp = dict(zip(names, perm))
                    Qm = frozenset((frozenset(mp[x] for x in g), s) for g, s in Qs)
                    P = pull(Qm, a, b, fresh, f)
                    if P is not None and P not in reached:
                        add.add(P)
        if not add:
            return reached
        reached |= add


def main():
    out = {}
    d = json.loads((HERE.parent / 'direct.json').read_text())
    c = json.loads((HERE.parent / 'constant.json').read_text())
    small = d['small']
    out['direct'] = dict(cases_field=d['cases'], small_keys=len(small), profiles_field=d['profiles'],
                         starts=d['starts'], old_questions=d['old_questions'],
                         recomputed_cases=sum(v['cases'] for v in small.values()) +
                         sum(v['cases'] for v in d['larger'].values()),
                         small_questions=sorted({v['questions'] for v in small.values()}),
                         larger={k: (v['questions'], v['cases']) for k, v in d['larger'].items()},
                         laws_total=sum(v['laws'] for v in small.values()))
    out['constant'] = dict(profiles=len(c['profiles']), counts=c['counts'])
    # own: profiles at q = 2
    profs = alternating_profiles(2)
    H = starts(4)          # the 742 proper four-letter tables, read as incoming rules (payers = bits 0, 1)
    seen = Counter()
    for row in H:
        missing = {(w & 3, w >> 2) for w in range(16) if row[w]}
        R = rule_from_missing(2, missing)
        assert rule_k2(R)
        seen[profile(R)] += 1
    full = profile(rule_from_missing(2, set()))
    out['own_profiles'] = dict(alternating_q2=len(profs), realised_by_742=len(seen),
                               all_realised=set(seen) == set(profs),
                               full_table_profile_already_realised=full in seen,
                               by_domain_size=dict(Counter(sum(v >= 0 for v in p) for p in profs)))
    # own: attainable questions for every profile, including the empty one
    counts = Counter()
    per = {}
    for f in profs:
        A = attainable_q2(f)
        counts[len(A)] += 1
        per[str(f)] = len(A)
    out['own_attainable'] = dict(distribution=sorted(counts.items()))
    # compare per profile with the authors' serialized counts
    auth = {str(tuple(r['demands'])): r['count'] for r in c['profiles']}
    out['own_vs_authors_per_profile'] = all(auth[k] == v for k, v in per.items()) and len(auth) == len(per)
    return out


if __name__ == '__main__':
    print(json.dumps(main(), indent=1, default=str))
