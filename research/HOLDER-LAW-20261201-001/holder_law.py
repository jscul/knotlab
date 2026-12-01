"""holder_law.py FORM OUT.jsonl [--sample K --seed S] [--chunk I/C] [--rounds R] [--upto F]: the tower's first layer under a
growth law that adds holders.  HOLDER-LAW-20261201-001; README.md.

FORM:
  QO  rule Q (A235, A236; the frozen engine research/ONE-PARENT-REREAD-20261123-001/thread_checks/rule_q_engine.py):
      a one-parent birth also takes one of its parent's shared distinctions, the oldest (convention O)
  QN  the same with the newest shared distinction (convention N)
  QB  rule Q (convention O) under the arity floor (A130): a join of three or more parents gets only the fresh
      distinctions its arity requires
For each sampled census start: up to R rounds; every stage of at most F distinctions is read by ONE-RULE's strict search
(strict_blocks.py: three disjoint blocks of three, none holding two places of one knot, majorities taking exactly the
six not-all-equal words, none read at a knot).  Recorded per stage: strict bound triples, those with every law needed,
those with a birth needed, whether two strict bound triples of different block rosters share a block (the first step
toward two layers), the most holders of a distinction, and whether any re-reading birth has occurred."""
import sys, json, random, time, itertools, signal
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research' / 'ONE-PARENT-REREAD-20261123-001' / 'thread_checks'))
sys.path.insert(0, str(ROOT / 'research' / 'ONE-RULE-20261130-001'))
import os
os.chdir(ROOT)                                            # the engine resolves its library path from the repository root
import rule_q_engine as QE
import strict_blocks as SB
F = SB.RB.forbid


class QB(QE.Q):
    """rule Q under the arity floor: births of three or more parents get max(0, 3 - inputs) fresh distinctions"""
    def round(self, max_live=None):
        n0 = len(self.stars); top0 = self.top; ok = super().round(max_live)
        if not ok: return ok
        row = self.births[-1]; stars = self.stars[:n0]; top = top0
        for b in row:
            ins = tuple(b['inputs'])
            f = max(0, 3 - len(ins)) if len(b['parents']) >= 3 else b['fresh']
            stars.append(ins + tuple(range(top, top + f))); top += f; b['fresh'] = f
        self.stars = stars; self.top = top; self.n_at[-1] = len(self.stars)
        return True


def make(form, S):
    if form == 'QO': return QE.Q(S, 'O')
    if form == 'QN': return QE.Q(S, 'N')
    if form == 'QB': return QB(S, 'O')
    raise ValueError(form)


def read(stage, n_start):
    r = SB.bound_triples(stage, 'maj', n_start=n_start); T = r['bound triples']
    rosters = [frozenset(frozenset(b) for b in t['blocks']) for t in T]
    share = any(a != b and (a & b) for a, b in itertools.combinations(rosters, 2))
    return {'strict bound triples': len(T), 'every law needed': sum(1 for t in T if len(t['laws needed']) == len(stage)),
            'a birth needed': sum(1 for t in T if t.get('a birth needed')), 'two triples sharing a block': share,
            'example': next((t for t in T if t.get('a birth needed')), None)}


STAGE_SECONDS = 60


def _timeout(*a): raise TimeoutError


signal.signal(signal.SIGALRM, _timeout)


if __name__ == '__main__':
    form, out = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    get = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
    K, seed, R, cap = get('--sample', 1000), get('--seed', 20261201), get('--rounds', 6), get('--upto', 22)
    starts = F.census(); order = sorted(random.Random(seed).sample(range(len(starts)), K))
    if '--chunk' in args:
        ci, cn = map(int, args[args.index('--chunk') + 1].split('/')); order = order[ci::cn]
    with open(out, 'w') as f:
        for i in order:
            t0 = time.time(); S = F.supports_of(starts[i]); q = make(form, S); rec = {'start': i, 'rounds': []}
            for t in range(1, R + 1):
                if not q.round(): rec['outcome'] = q.outcome; break
                stage = tuple(q.stars); n = len({x for k in stage for x in k})
                row = {'round': t, 'knots': len(stage), 'distinctions': n, 'most holders': q.max_holders(),
                       'reread so far': any(b['reread'] for rw in q.births for b in rw)}
                if n <= cap:
                    signal.alarm(STAGE_SECONDS)                # a stage whose search outlasts the limit is not read
                    try: row.update(read(stage, len(S)))
                    except TimeoutError: row['not read'] = 'time'
                    finally: signal.alarm(0)
                else: row['not read'] = True
                rec['rounds'].append(row)
            rec['seconds'] = round(time.time() - t0, 1); f.write(json.dumps(rec, default=list) + '\n'); f.flush()
