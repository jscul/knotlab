"""branch_take.py MODE OUT.jsonl.gz --starts FILE [--histories K --seed S --rounds R --read ROUNDS --chunk I/C
--seconds T]: the meeting rule with no convention for the take.  EVERY-TAKE-20261201-001; README.md.

The law is the recorded meeting rule MET (engine pm.py of PARTS-MEET-AGAIN-20261124-001A, unchanged): fresh
distinctions only as the arity needs (FLOOR0), short members cancelled with offshoots, release.  Where a birth has
several eligible shared distinctions to take, every one is a branch; a history is one path through the branches.
MODE:
  W1      each eligible distinction equally likely, independently at every take (sampled, K histories a start);
  ROUTES  each in proportion to the number of the parent's met knots that hold it (for a join, of the common met
          knots), which is what the rule itself reads (the advisor's second weighting; sampled);
  NEWEST  the registered convention, through the same hook (a control: it must reproduce the one-block counts);
  DEV     every history that follows the newest choice except at one take, where it takes another candidate
          (exhaustive over takes with two or more candidates, each such history once).
Every take is logged (candidate count, the index taken, its chance under W1 and under ROUTES), so every history's
weight under both, and under "each history once" (the product of candidate counts), can be computed.
Each history runs in its own forked process with a wall-clock limit (the reader's search cannot be interrupted
inside); a history over the limit is recorded as not finished.  Each stage in --read rounds is read: strict bound
triples (wide_reader.py, the outside-take referee's exact reader widened to 127 distinctions), those with a birth
needed, sign pairs (two triples sharing exactly one block, the other four apart), sign-bearing blocks and whether two
of them are disjoint (the advisor's rung), and on sign stages the seeded search (ONE-BLOCK-20261201-001/
screen_seeded.py): the largest set of compatible crossing triples through a sign, and any binding set one layer up."""
import sys, os, json, gzip, random, time, hashlib, itertools, multiprocessing as mp
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/ONE-BLOCK-20261201-001'))
_argv = sys.argv[:]
import pm, forbid as F, wide_reader as RD
import screen_seeded as SS          # truncates sys.argv on import
sys.argv = _argv
LAW = pm.Law(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST')   # the choice is overridden
CENSUS = F.census()


def routes(S, b, cands):
    ps = b['parents']
    if b['kind'] == 'join':
        common = None
        for p in ps:
            m = S.meets(p); common = m if common is None else common & m
        near = (common or set()) - set(ps)
    else:
        near = S.meets(ps[0])
    return [sum(1 for w in near if d in S.places[w]) for d in cands]


def grow(i, mode, R, rng=None, dev=None):
    """Grow start i for R rounds; returns the stages by round and the take log."""
    S = pm.from_stars(F.supports_of(CENSUS[i])); log = []; cur = {}
    def choice_of(S_, b):
        cur['b'] = b; return None
    def chooser(key, cands):
        w = routes(S, cur['b'], cands); k = len(cands); j = len(log)
        if mode == 'W1':
            x = rng.randrange(k)
        elif mode == 'ROUTES':
            x = rng.choices(range(k), weights=w)[0]
        elif mode == 'NEWEST':
            x = k - 1
        else:                                   # DEV: (take index, candidate index) replaces the newest at one take
            x = dev[1] if dev is not None and j == dev[0] else k - 1
        log.append([k, x, round(1 / k, 6), round(w[x] / sum(w), 6) if sum(w) else None])
        return cands[x]
    stages = {}
    for t in range(1, R + 1):
        try:
            r = pm.round_step(S, LAW, {'chooser': chooser, 'choice_of': choice_of})
        except pm.GuardStop:
            stages['outcome'] = 'guard'; break
        stages[t] = (tuple(tuple(sorted(S.places[u])) for u in S.knots()), S.n_start, S.n_distinctions,
                     max(len(x) for x in S.holders))
        if r['stopped'] or r['residual_stall'] or not r['births']:
            stages['outcome'] = 'stopped'; break
    return stages, log


def read(st, n_start):
    rd = RD.read_stage(st, n_start)
    T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in x['blocks']), key=sorted)) for x in rd['hits']))
    row = {'triples': len(T), 'with a birth needed': sum(1 for x in rd['hits'] if any(j >= n_start for j in x['needed'])),
           'sign pairs': rd['sign_pairs'], 'pairs sharing two blocks': rd['pairs_sharing_two_blocks']}
    sb = [frozenset(b) for b in rd['sign_blocks']]
    row['sign-bearing blocks'] = len(sb)
    row['two disjoint sign-bearing blocks'] = any(not (a & c) for a, c in itertools.combinations(sb, 2))
    if rd['sign_pairs']:
        sc = SS.seeded(T, budget=2_000_000)
        row.update({'most compatible': sc['most compatible triples'], 'binding sets': sc['any binding set'],
                    'screen finished': sc['finished']})
        if sc['most compatible triples'] >= 4 or sc['any binding set'] or row['two disjoint sign-bearing blocks']:
            row['stage'] = st
    return row


