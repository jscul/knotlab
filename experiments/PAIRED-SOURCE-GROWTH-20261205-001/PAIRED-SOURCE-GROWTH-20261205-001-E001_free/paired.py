"""Choose the first repeat from the source reading and keep its fixed comparisons."""

from contextlib import ExitStack
import gzip
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "DIRECT-DEEP-REUSE-20261205-001"
PARENT_ARCHIVE = f"artifacts/{PARENT}/{PARENT}-E001_direct"
ARCHIVED_UPPER = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"


def load(name, path):
    spec = spec_from_file_location(f"_paired_source_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


actual = load("actual", ROOT / "experiments" / PARENT / f"{PARENT}-E001_direct" / "actual.py")
deep, read, paid, require = actual.deep, actual.read, actual.paid, actual.require
REFERENCES = {"keep_M_K": "actual", "omit_M": "omit_M", "omit_K": "actual", "omit_M_K": "omit_M"}
SKIP = {"omit_K", "omit_M_K"}
CUTS = ("omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J")
STRICT_CUTS = ("omit_M_K", "omit_D", "omit_J")


def erased(stage, indices):
    return tuple(law for i, law in enumerate(stage) if i not in indices)


def source_signs(stage, width, axes, values):
    with ExitStack() as stack:
        raw = read.Projection(stack, stage, (1 << width) - 1)
        states = [raw.read(axes, value) for value in values]
    require((states[0] is None) == (states[1] is None), "Complementary source words disagree")
    return {value: read.witness(state, axes) for value, state in zip(values, states, strict=True)}


def stage_stamps(snapshot):
    return {kind: {name: read.stamp(stage) if stage is not None else None for name, stage in stages.items()}
            for kind, stages in snapshot.items() if kind != "width"}


class Paired:
    """One ordered prefix. The source repeat is selected before any reading of its use."""

    def __init__(self, base, formation, source, paid, Jcontrol):
        births = formation["births"] if isinstance(formation, dict) else formation
        self.base = read.laws_of(base)
        self.births = read.laws_of(births)
        self.age = self.M_age = source["source_birth"]
        self.stage = self.base + self.births
        self.width = max(map(max, self.stage)) + 1
        self.source = source
        self.Q, self.forbidden = tuple(source["quartet"]), tuple(source["old_excluded"])
        self.blockers = tuple([-lit for lit in read.literals(self.Q, word)] for word in self.forbidden)
        self.M_index = len(self.stage) - 1
        self.D_index = source["starting_index"]
        self.J_index = Jcontrol.erase
        self.paid, self.J = paid, Jcontrol
        require(len(self.births) == self.age and self.births[-1] == tuple(source["source_knot"])
                and len(self.Q) == len(set(self.Q)) == 4 and self.forbidden[0].translate(read.FLIP) == self.forbidden[1]
                and paid.age == self.age and paid.prepare(False)["passes"] and Jcontrol.lock()["passes"]
                and paid.raw["actual"] == self.stage and Jcontrol.stage == self.stage,
                "The paired observer must start immediately at its fixed lawful formation")
        self.reference = paid.setups["baseline"]
        self.live = {"keep_M_K": self.reference.paid["actual"], "omit_M": self.reference.paid["omit_M"],
                     "omit_D": self.reference.paid["omit_starting"], "omit_J": Jcontrol.paid_stage}
        self.initial_paid = dict(self.live)
        self.first_failure = {}
        self.reference_alternates = []
        self.all_actual_post_M = True
        self.first_repeat = None
        self.double_Q_first_closed = None
        self._M_off_signs = source_signs(erased(self.stage, (self.M_index,)), self.width, self.Q, self.forbidden)
        require(all(self._M_off_signs.values()), "Omitting M at formation did not recover both source words")
        self.initial_M_off_signs = self._M_off_signs
        self.steps = []
        self.uses = []
        self._measured = {}
        self.gate_keys = set()
        self.before = None
        self.after = self._snapshot()

    def _indices(self):
        indices = {"keep_M_K": (), "omit_M": (self.M_index,), "omit_D": (self.D_index,), "omit_J": (self.J_index,)}
        if self.first_repeat:
            k_index = len(self.base) + self.first_repeat["birth"] - 1
            indices.update(omit_K=(k_index,), omit_M_K=(self.M_index, k_index))
        return indices

    def _snapshot(self):
        return {"raw": {name: erased(self.stage, indices) for name, indices in self._indices().items()},
                "paid": {name: self.live[name] if name not in self.first_failure else None for name in self.live},
                "width": self.width}

    def _map(self, name, values):
        return actual.mapped(values, self.J.g) if name == "omit_J" else self.reference.map(values)

    def _lift(self, name, state):
        if name == "omit_J":
            return actual.lift(state, self.J.founder["founder_payer"][0], self.J.g)
        return self.reference.lift(state)

    def _private_bits(self, name):
        if name == "omit_J":
            return (self.J.g,)
        return tuple(range(self.reference.boundary, self.reference.boundary + self.reference.extra))

    def _paid_width(self, name, real_width):
        return real_width + len(self._private_bits(name))

    def _advance_reference(self, label, reference, law, drawn, md_step, age, skip):
        stage = self.live[label]
        if label in self.first_failure:
            return {"passes": False, "stopped_at": self.first_failure[label]["birth"]}
        reference_step = md_step["arms"][reference]
        required = reference_step["funding"]["chosen"]
        mapped, mapped_drawn = self.reference.map(law), self.reference.map(drawn)
        if skip:
            return {"passes": True, "skips_K": True, "reference_payer": required, "before_sha256": read.stamp(stage)}
        if label in SKIP:
            funding = paid.funding(stage, mapped, self.width + self.reference.extra, required)
        else:
            require(reference_step["before_sha256"] == read.stamp(stage), "A paid reference diverges from its registered arm")
            funding = reference_step["funding"]
        aliases = actual.held_pairs(funding)
        held = required is not None and tuple(required) in aliases
        result = {"birth": age, "knot": law, "mapped_knot": mapped, "reference_payer": required,
                  "mapped_drawn_payer": mapped_drawn, "actual_pair_held": mapped_drawn in aliases,
                  "actual_pair_used": False, "funding": funding, "before_sha256": read.stamp(stage)}
        if not held:
            result.update(passes=False, status="reference_payer_unavailable")
        else:
            gate = reference_step["gate"] if label not in SKIP else self.paid.book.check(stage + (mapped,))
            self.gate_keys.add(gate["gate_key"])
            result.update(gate=gate, passes=gate["passes"], status="paid" if gate["passes"] else "whole_stage_gate_failed",
                          actual_pair_used=gate["passes"] and tuple(required) == mapped_drawn)
        if result["passes"]:
            self.live[label] += (mapped,)
        else:
            self.first_failure[label] = result
        return result

    def _advance_J(self, j_step, law, age):
        if "omit_J" in self.first_failure:
            return {"passes": False, "stopped_at": self.first_failure["omit_J"]["birth"]}
        checked = j_step["paid"]
        require(checked is not None and checked["before_sha256"] == read.stamp(self.live["omit_J"]),
                "The introducing comparison did not reach the same physical prefix")
        result = {"birth": age, "knot": law, "mapped_knot": checked["knot"],
                  "actual_pair_held": j_step["drawn_pair_held_in_J"], "actual_pair_used": checked["passes"],
                  "passes": checked["passes"], "status": checked["status"], "proof": checked}
        if result["passes"]:
            self.live["omit_J"] += (checked["knot"],)
        else:
            self.first_failure["omit_J"] = result
        return result

    def advance(self, age, law, offer, md_step, j_step):
        """Advance after the archived M/D and J controls observed this actual birth."""
        law = paid.knot(law)
        drawn, = paid.offer_pairs((law,), (offer,))
        require(age == self.age + 1 == j_step["birth"] == self.paid.age and j_step["knot"] == law
                and self.J.stage == self.paid.raw["actual"] == self.stage + (law,)
                and md_step["mapped_knot"] == self.reference.map(law)
                and md_step["mapped_drawn_payer"] == self.reference.map(drawn),
                "The paired observer received a different physical step from its controls")
        next_stage = self.stage + (law,)
        next_width = self.width + int(max(law) == self.width)
        marker = {"birth": age, "knot": law, "drawn_pair": drawn}
        first = False
        if self.first_repeat is None:
            before_signs = self._M_off_signs
            self._M_off_signs = source_signs(erased(next_stage, (self.M_index,)), next_width, self.Q, self.forbidden)
            marker["source_M_off_before"] = before_signs
            marker["source_M_off_after"] = self._M_off_signs
            if not any(self._M_off_signs.values()):
                require(all(before_signs.values()) and next_width == self.width,
                        "A repeat did not exclude previously available words at an all-old birth")
                self.first_repeat = {"birth": age, "knot": law, "drawn_pair": drawn, "offer": offer,
                                     "source_M_off_before": before_signs, "source_M_off_after": self._M_off_signs}
                marker["first_repeat"] = self.first_repeat
                first = True
                for twin, original in (("omit_K", "keep_M_K"), ("omit_M_K", "omit_M")):
                    self.live[twin] = self.live[original]
                    if original in self.first_failure:
                        self.first_failure[twin] = self.first_failure[original]
        self.before = self._snapshot()
        rows = {}
        for label, reference in REFERENCES.items():
            if label in self.live:
                rows[label] = self._advance_reference(label, reference, law, drawn, md_step, age, first and label in SKIP)
        rows["omit_D"] = self._advance_reference("omit_D", "omit_starting", law, drawn, md_step, age, False)
        rows["omit_J"] = self._advance_J(j_step, law, age)
        alternates = {label: row["reference_payer"] for label, row in rows.items()
                      if label not in SKIP and row.get("passes") and "reference_payer" in row
                      and not row["actual_pair_used"]}
        if alternates:
            self.reference_alternates.append({"birth": age, "physical_drawn_pair": drawn, "mapped_alternates": alternates})
        self.all_actual_post_M &= all(row.get("actual_pair_used") or row.get("skips_K")
                                      for name, row in rows.items() if name in REFERENCES)
        self.stage, self.width, self.age = next_stage, next_width, age
        self.after = self._snapshot()
        if self.first_repeat:
            double = source_signs(self.after["raw"]["omit_M_K"], self.width, self.Q, self.forbidden)
            marker["double_Q_after"] = [word for word, state in double.items() if state is not None]
            marker["double_Q_both_available"] = all(double.values())
            if first:
                require(marker["double_Q_both_available"], "The newly skipped K did not preserve the previous source words")
            if not marker["double_Q_both_available"] and self.double_Q_first_closed is None:
                self.double_Q_first_closed = {"birth": age, "knot": law, "before": self.steps[-1].get("double_Q_after"),
                                              "after": marker["double_Q_after"]}
        self.steps.append({**marker, "double_Q_witnesses": double if self.first_repeat else None,
                           "arms": rows, "before": stage_stamps(self.before), "after": stage_stamps(self.after)})
        return marker

    def _panel(self, snapshot, label, axes):
        raw_stage, private_stage = snapshot["raw"][label], snapshot["paid"][label]
        real_width = snapshot["width"]
        with ExitStack() as stack:
            raw = read.Projection(stack, raw_stage, (1 << real_width) - 1)
            blocked = read.Projection(stack, raw_stage, (1 << real_width) - 1, self.blockers)
            if private_stage is not None:
                private_width = self._paid_width(label, real_width)
                repaired = [[-lit for lit in read.literals(self._map(label, self.Q), word)] for word in self.forbidden]
                private = read.Projection(stack, private_stage, (1 << private_width) - 1)
                private_blocked = read.Projection(stack, private_stage, (1 << private_width) - 1, repaired)
                private_names = set(self._private_bits(label))
                exterior = {law for law in private_stage if not private_names.intersection(law)}
                require(exterior == {self._map(label, law) for law in raw_stage},
                        "A paid comparison changes a retained real knot")
            panels = {}
            for subject, names in (("target", axes), ("source", self.Q)):
                raw_table, blocked_table = raw.table(names), blocked.table(names)
                item = {"axes": names, "raw": self._values(raw_table), "raw_Q_reimposed": self._values(blocked_table)}
                if private_stage is not None:
                    mapped_axes = self._map(label, names)
                    paid_table, paid_restricted = private.table(mapped_axes), private_blocked.table(mapped_axes)
                    for original, copy in ((raw_table, paid_table), (blocked_table, paid_restricted)):
                        require(read.table_mask(original) == read.table_mask(copy),
                                "A paid target/source table differs from the literal cut")
                        for value, state in zip(read.WORDS, original, strict=True):
                            if state is not None:
                                lift = self._lift(label, state)
                                require(deep.law_holds(lift, private_stage) and read.bits(lift, mapped_axes) == value,
                                        "A complete allowed state could not lift to its paid cut")
                    item.update(paid_axes=mapped_axes, paid=self._values(paid_table),
                                paid_Q_reimposed=self._values(paid_restricted))
                panels[subject] = item
        return panels

    @staticmethod
    def _values(table):
        return {word: hex(state) for word, state in zip(read.WORDS, table, strict=True) if state is not None}

    def _signed_restorations(self, label, table, axes, signs, required):
        rows = []
        raw_stage, private_stage = self.after["raw"][label], self.after["paid"][label]
        missing = [self.stage[i] for i in self._indices()[label]]
        for sign in signs:
            value = table["raw"].get(sign)
            bypass = sign in table["raw_Q_reimposed"]
            item = {"word": sign, "restores": value is not None, "Q_bypass": bypass}
            if value is not None:
                state = int(value, 16)
                violated = [law for law in missing if not deep.law_holds(state, (law,))]
                require(read.bits(state, axes) == sign and deep.law_holds(state, raw_stage) and violated,
                        "A complete restoration does not satisfy its literal omission")
                if required:
                    require(violated == missing and read.bits(state, self.Q) in self.forbidden,
                            "A strict complete state does not require all declared cuts")
                item.update(real=value, old_Q_word=read.bits(state, self.Q), violated_omissions=violated)
                if private_stage is not None:
                    mapped_real = self._lift(label, state)
                    real_names = range(self.width)
                    private_bits = self._private_bits(label)
                    expansions = [
                        mapped_real ^ sum(bit << name for bit, name in zip(bits, private_bits, strict=True))
                        for bits in product((0, 1), repeat=len(private_bits))
                    ]
                    extensions = [model for model in expansions if deep.law_holds(model, private_stage)]
                    reinstated = [sum(deep.law_holds(model, (self._map(label, law),)) for model in extensions)
                                  for law in missing]
                    under_q = [model for model in extensions
                               if read.bits(model, self._map(label, self.Q)) not in self.forbidden]
                    require(mapped_real in extensions
                            and all(read.bits(model, self._map(label, real_names)) == read.bits(state, real_names)
                                    for model in extensions)
                            and (not required or not (any(reinstated) or under_q)),
                            "Fixed real restoration fails its complete paid comparison")
                    item.update(paid_extensions=list(map(hex, extensions)),
                                counts_with_each_omitted_law_reinstated=reinstated, with_Q=list(map(hex, under_q)))
                if required:
                    originals = actual.original_supports(raw_stage, axes, sign)
                    item.update(restored_original_count=len(originals),
                                restored_originals=sorted(originals, key=lambda hex_value: int(hex_value, 16)))
            rows.append(item)
        return rows

    def test(self, loss):
        """Verify the cuts independently of payment, then classify a reached direct reading."""
        require(self.first_repeat is not None and self.age > self.first_repeat["birth"],
                "A use must be strictly later than the first repeat")
        axes = tuple(loss["axes"])
        signs = (loss["word"], loss["complement"])
        slot = loss["replaced_slot"]
        drawn = self.steps[-1]["drawn_pair"]
        require(loss["birth"] == self.age and tuple(loss["knot"]) == self.stage[-1]
                and loss["source_birth"] == self.M_age and loss["starting_index"] == self.D_index
                and axes[slot] == loss["holder"] and axes[:slot] + axes[slot + 1:] == self.Q[:slot] + self.Q[slot + 1:]
                and signs[0].translate(read.FLIP) == signs[1], "A later signed reading cites a different experiment state")
        key = (self.age, axes, signs[0])
        if key in self._measured:
            return self._measured[key]
        table = {phase: {label: self._panel(snapshot, label, axes) for label in self._indices()}
                 for phase, snapshot in (("before", self.before), ("after", self.after))}
        actual_pre = table["before"]["keep_M_K"]["target"]["raw"]
        actual_post = table["after"]["keep_M_K"]["target"]["raw"]
        require(set(actual_pre) == set(read.listed(loss["before_mask"]))
                and set(actual_post) == set(read.listed(loss["after_mask"]))
                and all(value in actual_pre and value not in actual_post for value in signs),
                "The nominated physical reading does not lose both words")
        target = {name: table["after"][name]["target"] for name in CUTS}
        restored = [name for name, values in target.items() if all(word in values["raw"] for word in signs)]
        exclusive = [name for name in restored if all(word not in target[name]["raw_Q_reimposed"] for word in signs)]
        singles_absent = all(value not in target[name]["raw"] for name in ("omit_M", "omit_K") for value in signs)
        double_Q = table["after"]["omit_M_K"]["source"]["raw"]
        double_words = [value for value in self.forbidden if value in double_Q]
        require(double_words == self.steps[-1]["double_Q_after"], "The double-cut source ledger disagrees with its full table")
        actual_supports = loss["original_supports"]
        supports = [(row["after_sibling_on_same_original"], row["before_lost"]) for row in actual_supports]
        same_input = all(survives > 0 for survives, _ in supports)
        all_survive = all(survives == before and before > 0 for survives, before in supports)
        direct = loss["holder"] in self.stage[-1]
        exact = len(actual_pre) == 16 and len(actual_post) == 14 and read.quartet_shape(loss["after_mask"])["is_knot"]
        require(direct == loss["offer_contains_holder"] and exact == loss["exact_16_to_14"]
                and all_survive == loss["every_supporting_original_survives"], "Physical tags differ from the reader")
        strict = singles_absent and all(name in exclusive for name in STRICT_CUTS)
        raw_passes = strict and same_input
        full_raw = raw_passes and direct and exact and all_survive
        latest = self.steps[-1]["arms"]
        paid_passes = not self.first_failure
        actual_final = {name: bool(latest[name].get("actual_pair_used")) for name in self._indices()}
        all_six_actual = all(actual_final.values()) and len(actual_final) == 6
        primary = full_raw and paid_passes and all_six_actual
        status = ("primary" if primary else "raw_full_payments_failed" if full_raw else
                  "strict_partial" if raw_passes else "double_source_no_longer_open" if not double_words else
                  "single_source_restores" if not singles_absent else "missing_strict_restoration")
        summary = {
            "birth": self.age, "axes": list(axes), "knot": list(self.stage[-1]), "holder": loss["holder"],
            "slot": slot, "signs": list(signs), "primary": primary, "direct": direct, "exact_16_to_14": exact,
            "same_input": same_input, "all_survive": all_survive, "restoring_cuts": restored, "exclusive": exclusive,
            "singles_absent": singles_absent, "raw_passes": raw_passes, "full_raw": full_raw,
            "paid_passes": paid_passes, "actual_at_N": actual_final, "all_six_actual_at_N": all_six_actual,
            "all_actual_post_M": self.all_actual_post_M, "double_Q_after": double_words,
            "double_Q_both_available": len(double_words) == 2, "survivors_and_supports": supports,
            "drawn_pair": drawn, "status": status, "failed_paid_arms": sorted(self.first_failure),
        }
        physical_witnesses = {
            name: self._signed_restorations(name, target[name], axes, signs, strict and name in STRICT_CUTS)
            for name in CUTS
        }
        matched_inputs = None
        if full_raw:
            for row in actual_supports:
                witness = row["example_surviving_original"]
                before = int(witness["before_lost"]["actual_state_hex"], 16)
                after = int(witness["after_sibling"]["actual_state_hex"], 16)
                require((before ^ after) & read.ORIGINAL_MASK == 0 and read.bits(before, axes) == row["word"]
                        and read.bits(after, axes) == row["sibling_word"]
                        and deep.law_holds(before, self.before["raw"]["keep_M_K"])
                        and deep.law_holds(after, self.after["raw"]["keep_M_K"]), "A fixed-input witness fails")
            intact = self.before["paid"]["keep_M_K"], self.after["paid"]["keep_M_K"]
            if all(stage is not None for stage in intact):
                matched_inputs = [read.support_counts(*intact, (1 << self._paid_width("keep_M_K", self.width)) - 1,
                                                      self._map("keep_M_K", axes), value, slot) for value in signs]
                require([(row["after_sibling_on_same_original"], row["before_lost"]) for row in matched_inputs] == supports,
                        "The paid intact arm changes the signed original input census")
        self._measured[key] = summary
        self.uses.append({"summary": summary, "tables": table, "signed_restorations": physical_witnesses,
                          "original_supports": actual_supports, "matched_intact_supports": matched_inputs})
        return summary

    def receipts(self):
        return {"source": self.source, "initial_raw": self.base + self.births, "initial_paid": self.initial_paid,
                "initial_M_off_source_signs": self.initial_M_off_signs, "first_repeat": self.first_repeat,
                "double_Q_first_closed": self.double_Q_first_closed, "steps": self.steps, "uses": self.uses,
                "first_failure": self.first_failure, "reference_alternates": self.reference_alternates,
                "all_actual_post_M": self.all_actual_post_M,
                "gate_proofs": {key: self.paid.book.proofs[key] for key in sorted(self.gate_keys)}}


def archived(path):
    raw = subprocess.check_output(["git", "show", f"{ARCHIVED_UPPER}:{PARENT_ARCHIVE}/{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def calibrate():
    """Replay the saved positive and two same-history direct bypasses."""
    started = perf_counter()
    known = archived("later/group-6.json")
    source = archived("source-control/group-6.json.gz")["source"]
    native_readings = archived("later-readings/group-6.json.gz")
    base, births, offers = source["base"], known["births"], known["accepted_events"]
    age = source["source_birth"]
    founder, = actual.formation(base, births[:age], source, offers[:age])
    require(age == 18 and founder["founder_birth"] == 13 and founder["g"] == 28, "The archived source changed")
    J = actual.Actual(base, births[:age], source, offers[:age], founder)
    old = actual.parent_module("paid").Paid(base, births[:age], source, offers[:age])
    require(old.prepare(False)["passes"] and J.lock()["passes"], "The archived paid formation failed")
    reader = Paired(base, births[:age], source, old, J)
    occurrences = []
    signed = {}
    for i in range(age + 1, 100):
        knot, offer = births[i - 1], offers[i - 1]
        marker = reader.advance(i, knot, offer, old.advance(knot, offer)["baseline"], J.advance(knot, offer))
        if "first_repeat" in marker:
            occurrences.append(i)
        if i in (35, 43, 99):
            batch = next(row for row in native_readings["readings"] if row["birth"] == i)
            loss, = [row for row in batch["losses"] if row["offer_contains_holder"]]
            signed[i] = reader.test(loss)
    require(occurrences == [22] and reader.first_repeat["knot"] == (6, 13, 21),
            "The source-only repeat did not recover archived birth 22")
    good, J_bypass, double_bypass = signed[99], signed[35], signed[43]
    require(good["primary"] and good["all_actual_post_M"] and good["all_six_actual_at_N"]
            and good["survivors_and_supports"] == [(34, 34), (34, 34)]
            and good["restoring_cuts"] == good["exclusive"] == list(STRICT_CUTS)
            and good["double_Q_after"] == ["0101", "1010"], "The archived paid positive differs")
    for bad, cut in ((J_bypass, "omit_J"), (double_bypass, "omit_M_K")):
        require(bad["direct"] and not bad["primary"] and cut in bad["restoring_cuts"]
                and cut not in bad["exclusive"], "The archived direct bypass differs")
    used = reader.uses[-1]
    require([row["restored_original_count"] for row in used["signed_restorations"]["omit_M_K"]] == [17, 17]
            and all(row["counts_with_each_omitted_law_reinstated"] == [0, 0] and row["with_Q"] == []
                    for row in used["signed_restorations"]["omit_M_K"]),
            "The complete paid double-cut switches did not reproduce their archived census")
    return {"archive_M": age, "archive_K": occurrences[0], "archive_positive": good,
            "archive_J_bypass": J_bypass, "archive_double_bypass": double_bypass,
            "archived_paired_restorations_per_sign": [17, 17], "seconds": perf_counter() - started}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
