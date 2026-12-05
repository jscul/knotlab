"""Reconstruct the paid controls and check the matched complete states."""

from itertools import product

from gate_census import ExactGate, held, mask, obeys, require, word
from readings import FLIP, OLD_LOST, Project, Q


SHARED = (3, 6, 22)
COMMON = (3, 5, 6, 22, 24)
HOLDER = 43
HELPER = 59
RAW_WIDTH = 31
ARMS = ("intact_off", "intact_on", "cut13_off", "cut13_on", "intact_on_omit24")
MATCH = {"intact_on": "A", "cut13_on": "A", "intact_on_omit24": "C", "cut13_off": "L"}
SIGNS = tuple("".join(bits) for bits in product("01", repeat=len(COMMON)))


def control_rosters(base, births):
    require(births[-2] == (5, 24, 30) and births[-1] == (5, 22, 28)
            and base[13] == (3, 14, 22), "The registered chronological construction sees a different parent")
    source = base + births[:21]
    mapping = {v: v for v in SHARED}
    mapping.update({v: new for new, v in enumerate((x for x in range(RAW_WIDTH) if x not in SHARED), 31)})
    copy = tuple(tuple(sorted(mapping[v] for v in k)) for k in source)
    offer_roles = ((5, 24, HELPER), (5, HOLDER, HELPER), (5, 24, HOLDER))
    require(len(copy) == 53 and mapping[14] == HOLDER and copy[13] == (3, 22, HOLDER)
            and max(mapping.values()) + 1 == HELPER, "The independently reconstructed holder is not the archived swap")
    raw = base + births[:22]
    lower = base[:13] + base[14:] + births[:22]
    contexts = {}
    for label, actual in (("intact", raw), ("cut13", lower)):
        contexts[f"{label}_off"] = actual + copy + offer_roles[:2] + births[-1:]
        contexts[f"{label}_on"] = actual + copy + offer_roles + births[-1:]
    contexts["intact_on_omit24"] = raw + copy + offer_roles
    real = {"A": base + births, "C": base + births[:-1], "L": base[:13] + base[14:] + births}
    return source, mapping, real, contexts


