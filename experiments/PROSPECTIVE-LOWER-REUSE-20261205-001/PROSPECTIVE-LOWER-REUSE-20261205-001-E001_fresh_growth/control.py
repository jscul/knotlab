"""Enroll one paid source before its future, then replay the same physical suffix in three matched histories."""

from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
import json

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B368 = "REUSE-LOWER-QUARTET-20261205-001"
B353 = "REUSE-JOINT-23-20261204-001"


def load(name, path):
    spec = spec_from_file_location(name, path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


old = load("_prospective_paid_parent", ROOT / "experiments" / B368 / (B368 + "-E001_next_use") / "control.py")
prefix = load("_prospective_paid_prefix", ROOT / "experiments" / B353 / (B353 + "-E001_later_free_use")
              / "growth/prefix_proof.py")
cover = prefix._coverage()
require, table, possible, WORDS = old.require, old.table, old.possible, old.WORDS
core = old.old
ARMS = ("actual", "omit_M", "omit_starting")


def knot(values):
    t = tuple(sorted(values))
    require(len(t) == 3 and len(set(t)) == 3 and all(type(x) is int and x >= 0 for x in t), "invalid knot")
    return t


def offer_pairs(births, offers):
    """Seven-column raw traces, accepted offer dictionaries, and aligned actual-payer pairs are supported."""
    rows = []
    for v in offers:
        if isinstance(v, dict):
            if v.get("verdict", "accepted") == "accepted":
                rows.append((tuple(v["knot"]) if "knot" in v else None, tuple(v["held_pair"])))
        elif len(v) == 7:
            if v[5] == "accepted":
                rows.append((tuple(v[4]), tuple(v[2])))
        else:
            require(len(v) == 2, "unrecognized accepted offer")
            rows.append((None, tuple(v)))
    require(len(rows) == len(births), "actual accepted payer count differs from the physical prefix")
    for law, (issued, pair) in zip(births, rows, strict=True):
        require((issued is None or issued == law) and len(pair) == len(set(pair)) == 2 and set(pair) < set(law),
                "actual payer and issued knot differ")
    return tuple(tuple(sorted(pair)) for _, pair in rows)


def funding(roster, law, width, prefer=None):
    """All original names stay declared if erasure removes their last written occurrence."""
    require(law not in roster and all(v <= width for v in law), "duplicate offer or skipped fresh name")
    aliases = []
    for pair in combinations(law, 2):
        third, = set(law) - set(pair)
        donors = [i for i, k in enumerate(roster) if pair[0] in k and pair[1] in k]
        if donors and max(pair) < width and third <= width:
            aliases.append({"held_pair": pair, "third": third, "donors": [{"index": i, "knot": roster[i]} for i in donors]})
    pairs = [a["held_pair"] for a in aliases]
    chosen = prefer if prefer in pairs else next(iter(pairs), None)
    return {"aliases": aliases, "chosen": chosen, "original_pair_retained": prefer in pairs if prefer else None,
            "fresh": max(law) == width, "width_before": width, "passes": bool(pairs)}


def renamed(law, width):
    return tuple(x if x < width else x + 3 for x in law)


def real_lift(state, width, companion, hidden):
    low = (1 << width) - 1
    physical = (state & low) | (state >> width) << (width + 3)
    return old.lift(physical, companion, hidden, (width, width + 1, width + 2))


class GateBook:
    """A certificate binds a canonical roster; each use records the actual append order separately."""
    def __init__(self):
        self.proofs = {}

    def check(self, stage):
        canonical = tuple(sorted(stage))
        key = core.digest(canonical)
        if key not in self.proofs:
            cert = cover.positive(canonical)
            if cert["passes"]:
                cover.verify_positive(canonical, cert)
            else:
                loss = cover.negative(canonical, cert["missing_triple"], cert["missing_word"])
                checked = cover.verify_negative(canonical, loss)
                if not checked["proof_verified"]:
                    require(table(canonical, cert["missing_triple"], [cert["missing_word"]])[cert["missing_word"]] is None,
                            "negative whole-stage witness failed independent SAT")
                require(loss["required"], "gate rejection is outside the required words")
                cert["negative_certificate"] = loss
            self.proofs[key] = cert
        cert = self.proofs[key]
        return {"passes": cert["passes"], "gate_key": key, "ordered_stage_sha256": core.digest(stage),
                **({} if cert["passes"] else {"missing_triple": cert["missing_triple"],
                                               "missing_word": cert["missing_word"]})}

    def step(self, stage, law, width, payer, role):
        f = funding(stage, law, width, payer)
        out = {"role": role, "knot": law, "funding": f, "before_sha256": core.digest(stage)}
        if f["chosen"] != payer:
            return {**out, "passes": False, "reason": "specified_pair_unavailable"}
        return {**out, **self.check(stage + (law,))}


class SourceStage:
    def __init__(self, base, births, pairs):
        self.base, self.births, self.pairs = base, births, pairs
        self.start_width = max(map(max, base)) + 1
        require(set(range(self.start_width)) == set().union(*base), "starting names are not contiguous")
        self.before = base + births[:-1]
        self.all = base + births
        self.M = births[-1]
        self.width = max(map(max, self.before)) + 1
        self.gates = GateBook()
        self.history_certificate = None
        self._cuts, self._templates, self._panels = {}, {}, {}

    def physical_certificate(self):
        if self.history_certificate is None:
            self.history_certificate = prefix.issue(self.base, self.births)
            prefix.verify(self.base, self.births, self.history_certificate)
        return self.history_certificate

    def quartets(self, idx, axes):
        result = {}
        for name, stage, cut_id in (("before_M", self.before, None), ("actual", self.all, None),
                                    ("omit_starting", self.all[:idx] + self.all[idx + 1:], idx)):
            key = name, cut_id, axes
            if key not in self._panels:
                self._panels[key] = table(stage, axes)
            result[name] = self._panels[key]
        return result

    def cut(self, idx):
        if idx in self._cuts:
            return self._cuts[idx]
        d = self.base[idx]
        initial = self.base[:idx] + self.base[idx + 1:]
        raw, reduced, width = self.base, initial, self.start_width
        changes, first_unpaid = [], None
        payments = []
        for at, (k, pair) in enumerate(zip(self.births[:-1], self.pairs[:-1], strict=True), 1):
            actual = funding(raw, k, width, pair)
            require(actual["chosen"] == pair, "the recorded pre-source physical payer was unavailable")
            cut = funding(reduced, k, width, pair)
            donors = next((a["donors"] for a in cut["aliases"] if a["held_pair"] == cut["chosen"]), [])
            summary = {"birth": at, "knot": k, "drawn": pair, "chosen": cut["chosen"], "fresh": cut["fresh"],
                       "chosen_donors": donors}
            payments.append(summary)
            if cut["chosen"] != pair:
                changes.append(summary)
            if not cut["passes"] and first_unpaid is None:
                first_unpaid = summary
            width += int(max(k) == width)
            raw += (k,)
            reduced += (k,)
        require(width == self.width and raw == self.before, "physical name clock changed")
        repay = funding(reduced, d, width)
        actual_m = funding(raw, self.M, width, self.pairs[-1])
        require(actual_m["chosen"] == self.pairs[-1], "recorded source payer was unavailable")
        cut_m = funding(reduced, self.M, width, self.pairs[-1])
        out = {"starting_index": idx, "erased": d, "retained_births_before_M": payments,
               "changed_prior_payers": changes, "first_unpaid": first_unpaid, "D_repayment": repay,
               "actual_M_funding": actual_m, "cut_M_funding": cut_m,
               "declared_but_unwritten_originals": sorted(set(range(self.start_width)) - set().union(*initial))}
        reason = ("unpayable_retained_birth_before_source" if first_unpaid else
                  "D_has_no_paying_pair_before_M" if not repay["passes"] else
                  "M_has_no_paying_pair_with_D_omitted" if not cut_m["passes"] else None)
        if not repay["passes"]:
            out["would_D_have_a_payer_after_literal_M"] = funding(reduced + (self.M,), d, width)["passes"]
        if reason is None:
            model = table(reduced + (self.M,), d, ["000"])["000"]
            if model is None:
                reason = "omitted_D_still_implied"
            else:
                out["endpoint_recovery_on_D"] = {"word": "000", "state": model,
                                                 "complement": hex(int(model, 16) ^ ((1 << width) - 1))}
                self.physical_certificate()
                out["cut_prefix_gate_proof"] = "The intact prefix covers every still-required word. The two D-equal endpoint states fill its only additional obligation at every earlier cut prefix."
                gate = self.gates.step(reduced, d, width, repay["chosen"], "repay_D_before_M")
                require(gate["passes"], "repaid D did not restore the original faithful pre-M law set")
                out["D_repayment_gate"] = gate
        out["status"] = reason or "funded_pre_M"
        self._cuts[idx] = (out, reduced)
        return out, reduced

    def template(self, idx, t, h, c):
        key = idx, t, h, c
        if key in self._templates:
            return self._templates[key]
        ancestry, reduced = self.cut(idx)
        d, width = self.base[idx], self.width
        names = (width, width + 1, width + 2)
        seq, substitute, pairs, last_pair = old.layout(t, c, h, names)
        attempts, arms = {}, {}
        record = {"t": t, "h": h, "replaced": next(v for v in self.M if v not in (t, h)), "c": c,
                  "private_names": names, "sponsors": seq, "substitute": substitute}
        funds = funding(reduced, seq[0], width, pairs[0])
        if funds["chosen"] != pairs[0]:
            receipt = {**record, "passes": False, "reason": "first_pair_unheld_after_D_omission", "payment": funds}
            self._templates[key] = receipt, arms
            return receipt, arms
        for repay, prefix_name in ((True, "D_repaid"), (False, "D_omitted")):
            stage = reduced + (d,) if repay else reduced
            events = attempts[prefix_name] = []
            for i, (law, pair) in enumerate(zip(seq, pairs, strict=True)):
                event = self.gates.step(stage, law, width + min(i, 3), pair, ("introduce_r", "introduce_p", "introduce_q", "attach_h")[i])
                events.append(event)
                if not event["passes"]:
                    break
                stage += (law,)
            if not events[-1]["passes"]:
                continue
            require([k for k in stage if names[1] in k and names[2] in k] == list(seq[2:]), "private pair did not recur")
            branches = [("actual" if repay else "omit_starting", self.M, ancestry["cut_M_funding"]["chosen"])]
            if repay:
                branches.append(("omit_M", substitute, last_pair))
            for name, law, pair in branches:
                event = self.gates.step(stage, law, width + 3, pair, name)
                events.append(event)
                if event["passes"]:
                    arms[name] = stage + (law,)
        receipt = {**record, "branches": attempts, "passes": set(arms) == set(ARMS)}
        self._templates[key] = receipt, arms
        return receipt, arms


@lru_cache(maxsize=16)
def stage_for(base, births, payers):
    return SourceStage(base, births, payers)


class Control:
    def __init__(self, base, physical_prefix_through_M, source, offers):
        base = tuple(knot(k) for k in base)
        births = tuple(knot(k) for k in physical_prefix_through_M)
        require(births and len(set(base + births)) == len(base) + len(births), "empty or duplicate physical history")
        self.ctx = stage_for(base, births, offer_pairs(births, offers))
        self.Q = tuple(source.get("quartet", source.get("axes", ())))
        self.idx = source["starting_index"]
        self.reported_exclusions = tuple(sorted(source["old_excluded"])) if "old_excluded" in source else None
        require(len(self.Q) == len(set(self.Q)) == 4 and all(0 <= q < self.ctx.start_width for q in self.Q)
                and 0 <= self.idx < len(base), "invalid original quartet or starting omission")
        require(source.get("source_birth", len(births)) == len(births)
                and tuple(source.get("source_knot", births[-1])) == births[-1]
                and tuple(source.get("starting_knot", base[self.idx])) == base[self.idx],
                "source chronological identities differ")
        self.summary = None
        self.suffix, self.steps, self.uses = [], [], []
        self.terminal_checks = {}

    def prepare(self):
        if self.summary is not None:
            return self.summary
        ctx, idx = self.ctx, self.idx
        self.summary = out = {"quartet": self.Q, "starting_index": idx, "source_birth": len(ctx.births),
                              "source_knot": ctx.M, "source_sha256": core.digest(ctx.all), "passes": False,
                              "selection": None, "attempts": []}
        if max(ctx.M) >= ctx.width:
            out["status"] = "fresh_M_preserves_all_preexisting_real_states"
            return out
        chronology, _ = ctx.cut(idx)
        out["chronology"] = chronology
        if chronology["status"] != "funded_pre_M":
            out["status"] = chronology["status"]
            return out
        panels = ctx.quartets(idx, self.Q)
        pre, post, cut = (set(possible(panels[k])) for k in ("before_M", "actual", "omit_starting"))
        missing = sorted(set(WORDS) - post)
        proper = all(len({w[:i] + w[i + 1:] for w in post}) == 8 for i in range(4))
        require(len(pre) == 16 and post and missing and proper and (pre - post) & cut,
                "reported source lacks a newly formed canonical quartet and an actual D restoration")
        self.forbidden = tuple(missing)
        require(self.reported_exclusions is None or self.reported_exclusions == self.forbidden,
                "source reader and paid control disagree on the quartet exclusions")
        out["source_tables"] = panels
        out["forbidden"] = self.forbidden
        held = {p for k in ctx.before for p in combinations(k, 2)}
        for h in sorted(ctx.M, key=lambda v: (v < ctx.start_width, v)):
            for t in (v for v in ctx.M if v != h):
                for c in range(ctx.start_width):
                    if c in self.Q or c in ctx.M or tuple(sorted((t, c))) not in held:
                        continue
                    trial, arms = ctx.template(idx, t, h, c)
                    out["attempts"].append(trial)
                    if not trial["passes"]:
                        continue
                    self.template = trial
                    self.initial_paid = arms
                    self.raw = {"actual": ctx.all, "omit_M": ctx.before,
                                "omit_starting": ctx.all[:idx] + ctx.all[idx + 1:]}
                    require(all({k for k in arms[name] if max(k) < ctx.width} == set(self.raw[name]) for name in ARMS),
                            "incorrect real rosters after private substitution")
                    self.paid = dict(arms)
                    self.now = ctx.width
                    # The template uses the same four NAE formulas for every relabelling.
                    # This eight-row enumeration validates both private signs before the
                    # switch and the constructive extension after it for all real t,c,h.
                    out["local_private_extension_rows"] = core.local_projection()
                    signed = {}
                    for name, target in (("omit_M", panels["before_M"]), ("omit_starting", panels["omit_starting"])):
                        erased = ctx.M if name == "omit_M" else ctx.base[idx]
                        signed[name] = {}
                        for w in self.forbidden:
                            if target[w] is None:
                                continue
                            s = int(target[w], 16)
                            versions = [s | bits << ctx.width for bits in range(8)]
                            off = [v for v in versions if all(core.fits(v, k) for k in arms[name])]
                            on = [v for v in versions if all(core.fits(v, k) for k in arms["actual"])]
                            require(not core.fits(s, erased) and not on and
                                    real_lift(s, ctx.width, c, h) in off, "source equal-state switch failed")
                            signed[name][w] = {"real": hex(s), "erased_word": core.word(s, erased),
                                               "private_off": list(map(hex, off)), "private_on": []}
                    out["signed_source_switches"] = signed
                    out.update(passes=True, status="funded_source", selection={
                        k: trial[k] for k in ("t", "h", "replaced", "c", "private_names", "sponsors", "substitute")})
                    return out
        out["status"] = "all_eligible_private_sources_exhausted"
        return out

    def advance(self, law, offer):
        """Advance the paid bookkeeping only after a real birth has been accepted by the blind generator."""
        require(self.prepare()["passes"], "only a sealed funded source can advance")
        law = knot(law)
        pair, = offer_pairs((law,), (offer,))
        ctx = self.ctx
        physical = {name: funding(stage, law, self.now, pair) for name, stage in self.raw.items()}
        require(physical["actual"]["chosen"] == pair, "actual suffix did not use its recorded held pair")
        mapped, mapped_pair = renamed(law, ctx.width), renamed(pair, ctx.width)
        paid = {name: funding(stage, mapped, self.now + 3, mapped_pair) for name, stage in self.paid.items()}
        public = [a["held_pair"] for a in physical["actual"]["aliases"]]
        common = [p for p in public if all(any(a["held_pair"] == renamed(p, ctx.width) for a in f["aliases"])
                                            for f in paid.values())]
        self.suffix.append(law)
        step = {"birth": len(ctx.births) + len(self.suffix), "knot": law, "physical_drawn_payer": pair,
                "mapped_knot": mapped, "physical": physical, "paid": paid, "common_public_pairs": common}
        self.steps.append(step)
        for name in ARMS:
            self.raw[name] += (law,)
            self.paid[name] += (mapped,)
        self.now += int(max(law) == self.now)
        return step

    def _coverage(self):
        count, ctx = len(self.suffix), self.ctx
        if count in self.terminal_checks:
            return self.terminal_checks[count]
        actual_certificate = prefix.issue(ctx.base, ctx.births + tuple(self.suffix))
        prefix.verify(ctx.base, ctx.births + tuple(self.suffix), actual_certificate)
        mapped = tuple(renamed(k, ctx.width) for k in self.suffix)
        branches = {}
        for name in ARMS:
            end = ctx.gates.check(self.paid[name])
            row = {"endpoint_gate": end, "prefixes_pass": end["passes"]}
            first_unpaid = next((step for step in self.steps if not step["paid"][name]["passes"]), None)
            row["first_unpaid_birth"] = first_unpaid["birth"] if first_unpaid else None
            if not end["passes"]:
                # A future physical knot cannot repair a missing equal word on its triple:
                # every then-unwritten real knot already has both equal words in the
                # faithful actual history, and every actual state has a private lift.
                lo, hi = 0, count
                while lo + 1 < hi:
                    middle = (lo + hi) // 2
                    if ctx.gates.check(self.initial_paid[name] + mapped[:middle])["passes"]:
                        lo = middle
                    else:
                        hi = middle
                previous = ctx.gates.check(self.initial_paid[name] + mapped[:hi - 1])
                failed = ctx.gates.check(self.initial_paid[name] + mapped[:hi])
                require(previous["passes"] and not failed["passes"], "unable to isolate first paid gate failure")
                row["first_gate_failure"] = {"birth": len(ctx.births) + hi, "previous": previous, "failed": failed}
            branches[name] = row
        result = {"actual_prefix_certificate": actual_certificate, "paid_arms": branches,
                  "future_real_equal_word_proof": "The terminal models cover every required word except equal words on "
                  "later-written real knots. Every such all-old knot has an equal-state certificate in the blind actual "
                  "prefix before it was added. Remap its names and lift with r=1-c, p=h, q=1-h in each arm. "
                  "Complementation supplies the other equal word. A knot with a newly introduced name imposes no earlier triple obligation."}
        self.terminal_checks[count] = result
        return result

    def check(self, finalist):
        """Check a physical strict reading only at the current, already accepted use."""
        require(self.steps and self.summary["passes"], "no post-source accepted birth")
        ctx, step = self.ctx, self.steps[-1]
        axes = tuple(finalist["axes"])
        signs = (finalist["word"], finalist["complement"])
        require(len(axes) == 4, "expected a four-name reading")
        slot_changes = [i for i in range(4) if self.Q[i] != axes[i]]
        require(len(axes) == 4 and len(slot_changes) == 1 and len(set(axes)) == 4
                and ctx.start_width <= axes[slot_changes[0]] < self.now and
                tuple(finalist.get("knot", step["knot"])) == step["knot"] and signs[0] in WORDS
                and signs[0].translate(core.FLIP) == signs[1], "different latest use, quartet, or signed pair")
        end = self._coverage()
        arms = end["paid_arms"]
        link = {"birth": step["birth"], "knot": step["knot"], "axes": axes, "signs": signs,
                "common_public_pairs": step["common_public_pairs"], "source_age": len(ctx.births),
                "terminal_receipt_suffix_length": len(self.suffix),
                "arm_status": {a: {"funded_each_prefix": z["first_unpaid_birth"] is None,
                                   "all_prefix_gates_pass": z["prefixes_pass"],
                                   "first_unpaid_birth": z["first_unpaid_birth"],
                                   "first_gate_failure": z.get("first_gate_failure")} for a, z in arms.items()}}
        invalid = [a for a, z in arms.items() if z["first_unpaid_birth"] is not None or not z["prefixes_pass"]]
        if invalid or not step["common_public_pairs"]:
            report = {**link, "passes": False, "status": "paid_history_unavailable" if invalid else "no_common_final_pair"}
            self.uses.append(report)
            return report
        drawn = step["physical_drawn_payer"]
        public = step["common_public_pairs"]
        payer = drawn if drawn in public else public[0]
        checks = {}
        q_clauses = tuple(tuple(-lit for lit in core.pins(self.Q, w)) for w in self.forbidden)
        mapped_axes = renamed(axes, ctx.width)
        for phase in ("before", "after"):
            panels = {}
            for name in ARMS:
                raw = self.raw[name][:-1] if phase == "before" else self.raw[name]
                paid = self.paid[name][:-1] if phase == "before" else self.paid[name]
                ordinary, private = table(raw, axes), table(paid, mapped_axes)
                require(possible(ordinary) == possible(private), "matched sixteen-word tables differ")
                lifts = {}
                for w in possible(ordinary):
                    s = real_lift(int(ordinary[w], 16), ctx.width, self.template["c"], self.template["h"])
                    require(core.word(s, mapped_axes) == w and all(core.fits(s, k) for k in paid),
                            "a complete positive raw state failed its constructive private lift")
                    lifts[w] = hex(s)
                panels[name] = {"real": ordinary, "paid": private, "real_states_lifted": lifts}
                if phase == "after" and name != "actual":
                    panels[name]["real_with_Q"] = table(raw, axes, signs, q_clauses)
                    panels[name]["paid_with_Q"] = table(paid, mapped_axes, signs, q_clauses)
                    require(all(ordinary[w] and private[w] and not panels[name]["real_with_Q"][w]
                                and not panels[name]["paid_with_Q"][w] for w in signs), "credited cut bypasses Q")
            checks[phase] = panels
        require(all(checks["before"]["actual"]["real"][w] and checks["after"]["actual"]["real"][w] is None
                    for w in signs), "nominated signs were not newly removed")
        public_cut = {"omit_source": "omit_M", "omit_lower": "omit_starting", "omit_M": "omit_M",
                      "omit_starting": "omit_starting"}
        supplied = {(public_cut[v.get("cut", v.get("omitted"))], v["reading_word"]): v["actual_state_hex"]
                    for v in finalist.get("actual_witnesses", ())}
        if supplied:
            require(set(supplied) == set(product(("omit_M", "omit_starting"), signs)), "restoration witness mismatch")
        complete = {}
        for cut, erased in (("omit_M", ctx.M), ("omit_starting", ctx.base[self.idx])):
            complete[cut] = {}
            for w in signs:
                physical = int(supplied.get((cut, w), checks["after"][cut]["real"][w]), 16)
                require(0 <= physical < (1 << self.now) and all(core.fits(physical, k) for k in self.raw[cut])
                        and core.word(physical, axes) == w and core.word(physical, self.Q) in self.forbidden
                        and not core.fits(physical, erased), "invalid signed complete restoration")
                private_start = ctx.width
                remapped = (physical & ((1 << private_start) - 1)) | (physical >> private_start) << (private_start + 3)
                states = [remapped | bits << private_start for bits in range(8)]
                off = [hex(s) for s in states if all(core.fits(s, k) for k in self.paid[cut])]
                on = [hex(s) for s in states if all(core.fits(s, k) for k in self.paid["actual"])]
                require(hex(real_lift(physical, ctx.width, self.template["c"], self.template["h"])) in off
                        and not on, "the fixed-real-state switch failed")
                complete[cut][w] = {"real": hex(physical), "old_quartet": core.word(physical, self.Q),
                                    "erased_word": core.word(physical, erased), "extensions_off": off,
                                    "extensions_on": on}
        result = {**link, "passes": True, "status": "two_strict_matched_paid_switches", "common_payer": payer,
                  "mapped_payer": renamed(payer, ctx.width), "drawn_payer_worked": payer == drawn,
                  "tables": checks, "signed_complete_states": complete,
                  "all_real_state_lift": "All future knots concern real identities only. Any intact or cut real state "
                  "extends in its matched arm with r=1-c, p=h, q=1-h. Every restoration violates the erased real law, "
                  "so the paid intact arm excludes all extensions of every restored state."}
        self.uses.append(result)
        return result

    def final_prefix_coverage(self):
        """Classify the recorded paid chronology even when no later reading reached its strict test."""
        setup = self.prepare()
        if not setup["passes"]:
            return {"reached": False, "status": "source_not_funded", "source_status": setup["status"]}
        end = self._coverage()
        arms = end["paid_arms"]
        good = all(v["prefixes_pass"] and v["first_unpaid_birth"] is None for v in arms.values())
        return {"reached": True, "status": "all_paid_prefixes_lawful" if good else "paid_prefix_failure",
                "source_birth": len(self.ctx.births), "terminal_birth": len(self.ctx.births) + len(self.suffix),
                "all_paid_prefixes_lawful": good, "paid_arms": arms, "strict_readings_tested": len(self.uses),
                "strict_readings_passed": sum(r["passes"] for r in self.uses),
                "coverage_receipt_suffix_length": len(self.suffix)}

    def receipts(self):
        """Include only proofs reached in this source and its issued suffix; omit unrelated cached candidates."""
        self.prepare()
        keys = set()
        def collect(value):
            if isinstance(value, dict):
                if "gate_key" in value:
                    keys.add(value["gate_key"])
                for child in value.values():
                    collect(child)
            elif isinstance(value, (list, tuple)):
                for child in value:
                    collect(child)
        collect(self.summary)
        collect(self.terminal_checks)
        return {"source": self.summary, "accepted_suffix": self.steps, "uses": self.uses,
                "checked_endpoints": self.terminal_checks,
                "source_physical_prefix_proof": self.ctx.history_certificate if self.summary.get("chronology", {}).get("cut_prefix_gate_proof") else None,
                "gate_proofs": {key: self.ctx.gates.proofs[key] for key in sorted(keys)}}


def calibrate():
    fixture = ROOT / "artifacts" / B368 / (B368 + "-E001_next_use") / "result.json"
    historical = json.loads(fixture.read_bytes())["witness"]
    base, births = historical["base"], historical["births"]
    require(len(births) == 28 and tuple(births[-1]) == (2, 15, 28), "the archived positive fixture changed")
    history = core.load("_prospective_formation_old_draws", core.FAMILY / "control_history.py")
    _, original, pay, _ = history._provenance()
    require(tuple(map(tuple, births[:26])) == original, "wrong historical receipt roster")
    payers = [p["payer"] for p in pay] + [(15, 19)]
    source_data = {"quartet": (5, 10, 15, 19), "starting_index": 29}
    start = perf_counter()
    control = Control(base, births[:27], source_data, payers)
    pre = control.prepare()
    elapsed = perf_counter() - start
    require(pre["passes"] and (pre["selection"]["t"], pre["selection"]["c"], pre["selection"]["h"]) == (15, 7, 27),
            "the source-only generalization did not reproduce B368")
    start = perf_counter()
    control.advance(births[-1], (15, 28))
    post = control.check(historical)
    after_seconds = perf_counter() - start
    require(post["passes"] and tuple(post["common_payer"]) == (15, 28), "the archived matched transfer failed")
    # A separate tiny name clock. Its next physical names 5 and 6 would collide with
    # private labels (5,6,7) under an identity mapping, and instead enter as 8 and 9.
    toy_init = ((0, 1, 2), (1, 3, 4))
    toy_sponsors = ((0, 1, 5), (1, 5, 6), (5, 6, 7), (2, 6, 7))
    rv, pv = toy_init, toy_init + toy_sponsors
    uses = [((0, 1, 5), (0, 1)), ((1, 5, 6), (1, 5))]
    for i, (law, pair) in enumerate(uses):
        mapped, paid = renamed(law, 5), renamed(pair, 5)
        require(funding(rv, law, 5 + i, pair)["chosen"] == pair and funding(pv, mapped, 8 + i, paid)["chosen"] == paid,
                "synthetic newly made distinction lost its payable identity")
        rv += (law,)
        pv += (mapped,)
    for real in range(1 << 7):
        s = real_lift(real, 5, 1, 2)
        require(all(core.fits(s, k) for k in pv) == all(core.fits(real, k) for k in rv),
                "synthetic fresh-name remapping failed literal full-state comparison")
    return {"archived_source_and_use_only": True, "funded_template": pre["selection"], "source_seconds": round(elapsed, 4),
            "matched_seconds": round(after_seconds, 4), "candidate": post["knot"], "common_payer": post["common_payer"],
            "strict_signed_pair": post["signs"], "synthetic_original_and_grown_rows": 128,
            "two_subsequent_real_fresh_ids": [[5, 8], [6, 9]]}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
