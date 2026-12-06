"""Reattach the frozen signed physical roles to one specific changed lower."""

from itertools import product

from pysat.solvers import Glucose3

from frames import payer_inventory, require
from project import clauses, pin_literals


def pin_map(pins):
    attached = {}
    for name,bit in pins:
        if attached.setdefault(name,bit)!=bit:
            return None
    return attached


def complement(signed):
    return tuple((n,1-b) for n,b in signed)


class Reads:
    def __init__(self,raw,active):
        self.raw=raw
        self.active=tuple(active)
        self.switch_offset=81
        self.solver=Glucose3(bootstrap_with=[(-self.switch_offset-i,*c) for i in active for c in clauses((raw[i-1],))])

    def __enter__(self):
        return self

    def __exit__(self,*_):
        self.solver.delete()

    def witness(self,pins,cut=None,violate=False):
        with_values = pin_map(pins)
        if with_values is None:
            return None
        tests = ((),) if not violate else tuple(tuple((v,b) for v in self.raw[cut-1]) for b in (0,1))
        for violated in tests:
            fixed = pin_map((*with_values.items(),*violated))
            if fixed is None:
                continue
            if self.solver.solve(assumptions=[self.switch_offset+i if i!=cut else -self.switch_offset-i for i in self.active]
                                 +list(pin_literals(fixed.items()))):
                x = sum(1<<(n-1) for n in self.solver.get_model() if 0<n<=81)
                require(all(x>>n&1==b for n,b in fixed.items()),'A literal source model does not realize its signs')
                kind = lambda i:len({x>>v&1 for v in self.raw[i-1]})==2
                require(all(i==cut or kind(i) for i in self.active) and (not violate or not kind(cut)),
                        'A counterfactual source model violated the wrong physical row')
                return hex(x)
        return None


def two_signs(state):
    return (state,hex(int(state,16)^((1<<81)-1))) if state is not None else None


def leaf_projection(read,leaf):
    public = leaf.public
    measured = tuple(f.measured for f in leaf.feeds)
    inputs = public+measured
    contributors = tuple(x for f in leaf.feeds for x in f.payer)
    allowed=[]
    for digits in product((0,1),repeat=4):
        pins=tuple(zip(inputs,digits,strict=True))
        for value in (0,1):
            if any(read.witness((*pins,(n,value))) is not None for n in contributors):
                allowed.append(digits+(value,))
    projections=tuple(len({word[:i]+word[i+1:] for word in allowed}) for i in range(5))
    return {'axes_real':inputs,'complete_unpinned_words':len(allowed),'proper_projections':projections,
            'missing_words':[''.join(map(str,w)) for w in product((0,1),repeat=5) if w not in allowed],
            'proper_nominated_leaf':0<len(allowed)<32 and projections==(16,)*5}


def leaf_reads(read,leaf):
    projection=leaf_projection(read,leaf)
    public=leaf.signed_public
    both = (*public,*((f.measured,1) for f in leaf.feeds))
    both_can_read=read.witness(both)
    feed_tests=[]
    for number,one in enumerate(leaf.feeds):
        other=leaf.feeds[number^1]
        prior_must=(*public,(one.measured,1),(one.hidden,1))
        wrong=(*public,(one.measured,1),(one.hidden,0))
        cut_want=(*both,(one.hidden,0),(other.hidden,1))
        bypass=(*public,(other.measured,1),(other.hidden,0))
        intact=read.witness(prior_must)
        competing=read.witness(wrong)
        release=read.witness(cut_want,one.position,violate=True)
        wrong_second=read.witness(bypass,one.position)
        feed_tests.append({'designated_position':one.position,'payer':one.payer,'positive_context':two_signs(intact),
                           'intact_opposite_counterexample':two_signs(competing),'only_own_reversal_under_cut':two_signs(release),
                           'cut_bypass_in_unchanged_feeder':two_signs(wrong_second),
                           'passes':bool(intact and not competing and release and not wrong_second)})
    return {'public':public,'projected_lex_table':projection,'both_feeders_measured_one':two_signs(both_can_read),
            'feed_tests':feed_tests,'passes':projection['proper_nominated_leaf'] and bool(both_can_read) and all(c['passes'] for c in feed_tests)}


