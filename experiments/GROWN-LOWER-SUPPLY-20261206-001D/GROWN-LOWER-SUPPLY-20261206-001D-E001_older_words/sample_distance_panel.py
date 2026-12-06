"""Signed lower gates and independent literal checks of the old original panel."""

from pysat.solvers import Minisat22


def signed_lower(cohorts, stages, zero, one):
    if not cohorts.intact(zero, one):
        return "no_intact_original"
    for variant, parent, hidden in stages:
        for slot, cut in enumerate(parent.cuts):
            z, o = zero, one
            if variant.family == "C":
                z |= 1 << hidden[slot]
                o |= 1 << hidden[slot ^ 1]
            if not cohorts.release(z, o, cut):
                return "some_cut_failed"
    return "signed_eight"


def signed_context(cohorts, stages, zero, one):
    for variant, parent, _ in stages:
        if variant.family == "A":
            name = variant.replaced
            if dict(parent.pins)[name]:
                zero |= 1 << name
            else:
                one |= 1 << name
    return cohorts.intact(zero, one)


def literal(v, b):
    return v+1 if b else -(v+1)


class ProjectionCatalogue:
    def __init__(self, primary, base):
        self.primary = primary
        self.base = base
        self.row_masks = tuple(sum(1 << v for v in knot) for knot in base)
        self.by_names = {}
        self.rows = []
        self.checker = Minisat22(bootstrap_with=[[literal(v, b) for v in knot] for knot in base for b in (0, 1)])

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.checker.delete()

    def allows(self, pins):
        return self.checker.solve(assumptions=[literal(v, b) for v, b in pins])

    def check(self, names):
        existing = self.by_names.get(names)
        if existing is not None:
            return existing, self.rows[existing]
        axes = tuple(i for i in range(names.bit_length()) if names >> i & 1)
        written = next((i for i, row in enumerate(self.row_masks) if names & row == row), None)
        if written is None:
            result = self.primary.check(axes)
            if result["status"] == "complete_original_panel":
                for code in range(1 << len(axes)):
                    pins = tuple((v, code >> i & 1) for i, v in enumerate(axes))
                    if not self.allows(pins):
                        raise ValueError("The independent solver found a missing original word")
                entry = {"status": "full", "axes": axes, "original_words_verified_independently": 1 << len(axes)}
            else:
                entry = self.obstruction(axes, tuple(result["forbidden_original_pins"]), "implied_original_subword")
        else:
            pins = tuple((v, 0) for v in self.base[written])
            entry = self.obstruction(axes, pins, "contained_written_knot") | {"written_lower_index": written}
        index = len(self.rows)
        self.rows.append(entry)
        self.by_names[names] = index
        return index, entry

    def obstruction(self, axes, pins, kind):
        fixed = dict(pins)
        word = {v: fixed.get(v, 0) for v in axes}
        if len(set(word.values())) == 1:
            extra = next((v for v in axes if v not in fixed), None)
            if extra is not None:
                word[extra] ^= 1
        values = tuple((v, word[v]) for v in axes)
        if any(self.allows(test) for test in (pins, tuple((v, 1-b) for v, b in pins), values, tuple((v, 1-b) for v, b in values))):
            raise ValueError("The independent solver does not confirm the forbidden original word")
        return {"status": "missing", "cause": kind, "axes": axes, "forbidden_pins": pins,
                "missing_word": "".join(str(b) for _, b in values), "mixed_missing_word": len(set(word.values())) == 2}