class PaidAudit:
    def __init__(self, base, births):
        self.source, self.mapping, self.real, self.controls = control_rosters(base, births)
        self.gates = {name: ExactGate(self.controls[name]) for name in ARMS}
        with Project(self.source) as old:
            patterns = tuple("".join(bits) for bits in product("01", repeat=3))
            self.references = old.table(SHARED, patterns, complement=False)
            self.holder_profile = old.table(SHARED + (14,))
        require(len(self.references) == 8, "The unchanged independent reference supplies a restriction on the three shared names")

    def payment(self, candidate):
        law = candidate["knot"]
        attempted = []
        inspected = {}
        for alias in candidate["payers"]:
            pair = alias["pair"]
            states = {}
            for name in ARMS:
                current = self.controls[name]
                donors = [k for k in current if set(pair) <= set(k)]
                check = {"paired_donors": donors, "funded": bool(donors) and law not in current}
                states[name] = check
                if not check["funded"]:
                    break
                if name not in inspected:
                    inspected[name] = self.gates[name].probe(law)
                check["gate"] = inspected[name]
                if not check["gate"]["passes"]:
                    break
            booking = {"pair": pair, "by_arm": states, "passes": len(states) == len(ARMS)
                       and all(a.get("gate", {}).get("passes") for a in states.values())}
            attempted.append(booking)
            if booking["passes"]:
                return {"attempted_aliases": attempted, "selected": pair, "passes": True, "whole_gates": inspected}
        return {"attempted_aliases": attempted, "selected": None, "passes": False, "whole_gates": inspected}

    def full_extension(self, raw, stage, join):
        raw_laws = [k for k in stage if max(k) < RAW_WIDTH]
        failures = [k for k in raw_laws if not obeys(raw, (mask(k),))]
        shared = word(raw, SHARED)
        known = {key[-1]: value for key, value in self.holder_profile.items() if key[:-1] == shared}
        ports = word(raw, (5, 24))
        available = {sign: s for sign, s in known.items() if not join or len(set(ports + sign)) > 1}
        result = {"raw_hex": hex(raw), "reference_hex": hex(self.references[shared]), "shared_values": shared,
                  "physical_5_24": ports, "isolated_holder_values": sorted(known), "allowed_private_holder_values": sorted(available),
                  "violated_actually_retained_knots": failures, "extends": bool(available) and not failures}
        if result["extends"]:
            pr = next(iter(available.values()))
            added = sum(1 << new for old, new in self.mapping.items() if old != new and pr >> old & 1)
            h = (1 - ((raw >> 5) & 1)) << HELPER
            model = raw | added | h
            require(obeys(model, tuple(map(mask, stage))) and (model & ((1 << RAW_WIDTH) - 1)) == raw,
                    "The published complete extension fails a retained law or changes a raw distinction")
            result["complete_without_reference_hex"] = hex(model)
            reference = self.references[shared]
            ref_map = {v: v if v in SHARED else HELPER + 1 + v for v in range(RAW_WIDTH)}
            extension = model | sum(1 << new for old, new in ref_map.items() if old != new and reference >> old & 1)
            require(word(extension, tuple(ref_map.values())) == word(reference, tuple(ref_map)),
                    "The disjoint observer no longer preserves its complete state")
            result["complete_with_reference_hex"] = hex(extension)
        return result

    def table_match(self, law, axes):
        verdicts = {}
        for k, extra in (("before_25", ()), ("after_25", (law,))):
            rows = {}
            for name, stage in (self.real | self.controls).items():
                with Project(stage + extra) as read:
                    rows[name] = {w: hex(value) for w, value in read.table(axes).items()}
            checks = {private: sorted(rows[private]) == sorted(rows[actual]) for private, actual in MATCH.items()}
            verdicts[k] = {"witnesses": rows, "required_matches": checks}
        return verdicts

    def whole_states(self, law, axes, smaller, kept_axes):
        controls = {name: layout + (law,) for name, layout in self.controls.items()}
        reinstated = {}
        for raw_arm, first, second, before_join in (("C", "intact_on_omit24", "intact_on", True),
                                                    ("L", "cut13_off", "cut13_on", False)):
            readings = {}
            for wanted in (smaller, smaller.translate(FLIP)):
                with Project(self.real[raw_arm] + (law,)) as actual:
                    raw_models = actual.table(COMMON, SIGNS, complement=False, more=held(axes, wanted))
                cases = {}
                for signature, state in raw_models.items():
                    require(word(state, Q) in OLD_LOST, "A restoration that has reached paid replay bypasses the old knot")
                    off = self.full_extension(state, controls[first], before_join)
                    on = self.full_extension(state, controls[second], True)
                    cases[signature] = {"old_quartet": word(state, Q), "off": off, "on": on}
                readings[wanted] = {"states": cases, "passes": bool(cases) and all(
                    row["off"]["extends"] and not row["on"]["extends"] for row in cases.values())}
            reinstated[raw_arm] = readings

        retained = {}
        for phase, extra in (("before_25", ()), ("after_25", (law,))):
            rows = {}
            for wanted in (smaller, smaller.translate(FLIP)):
                pin = "".join(wanted[axes.index(v)] for v in kept_axes)
                with Project(self.real["A"] + extra) as actual:
                    raw_models = actual.table(COMMON, SIGNS, complement=False, more=held(kept_axes, pin))
                    target_role = next(v for v in axes if v not in kept_axes)
                    holder_values = sorted(actual.table((target_role,), ("0", "1"), complement=False, more=held(kept_axes, pin)))
                failures = {}
                for context in ("intact_on", "cut13_on"):
                    blocked = []
                    for signature, state in raw_models.items():
                        row = self.full_extension(state, self.controls[context] + extra, True)
                        if not row["extends"]:
                            blocked.append({"held_values": signature, **row})
                    failures[context] = blocked
                rows[wanted] = {"retained_axes": kept_axes, "pinned_word": pin, "input_profiles": len(raw_models),
                                "holder_values": holder_values, "rejected": failures,
                                "passes": bool(raw_models) and not any(failures.values())}
            retained[phase] = rows
        return {"restorations": reinstated, "intact_relevant": retained,
                "passes": all(r["passes"] for ctxt in reinstated.values() for r in ctxt.values())
                          and all(r["passes"] for ctxt in retained.values() for r in ctxt.values())}

    def compare(self, candidate, axes, smaller):
        law = candidate["knot"]
        payment = self.payment(candidate)
        if not payment["passes"]:
            return {"payment": payment, "passes": False}
        axes_kept = tuple(v for v in axes if v in Q)
        tables = self.table_match(law, axes)
        semantic_states = self.whole_states(law, axes, smaller, axes_kept)
        let = all(all(r["required_matches"].values()) for r in tables.values())
        return {"payment": payment, "full_tables": tables, "complete_states": semantic_states, "tables_match": let,
                "passes": let and semantic_states["passes"]}
