"""Regrow one stored history to N names and class every offer the gate refuses as structural or order-only, and split the
order-only ones three ways (the advisor's split, 2026-12-10):
- avoidable: S + k + U (U the triples S + k forces to a knot's six words) can be peeled back to S, so writing U first in
  some order, then k, passes the gate (held pairs not checked);
- not through S: S + k + U has a single-write order, but none that runs through S;
- blocked for ever: S + k + U holds a set of knots each implied by the rest, so no faithful stage containing S + k has a
  single-write order (proof.md, Lemma 2).

A refused offer k at stage S is order-only when S + k, with the unwritten triples it forces to a knot's six words written
too, is faithful (`wholes.closure_faithful`): the whole S + k holds together, and the gate refused it only because a knot's
fact appeared before it was written. Otherwise it is structural: S + k leaves no state, ties a pair, or removes a mixed word
from three names, and since missing words only grow as knots are added, no faithful stage contains S + k.
The regrown births must equal the stored history's (the known answer); a mismatch is recorded.
One law per process, since the walk law patches the shared growth module:
  .venv/bin/python -B research/ORDER-FREE-20261210-001/refusals2.py LAW SEED N
"""
from collections import Counter
from pathlib import Path
import gzip
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STORED = ROOT / 'research/LATE-KINDS-20261209-001/histories'


class Done(Exception):
    pass


def main():
    law, seed, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if law == 'W':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk as mod
        mod.STOP[0] = 0.5
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance as mod
    sys.path.insert(0, str(HERE))
    import wholes as W
    import reorder as RO
    growth = mod.growth
    start = ((0, 1, 2),)
    accepted, width, tally, implied_sizes = [], [3], Counter(), Counter()
    split, core_sizes = Counter(), Counter()
    t0 = time.time()

    def trace(batch, ok, reason):
        (t,) = batch
        fresh = t[-1] >= width[0]
        if ok:
            accepted.append(list(t)); width[0] = max(width[0], t[-1] + 1)
            if width[0] > N:
                raise Done
            return
        cf, r = W.closure_faithful(list(start) + [tuple(k) for k in accepted] + [tuple(t)])
        kind = 'order_only' if cf else ('no_state' if not r['sat'] else ('tie' if r['forced'] else 'mixed'))
        tally['|'.join((reason, 'fresh' if fresh else 'old', kind))] += 1
        if cf:
            implied_sizes[len(r['implied'])] += 1
            S = list(start) + [tuple(k) for k in accepted]
            closure = S + [tuple(t)] + [tuple(u) for u in r['implied']]
            core = RO.self_implying_core(closure)
            if core:
                split['blocked_for_ever'] += 1
                core_sizes[len(core)] += 1
            else:
                # peel only the new knots, keeping S
                new = [tuple(t)] + [tuple(u) for u in r['implied']]
                Sset = set(S)
                R = list(closure)
                while True:
                    cand = [k for k in R if k not in Sset]
                    if not cand:
                        break
                    imp = set(W.implied_among(R, cand))
                    free = [k for k in cand if k not in imp]
                    if not free:
                        break
                    R = [k for k in R if k not in set(free)]
                split['avoidable' if all(k in Sset for k in R) else 'not_through_S'] += 1

    try:
        growth.generate(start, 'pair', 1, 0.9, seed, 10 ** 5, trace=trace)
    except Done:
        pass
    stored = json.loads(gzip.decompress((STORED / f'{law}_{seed}.json.gz').read_bytes()))['accepted']
    accepted = accepted[:-1]                      # the last birth brought name N + 1
    same = stored[:len(accepted)] == accepted
    print(json.dumps({'law': law, 'seed': seed, 'N': N, 'births': len(accepted), 'same_as_stored': same,
                      'tally': dict(sorted(tally.items())), 'implied_per_order_only': dict(sorted(implied_sizes.items())),
                      'order_only_split': dict(split), 'core_sizes': dict(sorted(core_sizes.items())),
                      'seconds': round(time.time() - t0, 1)}))


if __name__ == '__main__':
    main()
