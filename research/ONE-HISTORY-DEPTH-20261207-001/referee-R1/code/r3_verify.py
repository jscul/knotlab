"""Referee R1, claim 3: strict recheck, with a second SAT solver (CaDiCaL), of every candidate depth-two closing that
r3_hits.py flagged on law A seed 2, W = 100.

For write t = (p, q, f) and word (L, f = s), on the stage before t (prefix lower + every birth before t) and after t:
  1. the word is allowed before and lost after; every proper projection is allowed after; the panel L + f is full before
     and loses exactly the word and its complement after;
  2. N: lower knots whose omission alone (after t) returns the word;
  3. each part's own reading: L_x, a deletion-minimal subset of L that forces x = s before t, without f;
     neither reading inside the other;
  4. the part's lower knots: NL_x, lower knots whose omission alone breaks L_x forcing x; causes C_x = NL_x within N;
     strict two per side: |C_p| >= 2, |C_q| >= 2, and NL_p, NL_q disjoint (no shared lower knot, as the reader requires);
  5. the part's upper knots: U_p minimal sufficient for L_p forcing p; then whether L_q still forces q with U_p omitted,
     and U_q minimal within what is left (disjoint upper knots); each part needs a credited closing: some old write the
     reader credited is necessary for that part (omitting it alone breaks the forcing).
"""
import json
import sys
from pathlib import Path

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parent))
from satstage import STUDY, load, prefix_split, tape  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'results'
LOW, UP, NEW = 100_000, 200_000, 300_000


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class St:
    def __init__(self, lower, upper, t):
        self.s = Solver(name='cd15')
        self.nl, self.nu = len(lower), len(upper)
        for j, k in enumerate(lower):
            self._add(k, LOW + j)
        for j, k in enumerate(upper):
            self._add(k, UP + j)
        self._add(t, NEW)

    def _add(self, k, g):
        a, b, c = k
        self.s.add_clause([a + 1, b + 1, c + 1, -g])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])

    def sat(self, lits, after=True, ol=(), ou=()):
        ol, ou = set(ol), set(ou)
        a = [(-(LOW + j) if j in ol else LOW + j) for j in range(self.nl)]
        a += [(-(UP + j) if j in ou else UP + j) for j in range(self.nu)]
        a.append(NEW if after else -NEW)
        return self.s.solve(assumptions=a + list(lits))


