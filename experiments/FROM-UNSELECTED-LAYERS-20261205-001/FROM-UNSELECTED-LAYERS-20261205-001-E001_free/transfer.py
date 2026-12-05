"""Enroll a dynamic receiving birth and continue its literal and paid comparisons."""

from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "FREE-TWO-GENERATION-20261205-001"
EARLIER = Path("experiments") / PRIOR / f"{PRIOR}-E001_free"
IMPLEMENTATION = "17040324a33b914dffa27d953e3e6c664ea66f32"


def inherited(name):
    rel = EARLIER / f"{name}.py"
    path = ROOT / rel
    frozen = check_output(["git", "show", f"{IMPLEMENTATION}:{rel}"], cwd=ROOT)
    if path.read_bytes() != frozen:
        raise ValueError(f"The inherited implementation changed: {rel}")
    spec = spec_from_file_location(f"_unselected_layer_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prior = inherited("controls")
score = inherited("score")
Arm, exact, deep, paid, require = prior.Arm, prior.exact, prior.deep, prior.paid, prior.require
LOCAL = ("omit_51", "fresh_true", "fresh_null")
OLDER = ("intact", "omit_M", "omit_K", "omit_M_K", "omit_J", "omit_D")
RESTORING = ("omit_51", "fresh_null", "omit_M_K", "omit_D", "omit_J")


def layout_proof(arm, physical, raw):
    """Check an exact projection on all declared names, including unwritten ones in a cut."""
    n = prior.width(physical)
    names = arm.names(range(n))
    real = {name: ref for ref, name in enumerate(names)}
    private = {name: (ref, flip) for name, ref, flip in arm.private_bits}
    written = set().union(*arm.stage)
    require(len(real) == n and len(private) == len(arm.private_bits) and real.keys().isdisjoint(private)
            and private.keys() <= written <= real.keys() | private.keys(), "A paid roster writes outside its name map")
    require(sorted(law for law in arm.stage if private.keys().isdisjoint(law)) == sorted(map(arm.names, raw)),
            "A paid arm changes a retained real law")
    dependencies = real | {name: ref for name, (ref, _) in private.items()}
    rows = []
    for law in arm.stage:
        if private.keys().isdisjoint(law):
            continue
        refs = sorted({dependencies[name] for name in law})
        lifted = []
        for bits in product((0, 1), repeat=len(refs)):
            state = sum(bit << ref for ref, bit in zip(refs, bits, strict=True))
            witness = arm.lift(state)
            require(exact.bits(witness, names) == exact.bits(state, range(n)) and deep.law_holds(witness, (law,)),
                    "A private write excludes a complete assignment of declared real names")
            lifted.append(("".join(map(str, bits)), exact.bits(witness, law)))
        rows.append({"private_law": law, "real_dependencies": refs, "lift_rows": lifted})
    return {"real_name_map": names, "private_bits": arm.private_bits, "private_law_lifts": rows,
            "unwritten_real_names": sorted(real[name] for name in real.keys() - written), "full_projection_exact": True}


def cut_indices(base, source):
    """Translate recorded birth ages to literal ordered physical deletions."""
    m, k, j, n = (source[key] for key in ("M", "K", "J", "birth"))
    d = source["D_index"]
    require(0 < j < m < k < n and 0 <= d < len(base) and tuple(base[d]) == tuple(source["D"]),
            "Invalid chronological source or lower identity")
    mi, ki, ji, ni = (len(base) + age - 1 for age in (m, k, j, n))
    return {"physical": (), "intact": (), "omit_M": (mi,), "omit_K": (ki,), "omit_M_K": (mi, ki),
            "omit_J": (ji,), "omit_D": (d,), "omit_51": (ni,), "fresh_true": (), "fresh_null": (ni,)}


def prepare_local(base, births, source, offer):
    """Rank every eligible original pair at N, stopping on the first funded lawful pair."""
    base, births = exact.laws_of(base), exact.laws_of(births)
    stage = base + births
    n = source["birth"]
    before, law = stage[:-1], births[-1]
    require(n == len(births) and law == tuple(source["N"]), "The local preparation must stop at the candidate receiving birth")
    payer = prior.validate_offer(before, law, offer, n)
    drawn = offer["third"]
    require(payer == tuple(source["N_payer"]) and drawn == source["N_third"] and drawn not in payer,
            "The local comparison requires the exact physically drawn pair and third name")
    p = prior.width(before)
    q = p + 1
    require(p == prior.width(stage), "A fresh receiving law cannot exclude a word on already held names")
    indices = cut_indices(base, source)
    excluded = set(source["Q"]) | set(source["R"]) | set(law)
    for key in ("omit_M", "omit_K", "omit_J", "omit_D"):
        excluded.update(stage[indices[key][0]])
    eligible = sorted({pair for knot in before for pair in combinations(knot, 2) if pair[-1] < 27 and excluded.isdisjoint(pair)})
    gate = paid.GateBook()
    require(gate.check(before)["passes"], "The actual stage just before N failed its whole-stage gate")
    attempts = []
    for rank, (a, b) in enumerate(eligible, 1):
        trial = {"rank": rank, "anchors": (a, b), "writes": [], "forks": {}}
        attempts.append(trial)
        roster = before
        for width, sponsor, sponsor_pair in ((p, (a, b, p), (a, b)), (q, (a, p, q), (a, p))):
            step = deep.paid_step(gate, roster, sponsor, width, sponsor_pair, "introduce_private_name")
            trial["writes"].append(step)
            if not step["passes"]:
                break
            roster += (sponsor,)
        if len(roster) != len(before) + 2:
            continue
        replacement = (drawn, p, q)
        for name, final, wanted in (("fresh_true", law, payer), ("fresh_null", replacement, (p, q))):
            trial["forks"][name] = deep.paid_step(gate, roster, final, q + 1, wanted, name)
        if not all(step["passes"] for step in trial["forks"].values()):
            continue
        private = ((p, a, 1), (q, drawn, 1))
        layouts = {name: arm.export() for name, arm in (
            ("omit_51", Arm("omit_51", before, (), ())),
            ("fresh_true", Arm("fresh_true", roster + (law,), ((p, 2),), private)),
            ("fresh_null", Arm("fresh_null", roster + (replacement,), ((p, 2),), private)))}
        projection = {name: layout_proof(Arm(name, **layout), stage, before if name != "fresh_true" else stage)
                      for name, layout in layouts.items()}
        return {"passes": True, "status": "funded_local_source", "layouts": layouts, "attempts": attempts,
                "selection": {"rank": rank, "anchors": (a, b), "private_names": (p, q), "drawn_third": drawn,
                              "true_knot": law, "null_knot": replacement},
                "eligible_count": len(eligible), "projection": projection, "gate_proofs": gate.proofs}
    return {"passes": False, "status": "all_local_pairs_refused" if eligible else "no_disjoint_held_original_pair",
            "layouts": {}, "attempts": attempts, "eligible_count": len(eligible), "gate_proofs": gate.proofs}


def split_layouts(origin):
    """Replay a selected source only, preserving the actual name maps of older comparisons."""
    base = exact.laws_of(origin.get("base", origin.get("donor")))
    ancestry = origin["paid_layouts"]
    required = {"physical", *LOCAL, *OLDER}
    require(required <= ancestry.keys() <= required | {"requested_intact"}, "Missing or unknown enrolled paid comparisons")
    cuts = cut_indices(base, origin["source"])
    if "requested_intact" in ancestry:
        cuts["requested_intact"] = ()
    if "cuts" in origin:
        received = {key: tuple(value) for key, value in origin["cuts"].items()}
        require(received == cuts, "The source receipt changes one of the literal exclusions")
    # The historical scorer gives requested_intact special treatment as a duplicate. Here it may have its own paid law.
    label = {name: "matched_intact" if name == "requested_intact" else name for name in ancestry}
    converted = {label[name]: Arm(label[name], **value) for name, value in ancestry.items()}
    return converted, {label[name]: indices for name, indices in cuts.items()}


def signed_tables(snapshot, axes, words, source):
    """Compare literal and paid projections with the two restrictions separately."""
    labels = {"target": tuple(axes), "R": tuple(source["R"]), "Q": tuple(source["Q"])}
    restrictions = {"open": (), "R_only": ((labels["R"], tuple(source["R_words"])),),
                    "Q_only": ((labels["Q"], tuple(source["Q_words"])),)}
    n, result = snapshot["width"], {}
    for name, raw in snapshot["raw"].items():
        layout = snapshot["maps"][name]
        roster = snapshot["paid"][name]
        arm = Arm(name, roster, layout["shifts"], layout["private_bits"]) if roster is not None else None
        private = set(layout["private_names"])
        if arm is not None:
            require(sorted(law for law in roster if private.isdisjoint(law)) == sorted(map(arm.names, raw)),
                    "A paid history changes a retained law of its literal comparison")
        panels = {label: {} for label in labels}
        for mode, forbidden in restrictions.items():
            raw_clauses = [[-lit for lit in exact.literals(coords, word)] for coords, bad in forbidden for word in bad]
            with ExitStack() as stack:
                real = exact.Projection(stack, raw, (1 << n) - 1, raw_clauses)
                if arm is not None:
                    clauses = [[-lit for lit in exact.literals(arm.names(coords), word)] for coords, bad in forbidden for word in bad]
                    fitted = exact.Projection(stack, roster, (1 << (n + len(private))) - 1, clauses)
                for label, coords in labels.items():
                    observed = {word: hex(v) for word, v in zip(exact.WORDS, real.table(coords), strict=True) if v is not None}
                    table = {"raw": observed}
                    if arm is not None:
                        mapped = arm.names(coords)
                        matched = {word: hex(v) for word, v in zip(exact.WORDS, fitted.table(mapped), strict=True) if v is not None}
                        require(observed.keys() == matched.keys(), "The paid table differs from its literal comparison")
                        for word, witness in observed.items():
                            state = int(witness, 16)
                            lift = arm.lift(state)
                            require(exact.bits(lift, arm.names(range(n))) == exact.bits(state, range(n))
                                    and exact.bits(lift, mapped) == word and deep.law_holds(lift, roster)
                                    and all(exact.bits(lift, arm.names(r)) not in bad for r, bad in forbidden),
                                    "A projected real state fails its constructive paid lift")
                        table["paid"] = matched
                    panels[label][mode] = table
        signed = {}
        for word in words:
            model = panels["target"]["open"]["raw"].get(word)
            if model is None:
                continue
            real = int(model, 16)
            item = {"raw": model, "R_word": exact.bits(real, labels["R"]), "Q_word": exact.bits(real, labels["Q"]),
                    "violated_omissions": [law for law in snapshot["omissions"][name] if not deep.law_holds(real, (law,))]}
            if arm is not None:
                lift = arm.lift(real)
                extensions = [lift ^ sum(bit << v for bit, v in zip(flags, sorted(private), strict=True))
                              for flags in product((0, 1), repeat=len(private))]
                valid = [value for value in extensions if deep.law_holds(value, roster)]
                require(lift in valid, "A signed complete state has no prescribed paid extension")
                item.update(paid_lift=hex(lift), paid_extensions=[hex(v) for v in valid],
                            keeping_each_deleted_law=[sum(deep.law_holds(v, (arm.names(law),)) for v in valid)
                                                       for law in snapshot["omissions"][name]])
            signed[word] = item
        result[name] = {"tables": panels, "signed": signed, "paid_reached": arm is not None}
    return result


class Controls(prior.Controls):
    """Continue every fixed paid history using the actual pair, with no restart."""

    def __init__(self, origin):
        self.source = dict(origin["source"])
        self.age = self.source["birth"]
        self.stage = exact.laws_of(origin["stage"])
        base = exact.laws_of(origin.get("base", origin.get("donor")))
        births = exact.laws_of(origin["births"])
        require(len(births) == self.age and self.stage == base + births and self.stage[-1] == tuple(self.source["N"]),
                "The paid continuation must start on its fixed receiving birth")
        self.arms, self.cuts = split_layouts(origin)
        self.book, self.steps = paid.GateBook(), []
        for name, arm in self.arms.items():
            raw = tuple(law for i, law in enumerate(self.stage) if i not in self.cuts[name])
            layout_proof(arm, self.stage, raw)
            require(self.book.check(arm.stage)["passes"], "An enrolled comparison failed its whole-stage gate")
        self.before = self.snapshot()

    def prove(self, snapshot, axes, words):
        axes, words = tuple(axes), tuple(words)
        require(snapshot == self.snapshot() and len(set(axes)) == 4 and len(words) == 2
                and words[0].translate(exact.FLIP) == words[1], "The signed paid proof uses a different accepted reading")
        before = signed_tables(self.before, axes, words, self.source)
        after = signed_tables(snapshot, axes, words, self.source)
        target = {label: panel["tables"]["target"] for label, panel in after.items()}

        def absent(name, mode="open"):
            return set(words).isdisjoint(target[name][mode]["raw"])

        def strict(name, *modes):
            return set(words) <= target[name]["open"]["raw"].keys() and all(absent(name, mode) for mode in modes)

        local = strict("omit_51", "R_only") and strict("fresh_null", "R_only")
        old = absent("omit_M") and absent("omit_K") and all(strict(name, "R_only", "Q_only") for name in RESTORING[2:])
        paid_local = local and all(after[name]["paid_reached"] for name in LOCAL)
        older = (*OLDER, "matched_intact") if "matched_intact" in after else OLDER
        paid_old = old and all(after[name]["paid_reached"] for name in older)
        before_words = before["physical"]["tables"]["target"]["open"]["raw"]
        after_words = target["physical"]["open"]["raw"]
        exact_loss = len(before_words) == 16 and set(before_words) - set(after_words) == set(words)
        coverage = all(row["paid_reached"] for row in after.values())
        completed = exact_loss and paid_local and paid_old and coverage
        if completed:
            for name in RESTORING:
                require(all(values["violated_omissions"] and not any(values["keeping_each_deleted_law"])
                            for values in after[name]["signed"].values()),
                        "A restored fixed state survives reintroducing one of the omitted laws")
        return {"birth": self.age, "axes": axes, "words": words, "paid_coverage": coverage, "exact_16_to_14": exact_loss,
                "raw_local": local, "raw_ancestral": old, "paid_local": paid_local, "paid_ancestral": paid_old,
                "paid_both": completed, "before": before, "after": after}


class Scorer(score.Scorer):
    """Keep the source signs under their literal omissions even after payment stops."""

    def __init__(self, origin, controls):
        super().__init__(origin, controls)
        self.source_word_prefixes = []
        self.source_word_first_closed = {}
        self.measure_source_words()

    def measure_source_words(self):
        modes = {"omit_51": ("R",), "omit_M_K": ("R", "Q"), "omit_D": ("R", "Q"), "omit_J": ("R", "Q")}
        readings = {"R": (self.R, self.R_words), "Q": (self.Q, self.Q_words)}
        previous = self.source_word_prefixes[-1]["available"] if self.source_word_prefixes else None
        available = {}
        for name, labels in modes.items():
            available[name] = {}
            with ExitStack() as stack:
                projection = exact.Projection(stack, self._raw_cut(name), self.width_mask)
                for label in labels:
                    coords, words = readings[label]
                    present = tuple(word for word in words if projection.read(coords, word) is not None)
                    require(len(present) in (0, 2), "A returning source sign loses its complement")
                    available[name][label] = present
                    if previous is not None:
                        require(set(present) <= set(previous[name][label]), "A retained physical write restores a source sign")
                    if not present:
                        self.source_word_first_closed.setdefault(name, {}).setdefault(label, self.age)
        self.source_word_prefixes.append({"birth": self.age, "available": available})

    def observe(self, birth, knot, stage, *, offer):
        require(offer["birth"] == birth == offer.get("absolute_birth", birth),
                "The new physical tape and its absolute birth disagree")
        stop = super().observe(birth, knot, stage, offer={**offer, "absolute_birth": birth})
        self.measure_source_words()
        return stop

    def receipts(self):
        readings = {"R": (self.R, self.R_words), "Q": (self.Q, self.Q_words)}
        return {**super().receipts(), "source_word_return": {"readings": readings,
                "prefixes": self.source_word_prefixes, "first_closed": self.source_word_first_closed}}


def make_controls(origin):
    return Controls(origin)


def observer(origin, controls=None):
    """Provide the absolute-birth callback and receipts at the enrolled mark."""
    return Scorer(origin, make_controls(origin) if controls is None else controls)
