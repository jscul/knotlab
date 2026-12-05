"""Read every replacement of a fixed receiving relation on the actual birth clock."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "PROSPECTIVE-LOWER-REUSE-20261205-001"


def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


read = load("_free_two_generation_read", ROOT / "experiments" / PRIOR / f"{PRIOR}-E001_fresh_growth/reader.py")
native = load("_free_two_generation_canonical", ROOT / "research/DIRECT-DEEP-REUSE-20261205-001/native_readings.py")
require = read.require
FULL = (1 << len(read.WORDS)) - 1
ORIGINALS = tuple(range(27))
LOCAL = ("physical", "omit_51", "fresh_true", "fresh_null")
ANCESTORS = ("physical", "intact", "omit_M", "omit_K", "omit_M_K", "omit_J", "omit_D")
CUTS = ("omit_51", "omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J")
CUTS_THAT_RESTORE = ("omit_M_K", "omit_D", "omit_J")
TALLY_KEYS = ("panels", "changed", "lost_words", "exact", "all_survive", "local_restoration", "ancestral_restoration",
              "local_raw", "ancestral_raw", "both_raw", "local_paid", "ancestral_paid", "both_paid", "primary")


def names(stage):
    return {n for law in stage for n in law}


def names_mask(stage):
    return sum(1 << n for n in names(stage))


def excluded_clauses(axes, words):
    return tuple([-literal for literal in read.literals(axes, word)] for word in words)


def assert_complementary(words):
    require(len(words) == 2 and words[0] in read.WORDS[:8] and words[1] == words[0].translate(read.FLIP),
            "Expected the smaller word and its exact complement")


def cohort(pre, post, width_mask, axes, word, slot, g):
    """Project unique complete originals, retaining the other three readout values exactly."""
    sibling = word[:slot] + word[slot].translate(read.FLIP) + word[slot+1:]
    fixed_word = read.literals(axes, word)
    sibling_units = read.literals(axes, sibling)
    retain = axes[:slot] + axes[slot+1:]
    rows, counts = [], Counter()
    with ExitStack() as stack:
        before = read.Projection(stack, pre, width_mask)
        after = read.Projection(stack, post, width_mask)
        while (state := before.read_units(fixed_word)) is not None:
            original = state & read.ORIGINAL_MASK
            pins = read.literals(ORIGINALS, read.bits(original, ORIGINALS))
            before.sat.add_clause([-li for li in pins])
            alternative = after.read_units(pins + sibling_units)
            category = "sibling"
            if alternative is None:
                alternative = after.read_units(pins)
                if alternative is None:
                    category = "erased"
                else:
                    category = "requires_changed_retained_g"
                    require(g in retain and read.bits(alternative, (g,)) != read.bits(state, (g,)),
                            "An intact original survives without the sibling or a changed retained grown value")
            if alternative is not None:
                require((alternative & read.ORIGINAL_MASK) == original, "A complete after-state changes the fixed original input")
                if category == "sibling":
                    require(read.bits(alternative, axes) == sibling and read.bits(alternative, retain) == read.bits(state, retain),
                            "The after-state changes some retained coordinate")
            counts[category] += 1
            rows.append({"original_input": original, "before": hex(state), "after": hex(alternative) if alternative is not None else None,
                         "class": category})
    rows.sort(key=lambda entry: entry["original_input"])
    require(rows and len({e["original_input"] for e in rows}) == len(rows), "The lost sign has no distinct supporting original inputs")
    return {"word": word, "sibling": sibling, "cohort": len(rows), "signed_counts": dict(counts), "rows": rows,
            "all_survive": counts["sibling"] == len(rows)}


class Scorer:
    """Advance the paid comparisons once and keep scoring raw cuts after refusals."""

    def __init__(self, origin, controls):
        self.base = read.laws_of(origin.get("base", origin.get("donor")))
        self.births = read.laws_of(origin["births"])
        self.stage = read.laws_of(origin["stage"])
        self.controls = controls
        self.source = origin["source"]
        self.Q, self.R = tuple(self.source["Q"]), tuple(self.source["R"])
        self.Q_words, self.R_words = tuple(self.source["Q_words"]), tuple(self.source["R_words"])
        self.N = self.source["birth"] if "birth" in self.source else self.source["N"]
        self.age = len(self.births)
        self.width_mask = names_mask(self.stage)
        positions = [i for i, (q, r) in enumerate(zip(self.Q, self.R, strict=True)) if q != r]
        require(len(positions) == 1, "The fixed R replaces exactly one coordinate of Q")
        self.g = self.R[positions[0]]
        require(self.source.get("g", self.g) == self.g and self.g >= 27 and names(self.base) == set(ORIGINALS)
                and set(self.Q) <= set(ORIGINALS) and len(set(self.R)) == len(set(self.Q)) == 4
                and self.stage == self.base + self.births and 0 < self.N <= self.age,
                "The scorer needs one exact physical parent and its fixed original names")
        assert_complementary(self.Q_words)
        assert_complementary(self.R_words)
        self.born = {}
        already = set(ORIGINALS)
        for age, law in enumerate(self.births, 1):
            fresh = set(law) - already
            require(fresh <= {len(already)}, "The accepted parent clock skipped a fresh name")
            self.born.update({v: age for v in fresh})
            already.update(fresh)
        self.filters = {"R": excluded_clauses(self.R, self.R_words), "Q": excluded_clauses(self.Q, self.Q_words)}
        m, k, j, d = (self.source[key] for key in ("M", "K", "J", "D_index"))
        require(0 < j < m < k < self.N and 0 <= d < len(self.base) and self.born.get(self.g, self.N) < self.N,
                "The fixed introducing, M, K and receiving births are out of order")
        if isinstance(self.source.get("N"), (list, tuple)):
            require(tuple(self.source["N"]) == self.births[self.N-1], "The receiving law differs from the archived birth")
        midpoint = len(self.base)
        m, k, j, n = (midpoint + age - 1 for age in (m, k, j, self.N))
        self.removed = {"omit_51": (n,), "omit_M": (m,), "omit_K": (k,), "omit_M_K": (m, k), "omit_D": (d,), "omit_J": (j,)}
        self.mark_width = names_mask(self.base + self.births[:self.N]).bit_length()
        self.losses, self.prefixes = [], []
        self.tally, self.birth_counts, self.earliest = Counter(dict.fromkeys(TALLY_KEYS, 0)), defaultdict(set), {}
        self.nearest, self.stop = {kind: [] for kind in ("post_mark", "preexisting")}, None
        self.by_holder_birth = {kind: Counter(dict.fromkeys(TALLY_KEYS, 0)) for kind in self.nearest}
        self.birth_counts_by_holder_birth = {kind: defaultdict(set) for kind in self.nearest}
        self._check_mark(positions[0])

    def _raw_cut(self, label):
        return tuple(law for i, law in enumerate(self.stage) if i not in self.removed[label])

    def _check_mark(self, slot):
        fixed = self.base + self.births[:self.N]
        width = names_mask(fixed)
        with ExitStack() as stack:
            prior = read.Projection(stack, fixed[:-1], width)
            after = read.Projection(stack, fixed, width)
            before_mask, after_mask = (read.table_mask(board.table(self.R)) for board in (prior, after))
        require(before_mask == FULL and tuple(read.listed(before_mask ^ after_mask)) == self.R_words and
                native.verified(tuple(read.listed(after_mask)), slot)["is_knot"], "The registered receiving birth did not make the stated R")

    def signed_cuts(self, axes, signs):
        results = {}
        for label in CUTS:
            roster = self._raw_cut(label)
            modes = {}
            for mode, extra in (("free", ()), *self.filters.items()):
                with ExitStack() as stack:
                    model = read.Projection(stack, roster, self.width_mask, extra)
                    table = model.table(axes)
                restored = {}
                for sign in signs:
                    state = table[int(sign, 2)]
                    if state is None:
                        continue
                    omitted = [self.stage[index] for index in self.removed[label]
                               if not read.allows(state, read.law_mask(self.stage[index]))]
                    require(omitted, "A restored complete state obeys every omitted law")
                    restored[sign] = {"state": hex(state), "R_word": read.bits(state, self.R), "Q_word": read.bits(state, self.Q),
                                      "violated_omissions": omitted}
                modes[mode] = {"mask": read.table_mask(table), "signed_states": restored}
            two = len(modes["free"]["signed_states"]) == 2
            require(len(modes["free"]["signed_states"]) in (0, 2), "A literal sign lost its complement on an omission")
            results[label] = {"tables": modes, "restores": two, "only_R": two and not modes["R"]["signed_states"],
                              "only_Q": two and not modes["Q"]["signed_states"]}
        return results

    def returning_inputs(self, axes, signs):
        cohorts = {}
        for name in ("omit_51", *CUTS_THAT_RESTORE):
            cohorts[name] = {}
            for word in signs:
                originals = set()
                with ExitStack() as stack:
                    model = read.Projection(stack, self._raw_cut(name), self.width_mask)
                    while (state := model.read(axes, word)) is not None:
                        value = state & read.ORIGINAL_MASK
                        require(value not in originals, "A returning original input is counted twice")
                        originals.add(value)
                        pins = read.literals(ORIGINALS, read.bits(value, ORIGINALS))
                        model.sat.add_clause([-v for v in pins])
                cohorts[name][word] = {"count": len(originals), "inputs": sorted(originals)}
        return cohorts

    def evaluate(self, before, axes, slot, lost, payer, law, paid):
        assert_complementary(lost)
        holder = axes[slot]
        require(holder in law and self.born[holder] < self.age, "Only established holders in the actual knot enter the census")
        born_after_mark = self.born[holder] > self.N
        require(born_after_mark == (holder >= self.mark_width), "The holder's recorded introduction crosses its enrolled name boundary")
        siblings = [cohort(before, self.stage, self.width_mask, axes, w, slot, self.g) for w in lost]
        require(len({(c["cohort"], tuple(sorted(c["signed_counts"].items()))) for c in siblings}) == 1,
                "Signed supporting original counts are not complementary")
        survives = all(s["all_survive"] for s in siblings)
        cuts = self.signed_cuts(axes, lost)
        local = cuts["omit_51"]["only_R"]
        ancestral = not cuts["omit_M"]["restores"] and not cuts["omit_K"]["restores"] and all(
            cuts[label]["only_R"] and cuts[label]["only_Q"] for label in CUTS_THAT_RESTORE)
        raw_local = local and survives
        raw_ancestral = ancestral and survives
        both_raw = raw_local and raw_ancestral
        local_paid = ancestral_paid = both_paid = False
        detailed = None
        if raw_local or raw_ancestral:
            snapshot = self.controls.snapshot()
            if "raw" in snapshot:
                require(all(read.laws_of(snapshot["raw"][name]) == self._raw_cut(name) for name in CUTS),
                        "Paid certificates and raw measurements use different physical omissions")
            detailed = self.controls.prove(snapshot, axes, lost)
            require(bool(detailed["paid_coverage"]) == all(paid.values()), "Control proofs use a different reached payer prefix")
            require(detailed["raw_local"] == local and detailed["raw_ancestral"] == ancestral and detailed["exact_16_to_14"],
                    "The two signed readings disagree on a literal cut or the candidate's canonical table")
            local_paid = raw_local and all(paid[label] for label in LOCAL) and bool(detailed["paid_local"])
            ancestral_paid = raw_ancestral and all(paid[label] for label in ANCESTORS) and bool(detailed["paid_ancestral"])
            both_paid = local_paid and ancestral_paid and bool(detailed["paid_both"])
        complete = both_paid and born_after_mark
        if complete:
            first_failed = None
        elif both_paid:
            first_failed = "preexisting_holder_sensitivity"
        elif not survives:
            first_failed = "fixed_original_input_or_retained_value_lost"
        elif not local:
            first_failed = "local_bypass" if cuts["omit_51"]["restores"] else "local_words_do_not_return"
        elif not ancestral:
            first_failed = "ancestral_restoration_or_reimposition_failed"
        elif all(paid.values()):
            first_failed = "paid_signed_projection_failed"
        else:
            first_failed = "paid_control_refused"
        return {"birth": self.age, "knot": law, "payer": payer, "holder": holder, "holder_birth": self.born[holder],
                "holder_born_after_mark": born_after_mark, "axes": axes, "slot": slot, "words": lost,
                "retains_g": self.g in axes, "direct": True, "holder_in_payer": holder in payer, "intact_originals": siblings,
                "all_survive": survives, "raw_cuts": cuts, "local_restoration": local, "ancestral_restoration": ancestral,
                "raw_local": raw_local, "raw_ancestral": raw_ancestral, "raw_both": both_raw, "local_paid": local_paid,
                "ancestral_paid": ancestral_paid, "both_paid": both_paid, "primary": complete, "first_failed": first_failed,
                "reached_paid_controls": paid, "paid_check": detailed,
                "returning_original_inputs": self.returning_inputs(axes, lost) if both_raw else None}

    def _record(self, loss):
        self.losses.append(loss)
        kind = "post_mark" if loss["holder_born_after_mark"] else "preexisting"
        reason = (kind, loss["first_failed"])
        if reason not in self.earliest:
            self.earliest[reason] = loss
        closest = self.nearest[kind]
        closest.append(loss)
        closest.sort(key=lambda row: (not row["both_paid"], not row["raw_both"], not row["raw_local"],
                                          not row["raw_ancestral"], not row["all_survive"],
                                          -sum(a["only_R"] for a in row["raw_cuts"].values()), row["birth"],
                                          row["holder"], row["slot"], row["words"][0]))
        del closest[12:]

    def observe(self, birth, knot, stage, *, offer):
        require(self.stop is None and birth == self.age + 1 == offer["absolute_birth"],
                "The readout advances only the actual next birth and stops at its first full case")
        before, law = self.stage, tuple(knot)
        payer = tuple(offer["held_pair"])
        require(read.laws_of(stage) == before + (law,) and offer["stage_sha256"] == read.stamp(stage)
                and tuple(sorted((*payer, offer["third"]))) == law and len(set(law)) == 3,
                "The observer changed the accepted physical birth, its held pair or preceding state")
        prior_mask = self.width_mask
        fresh = set(law) - names(before)
        require(fresh <= {prior_mask.bit_length()}, "The received knot skips a new distinction")
        self.stage, self.age = before + (law,), birth
        self.width_mask |= read.law_mask(law)
        self.born.update({n: birth for n in fresh})
        advance = self.controls.advance(birth, law, offer)
        paid = {name: bool(row["passes"]) for name, row in advance["arms"].items()}
        require(set(LOCAL) | set(ANCESTORS) <= set(paid) and paid["physical"], "The paid controls change the accepted chronology")
        if "requested_intact" in paid:
            require(paid["requested_intact"] == paid["intact"], "Two copies of the intact history disagree")
        counts, complete = {kind: Counter() for kind in self.nearest}, []
        with ExitStack() as stack:
            previous = read.Projection(stack, before, prior_mask)
            next_stage = read.Projection(stack, self.stage, self.width_mask)
            mask = read.law_mask(law)
            eligible = (set(law) & self.born.keys()) - set(self.R) - fresh
            for holder in sorted(eligible):
                tally = counts["post_mark" if self.born[holder] > self.N else "preexisting"]
                for slot in range(4):
                    axes = self.R[:slot] + (holder,) + self.R[slot+1:]
                    old = previous.table(axes)
                    current = next_stage.table(axes, prior=old, new_mask=mask)
                    old_mask, new_mask = read.table_mask(old), read.table_mask(current)
                    require(new_mask & ~old_mask == 0, "Adding a retained written knot restores a previously excluded word")
                    tally.update(("panels",))
                    if old_mask == new_mask:
                        continue
                    tally.update(("changed",))
                    lost = tuple(read.listed(old_mask ^ new_mask))
                    tally["lost_words"] += len(lost)
                    if old_mask != FULL or new_mask.bit_count() != 14:
                        continue
                    canonical = native.verified(tuple(read.listed(new_mask)), slot)
                    require(canonical["is_knot"], "A claimed 16-to-14 complementary loss is not canonical")
                    row = self.evaluate(before, axes, slot, lost, payer, law, paid)
                    row.update(before_mask=old_mask, after_mask=new_mask, canonical=canonical)
                    self._record(row)
                    tally.update(("exact",))
                    tally.update(key for key in ("all_survive", "local_restoration", "ancestral_restoration", "local_paid", "ancestral_paid", "both_paid", "primary") if row[key])
                    tally.update({public: bool(row[private]) for public, private in (("local_raw", "raw_local"), ("ancestral_raw", "raw_ancestral"), ("both_raw", "raw_both"))})
                    if row["primary"]:
                        complete.append(row)
        for kind, tally in counts.items():
            self.by_holder_birth[kind].update(tally)
            self.tally.update(tally)
            for key, count in tally.items():
                if count:
                    self.birth_counts[key].add(birth)
                    self.birth_counts_by_holder_birth[kind][key].add(birth)
        self.prefixes.append({"birth": birth, "knot": law, "payer": payer,
                              "counts": {k: dict(c) for k, c in counts.items()}, "reached_paid_controls": paid})
        if complete:
            row = min(complete, key=lambda a: (a["holder"], a["slot"], a["words"][0]))
            self.stop = {k: row[k] for k in ("birth", "knot", "payer", "holder", "slot", "axes", "words")}
        return self.stop

    def receipts(self):
        return {"source": self.source, "end": self.age, "decision": self.stop, "tally": dict(self.tally),
                "by_holder_birth": {k: dict(c) for k, c in self.by_holder_birth.items()},
                "distinct_births_by_holder_birth": {kind: {key: len(counts[key]) for key in TALLY_KEYS}
                                                    for kind, counts in self.birth_counts_by_holder_birth.items()},
                "distinct_births": {key: len(self.birth_counts[key]) for key in TALLY_KEYS},
                "prefixes": self.prefixes, "losses": self.losses, "nearest": self.nearest,
                "sensitivity_hits": [row for row in self.losses if row["both_paid"] and not row["holder_born_after_mark"]],
                "first_by_reason": list(self.earliest.values()), "first_paid_failures": self.controls.snapshot()["first_failures"]}
