"""Source-only funded comparisons and exact readings on the subsequently observed physical births."""

import gzip
import importlib.util
import json
from itertools import combinations, product
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "PROSPECTIVE-LOWER-REUSE-20261205-001"
FAMILY = PREVIOUS + "-E001_fresh_growth"
ORIGINAL = ROOT / "experiments" / PREVIOUS / FAMILY
SEALED = ROOT / "research" / PREVIOUS / "payment_sensitivity"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


supplement = load("_sealed_retro_payment_source", SEALED / "check.py")
old = supplement.old
physical = load("_sealed_physical_reader_for_paid", ORIGINAL / "reader.py")
require, core, ARMS = old.require, old.core, old.ARMS
WORDS = old.WORDS


def moved(names, boundary, extra):
    return tuple(v if v < boundary else v + extra for v in names)


def moved_state(state, boundary, extra):
    return (state & ((1 << boundary) - 1)) | ((state >> boundary) << (boundary + extra))


def public_pairs(funding):
    return [row["held_pair"] for row in funding["aliases"]]


def choose(pairs, drawn):
    return drawn if drawn in pairs else next(iter(pairs), None)


def recovered(state, boundary, extra):
    return (state & ((1 << boundary) - 1)) | ((state >> (boundary + extra)) << boundary)


def source_supplement(base_control, book):
    ctx = base_control.ctx
    width, m, d = ctx.width, ctx.M, ctx.base[base_control.idx]
    old_stages = base_control.initial_paid
    bare = base_control.raw["omit_starting"]
    donors = [{"pair": pair, "donors": [k for k in bare if set(pair) <= set(k)]} for pair in combinations(d, 2)]
    missing = [row["pair"] for row in donors if not row["donors"]]
    out = {"passes": False, "selection": None, "missing_original_pairs": missing, "D_pair_donors": donors,
           "attempts": []}
    if len(missing) != 1:
        return {**out, "status": "requires_exactly_one_missing_D_pair"}, None
    pair, = missing
    held = {arm: supplement.paid_pairs(stage) for arm, stage in old_stages.items()}
    require(pair not in held["omit_starting"] and all(pair in held[a] for a in ("actual", "omit_M")),
            "the initial paid arms and literal D omission disagree on the missing pair")
    excluded = set(base_control.Q + m + d)
    z = width + 3
    require(all(max(map(max, stage)) == z - 1 for stage in old_stages.values()), "wrong private source clock")
    for x in pair:
        y, = (v for v in pair if v != x)
        for c in range(ctx.start_width):
            if c in excluded:
                continue
            first = tuple(sorted((x, c)))
            missing_in = [arm for arm in ARMS if first not in held[arm]]
            if missing_in:
                out["attempts"].append({"x": x, "y": y, "c": c, "passes": False, "pair_unheld_in": missing_in})
                continue
            trial = supplement.attempt(old_stages, x, y, c, z, book)
            out["attempts"].append(trial)
            if trial["passes"]:
                selection = {key: trial[key] for key in ("x", "y", "c", "z", "laws", "required_pairs")}
                stages = {arm: stage + trial["laws"] for arm, stage in old_stages.items()}
                require(all(pair in supplement.paid_pairs(stage) for stage in stages.values()), "missing final pair")
                return {**out, "passes": True, "status": "source_paid", "selection": selection,
                        "new_private_name_lift": supplement.local_lift_rows(),
                        "source_sha256": {a: core.digest(s) for a, s in stages.items()}}, stages
    return {**out, "status": "source_supplements_exhausted"}, None


