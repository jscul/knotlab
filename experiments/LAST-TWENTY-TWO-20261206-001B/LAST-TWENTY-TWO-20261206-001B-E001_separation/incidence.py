"""Remove one original incidence and compare the complete recorded lower."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import product

from pysat.solvers import Glucose4


def names(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def union(values):
    found = 0
    for value in values:
        found |= value
    return found


def mask(variables):
    return union(1<<u for u in variables)


@dataclass(frozen=True, slots=True)
class FixedOriginal:
    variable_components: tuple
    knot_components: tuple
    component_variables: tuple

    def components_for(self, variables):
        return union(self.variable_components[u] for u in names(variables))

    @lru_cache(maxsize=256)
    def variables_in(self, components):
        return union(self.component_variables[c] for c in names(components))


@dataclass(frozen=True, slots=True)
class Part:
    identity: object
    retained: int
    earlier: int
    hidden: int
    cuts: int
    footprint: int

    @classmethod
    def archived(cls, part):
        footprint = part.enlarged | part.concealed | union(part.raw_cause_rows) | union(slot.context for slot in part.slots)
        return cls(part.identity,part.retained,part.enlarged,part.concealed,part.cuts,footprint)


@dataclass(frozen=True, slots=True)
class Side:
    causes: int
    measured: int
    earlier: int
    hidden: int
    footprint: int
    causes_originals: int


class Lower:
    def __init__(self, rows, width):
        self.rows = tuple(map(tuple,rows))
        self.width = width
        self.part_names = {}

    @lru_cache(maxsize=128)
    def fix(self, removed):
        size = self.width+len(self.rows)
        root = list(range(size))

        def find(i):
            while root[i]!=i:
                root[i] = root[root[i]]
                i = root[i]
            return i

        for i,row in enumerate(self.rows,self.width):
            for u in row:
                if u!=removed:
                    root[find(i)] = find(u)

        representatives = {}
        variable_components = []
        component_variables = []
        for u in range(self.width):
            if u==removed:
                variable_components.append(0)
                continue
            common = find(u)
            if common not in representatives:
                representatives[common] = len(representatives)
                component_variables.append(0)
            c = representatives[common]
            variable_components.append(1<<c)
            component_variables[c] |= 1<<u
        knot_components = tuple(1<<representatives[find(i)] for i in range(self.width,size))
        return FixedOriginal(tuple(variable_components),knot_components,tuple(component_variables))

    def part_at(self, part, removed):
        key = part.identity,removed
        cached = self.part_names.get(key)
        if cached is None:
            fixed = self.fix(removed)
            causes = union(fixed.knot_components[i] for i in names(part.cuts))
            cached = Side(causes,fixed.components_for(part.retained),fixed.components_for(part.earlier),
                          fixed.components_for(part.hidden),fixed.components_for(part.footprint),fixed.variables_in(causes))
            self.part_names[key] = cached
        return cached


FLAGS = ('required_knots_separated','retained_measurements_separated','earlier_measurements_separated',
         'named_footprints_separated','hidden_components_separated','retained_covered_by_own_causes',
         'earlier_covered_by_own_causes','retained_in_other_causes','earlier_measurement_name_shared_beyond_fixed',
         'hidden_measured_by_other','hidden_measured_by_other_exclusive')

COVERAGE = ('own_only','other_only','both_causes','neither_cause')


def compare(lower, left, right):
    common = left.retained & right.retained
    if common.bit_count()!=1 or left.cuts & right.cuts:
        raise ValueError('expected exactly one measured original and distinct credited knots')
    removed = common.bit_length()-1
    a,b = lower.part_at(left,removed),lower.part_at(right,removed)
    has_hidden_intersection = left.hidden & right.retained | right.hidden & left.retained
    al,br = left.retained & ~common,right.retained & ~common
    earlier_l,earlier_r = left.earlier & ~common,right.earlier & ~common
    flags = (not a.causes&b.causes,not a.measured&b.measured,not a.earlier&b.earlier,not a.footprint&b.footprint,
             not a.hidden&b.hidden,not (al&~a.causes_originals or br&~b.causes_originals),
             not (earlier_l&~a.causes_originals or earlier_r&~b.causes_originals),
             bool(al&b.causes_originals or br&a.causes_originals),bool(earlier_l&earlier_r),
             bool(has_hidden_intersection),bool(left.hidden & (right.retained & ~left.retained) or
                                                right.hidden & (left.retained & ~right.retained)))
    return removed,flags,a,b


def coverage(part, own, other, removed):
    out = {}
    remaining = ~(1<<removed)
    blocks = (own.causes_originals&~other.causes_originals,other.causes_originals&~own.causes_originals,
              own.causes_originals&other.causes_originals,~(own.causes_originals|other.causes_originals))
    for label,values in (('retained',part.retained),('dropped',part.earlier&~part.retained),('hidden',part.hidden),
                         ('other_named',part.footprint&~(part.earlier|part.hidden))):
        out[label] = [(values & remaining & names_in_class).bit_count() for names_in_class in blocks]
    return out


def conditional_projection(lower, left, right):
    """Check a small complete joined table against the exact conditional product."""
    common = left.retained & right.retained
    assert common.bit_count()==1
    fixed = common.bit_length()-1
    a,b = tuple(names(left.retained&~common)),tuple(names(right.retained&~common))
    clauses = [tuple(sign*(u+1) for u in row) for row in lower.rows for sign in (-1,1)]

    def table(board, axes, val):
        return {bits for bits in product((0,1),repeat=len(axes)) if board.solve(assumptions=[val,*
                ((u+1)*(2*t-1) for u,t in zip(axes,bits,strict=True))])}

    records = []
    with Glucose4(bootstrap_with=clauses) as solver:
        for bit in (0,1):
            literal = (fixed+1)*(2*bit-1)
            first,second,joined = table(solver,a,literal),table(solver,b,literal),table(solver,a+b,literal)
            expected = {x+y for x,y in product(first,second)}
            fail = min(expected-joined,default=None)
            records.append({'shared_value':bit,'left_words':len(first),'right_words':len(second),'joint_words':len(joined),
                            'total_joint_words':1<<(len(a)+len(b)),'factorizes':expected==joined,
                            'first_product_word_missing_jointly':fail})
    return records
