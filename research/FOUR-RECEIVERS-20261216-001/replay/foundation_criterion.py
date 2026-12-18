"""Test of the authors' exactness criterion (Theorem B3.2), ticket F (entry
B543), independent code: the decoder is exact exactly when every word of
L* = L + (two-name words inside the history's pieces) that is even on every
locked piece lies in K* = span(weight-two words of L*, all-ones).
Locked pieces are found from the independent private tables (sign one
empty), not from the authors' Lemma 3. Exactness is read from
foundation_class.json (literal decoder against literal table).
Usage: foundation_criterion.py <foundation_class.json> <out.json>
"""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_subspaces import span
from foundation_formula import pieces_of
from foundation_count import private_tables


def main():
    data = json.load(open(sys.argv[1]))
    tot = dict(states=0, agree=0, locked_states=0)
    bad = []
    for job in data:
        if job['generated']:
            continue
        m, sched, L = job['m'], job['schedule'], job['L']
        ALL = (1 << m) - 1
        for s in job['nongen_states']:
            seq = s['seq']
            st = seed_state(m, lambda x: False)
            names = list(range(1, m + 1))
            hist = []
            nxt = m + 1
            for t, (a, b) in enumerate(seq):
                issue = list(range(nxt, nxt + sched[t]))
                nxt += sched[t]
                hist.append(((a, b), issue))
                names = [n for n in names if n not in (a, b)] + issue
            pcs = private_tables(m, hist, names)
            locked = [p['inputs'] for p in pcs if p['G'][0].any() and not p['G'][1].any()]
            Pg = []
            for p in pcs:
                inp = p['inputs']
                for x in inp[1:]:
                    Pg.append((1 << (inp[0] - 1)) | (1 << (x - 1)))
            Ls = span(list(L) + Pg)
            Ks = span([v for v in Ls if bin(v).count('1') == 2] + [ALL])
            lockmasks = [sum(1 << (i - 1) for i in c) for c in locked]
            Y = [x for x in Ls if all(bin(x & lm).count('1') % 2 == 0 for lm in lockmasks)]
            crit = all(x in Ks for x in Y)
            tot['states'] += 1
            tot['locked_states'] += bool(locked)
            if crit == s['exact']:
                tot['agree'] += 1
            else:
                bad.append(dict(m=m, schedule=sched, L=L, seq=seq, exact=s['exact'], criterion=crit))
    json.dump(dict(totals=tot, failures=bad[:50]), open(sys.argv[2], 'w'), indent=1)
    print(tot, 'disagreements', len(bad))


if __name__ == '__main__':
    main()