class Comparison:
    def __init__(self, control, paid, supplement_choice=None):
        self.source = control
        self.boundary = control.ctx.width
        self.supplement = supplement_choice
        self.extra = 4 if supplement_choice else 3
        self.paid = dict(paid)
        self.first_failure = {}
        self.source_proof = self.prove_lift()

    def map(self, names):
        return moved(names, self.boundary, self.extra)

    def lift(self, value):
        boundary = self.boundary
        lifted = old.old.lift(moved_state(value, boundary, self.extra), self.source.template["c"],
                              self.source.template["h"], (boundary, boundary + 1, boundary + 2))
        if self.supplement:
            lifted |= (1 - ((value >> self.supplement["x"]) & 1)) << (boundary + 3)
        require(value == recovered(lifted, boundary, self.extra), "a real value changed during extension")
        return lifted

    def prove_lift(self):
        source = self.source
        laws = tuple(source.template["sponsors"])
        more = tuple(self.supplement["laws"]) if self.supplement else ()
        additions = {arm: laws + ((source.template["substitute"],) if arm == "omit_M" else ()) + more for arm in ARMS}
        for arm in ARMS:
            mapped = tuple(self.map(law) for law in source.raw[arm])
            require(len(self.paid[arm]) == len(set(self.paid[arm])) and set(self.paid[arm]) == set(mapped + additions[arm]),
                    "the paid source differs from the physical cut outside its private laws")
        local = sorted({v for arm in ARMS for law in additions[arm] for v in law if v < self.boundary})
        for bits in product((0, 1), repeat=len(local)):
            state = sum(bit << v for bit, v in zip(bits, local, strict=True))
            require(all(core.fits(self.lift(state), law) for arm in ARMS for law in additions[arm]),
                    "constructive lift fails on a local real assignment")
        return {"boundary": self.boundary, "private_names": list(range(self.boundary, self.boundary + self.extra)),
                "local_real_axes": local, "rows_verified": 1 << len(local), "added_laws": additions,
                "old_template": source.prepare()["selection"], "supplement": self.supplement}

    def advance(self, law, pair, width, age, actual_funding, book):
        mapped, preferred = self.map(law), self.map(pair)
        rows = {}
        for arm, stage in self.paid.items():
            f = old.funding(stage, mapped, width + self.extra, preferred)
            require(f["fresh"] == actual_funding["fresh"], "a private roster changed the fresh-name clock")
            new = stage + (mapped,)
            gate = book.check(new)
            rows[arm] = {"funding": f, "gate": gate, "before_sha256": core.digest(stage)}
            if arm not in self.first_failure and (not f["passes"] or not gate["passes"]):
                self.first_failure[arm] = {"birth": age, "knot": law, **rows[arm]}
            self.paid[arm] = new
        common = [p for p in public_pairs(actual_funding)
                  if all(self.map(p) in public_pairs(r["funding"]) for r in rows.values())]
        return {"mapped_knot": mapped, "mapped_drawn_payer": preferred, "arms": rows, "common_public_pairs": common,
                "lawful_through_birth": not self.first_failure}


def both_tables(stage, axes, quartet, q_clauses):
    return {name: {"target": old.table(stage, axes, exclude=clauses),
                   "Q": old.table(stage, quartet, exclude=clauses)}
            for name, clauses in (("free", ()), ("with_Q", q_clauses))}


def phase_stages(rosters, phase):
    return {a: s[:-1] if phase == "before" else s for a, s in rosters.items()}


def signed_witnesses(case, signs):
    names = {"omit_M": "omit_M", "omit_source": "omit_M", "omit_lower": "omit_starting",
             "omit_starting": "omit_starting"}
    rows = {}
    for w in case["actual_witnesses"]:
        arm, sign = names[w.get("cut", w.get("omitted"))], w["reading_word"]
        require((arm, sign) not in rows, "duplicate full-state restoration")
        rows[arm, sign] = int(w["actual_state_hex"], 16)
    require(set(rows) == set(product(ARMS[1:], signs)), "each cut must provide both original full-state witnesses")
    return rows


def fixed_states(config, raw, axes, signed, q_filter):
    control = config.source
    physical_width = 1 + max(map(max, raw["actual"]))
    result = {}
    for (arm, sign), state in signed.items():
        erased = control.ctx.M if arm == "omit_M" else control.ctx.base[control.idx]
        q_word = core.word(state, control.Q)
        require(0 <= state < 1 << physical_width and core.word(state, axes) == sign and
                all(core.fits(state, k) for k in raw[arm]) and
                not core.fits(state, erased) and q_word in control.forbidden, "bad physical restoration certificate")
        masked = moved_state(state, config.boundary, config.extra)
        lifted = config.lift(state)
        row = {"physical_hex": hex(state), "lift_hex": hex(lifted), "Q_word": q_word,
               "erased_knot": erased, "erased_word": core.word(state, erased)}
        for phase in ("before", "after"):
            stages = phase_stages(config.paid, phase)
            off, on, with_q = [], [], []
            for private in range(1 << config.extra):
                full = masked | (private << config.boundary)
                if all(core.fits(full, k) for k in stages[arm]):
                    off.append(hex(full))
                    if all(any(bool((full >> (abs(l) - 1)) & 1) == (l > 0) for l in clause) for clause in q_filter):
                        with_q.append(hex(full))
                if all(core.fits(full, k) for k in stages["actual"]):
                    on.append(hex(full))
            require(hex(lifted) in off and not on and not with_q, "fixed switch admitted a bypass or lost its lift")
            row[phase] = {"off": off, "on": on, "off_with_Q": with_q, "tested_private_rows": 1 << config.extra}
        result.setdefault(arm, {})[sign] = row
    return result