def assess(raw,active,case):
    required=set(case.required_raw_positions)
    require(required <= set(active),'Requested original cut is absent at the candidate stage')
    inv=payer_inventory(raw)
    left,right=case.left,case.right
    shared,=left.measured & right.measured
    left_value=dict(left.physical_pins)[shared]
    right_value=dict(right.physical_pins)[shared]
    flip=int(left_value!=right_value)
    right_pins=right.physical_pins if not flip else complement(right.physical_pins)
    joined=tuple(sorted(pin_map((*left.physical_pins,*right_pins)).items()))
    donors=[]
    all_roles=(left,right)
    for side,role in enumerate(all_roles):
        for parent in role.past_parents:
            for leaf in parent.leaves:
                public = tuple(sorted(leaf.public))
                inventory = tuple(i for i in inv.get(public,()) if i in active)
                donors.append({'side':side,'kind':'original_public','pair':public,'positions':inventory,'unpaid_after':None})
                for f in leaf.feeds:
                    p=f.payer
                    inventory=tuple(i for i in inv.get(p,()) if i in active)
                    unpaid=tuple(i for i in sorted(required) if not any(x!=i for x in inventory))
                    donors.append({'side':side,'kind':'feeder','pair':p,'positions':inventory,'unpaid_after':unpaid})
    required_a=[]
    for number,role in enumerate(all_roles):
        for earlier in role.past_parents:
            if earlier.replaced is not None:
                target=1-dict(earlier.previous_pins)[earlier.replaced]
                required_a.append((earlier.replaced,target^(number*flip)))
    with Reads(raw,active) as reads:
        plain=reads.witness(joined)
        retained=reads.witness((*joined,*required_a))
        earlier=[]
        cross=[]
        for index,role in enumerate(all_roles):
            relative_flip=index*flip
            for parent in role.past_parents:
                parent_setup=reads.witness(parent.previous_pins)
                leaves=[leaf_reads(reads,leaf) for leaf in parent.leaves]
                earlier.append({'side':index,'type':parent.family,'retained_before_transport':two_signs(parent_setup),
                                'leaves':leaves,'passes':bool(parent_setup) and all(leaf['passes'] for leaf in leaves)})
                for leaf in parent.leaves:
                    for j,own in enumerate(leaf.feeds):
                        other=leaf.feeds[j^1]
                        reversals=((own.hidden,relative_flip),(other.hidden,1-relative_flip)) if parent.family=='C' else ()
                        state=reads.witness((*joined,*reversals),own.position,violate=True)
                        cross.append({'physical_cut':own.position,'physical_originals_hex':two_signs(state), 'exposed_feeder_values':reversals})
    return {'common_original':shared,'aligned_output_signs':not flip,'required_A_reversals':required_a,
            'common_nominal_pins':joined,'intact_nominal_originals_hex':two_signs(plain),
            'intact_with_earlier_A_context_originals_hex':two_signs(retained),
            'source_conditioning':earlier,'crossed_lower_returns':cross,'pair_support':donors,
            'all_feeder_payers_available_on_all_sixteen_single_cuts':all(r['positions'] and not r['unpaid_after'] for r in donors if r['kind']=='feeder'),
            'all_public_pair_nominations_still_held':all(r['positions'] for r in donors if r['kind']=='original_public'),
            'all_earlier_source_tests_pass':all(p['passes'] for p in earlier),
            'all_sixteen_original_cut_witnesses':all(c['physical_originals_hex'] for c in cross)}


def protection(raw,case):
    """Choose the smallest available extra physical row for each fixed original payer need."""
    required=set(case.required_raw_positions)
    protected=set(required)
    inv=payer_inventory(raw)
    feeds=sorted({f.payer for role in (case.left,case.right) for f in role.all_feeds})
    public=sorted({tuple(sorted(leaf.public)) for role in (case.left,case.right)
                   for parent in role.past_parents for leaf in parent.leaves})
    for p in feeds:
        supply=inv.get(p,())
        if not any(i not in required for i in supply if i in protected) and sum(i in required for i in supply)<2:
            later=next((i for i in supply if i not in required),None)
            if later is not None:
                protected.add(later)
    for p in public:
        supply=inv.get(p,())
        if supply and not any(i in protected for i in supply):
            protected.add(supply[0])
    return tuple(sorted(protected))
