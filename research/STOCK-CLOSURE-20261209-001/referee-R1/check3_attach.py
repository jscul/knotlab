"""Check 3: the referee's own attachability search (the definition of SELF-LAYER-LAW proof.md, Theorem part 2):
a sequence H of writes on an entrance pair (y, z) is attachable when
  (i) every prefix of H is faithful as a stage by itself;
  (ii) no pair (i, j) of names other than y and z has both (i, j, y) and (i, j, z) written in H;
  (iii) each write pays a pair held at its turn in H, or the entrance pair, and has a fresh third, or an old third reached
        from a name of its pair by a route of partners through names of H (y and z included).
Every name of H other than y and z is therefore born fresh, one per write. H is all the knots of the closed stage CL.

Faithfulness of a prefix Q is read without the archived reader: CL is faithful (checked by both readers in check 1), so Q
can miss only the all-equal class on knots of CL inside its names, and Q is faithful exactly when it forces none of the
knots of CL that it has not written (lemma by hand in the report). A sample of prefixes is cross-read with both readers.

For each entrance pair the script reports: (ii); 'grows' = whether CL can be written in some order meeting (iii) alone
(greedy saturation decides it: the writable set only grows); and 'attachable' = (i) + (ii) + (iii), by a complete depth-first
search over sets of written knots with dead sets remembered (state limit given), with the first blocking reason seen.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3_attach.py OUT.json STATE_LIMIT IDX[:all|:tried]...
"""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402
sys.path.insert(0, str(R.ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402


class Stage:
    def __init__(self, CL):
        self.K = [tuple(sorted(t)) for t in CL]
        self.names = sorted({v for t in self.K for v in t})
        self.sel = R.Sel(self.K)
        self.fcache = {}

    def forced_unwritten(self, Q):
        """Knots of CL outside Q, inside Q's names, whose law Q forces (empty means Q is faithful)."""
        key = frozenset(Q)
        if key not in self.fcache:
            nm = {v for i in Q for v in self.K[i]}
            on = sorted(Q)
            self.fcache[key] = [j for j, t in enumerate(self.K) if j not in key and set(t) <= nm and
                                not self.sel.sat(on, [-(t[0] + 1), -(t[1] + 1), -(t[2] + 1)])]
        return self.fcache[key]

    def incidence(self, y, z):
        have = set(self.K)
        others = [v for v in self.names if v not in (y, z)]
        return [(i, j) for i, j in combinations(others, 2) if tuple(sorted((i, j, y))) in have and tuple(sorted((i, j, z))) in have]

    def writable(self, Q, present, held, k):
        t = self.K[k]
        new = [v for v in t if v not in present]
        if len(new) > 1:
            return False
        if new:
            return frozenset(v for v in t if v != new[0]) in held
        nb = {}
        for i in Q:
            for v in self.K[i]:
                nb.setdefault(v, set()).update(u for u in self.K[i] if u != v)
        for p in combinations(t, 2):
            if frozenset(p) not in held:
                continue
            third = next(v for v in t if v not in p)
            seen = set(p); dq = deque(p)
            while dq:
                v = dq.popleft()
                for w in nb.get(v, ()):
                    if w == third:
                        return True
                    if w not in seen and w in present:
                        seen.add(w); dq.append(w)
        return False

    def grows(self, y, z):
        Q = set(); present = {y, z}; held = {frozenset((y, z))}
        changed = True
        while changed:
            changed = False
            for k in range(len(self.K)):
                if k not in Q and self.writable(Q, present, held, k):
                    Q.add(k); present |= set(self.K[k]); held |= {frozenset(p) for p in combinations(self.K[k], 2)}
                    changed = True
        return len(Q) == len(self.K), len(Q)

    def attach(self, y, z, limit):
        dead = set(); states = [0]; why = Counter(); found = []
        allk = frozenset(range(len(self.K)))

        def dfs(Q):
            if found or states[0] > limit:
                return
            if Q == allk:
                found.append(True); return
            if Q in dead:
                return
            states[0] += 1
            present = {y, z} | {v for i in Q for v in self.K[i]}
            held = {frozenset((y, z))} | {frozenset(p) for i in Q for p in combinations(self.K[i], 2)}
            for k in sorted(allk - Q):
                if not self.writable(Q, present, held, k):
                    continue
                if self.forced_unwritten(Q | {k}):
                    why['unfaithful prefix'] += 1
                    continue
                dfs(Q | {k})
                if found or states[0] > limit:
                    return
            dead.add(Q)

        dfs(frozenset())
        if found:
            return 'attachable', states[0], dict(why)
        if states[0] > limit:
            return 'state limit', states[0], dict(why)
        return 'not attachable', states[0], dict(why)


def main():
    out = Path(sys.argv[1]); limit = int(sys.argv[2])
    res = []
    for arg in sys.argv[3:]:
        idx, mode = (arg.split(':') + ['tried'])[:2]
        idx = int(idx)
        theirs = json.loads((R.OUT / f'{idx}.json').read_text())
        CL = [tuple(t) for t in theirs[theirs['least']]['closed']]
        st = Stage(CL)
        held = sorted({tuple(sorted(p)) for t in st.K for p in combinations(t, 2)})
        tried = [tuple(sorted(p)) for p in theirs.get('tried_pairs', [])]
        if not tried:
            trying = R.OUT / f'{idx}.trying'
            if trying.exists():
                tried = [tuple(sorted(p)) for p in json.loads(trying.read_text())]
        pairs = held if mode == 'all' else tried
        rec = {'index': idx, 'history': theirs['history'], 'set': theirs['set'], 'closed_knots': len(CL), 'closed_names': len(st.names),
               'held_pairs': len(held), 'study_tried': [list(p) for p in tried], 'study_attachable': theirs.get('attachable_pairs'),
               'mode': mode, 'pairs': []}
        # cross-read a sample of prefixes (random subsets) with the archived and own readers against the lemma's criterion
        rng = random.Random(idx); agree = 0; n_cross = 0
        for _ in range(30):
            Q = frozenset(i for i in range(len(st.K)) if rng.random() < rng.choice((0.4, 0.7, 0.9)))
            if not Q:
                continue
            crit = not st.forced_unwritten(Q)
            sub = [st.K[i] for i in sorted(Q)]
            n_cross += 1; agree += (crit == growth.faithful(sub) == R.faithful(sub)[0])
        rec['criterion_cross_read'] = [agree, n_cross]
        for y, z in pairs:
            t0 = time.time()
            inc = st.incidence(y, z)
            g, gn = st.grows(y, z)
            if inc:
                verdict, states, why = 'not attachable (incidence)', 0, {}
            elif not g:
                verdict, states, why = 'not attachable (cannot be grown by fresh thirds and paid pairs)', 0, {}
            else:
                verdict, states, why = st.attach(y, z, limit)
            rec['pairs'].append({'pair': [y, z], 'incidence_violations': inc[:5], 'grows': g, 'grown_knots': gn,
                                 'verdict': verdict, 'states': states, 'blocked': why, 'seconds': round(time.time() - t0, 2)})
            print(idx, (y, z), verdict, 'inc', len(inc), 'grows', g, gn, '/', len(st.K), 'states', states, why, round(time.time() - t0, 1), flush=True)
        rec['summary'] = dict(Counter(p['verdict'] for p in rec['pairs']))
        print(idx, rec['summary'], 'cross-read', rec['criterion_cross_read'], flush=True)
        res.append(rec)
        st.sel.close()
        out.write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