def history(job, R, reads, seed, q):
    i, mode, h, dev = job
    rng = random.Random(f'{seed}-{mode}-{i}-{h}')
    stages, log = grow(i, mode, R, rng, dev)
    rec = {'start': i, 'mode': mode, 'history': h, 'deviation': dev, 'outcome': stages.pop('outcome', 'rounds done'),
           'takes': log, 'rounds': []}
    for t in sorted(stages):
        st, n_start, n, hold = stages[t]
        row = {'round': t, 'knots': len(st), 'distinctions': n, 'most holders': hold,
               'stage hash': hashlib.sha1(json.dumps(sorted(st)).encode()).hexdigest()[:16]}
        if t in reads:
            row.update(read(st, n_start) if n <= 127 else {'not read': 'size'})
        rec['rounds'].append(row)
    q.put(rec)


def deviations(i, R):
    """every (take index, alternative) of the newest history of start i, at takes with two or more candidates"""
    _, log = grow(i, 'NEWEST', R)
    return [(j, x) for j, (k, chosen, *_) in enumerate(log) if k >= 2 for x in range(k) if x != chosen]


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    get = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
    K, seed, R, secs = get('--histories', 10), get('--seed', 20261203), get('--rounds', 12), get('--seconds', 600)
    reads = set(map(int, get('--read', '1,2,3,4,5,6,7,8,9,10,11,12').split(',')))
    starts = json.load(open(args[args.index('--starts') + 1]))
    if mode == 'DEV':
        jobs = [(i, 'DEV', n, d) for i in starts for n, d in enumerate([None] + deviations(i, R))]
    elif mode == 'NEWEST':
        jobs = [(i, 'NEWEST', 0, None) for i in starts]
    else:
        jobs = [(i, mode, h, None) for i in starts for h in range(K)]
    if '--chunk' in args:
        ci, cn = map(int, args[args.index('--chunk') + 1].split('/')); jobs = jobs[ci::cn]
    ctx = mp.get_context('fork')
    with gzip.open(out, 'wt') as f:
        for job in jobs:
            q = ctx.Queue(); p = ctx.Process(target=history, args=(job, R, reads, seed, q)); t0 = time.time()
            p.start(); rec = None
            while rec is None and time.time() - t0 < secs:
                try:
                    rec = q.get(timeout=1)
                except Exception:
                    if not p.is_alive() and q.empty():
                        break
            p.join(5)
            if p.is_alive():
                p.kill(); p.join()
            if rec is None:
                rec = {'start': job[0], 'mode': job[1], 'history': job[2], 'deviation': job[3], 'outcome': 'not finished (time)'}
            rec['seconds'] = round(time.time() - t0, 1)
            f.write(json.dumps(rec, default=list) + '\n'); f.flush()