def compare_panels(config, raw_panels, axes, q_clauses):
    panels, total_lifts = {}, 0
    q = config.source.Q
    for phase in ("before", "after"):
        panels[phase] = {}
        for arm, stage in phase_stages(config.paid, phase).items():
            panels[phase][arm] = private = both_tables(stage, config.map(axes), config.map(q), q_clauses)
            for setting in ("free", "with_Q"):
                for names, coords in (("target", axes), ("Q", q)):
                    ordinary = raw_panels[phase][arm][setting][names]
                    require(old.possible(ordinary) == old.possible(private[setting][names]), "paid and physical tables differ")
                    for word in old.possible(ordinary):
                        state = config.lift(int(ordinary[word], 16))
                        require(core.word(state, config.map(coords)) == word and all(core.fits(state, k) for k in stage)
                                and (setting == "free" or core.word(state, q) not in config.source.forbidden),
                                "full raw table witness failed literal paid lift")
                        total_lifts += 1
    return {"tables": panels, "literal_table_witnesses_lifted": total_lifts}


class Paid:
    """Prepare at formation, then observe accepted knots. Methods never draw future proposals."""

    def __init__(self, base, births, source, offers):
        self.base = old.Control(base, births, source, offers)
        self.book = old.GateBook()
        self.width = self.base.ctx.width
        self.age = len(self.base.ctx.births)
        self.raw = {}
        self.setups = {}
        self.summary = None
        self.steps, self.uses = [], []
        self.revised_required = None

    def prepare(self, revised_required=True):
        if self.summary is not None:
            require(self.revised_required == revised_required, "comparison enrollment mode changed")
            return self.summary
        self.revised_required = revised_required
        baseline = self.base.prepare()
        out = self.summary = {"passes": False, "status": baseline["status"], "baseline": baseline, "revised": None,
                              "selection": None, "source_birth": self.age, "revised_required": revised_required}
        if not baseline["passes"]:
            return out
        self.raw = dict(self.base.raw)
        self.setups["baseline"] = Comparison(self.base, self.base.initial_paid)
        if revised_required:
            revised, stages = source_supplement(self.base, self.book)
            out.update(revised=revised, selection=revised["selection"], status=revised["status"])
            if not revised["passes"]:
                return out
            self.setups["revised"] = Comparison(self.base, stages, revised["selection"])
        else:
            out["selection"] = baseline["selection"]
        out.update(passes=True, status="funded_comparison_source",
                   source_lifts={name: cfg.source_proof for name, cfg in self.setups.items()})
        return out

    def advance(self, knot, offer):
        require(self.summary is not None and self.summary["passes"], "no enrolled paid source")
        law = old.knot(knot)
        pair, = old.offer_pairs((law,), (offer,))
        age = self.age + 1
        if isinstance(offer, dict) and "birth" in offer:
            require(offer["birth"] == age, "paid continuation skipped an accepted birth")
        f = old.funding(self.raw["actual"], law, self.width, pair)
        require(f["chosen"] == pair, "archived payer missing from physical prefix")
        stage = self.raw["actual"] + (law,)
        gate = self.book.check(stage)
        require(gate["passes"], "the actual accepted physical stage failed its entire gate")
        if isinstance(offer, dict) and offer.get("stage_sha256"):
            require(offer["stage_sha256"] == gate["ordered_stage_sha256"], "physical stage hash differs")
        row = {"birth": age, "knot": law, "drawn_pair": pair, "physical_funding": f, "physical_gate": gate}
        for name, cfg in self.setups.items():
            row[name] = cfg.advance(law, pair, self.width, age, f, self.book)
        self.raw = {a: roster + (law,) for a, roster in self.raw.items()}
        self.steps.append(row)
        self.width += int(f["fresh"])
        self.age = age
        return row

    def common_pairs(self, which="baseline"):
        require(bool(self.steps) and which in self.setups, "unobserved payment comparison")
        return list(self.steps[-1][which]["common_public_pairs"])

    def test(self, case, common_payer=None):
        require(bool(self.steps), "no downstream birth to compare")
        event = self.steps[-1]
        axes, q = tuple(case["axes"]), self.base.Q
        require(len(axes) == len(q) == 4, "expected a quartet")
        changes = [i for i in range(len(q)) if axes[i] != q[i]]
        require(len(axes) == 4 and len(set(axes)) == 4 and len(changes) == 1 and
                self.base.ctx.start_width <= axes[changes[0]] < self.width and case.get("birth", self.age) == self.age and
                tuple(case["knot"]) == event["knot"], "case does not match the latest physical birth and one replacement")
        signs = (case["word"], case["complement"])
        require(signs[0] in WORDS and signs[0].translate(core.FLIP) == signs[1], "noncomplementary signed pair")
        if "complete_stage_sha256" in case:
            require(core.digest(self.raw["actual"]) == case["complete_stage_sha256"], "mismatched physical reading")
        if "source_birth" in case:
            require(case["source_birth"] == len(self.base.ctx.births) and case["starting_index"] == self.base.idx
                    and tuple(case["old_quartet"]) == q, "case refers to another source")
        slot = changes[0]
        ctrl = self.base
        filters = tuple(tuple(-lit for lit in core.pins(q, word)) for word in ctrl.forbidden)
        signed = signed_witnesses(case, signs)
        coverage = {name: self.common_pairs(name) for name in self.setups}
        applicable = [name for name, cfg in self.setups.items() if not cfg.first_failure]
        shared = [p for p in public_pairs(event["physical_funding"]) if applicable and
                  all(p in coverage[name] for name in applicable)]
        drawn = event["drawn_pair"]
        chosen = tuple(common_payer) if common_payer is not None else choose(shared, drawn)
        if common_payer is not None:
            # A downstream comparison can specify a held pair even if a historical
            # prefix already failed. Report that failed history normally.
            require(chosen in public_pairs(event["physical_funding"]) and
                    all(chosen in coverage[n] for n in applicable), "specified payer is outside a lawful matched arm")
        raw = {phase: {arm: both_tables(stage, axes, q, filters) for arm, stage in phase_stages(self.raw, phase).items()}
               for phase in ("before", "after")}
        for w in signs:
            require(raw["before"]["actual"]["free"]["target"][w] and raw["after"]["actual"]["free"]["target"][w] is None
                    and all(raw["after"][a]["free"]["target"][w] and raw["after"][a]["with_Q"]["target"][w] is None
                            for a in ARMS[1:]), "physical case does not have two strict cutoff restorations")
        supports = [physical.support_counts(self.raw["actual"][:-1], self.raw["actual"], (1 << self.width) - 1,
                                            axes, w, slot) for w in signs]
        keys = ("word", "sibling_word", "before_lost", "after_sibling_on_same_original", "removed_originals",
                "all_supports_survive")
        if "original_supports" in case:
            require([{k: r[k] for k in keys} for r in supports] ==
                    [{k: r[k] for k in keys} for r in case["original_supports"]], "physical survivor counts differ")
        require(len({(s["before_lost"], s["after_sibling_on_same_original"]) for s in supports}) == 1,
                "missing complementary original-input symmetry")
        all_survive = all(s["all_supports_survive"] for s in supports)
        report = {"birth": self.age, "knot": event["knot"], "axes": axes, "signs": signs, "Q": q,
                  "physical_tables": raw, "original_supports": supports, "all_survive": all_survive,
                  "common_public_pairs": coverage, "common_across_lawful_comparisons": shared, "drawn_pair": drawn,
                  "common_payer": chosen, "baseline": None, "revised": None}
        for name, cfg in self.setups.items():
            payer = chosen if chosen in coverage[name] else choose(coverage[name], drawn)
            row = report[name] = {"passes": False, "common_public_pairs": coverage[name], "common_payer": payer,
                                  "drawn_payer_worked": payer == drawn, "first_failure": cfg.first_failure.copy(),
                                  "all_survive": all_survive, "strict_all_survive": False}
            if cfg.first_failure or payer is None:
                row["status"] = "paid_history_unavailable" if cfg.first_failure else "no_common_final_pair"
                continue
            switches = fixed_states(cfg, self.raw, axes, signed, filters)
            row.update(passes=True, status="two_strict_matched_paid_switches", mapped_payer=cfg.map(payer),
                       signed_complete_states=switches, **compare_panels(cfg, raw, axes, filters),
                       strict_all_survive=all_survive, paid_original_supports=[{k: r[k] for k in keys} for r in supports],
                       exact_support_identity="Every paid state restricts to a raw state. The constructive source "
                       "lift preserves every real value through every remapped suffix law, in both directions of the count.")
        active = report["revised" if self.revised_required else "baseline"]
        report.update(passes=active["passes"], strict_all_survive=active["strict_all_survive"], status=active["status"],
                      common_payer=active["common_payer"])
        self.uses.append(report)
        return report

    def finish(self):
        require(self.summary is not None, "prepare the source first")
        return {"source_status": self.summary["status"], "source_birth": len(self.base.ctx.births), "terminal_birth": self.age,
                "revised_required": self.revised_required, "comparisons": {
                    n: {"all_paid_prefixes_lawful": not cfg.first_failure, "first_failure": cfg.first_failure.copy(),
                        "strict_uses": len(self.uses), "strict_passes": sum(r[n]["passes"] for r in self.uses)}
                    for n, cfg in self.setups.items()}}

    def receipts(self):
        return {"source": self.summary, "baseline_source_evidence": self.base.receipts(), "accepted_suffix": self.steps,
                "uses": self.uses, "terminal": self.finish(), "gate_proofs": self.book.proofs}


