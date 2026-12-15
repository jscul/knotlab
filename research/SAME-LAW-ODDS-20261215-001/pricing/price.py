"""Exact anonymous payment tapes from symmetric binary joins."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from itertools import combinations_with_replacement, product
from math import comb


STOP = 'stop'


@dataclass(frozen=True)
class Rule:
    arity: int
    missing_weights: frozenset[int]

    def __post_init__(self):
        if self.arity < 4:
            raise ValueError('Arity must be at least four')
        object.__setattr__(self,'missing_weights',frozenset(self.missing_weights))
        f = self.missing_weights
        if not f or min(f) < 0 or max(f) > self.arity or any(w+1 in f for w in f):
            raise ValueError('Missing weights must be nonempty, in range and nonconsecutive')

    @cached_property
    def fresh_requirements(self):
        """For each fresh weight, the mask of hidden settings allowed by the fresh rule."""
        return tuple(
            sum(1 << (2*a+b) for a,b in product((0,1),repeat=2)
                if weight+a+b not in self.missing_weights)
            for weight in range(self.arity-1)
        )


@dataclass(frozen=True)
class Opening:
    sizes: tuple[int,...]
    missing: frozenset[tuple[int,...]]

    def pay(self, i, j, rule, *, materialize=True):
        """Existentially eliminate two payers, returning None for a refused pair."""
        if j < i:
            i,j = j,i
        remaining = list(self.sizes)
        remaining[i] -= 1
        remaining[j] -= 1
        if remaining[i] < 0 or remaining[j] < 0:
            raise ValueError('A payment requires two living names')
        requirements = rule.fresh_requirements
        # A missing exterior has no setting allowed by both parts of the join.
        # Gather the old missing settings for each common exterior weight.
        rejected = defaultdict(int)
        for old in self.missing:
            for bit in range(4):
                row = list(old)
                row[i] -= bit >> 1
                row[j] -= bit & 1
                if 0 <= row[i] <= remaining[i] and 0 <= row[j] <= remaining[j]:
                    key = tuple(row)
                    mask = rejected[key] | 1 << bit
                    rejected[key] = mask
                    if not materialize and any(mask & needed == needed for needed in requirements):
                        return True
        if not materialize:
            return None
        words = frozenset(
            exterior+(w,) for exterior,mask in rejected.items()
            for w,needed in enumerate(requirements) if mask & needed == needed
        )
        if not words:
            return None
        return Opening(tuple(remaining)+(rule.arity-2,),words)

    def candidate_groups(self):
        for i,j in combinations_with_replacement(range(len(self.sizes)),2):
            a,b = self.sizes[i],self.sizes[j]
            count = comb(a,2) if i == j else a*b
            if count:
                yield i,j,count


def opening_from_history(arity,missing_weights,history=()):
    """Replay the seed and each prior named payment using the seed's own rule."""
    rule = Rule(arity,missing_weights)
    groups = [list(range(1,arity+1))]
    opening = Opening((arity,),frozenset((w,) for w in rule.missing_weights))
    next_name = arity+1
    for rank,pair in enumerate(history,1):
        a,b = pair
        names = {x:i for i,group in enumerate(groups) for x in group}
        if a == b or a not in names or b not in names:
            raise ValueError(f'History payment {rank} does not use two distinct living names')
        i,j = names[a],names[b]
        after = opening.pay(i,j,rule)
        if after is None:
            raise ValueError(f'History payment {rank} is refused')
        groups[i].remove(a)
        groups[j].remove(b)
        groups.append(list(range(next_name,next_name+rule.arity-2)))
        next_name += rule.arity-2
        opening = after
    return opening


def forecast(opening,rule,horizon=3,*,draw='name'):
    """Return the exact distribution of tuples of origin pairs or a terminal stop.

    Origin 0 predates observation. Each payment issues its own numbered origin.
    """
    if draw not in ('name','pair'):
        raise ValueError("Draw must be 'name' or 'pair'")
    if horizon < 0:
        raise ValueError('Horizon must be nonnegative')

    @lru_cache(maxsize=256)
    def finish(state,origins,depth):
        if depth == horizon:
            return {():Fraction(1)}
        legal = []
        degree = Counter()
        for i,j,count in state.candidate_groups():
            child = state.pay(i,j,rule,materialize=depth+1 < horizon)
            if child is None:
                continue
            legal.append((i,j,count,child))
            degree[i] += state.sizes[j]-int(i==j)
            if i != j:
                degree[j] += state.sizes[i]
        if not legal:
            return {(STOP,):Fraction(1)}
        eligible = sum(state.sizes[i] for i in degree)
        pair_count = sum(n for _,_,n,_ in legal)
        out = defaultdict(Fraction)
        for i,j,count,child in legal:
            if draw == 'pair':
                chance = Fraction(count,pair_count)
            else:
                chance = count*(Fraction(1,eligible*degree[i])+Fraction(1,eligible*degree[j]))
            record = tuple(sorted((origins[i],origins[j])))
            if depth+1 == horizon:
                out[(record,)] += chance
            else:
                tails = finish(child,origins+(depth+1,),depth+1)
                for tape,probability in tails.items():
                    out[(record,)+tape] += chance*probability
        assert sum(out.values()) == 1
        return dict(out)

    return finish(opening,(0,)*len(opening.sizes),0)


def price_records(arity,missing_weights,history=(),*,continuation=None,horizon=3,draw='name'):
    """Replay a named history, then price forecasts under the same or a new rule.

    A continuation is either a Rule or (arity, missing weights) and begins only
    at the observation cut. The supplied history always uses the seed rule.
    """
    seed = Rule(arity,missing_weights)
    opening = opening_from_history(seed.arity,seed.missing_weights,history)
    rule = seed if continuation is None else continuation
    if not isinstance(rule,Rule):
        rule = Rule(*rule)
    return forecast(opening,rule,horizon,draw=draw)


def probability(records,event):
    return sum((mass for tape,mass in records.items() if event(tape)),Fraction(0))


def event_D(tape):
    return len(tape) >= 2 and tape[1] == (1,1)
