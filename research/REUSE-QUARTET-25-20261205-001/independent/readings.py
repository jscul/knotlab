"""Literal quartet projections and independent static causal omissions."""

from itertools import product

from pysat.solvers import Glucose4

from gate_census import clauses, held, mask, obeys, require, solver_state, word


Q = (3, 22, 28, 24)
OLD_LOST = ("0001", "1110")
WORDS = tuple("".join(bits) for bits in product("01", repeat=4))
FLIP = str.maketrans("01", "10")
BLOCK_OLD = tuple(tuple(-lit for lit in held(Q, bits)) for bits in OLD_LOST)


def axes_catalogue(other_holders=(27, 29, 30)):
    return tuple((*Q[:slot], holder, *Q[slot + 1:]) for holder in other_holders for slot in range(len(Q)))


class Project:
    def __init__(self, stage, blocked=()):
        self.masks = tuple(map(mask, stage))
        self.scope = mask({v for k in stage for v in k})
        self.sat = Glucose4(bootstrap_with=clauses(stage) + [list(b) for b in blocked])

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.sat.delete()

    def obtain(self, axes, value, more=()):
        if not self.sat.solve(assumptions=held(axes, value) + list(more)):
            return None
        assembly = solver_state(self.sat)
        require(word(assembly, axes) == value and obeys(assembly, self.masks),
                "A direct projection obtained a state with different bits or a violated knot")
        return assembly

    def table(self, axes, scope_words=WORDS, *, complement=True, more=()):
        require(not more or not complement, "Fixed values require explicit, signed queries")
        found = {}
        for value in scope_words:
            if complement and value[0] != "0":
                continue
            model = self.obtain(axes, value, more)
            if model is None:
                continue
            found[value] = model
            if complement:
                found[value.translate(FLIP)] = model ^ self.scope
        return dict(sorted(found.items()))


def canonical(values):
    if not values or len(values) == len(WORDS):
        return False
    return all(len({bits[:i] + bits[i + 1:] for bits in values}) == 8 for i in range(4))


def static_omissions(raw_stage, base, births, offer, axes, lost_word):
    """Keep the same later offer and test exact restoration with and without Q."""
    require(raw_stage == base + births and len(births) == 24 and births[-1] == (5, 22, 28)
            and base[13] == (3, 14, 22), "The raw causal panel has a different pair of omissions")
    result = {}
    for tag, before, omitted in (("omit24", base + births[:-1], births[-1]),
                                 ("omit_lower13", base[:13] + base[14:] + births, base[13])):
        trial = before + (offer,)
        with Project(trial) as raw, Project(trial, BLOCK_OLD) as reapplied:
            by_word = {}
            for wanted in (lost_word, lost_word.translate(FLIP)):
                found = raw.obtain(axes, wanted)
                bypass = reapplied.obtain(axes, wanted)
                if bypass is not None:
                    require(found is not None and word(bypass, Q) not in OLD_LOST and obeys(bypass, raw.masks),
                            "The restoration reimposition model uses an excluded quartet word")
                by_word[wanted] = {"restored": found is not None, "bypasses_old_relation": bypass is not None}
                if found is not None:
                    require(obeys(found, raw.masks) and not obeys(found, (mask(omitted),)),
                            "A restored word changes a retained raw law or survives the actual omitted knot")
                    by_word[wanted].update(restore_state_hex=hex(found), restored_old_q=word(found, Q))
                if bypass is not None:
                    by_word[wanted]["bypass_state_hex"] = hex(bypass)
            result[tag] = by_word
    counts = {}
    for tag, readings in result.items():
        signs = {(r["restored"], r["bypasses_old_relation"]) for r in readings.values()}
        require(len(signs) == 1, "The two complementary raw causal queries fail global sign symmetry")
        counts[tag] = next(iter(signs))
    restored_cuts = sum(y for y, _ in counts.values())
    strict = sum(y and not bypass for y, bypass in counts.values())
    return {"signed": result, "restoring_static_cuts": restored_cuts, "all_restorations_use_old_q_on_cuts": strict,
            "qualifies_for_paid_check": strict == 2}
