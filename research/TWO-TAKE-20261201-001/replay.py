"""replay.py: replay a whole-stage solution of roles2.py in the engine (pm.py), steering only the choices the law leaves
open, and stop at the first place the engine departs from the plan.  TWO-TAKE-20261201-001; README.md.

The start is the plan's round-0 laws, read as a structure (pm.from_stars).  The law is pm.Law(ration, treatment
SHORT-TAKES, take MET) exactly as recorded.  The engine forms the groups, the joins, the offshoots and the dealing
itself; the replay only answers its choosers (which allowed shared distinction a short member gives, which eligible
distinction a birth takes), with the plan's choice when the engine offers it.  A departure is recorded with its reason:
a birth the plan lacks, a planned birth not made, a planned choice not offered, or a birth whose inputs differ.

Usage: replay.py PLAN.json [--out OUT.json]  (PLAN: a row of out/targets2.json with result 'sat' and mode 'whole')"""
import sys, json, argparse
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/LAY-TWO-20261201-001'))
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
import pm, stages


def replay(plan, ration='FLOOR0'):
    laws = [tuple(l) for l in stages.get(plan['stage'])]
    n = len(laws)
    R = plan['rounds_of']
    role = {tuple(map(int, k.split(':'))): v for k, v in plan['roles'].items()}
    given = {(int(a), int(b)): int(c) for a, b, c in (s.split(':') for s in plan['given'])}     # (k, x) -> giver
    start = [i for i in range(n) if R[i] == 0]
    S = pm.from_stars([laws[i] for i in start])
    lab = {i: S.labels[i] for i in range(len(S.labels))}           # engine distinction -> label
    knot = {u: i for u, i in enumerate(start)}                     # engine knot -> plan law
    law = pm.Law(ration=ration, treatment='SHORT-TAKES', take='MET', choice='OLDEST')
    log = []
    parents_of = {}
    for k in range(n):
        if R[k] == 0:
            continue
        ps = set()
        for x in laws[k]:
            if role[k, x] == 2:
                ps.add(next(q for q in range(n) if q != k and x in laws[q] and role[q, x] == 1))
            if (k, x) in given:
                ps.add(given[k, x])
        parents_of[k] = frozenset(ps)
    rule_take = {k: [x for x in laws[k] if role[k, x] == 3 and (k, x) not in given] for k in range(n) if R[k] > 0}
    state = {'dep': None}

    def ident(b):
        """the plan law this engine birth is, from its parents and the loose distinctions it received"""
        ps = frozenset(knot.get(p, -1) for p in b['parents'])
        cands = [k for k in parents_of if parents_of[k] == ps and R[k] == S.round + 1]
        for d in b['loose']:
            if d not in lab:          # a fresh distinction of a parent, named now by the plan law that receives it
                p = next(knot[u] for u in b['parents'] if d in S.places[u])
                opts = {x for k in cands for x in laws[k] if role[k, x] == 2 and x in laws[p] and role[p, x] == 1}
                opts -= set(lab.values())
                if len(opts) != 1:
                    return None, 'the loose distinction %d from plan law %d matches %d planned receipts' % (d, p, len(opts))
                lab[d] = opts.pop()
        got = {lab[d] for d in b['loose']}
        cands = [k for k in cands if got <= {x for x in laws[k] if role[k, x] == 2}]
        if len(cands) != 1:
            return None, 'birth with plan parents %s and loose %s matches %d plan laws' % (sorted(ps), sorted(got), len(cands))
        return cands[0], None

    cur = {}

    def choice_of(S_, b):
        cur['b'] = b
        return None

    def chooser(key, cands):
        b = cur['b']
        k, why = ident(b)
        if k is None:
            state['dep'] = state['dep'] or why
            return cands[0]
        labs = [lab.get(c) for c in cands]
        if key[0] == 'short':
            u = key[2]
            want = next((x for x in laws[k] if given.get((k, x)) == knot.get(u)), None)
        else:
            want = rule_take[k][0] if rule_take[k] else None
        if want is None:
            state['dep'] = state['dep'] or 'plan law %d has no %s here but the engine offers %s' % (k, 'given distinction' if key[0] == 'short' else 'take', labs)
            return cands[0]
        if want not in labs:
            state['dep'] = state['dep'] or 'plan law %d wants %s %d; the engine offers %s' % (k, 'given' if key[0] == 'short' else 'take', want, labs)
            return cands[0]
        return cands[labs.index(want)]

    last = max(R)
    for rnd in range(1, last + 2):
        before = S.n_knots
        rec = pm.round_step(S, law, {'chooser': chooser, 'choice_of': choice_of})
        planned = {k for k in range(n) if R[k] == rnd}
        made = []
        for b in rec['births']:
            k, why = ident({'parents': b['parents'], 'loose': b['loose']}) if all(d in lab for d in b['loose']) else (None, 'unnamed loose')
            if k is None:
                # names were fixed during the round; look the birth up again by parents and loose labels
                ps = frozenset(knot.get(p, -1) for p in b['parents'])
                got = {lab.get(d) for d in b['loose']}
                ks = [k2 for k2 in planned if parents_of.get(k2) == ps and got <= {x for x in laws[k2] if role[k2, x] == 2}]
                k = ks[0] if len(ks) == 1 else None
            if k is None or k in made:
                state['dep'] = state['dep'] or 'round %d: the engine makes a %s of plan laws %s with loose %s that the plan lacks' % (
                    rnd, b['kind'], sorted(knot.get(p, -1) for p in b['parents']), sorted(lab.get(d) for d in b['loose']))
                break
            made.append(k)
            knot[b['id']] = k
            ins = [lab.get(d) for d in b['inputs']]
            nfresh = b['f']
            want_old = [x for x in laws[k] if role[k, x] != 1]
            if sorted(ins) != sorted(want_old) or nfresh != sum(1 for x in laws[k] if role[k, x] == 1):
                state['dep'] = state['dep'] or 'round %d: plan law %d has inputs %s and %d fresh; the engine gives %s and %d fresh' % (
                    rnd, k, sorted(want_old), sum(1 for x in laws[k] if role[k, x] == 1), sorted(ins), nfresh)
                break
        log.append({'round': rnd, 'births': len(rec['births']), 'planned': len(planned), 'matched': len(made),
                    'groups': rec['groups'], 'short': rec['short'], 'residual_stall': rec['residual_stall']})
        if state['dep'] is None and set(made) != planned:
            state['dep'] = 'round %d: planned laws %s not made' % (rnd, sorted(planned - set(made)))
        if state['dep'] or rec['stopped'] or not rec['births']:
            break
    # the stage as grown, in plan labels where known
    grown = sorted(tuple(sorted(lab.get(d, -1 - d) for d in S.places[u])) for u in S.knots())
    target = sorted(tuple(sorted(l)) for l in laws)
    return {'stage': plan['stage'], 'start': [laws[i] for i in start], 'start knots': len(start),
            'departure': state['dep'], 'rounds': log, 'grown equals target': grown == target, 'grown': grown}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('--index', type=int, default=0); ap.add_argument('--out')
    a = ap.parse_args()
    plans = [r for r in json.load(open(a.plan)) if r.get('result') == 'sat' and r['mode'] == 'whole' and r['law'] == 'short']
    res = replay(plans[a.index], plans[a.index]['floor'])
    print(json.dumps({k: v for k, v in res.items() if k != 'grown'}, indent=1))
    if a.out:
        json.dump(res, open(a.out, 'w'), indent=1)
