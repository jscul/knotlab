"""Chronological four-grown marks, with exact lower deletions at enrollment."""

from itertools import combinations, product
from math import comb
from time import perf_counter

from pysat.solvers import Glucose3


TAILS = tuple(product((0, 1), repeat=3))
HALF_WORDS = tuple("0" + "".join(map(str, word)) for word in TAILS)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def names(stage):
    return {v for knot in stage for v in knot}


def flip(word):
    return word.translate(str.maketrans("01", "10"))


def units(axes, word):
    return [v+1 if bit=="1" else -v-1 for v, bit in zip(axes, word, strict=True)]


def clauses(knot):
    positive = [v+1 for v in knot]
    return positive, [-v for v in positive]


def solver(stage):
    return Glucose3(bootstrap_with=[clause for law in stage for clause in clauses(law)])


def accepted_model(board):
    return sum(1 << (lit-1) for lit in board.get_model() if lit > 0)


class Witnesses:
    """Models can cheaply prove presence. Only an exact SAT refusal proves absence."""

    def __init__(self, width, saved=()):
        self.width = width
        self.rows = []
        self.seen = set()
        self.masks = [0]*width
        self.total = 0
        for sample in saved:
            self.add(sample)

    def add(self, sample):
        if sample in self.seen or len(self.rows)>=512:
            return
        self.seen.add(sample)
        self.rows.append(sample)
        token = self.total+1
        self.total |= token
        word = sample
        while word:
            chosen = word & -word
            self.masks[chosen.bit_length()-1] |= token
            word -= chosen

    def extending(self, knot, width):
        if width == self.width:
            mask = sum(1<<v for v in knot)
            return Witnesses(width, (r for r in self.rows if r & mask not in (0,mask)))
        old_pair = sum(1<<v for v in knot if v<self.width)

        def lifted():
            for r in self.rows:
                # The opposite of the shared paying value works universally.
                first = r if r & old_pair else r | (1<<self.width)
                yield first
                if r & old_pair not in (0,old_pair):
                    yield first ^ (1<<self.width)

        return Witnesses(width,lifted())

    def stored_words(self, axes):
        a,b,c,d = (self.masks[v] for v in axes)
        n = self.total
        # Treat the complement of each complete model as a valid model too.
        # The first row bit is 0, so each sign pair occupies one bit here.
        ab0,ab1 = ((n^a)&(n^b)) | (a&b), ((n^a)&b) | (a&(n^b))
        ac0,ac1 = ((n^a)&(n^c)) | (a&c), ((n^a)&c) | (a&(n^c))
        ad0,ad1 = ((n^a)&(n^d)) | (a&d), ((n^a)&d) | (a&(n^d))
        return tuple(bool(i&j&k) for i in (ab0,ab1) for j in (ac0,ac1) for k in (ad0,ad1))

    def missing(self, board, axes):
        unsat, tested = [], 0
        present = self.stored_words(axes)
        for word, known in zip(HALF_WORDS,present,strict=True):
            if known:
                continue
            tested += 1
            if board.solve(assumptions=units(axes,word)):
                self.add(accepted_model(board))
            else:
                unsat.append(word)
        return unsat,tested


def support_by_lower(before, after, axes, lost):
    """At the source birth alone, identify every lower row with both returns."""
    choices = []
    for index in range(len(before)):
        with solver(after[:index]+after[index+1:]) as cut:
            if cut.solve(assumptions=units(axes,lost[0])):
                require(cut.solve(assumptions=units(axes,lost[1])), "Source deletion breaks complement symmetry")
                choices.append(index)
    return choices


