"""slots.py: which parts of a first cover no knot outside them can reach, at every height.  TIED-COPIES-20261203-001.

proof.md, Lemma 6: let C be a set of the first cover's laws.  If the slots that no law of C holds can be given two
colours so that every law outside C has two such slots of different colours, then in every stage of every height whose
knots each descend from one law of the first cover (each member descends from that law's slot in its group), the knots
descending from C are reached by no other knot: give every distinction descending from an outside slot its slot's
colour, and every other knot holds a 0 and a 1.  For each grown strict class, every proper part C is read: one-way (C is
not reached), two-way (C and the rest each pass), and the least such parts.
Usage: slots.py"""
import sys, itertools, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied


def free_of(T, C):
    """does a two-colouring of the slots no law of C holds give every law outside C two outside slots differing?"""
    held = {s for i in C for s in T[i]}
    out = sorted({s for l in T for s in l} - held)
    rest = [l for i, l in enumerate(T) if i not in C]
    for col in itertools.product((0, 1), repeat=len(out)):
        c = dict(zip(out, col))
        if all(len({c[s] for s in l if s in c}) == 2 for l in rest):
            return {str(k): v for k, v in c.items()}
    return None


if __name__ == '__main__':
    res = {}
    for name, T in tied.PATTERNS.items():
        n = len(T); rows = []
        for r in range(1, n):
            for C in itertools.combinations(range(n), r):
                rest = tuple(i for i in range(n) if i not in C)
                one = free_of(T, C); back = free_of(T, rest)
                if one or back:
                    rows.append({'part': [list(T[i]) for i in C], 'not reached (one-way)': one is not None,
                                 'two-way': one is not None and back is not None, 'colouring': one})
        least = [r for r in rows if r['not reached (one-way)'] and not any(
            set(map(tuple, q['part'])) < set(map(tuple, r['part'])) for q in rows if q['not reached (one-way)'])]
        res[name] = {'parts not reached': sum(r['not reached (one-way)'] for r in rows),
                     'two-way splits': sum(r['two-way'] for r in rows) // 2,
                     'least parts not reached': [r['part'] for r in least], 'rows': rows}
        print(name, '| parts not reached:', res[name]['parts not reached'], '| two-way splits:', res[name]['two-way splits'],
              '| least:', res[name]['least parts not reached'])
    json.dump(res, open(HERE / 'out/slots.json', 'w'), indent=1)
