"""Exact original projections with reusable literal supports on physical row positions."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations

from pysat.solvers import Cadical195, Glucose3


def axes_of(mask):
    while mask:
        flag = mask & -mask
        mask ^= flag
        yield flag.bit_length() - 1


def bits(values):
    return sum(1 << v for v in set(values))


def clauses(roster):
    return [tuple(d*(n+1) for n in row) for row in roster for d in (1,-1)]


def pin_literals(values):
    return tuple(n+1 if s else -n-1 for n,s in values)


def small(rows, tracked):
    outside = ~tracked
    near = defaultdict(list)
    for i, names in rows:
        not_read = names & outside
        if not not_read:
            return 'written_original', (i,), tuple((v,0) for v in axes_of(names))
        if not_read & (not_read-1) == 0:
            near[not_read].append((i,names^not_read))
    for group in near.values():
        for (i,l),(j,r) in combinations(group,2):
            if not (l&r):
                return 'two_original_knots', (i,j), tuple((v,(r>>v)&1) for v in axes_of(l|r))
    return None


def norm(clause):
    return tuple(sorted(clause,key=lambda p:(abs(p),p)))


def proof_record(support, pins, reason):
    # Use the smaller physical name to choose a reproducible one of the complementary signs.
    pins = tuple(sorted(pins))
    if pins and pins[0][1]:
        pins = tuple((n,1-b) for n,b in pins)
    return {'status':'missing_original_word','cause':reason,'support_positions':tuple(sorted(support)),
            'forbidden_original_pins':pins}


def clause_order(clause):
    return len(clause),norm(clause)


def reduce_subsumed(inherited, pending):
    """Removing any superset of an already kept clause preserves the formula."""
    if not pending:
        return inherited
    by_lit = defaultdict(list)
    kept = {}
    for row in sorted(inherited.keys()|pending.keys(),key=clause_order):
        if any(c<=row for p in row for c in by_lit[p]):
            continue
        kept[row] = inherited.get(row,pending.get(row))
        for p in row:
            by_lit[p].append(row)
    return kept


@dataclass(frozen=True)
class Limits:
    max_resolutions: int = 75_000
    max_clauses: int = 8_000
    max_fallback_words: int = 1 << 24


def eliminate(roster, visible, limits):
    """Existential resolution with signed literals, subsumption and physical row provenance."""
    inp = {frozenset(c):frozenset((i,)) for i,k in roster for c in clauses((k,))}
    unmeasured = {v+1 for _,k in roster for v in k if v not in visible}
    work = 0
    steps = []
    while unmeasured:
        occurrences = Counter(x for c in inp for x in c)
        v = min(unmeasured,key=lambda x:(occurrences[x]*occurrences[-x], x))
        unmeasured.remove(v)
        matched = occurrences[v]*occurrences[-v]
        if work + matched > limits.max_resolutions:
            return {'status':'projection_limit','work':work,'next_resolution_pairs':matched,'partial_steps':steps}
        work += matched
        p,n,kept = [],[],{}
        for clause,support in inp.items():
            if v in clause:
                p.append((clause-{v},support))
            elif -v in clause:
                n.append((clause-{-v},support))
            else:
                kept[clause]=support
        next_rows={}
        ordered_right = sorted(n,key=lambda x:clause_order(x[0]))
        for a, asupport in sorted(p,key=lambda x:clause_order(x[0])):
            for b, bsupport in ordered_right:
                new = a|b
                if any(-x in new for x in new):
                    continue
                if all(abs(x)-1 in visible for x in new):
                    return proof_record(asupport|bsupport, ((abs(x)-1,int(x<0)) for x in new), 'implied_original_subword')
                if new not in kept and new not in next_rows:
                    next_rows[new] = asupport|bsupport
        inp = reduce_subsumed(kept,next_rows)
        steps.append((v-1,len(inp)))
        if len(inp)>limits.max_clauses:
            return {'status':'projection_limit','work':work,'active_clauses':len(inp),'partial_steps':steps}
    if inp:
        remaining = min(inp,key=clause_order)
        return proof_record(inp[remaining], ((abs(x)-1,int(x<0)) for x in remaining),'implied_original_subword')
    return {'status':'full_original_projection','method':'existential_resolution_with_subsumption',
            'steps':steps,'resolution_pairs_tested':work}


def independent_missing(raw, proof):
    rows = proof['support_positions']
    pins = pin_literals(proof['forbidden_original_pins'])
    if not rows or not pins:
        raise AssertionError('A faithful retained roster cannot exclude an empty word')
    with Glucose3(bootstrap_with=clauses(raw[i-1] for i in rows)) as other:
        if other.solve(assumptions=pins) or other.solve(assumptions=[-x for x in pins]):
            raise AssertionError('Independent literal solver restores the supposedly missing word')
    return proof | {'independent_signed_referee':'Glucose3','referee_queries':2}


def independent_full(roster, proof):
    """The recorded pivot order can also be checked without primary subsumption."""
    table = {frozenset(row) for row in clauses(k for _,k in roster)}
    if len(proof['steps']) != len(set(v for v,_ in proof['steps'])):
        raise AssertionError('The projection proof repeats an elimination name')
    for name,_ in proof['steps']:
        v = name+1
        pos = {c-{v} for c in table if v in c}
        neg = {c-{-v} for c in table if -v in c}
        table = {c for c in table if v not in c and -v not in c}
        for lhs in pos:
            for rhs in neg:
                if all(-x not in rhs for x in lhs):
                    table.add(lhs|rhs)
        if len(table)>200_000:
            return False
    if table:
        raise AssertionError('Independent elimination preserved an excluded projected word')
    return True


class Projection:
    def __init__(self, raw, limits=Limits()):
        self.raw = raw
        self.row_names = tuple(bits(t) for t in raw)
        self.limits = limits

    def diagnose(self, active, axes):
        # Row positions are physical births 1..n, and original distinction identities are 0..80.
        checked = small(((i,self.row_names[i-1]) for i in active),bits(axes))
        if checked:
            reason,ids,pins = checked
            return independent_missing(self.raw,proof_record(ids,pins,reason))
        docket = tuple((i,self.raw[i-1]) for i in active)
        result = eliminate(docket,frozenset(axes),self.limits)
        if result['status']=='missing_original_word':
            return independent_missing(self.raw,result)
        if result['status']=='full_original_projection' and independent_full(docket,result):
            return result | {'independent_full_referee':'signed_literal_resolution_without_subsumption'}
        return self.exact_fallback(docket,axes,result)

    def exact_fallback(self, rows, axes, previous):
        whole = 1 << (len(axes)-1)
        cap = min(whole,self.limits.max_fallback_words)
        guards = [81+p for p,_ in rows]
        native = [(-81-p,*c) for p,k in rows for c in clauses((k,))]
        pin = [-n-1 for n in reversed(axes)]
        with Cadical195(bootstrap_with=native) as solver:
            for index in range(cap):
                if index:
                    which = (index&-index).bit_length()-1
                    pin[which] *= -1
                if not solver.solve(assumptions=guards+pin):
                    core = solver.get_core()
                    proof = proof_record((x-81 for x in core if x>81),((abs(x)-1,int(x>0)) for x in core if abs(x)<=81),
                                         'implied_original_subword')
                    return independent_missing(self.raw,proof) | {'gray_half_words_through_first_failure':index+1}
        if cap==whole:
            return {'status':'full_original_projection','method':'complete_literal_half_table_and_complement','half_words':whole}
        return {'status':'unresolved_original_projection','earlier':previous,'half_words_checked':cap,'half_words_needed':whole}