class Chronological:
    """A stage reader that sees the next birth only after it is written."""

    def __init__(self, base):
        self.base = tuple(map(tuple,base))
        self.stage = self.base
        self.originals = names(self.base)
        require(self.originals==set(range(27)), "S expects the sealed 27 original names")
        self.age = 0
        self.born = dict.fromkeys(self.originals,0)
        self.board = solver(self.stage)
        self.witnesses = Witnesses(27)
        self.clock = []
        self.closed_by_retained = {}

    def __enter__(self):
        return self

    def __exit__(self, *trace):
        self.board.delete()

    def observe(self, event):
        now = perf_counter()
        knot, age = tuple(event["knot"]),event["birth"]
        payer, third = tuple(event["held_pair"]),event["third"]
        before, witnesses_before = self.stage,self.witnesses
        require(age==self.age+1 and tuple(sorted(set(knot)))==knot and knot not in before
                and tuple(sorted((*payer,third)))==knot and any(set(payer)<set(old) for old in before),
                "A reported write does not reproduce its physical birth and actual payer")
        old_grown = sorted(set(self.born) - self.originals)
        new = set(knot) - self.born.keys()
        if new:
            require(new=={len(self.born)} and next(iter(new))==third, "An actual fresh third must be the next real name")
            self.born[third] = age
        self.stage,self.age = before+(knot,),age
        self.witnesses = witnesses_before.extending(knot,len(self.born))
        for clause in clauses(knot):
            self.board.add_clause(clause)
        tally = {"age":age,"physical_existing_four_names":comb(len(old_grown),4),"known_no_loss_on_fresh":bool(new),
                 "written_triple_precludes_fourteen":0,"after_sat_calls":0,"before_sat_calls":0,"exact_losses":0,
                 "candidate_source_pairs":0,"sources_with_lower_return":0}
        observed, linked = [], []
        if not new:
            observed = self.read_before_after(before,witnesses_before,old_grown,event,tally)
            for reading in observed:
                linked.extend(self.link(reading))
            for reading in observed:
                for retained in combinations(reading["axes"],3):
                    self.closed_by_retained.setdefault(retained,[]).append(reading)
            tally.update(exact_losses=len(observed), candidate_source_pairs=sum(len(r["source_roles"]) for r in observed),
                         newly_linked_literal_pairs=len(linked), sources_with_lower_return=sum(bool(r["lower_rows"]) for r in observed))
        tally["seconds"] = perf_counter()-now
        self.clock.append(tally)
        return observed,linked

    def read_before_after(self,before,older_models,old_grown,event,tally):
        grown_three = {law for law in self.stage if set(law).isdisjoint(self.originals)}
        knot,age = tuple(event["knot"]),event["birth"]
        result, old_board = [],None
        try:
            for axes in combinations(old_grown,4):
                a,b,c,d = axes
                if (a,b,c) in grown_three or (a,b,d) in grown_three or (a,c,d) in grown_three or (b,c,d) in grown_three:
                    tally["written_triple_precludes_fourteen"] += 1
                    continue
                missing,queries = self.witnesses.missing(self.board,axes)
                tally["after_sat_calls"] += queries
                if len(missing)!=1:
                    continue
                if old_board is None:
                    old_board = solver(before)
                earlier,queries = older_models.missing(old_board,axes)
                tally["before_sat_calls"] += queries
                if earlier:
                    continue
                lost = (missing[0],flip(missing[0]))
                roles = [{"holder":v,"introduced":self.born[v]} for v in sorted(set(axes)&set(knot))]
                require(all(r["introduced"]<age for r in roles), "Source role did not grow at a prior birth")
                result.append({"age":age,"axes":axes,"lost":lost,"knot":knot,"payer":tuple(event["held_pair"]),"third":event["third"],
                               "source_roles":roles,"lower_rows":support_by_lower(self.base,self.stage,axes,lost)})
        finally:
            if old_board is not None:
                old_board.delete()
        return result

    def link(self, later):
        """Identify the chronology and exact correspondence before history checks."""
        found = []
        for retained in combinations(later["axes"],3):
            entered, = set(later["axes"]) - set(retained)
            if entered not in later["knot"]:
                continue
            for early in self.closed_by_retained.get(retained,()):
                if self.born[entered]<=early["age"]:
                    continue
                retired, = set(early["axes"]) - set(retained)
                sign_map = {}
                for word in later["lost"]:
                    there = dict(zip(later["axes"],word,strict=True))
                    for old in early["lost"]:
                        before = dict(zip(early["axes"],old,strict=True))
                        if all(before[v]==there[v] for v in retained):
                            sign_map[word] = old
                found.append({"early":early,"later":later,"retained":retained,"retired":retired,"entered":entered,
                              "entered_at":self.born[entered],"alignment":sign_map})
        return found
