"""Attribute recorded overlaps independently of literal old-word certificates."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

from pysat.solvers import Glucose4

from occupancy import PREDICTORS, mask, names, probability, tail_polynomial


def require(test, explanation):
    if not test:
        raise ValueError(explanation)


@dataclass(frozen=True, slots=True)
class Slot:
    measured: int
    hidden: int
    cut: int
    context: int
    forbidden_pins: tuple

    @classmethod
    def from_role(cls, hidden, cut, measured, public_pins):
        bits = (*public_pins, (measured,1), (hidden,0))
        if len({v for v,_ in bits}) != 4:
            raise ValueError(('source inputs and hidden distinction changed', bits))
        return cls(measured, hidden, cut, mask(v for v,_ in bits[:-1]), tuple(sorted(bits)))


class Source:
    def __init__(self, base, physical):
        self.base = tuple(map(tuple,base))
        self.physical = tuple(physical)
        self.rows = tuple(mask(row) for row in self.base)
        self.payers = defaultdict(list)
        for i,row in enumerate(self.base):
            for payer in combinations(row,2):
                self.payers[mask(payer)].append(i)
        self.n = len(physical)
        self.knots = len(set(self.rows))
        require(self.knots==len(self.rows), 'the archived lower changed its distinct knots')
        self.direct = lru_cache(maxsize=150000)(self.direct)
        self.short = lru_cache(maxsize=150000)(self.short)
        self.checked_forcing = set()

    def direct(self, observed):
        for i,row in enumerate(self.rows):
            if row & observed == row:
                return (i,)
        return ()

    def short(self, observed):
        if direct := self.direct(observed):
            return 'direct',direct
        forcing = defaultdict(list)
        for i,row in enumerate(self.rows):
            outside = row & ~observed
            if outside.bit_count()!=1:
                continue
            measured = row ^ outside
            for j,other in forcing[outside]:
                if measured & other == 0:
                    return 'two',(j,i)
            forcing[outside].append((i,measured))
        return None,()

    def classify(self, observed, observed_full):
        label, witness = self.short(observed)
        if observed_full is True:
            require(label is None, 'an archived full word set has a definite older obstruction')
            return 'full',()
        if label:
            return label,witness
        return ('other' if observed_full is False else 'unknown'),()

    def verify_forces(self):
        clauses = [tuple(sign*(v+1) for v in row) for row in self.base for sign in (-1,1)]
        with Glucose4(bootstrap_with=clauses) as board:
            for pins in sorted(self.checked_forcing):
                values = [(u+1)*(2*b-1) for u,b in pins]
                require(not board.solve(assumptions=values) and not board.solve(assumptions=[-v for v in values]),
                        ('the old source does not force the measured hidden original',pins))
        return len(self.checked_forcing)


@dataclass(frozen=True, slots=True)
class Part:
    identity: object
    retained: int
    enlarged: int
    concealed: int
    cuts: int
    slots: tuple
    raw_cause_rows: tuple
    donor_rows: tuple
    measured_count: int
    outside_hidden_count: int
    distinct_names_needed: int
    outside_tails: tuple
    inside_direct: bool

    @classmethod
    def form(cls, identity, measured, enlarged, slots, stage):
        slots = tuple(slots)
        hidden = mask(s.hidden for s in slots)
        causes = tuple(stage.rows[s.cut] for s in slots)
        cut_ids = mask(s.cut for s in slots)
        require(cut_ids.bit_count()==len(slots), ('same named cause repeated within a single part',identity))
        donors = tuple(tuple(stage.payers[mask((s.measured,s.hidden))]) for s in slots)
        require(all(donors), ('a recorded feeder no longer has a held pair',identity))
        names_needed = measured | hidden
        for cause,slot in zip(causes,slots,strict=True):
            names_needed |= cause | slot.context
        return cls(identity,measured,enlarged,hidden,cut_ids,slots,causes,donors,measured.bit_count(),(hidden & ~measured).bit_count(),
                   names_needed.bit_count(),tail_polynomial(tuple(cause & ~measured for cause in causes)),bool(stage.direct(measured)))

def part_from_proof(proof, source):
    slots = []
    full = mask(v for v,_ in proof['signed_original_pins'])
    extra = full
    for parent in proof['parents']:
        if parent['replaced_original'] is not None:
            extra |= 1 << parent['replaced_original']
        for first in parent['first_joins']:
            public = tuple(zip(first['public'],map(int, first['word']),strict=True))
            slots.extend(Slot.from_role(feed['hidden'],feed['lower_index'],feed['measured'],public) for feed in first['feeds'])
    return Part.form(tuple(proof['physical_variant_indices']),full,extra,slots,source)


def region(a,b):
    union = a.retained | b.retained
    s = (a.retained & b.retained).bit_count()
    return (a.measured_count,b.measured_count,s,a.outside_hidden_count,b.outside_hidden_count,
            bool(union & a.retained & b.retained & (a.concealed | b.concealed)),a.inside_direct or b.inside_direct,
            a.outside_tails,b.outside_tails,max(a.distinct_names_needed,b.distinct_names_needed,union.bit_count()))


def direction(current, other, source, *, record_forces):
    common = current.retained & other.retained
    both = current.retained | other.retained
    target = current.concealed & other.retained
    own = current.concealed & current.retained
    measured_cross = target & ~current.retained
    raw_cross = raw_inside = raw_shared = nominated = cause_using_hidden = specific_last = 0
    forces = []
    for slot, roster in zip(current.slots,current.raw_cause_rows,strict=True):
        h = 1 << slot.hidden
        cross = bool(h & target)
        raw_cross += cross
        raw_inside += bool(h & own)
        raw_shared += bool(h & common)
        wholly = bool(roster & both == roster)
        nominated += wholly
        cause_using_hidden += cross and wholly and bool(roster & h)
        specific_last += cross and wholly and roster & ~current.retained == h
        if cross and (slot.context & both == slot.context):
            forces.append(slot.forbidden_pins)
            if record_forces:
                source.checked_forcing.add(slot.forbidden_pins)
    return {'cross_hidden_names':target.bit_count(), 'exclusive_cross_hidden_names':measured_cross.bit_count(),
            'shared_measured_hidden_names':(target & common).bit_count(), 'within_hidden_names':own.bit_count(),
            'distinct_hidden_names':current.concealed.bit_count(),'duplicate_hidden_occurrences':len(current.slots)-current.concealed.bit_count(),
            'cross_role_occurrences':raw_cross,'within_role_occurrences':raw_inside,'shared_role_occurrences':raw_shared,
            'completed_nominated_causes':nominated,'complete_own_cause_with_cross_hidden':cause_using_hidden,
            'complete_own_cause_missing_only_hidden':specific_last,'available_forcing_words':len(forces),
            'feeder_pair_donor_occurrences':sum(map(len,current.donor_rows)),
            'feeder_roles_with_a_sole_donor':sum(len(rows)==1 for rows in current.donor_rows)}, forces


class Rollup:
    def __init__(self,n,knots):
        self.n,self.knots = n,knots
        self.classes = Counter()
        self.by_intersection = Counter()
        self.counts = Counter()
        self.shapes = Counter()
        self.panel_observation = {}

    def record(self, panel, category, left, right, observed, placement):
        x,y = left['cross_hidden_names']>0,right['cross_hidden_names']>0
        ex,ey = left['exclusive_cross_hidden_names']>0,right['exclusive_cross_hidden_names']>0
        self.classes[category] += 1
        self.by_intersection[(x,y,category)] += 1
        prior, cross_cases = self.panel_observation.setdefault(panel,(category,0))
        require(prior==category, 'one measured panel has incompatible older-word classifications')
        self.panel_observation[panel] = (category,cross_cases | (1 << (2*x+y)))
        self.counts['any_hidden_to_other'] += x or y
        self.counts['some_exclusive_hidden_to_other'] += ex or ey
        self.counts['some_within_hidden'] += left['within_hidden_names']>0 or right['within_hidden_names']>0
        self.counts['some_shared_hidden'] += observed['shared']
        self.counts['some_completed_nominated_cause'] += bool(left['completed_nominated_causes']+right['completed_nominated_causes'])
        self.counts['some_causal_row_contains_its_cross_hidden'] += bool(left['complete_own_cause_with_cross_hidden']+right['complete_own_cause_with_cross_hidden'])
        self.counts['some_causal_row_completed_by_its_cross_hidden'] += bool(left['complete_own_cause_missing_only_hidden']+right['complete_own_cause_missing_only_hidden'])
        self.counts['at_least_one_cross_forcing_word'] += bool(left['available_forcing_words']+right['available_forcing_words'])
        self.counts['some_old_knot_entirely_inside_one_part'] += observed['within_direct']
        self.counts['hidden_names_shared_by_parts'] += observed['shared_hidden_count']
        self.counts['sum_measured_union_widths'] += observed['union_width']
        for tag, row in (('left_to_right',left),('right_to_left',right)):
            self.counts.update({f'{tag}_{k}':v for k,v in row.items()})
        self.shapes[placement] += 1

    def report(self):
        total = sum(self.classes.values())
        require(total==sum(self.shapes.values()), 'physical spellings were reweighted unexpectedly')
        means = {}
        for model in PREDICTORS:
            by_shape = [(probability(self.n,self.knots,shape,model),count) for shape,count in self.shapes.items()]
            means[model] = (sum(v*k for v,k in by_shape)/total) if total and all(v is not None for v,_ in by_shape) else None
        panel_categories = Counter(self.panel_observation.values())
        return {'physical_pairs':total, 'blocker_classes':dict(self.classes), 'counts':dict(self.counts),
                'distinct_measured_unions':len(self.panel_observation), 'distinct_panels_by_blocker_and_seen_cross_directions':[
                    [category,seen,count] for (category,seen),count in sorted(panel_categories.items())],
                'directional_overlap_by_blocker':[[a,b,grade,n] for (a,b,grade),n in sorted(self.by_intersection.items())],
                'predicted_clear_at_recorded_size':means,'shape_counts':[[shape,n] for shape,n in sorted(self.shapes.items())]}


class Comparison:
    def __init__(self, source):
        self.source = source
        self.statistics = defaultdict(lambda:Rollup(source.n,source.knots))
        self.before_a = Counter()
        self.examples = {}

    def compare(self, left, right, full, *, scopes=('all',), ref=None):
        E = left.retained | right.retained
        require((left.retained&right.retained).bit_count()==1 and left.cuts & right.cuts == 0,
                ('not a compatible archived physical pair',left.identity,right.identity))
        label,witness = self.source.classify(E,full)
        l,lf = direction(left,right,self.source,record_forces=True)
        r,rf = direction(right,left,self.source,record_forces=True)
        require(label!='full' or (not lf and not rf), 'a known full panel meets a sufficient forcing certificate')
        observed = {'shared':bool(left.retained&right.retained&(left.concealed|right.concealed)),
                    'shared_hidden_count':(left.concealed&right.concealed).bit_count(),
                    'union_width':E.bit_count(), 'within_direct':left.inside_direct or right.inside_direct}
        placement = region(left,right)
        for name in scopes:
            self.statistics[name].record(E,label,l,r,observed,placement)
        group = label, bool(l['cross_hidden_names']),bool(r['cross_hidden_names']),bool(lf or rf)
        if group not in self.examples:
            self.examples[group] = {'first':left.identity,'second':right.identity,'raw_archive_ref':ref,
                                    'retained_originals':[tuple(names(left.retained)),tuple(names(right.retained))],
                                    'ordered_feeder_payer_hidden_and_own_cut':[
                                        [[s.measured,s.hidden,s.cut,list(donors)] for s,donors in zip(part.slots,part.donor_rows,strict=True)]
                                        for part in (left,right)],
                                    'older_certificate_rows':witness,'explicit_forcing_subwords':(lf,rf),'directions':[l,r]}
        before = left.enlarged | right.enlarged
        if before==E:
            self.before_a['same_measured_union'] += 1
        else:
            self.before_a['expanded_measured_union'] += 1
        expanded_overlap = (left.enlarged & right.enlarged).bit_count()
        self.before_a['more_than_one_shared_when_restoring_A'] += expanded_overlap>1
        before_cross = bool(left.concealed & right.enlarged or right.concealed & left.enlarged)
        self.before_a['some_cross_with_restored_A_originals'] += before_cross
        self.before_a['cross_removed_by_registered_A_measurement_shrinkage'] += before_cross and not (l['cross_hidden_names'] or r['cross_hidden_names'])
        before_grade, _ = self.source.classify(before,full if before==E else False if label in ('direct','two','other') else None)
        self.before_a['old_word_status_expanded_'+before_grade] += 1
        self.before_a['a_direct_obstruction_removed_by_registered_measurement_shrinkage'] += before_grade=='direct' and label!='direct'
        return label

    def report(self):
        samples = self.source.verify_forces()
        return {'statistics':{name: table.report() for name,table in self.statistics.items()}, 'original_A_measurement_sensitivity':dict(self.before_a),
                'distinct_forcing_contexts_checked_two_signs':samples,'examples':[[*key,val] for key,val in sorted(self.examples.items())]}