def calibrate():
    """Published group 2's paid positive and group 6's exactly matched revised-versus-baseline comparison."""
    archive = ROOT / "artifacts" / PREVIOUS / FAMILY
    def read(group, stem, compressed=False):
        path = archive / stem / (f"group-{group}.json" + (".gz" if compressed else ""))
        data = path.read_bytes()
        return json.loads(gzip.decompress(data) if compressed else data)
    output = {}
    for group, birth, revised in ((2, 52, False), (6, 62, True)):
        start = perf_counter()
        donor = read(group, "donors")
        enrollment = read(group, "enrollment")
        prior = read(group, "source-control", True)
        history = read(group, "later")
        readings = read(group, "later-readings", True)
        target = next(c["use"] for c in readings["paid_tests"] if c["use"]["birth"] == birth)
        case = next(c for row in readings["readings"] if row["birth"] == birth for c in row["candidates"]
                    if c["axes"] == target["axes"] and c["word"] == target["word"])
        p = Paid(donor["base"], enrollment["births"], prior["source"], enrollment["accepted_events"])
        ready = p.prepare(revised)
        require(ready["passes"], "archived funding did not reproduce")
        source_seconds = perf_counter() - start
        source_age = len(enrollment["births"])
        for k, offer in zip(history["births"][source_age:birth], history["accepted_events"][source_age:birth], strict=True):
            p.advance(k, offer)
        r = p.test(case)
        terminal = p.finish()["comparisons"]
        require(r["passes"] and bool(r["baseline"]["passes"]) != revised, "archive paid switch disagrees")
        if revised:
            require(ready["selection"]["x"] == 11 and ready["selection"]["c"] == 1 and
                    terminal["baseline"]["first_failure"]["omit_starting"]["birth"] == 24 and
                    terminal["revised"]["all_paid_prefixes_lawful"] and r["common_payer"] == (5, 35) and
                    r["strict_all_survive"] and all(v["before_lost"] == 68 for v in r["original_supports"]),
                    "sealed group-6 supplement did not reproduce")
        output[group] = {"birth": birth, "total_seconds": round(perf_counter() - start, 4),
                         "source_seconds": round(source_seconds, 4), "passes": r["passes"],
                         "baseline_passes": r["baseline"]["passes"], "revised_passes": r["revised"]["passes"] if revised else None,
                         "common_payer": r["common_payer"], "all_survive": r["all_survive"],
                         "signed_support": [(s["before_lost"], s["after_sibling_on_same_original"]) for s in r["original_supports"]],
                         "certified_post_source_gates": len(p.book.proofs)}
    return output


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