def main():
    law, seed, W = 'A', 2, 100
    run = load(STUDY / 'runs' / f'{law}_s{seed}_W{W}_frozen.json.gz')
    cred = {c['after_prefix']: c for c in run['closings']}
    rows = {w[0]: w for w in run['old_writes']}
    start, births = tape(law, seed)
    knots, first = prefix_split(start, births, W)
    lower = knots[:first]
    cands = []
    for m in 'AB':
        for o in json.loads((OUT / f'r3_hits_{m}_{law}_s{seed}_W{W}.json').read_text()):
            if o['candidate_missed_depth2']:
                cands.append((m, o))
    out = []
    for m, o in cands:
        ap, f, s, word = o['write'], o['f'], o['s'], list(o['word'])
        i = first + ap - 1
        t = knots[i]
        p, q = [x for x in t if x != f]
        upper = knots[first:i]
        st = St(lower, upper, t)
        r = {'part': m, 'write': ap, 'knot': list(t), 'f': f, 's': s, 'word': word, 'names': max(max(k) for k in knots[:i + 1]) + 1}
        w = len(word)
        r['allowed_before'] = st.sat(word, after=False)
        r['lost_after'] = not st.sat(word)
        r['prime'] = all(st.sat(word[:j] + word[j + 1:]) for j in range(w))
        axes = [abs(x) - 1 for x in word]
        comp = [-x for x in word]
        full, exact = True, True
        for mm in range(1 << w):
            ws = [lit(v, (mm >> j) & 1) for j, v in enumerate(axes)]
            if not st.sat(ws, after=False):
                full = False
            if st.sat(ws) == (ws == word or ws == comp):
                exact = False
        r['panel_full_before'], r['exactly_pair_lost_after'] = full, exact
        N = [k for k in range(len(lower)) if st.sat(word, ol=(k,))]
        r['N'] = N
        L = word[:-1]
        parts = {}
        for name, x in (('p', p), ('q', q)):
            tgt = [-lit(x, s)]
            forced = not st.sat(L + tgt, after=False)
            if not forced:
                parts[name] = {'name': x, 'L_forces_without_f': False}
                continue
            Lx = list(L)
            j = 0
            while j < len(Lx):
                trial = Lx[:j] + Lx[j + 1:]
                if not st.sat(trial + tgt, after=False):
                    Lx = trial
                else:
                    j += 1
            NL = [k for k in range(len(lower)) if st.sat(Lx + tgt, after=False, ol=(k,))]
            nec_up = [j for j in range(len(upper)) if st.sat(Lx + tgt, after=False, ou=(j,))]
            parts[name] = {'name': x, 'L_forces_without_f': True, 'reading': Lx, 'NL': NL,
                           'causes': sorted(set(NL) & set(N)),
                           'necessary_upper': [[j + 1, list(upper[j]), (j + 1) in cred] for j in nec_up],
                           'needs_credited_closing': any((j + 1) in cred for j in nec_up)}
        r['parts'] = parts
        if all(parts[k]['L_forces_without_f'] for k in 'pq'):
            Pp, Pq = parts['p'], parts['q']
            r['readings_nested'] = set(Pp['reading']) <= set(Pq['reading']) or set(Pq['reading']) <= set(Pp['reading'])
            r['lower_disjoint'] = not (set(Pp['NL']) & set(Pq['NL']))
            r['two_causes_each'] = len(Pp['causes']) >= 2 and len(Pq['causes']) >= 2
            # upper knots: U_p minimal, then q within the rest
            tp, tq = [-lit(p, s)], [-lit(q, s)]
            allu = list(range(len(upper)))
            keep = set(allu)
            for j in allu:
                trial = keep - {j}
                if not st.sat(Pp['reading'] + tp, after=False, ou=[u for u in allu if u not in trial]):
                    keep = trial
            Up = sorted(keep)
            q_without_Up = not st.sat(Pq['reading'] + tq, after=False, ou=Up)
            Uq = None
            if q_without_Up:
                keepq = set(allu) - set(Up)
                for j in sorted(keepq):
                    trial = keepq - {j}
                    if not st.sat(Pq['reading'] + tq, after=False, ou=[u for u in allu if u not in trial]):
                        keepq = trial
                Uq = sorted(keepq)
            r['U_p'] = [[j + 1, (j + 1) in cred] for j in Up]
            r['U_q_disjoint_from_U_p'] = None if Uq is None else [[j + 1, (j + 1) in cred] for j in Uq]
            r['upper_disjoint'] = q_without_Up
            r['strict_depth_two'] = (r['allowed_before'] and r['lost_after'] and r['prime'] and full and exact
                                     and not r['readings_nested'] and r['lower_disjoint'] and r['two_causes_each']
                                     and r['upper_disjoint'] and Pp['needs_credited_closing']
                                     and Pq['needs_credited_closing'])
        else:
            r['strict_depth_two'] = False
        r['reader_row'] = rows.get(ap)
        r['reader_credit_here'] = cred.get(ap)
        st.s.delete()
        out.append(r)
        pp, pq = parts['p'], parts['q']
        print(m, ap, t, 'f', f, 's', s, 'word', word, 'panel', full, exact, 'prime', r['prime'], '|N|', len(N),
              'Lp', pp.get('reading'), 'Lq', pq.get('reading'), 'Cp', pp.get('causes'), 'Cq', pq.get('causes'),
              'lower disjoint', r.get('lower_disjoint'), 'upper disjoint', r.get('upper_disjoint'),
              'p via closing', pp.get('needs_credited_closing'), 'q via closing', pq.get('needs_credited_closing'),
              'STRICT', r['strict_depth_two'], flush=True)
    (OUT / 'r3_verify_A_s2_W100.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print('candidates', len(out), 'strict depth-two', sum(r['strict_depth_two'] for r in out))


if __name__ == '__main__':
    main()
