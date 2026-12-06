"""Read the literal paid actions of the archived nine-label rules."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, permutations
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NINE = ROOT / 'research/WEAVE-MEMORY-20261206-001/nine_labels'
original_path = sys.path[:]
try:
    sys.path.insert(0,str(NINE))
    import bootstrap
    import replay as nine
finally:
    sys.path[:] = original_path


FRESH = -1
SPELLINGS = tuple(permutations(range(3)))


def sorted_pair(values):
    pair = tuple(sorted(values))
    assert len(pair) == 2
    return pair


def numeric_record(birth):
    third, = set(birth.names) - birth.payer
    return (sorted_pair(birth.payer), FRESH if third is None else third, birth.phase, birth.fresh_label)


@dataclass(frozen=True, slots=True)
class Frame:
    written: int
    labels: tuple
    rows: tuple
    singly_held: tuple
    offers: tuple
    chosen: tuple | None

    @property
    def n(self):
        return len(self.labels)

    def choices(self):
        at = defaultdict(set)
        for payer, third, _, _ in self.offers:
            assert payer in self.singly_held
            at[payer].add(third)
        assert all(len(choices) == 1 for choices in at.values())
        return {payer: tuple(sorted(values)) for payer, values in at.items()}

    def next_write(self):
        if self.chosen is None:
            return None
        payer, third, phase, label = self.chosen
        return [payer, tuple(sorted((*payer, self.n if third == FRESH else third))), phase, label]


def trajectory(max_knots, roles=(0,1,2), *, distinct=False):
    """Yield 1..max_knots inclusive. The last menu is read and no later birth is written."""
    table = nine.head_table()
    a,b,c = roles
    seed = frozenset(range(3))
    stored = {a:nine.ORIGIN,b:nine.EAST,c:nine.DIAGONAL} if distinct else dict.fromkeys(seed,nine.ORIGIN)
    rows = {seed}
    for written in range(1,max_knots + 1):
        if distinct:
            records = nine.Roster(stored,rows)
            births, _, _ = records.offers(table)
            physical = bootstrap.Incidences(stored,rows)
        else:
            births, physical, records = bootstrap.menu(stored,rows,table)
        assert len(rows) == written
        if distinct or written >= 3:
            nine.check_links(records)
        if written == 1 and not distinct:
            valid = [birth for birth in births if birth.payer == frozenset((a,c))]
            assert len(births) == 3
        elif written == 2 and not distinct:
            valid = [birth for birth in births if birth.payer == frozenset((b,c))]
            assert len(births) == 2
        else:
            valid = births
        (chosen,) = valid
        assert chosen.payer in physical.at_pair and len(physical.at_pair[chosen.payer]) == 1
        assert set(stored) == set(range(len(stored)))
        rows_canonical = tuple(sorted(tuple(sorted(row)) for row in rows))
        lengths = defaultdict(int)
        for t in rows_canonical:
            for p in combinations(t,2):
                lengths[p] += 1
        assert {p:len(at) for p,at in physical.at_pair.items()} == {frozenset(p):m for p,m in lengths.items()}
        yield Frame(written,tuple(stored[v] for v in range(len(stored))),rows_canonical,
                    tuple(sorted(p for p,m in lengths.items() if m == 1)),
                    tuple(sorted(map(numeric_record,births))),
                    numeric_record(chosen) if written < max_knots else None)
        if written < max_knots:
            stored, rows, _ = bootstrap.write(chosen,stored,rows,physical)


def changed_offer(offer, perm):
    payer, third, phase, label = offer
    return (sorted_pair(perm[v] for v in payer), FRESH if third == FRESH else perm[third], phase, label)


def verify_equivariance(reference, others):
    """Verify every signed immutable reference label, physical incidence and raw action."""
    assert len(others) == len(SPELLINGS)
    for seed_map, frame in zip(SPELLINGS,others,strict=True):
        assert (reference.written,reference.n) == (frame.written,frame.n)
        relabel = (*seed_map,*range(3,reference.n))
        assert all(reference.labels[v] == frame.labels[relabel[v]] for v in range(reference.n))
        assert {tuple(sorted(relabel[v] for v in row)) for row in reference.rows} == set(frame.rows)
        assert {sorted_pair(relabel[v] for v in p) for p in reference.singly_held} == set(frame.singly_held)
        assert {changed_offer(offer,relabel) for offer in reference.offers} == set(frame.offers)
        assert (None if reference.chosen is None else changed_offer(reference.chosen,relabel)) == frame.chosen


def families(max_knots, control_knots):
    """Return the physical frames, exhausting independently queried oracle spellings."""
    uniform = (trajectory(max_knots,roles) for roles in SPELLINGS)
    for group in zip(*uniform,strict=True):
        verify_equivariance(group[0],group)
        yield 'uniform',group
    for stage in trajectory(control_knots,distinct=True):
        yield 'distinct', (stage,)
