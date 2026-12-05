"""Check issued unconditioned gate certificates directly on literal states and clauses."""

from itertools import combinations
import json

from visible_states import digest, mask, obeys, require, word


def names(roster):
    return sorted({x for law in roster for x in law})


def complete(raw, roster, axis=(), target=""):
    state = int(raw, 16)
    known = mask(names(roster))
    require(0 <= state and state & known == state
            and obeys(state, tuple(map(mask, roster))) and word(state, axis) == target,
            "A published complete state fails an exact retained knot or its reading")
    return state


def bank(roster, cert):
    labels = names(roster)
    models = cert["models"]
    states = [complete(s, roster) for s in models]
    require(cert["stage_sha256"] == digest(roster) and cert["names"] == labels
            and cert["model_count"] == len(models) and cert["models_sha256"] == digest(models)
            and cert["passes"] and states == sorted(set(states)) and states[-1] < 1 << labels[-1],
            "The model bank has a changed stage, complement representative, or digest")
    cols = {v: sum(1 << i for i, state in enumerate(states) if state >> v & 1) for v in labels}
    filled = (1 << len(states)) - 1
    written = set(roster)
    for a, b, c in combinations(labels, 3):
        v, w = cols[a] ^ cols[b], cols[a] ^ cols[c]
        require(v & w and v & (filled ^ w) and w & (filled ^ v)
                and ((a, b, c) in written or (filled ^ v) & (filled ^ w)),
                "The claimed set of models leaves a required triple word unsupported")
    return len(models)


def conflict(formula, assumed):
    fixed = set(assumed)
    while True:
        if any(-lit in fixed for lit in fixed):
            return True
        units = set()
        for clause in formula:
            if fixed.intersection(clause):
                continue
            remaining = [lit for lit in clause if -lit not in fixed]
            if not remaining:
                return True
            if len(remaining) == 1:
                units.add(remaining[0])
        if not units:
            return False
        fixed.update(units)


def verify_parent_to_offer(parent, offer, result):
    stage = parent + (offer,)
    certificate = result["certificate"]
    require(result["base_sha256"] == digest(parent) and tuple(result["knot"]) == offer
            and certificate["stage_sha256"] == digest(stage), "A gate certificate checks a different roster")
    if result["passes"]:
        return "positive_model_banks", bank(stage, certificate)

    axis, target = tuple(result["missing_triple"]), result["missing_word"]
    literals = [v + 1 if b == "1" else -v - 1 for v, b in zip(axis, target, strict=True)]
    saved, state = certificate["proof"], result["preceding_sat"]
    written = axis in stage
    require(len(axis) == 3 and tuple(sorted(set(axis))) == axis and set(axis) <= set(names(stage))
            and target in ("000", "001", "010", "011", "100", "101", "110", "111")
            and (not written or target[0] != target[1] or target[1] != target[2])
            and certificate["status"] == "proved" and certificate["gate_failure"]
            and certificate["unit_literals"] == literals and certificate["required"]
            and certificate["written"] == written and certificate["names"] == list(axis)
            and certificate["word"] == target and state["names"] == names(parent) and not state["free_names"],
            "Refusal names a word the gate does not require or changes its exact formula")
    raw = complete(state["state"], parent, axis, target)
    require(not obeys(raw, (mask(offer),)), "Recorded preceding state also survives the new law")
    clauses = [clause for law in stage for clause in (tuple(v + 1 for v in law), tuple(-v - 1 for v in law))]
    clauses.extend((unit,) for unit in literals)
    add = saved["additions"]
    require(certificate["formula_sha256"] == digest(clauses) and add[-1] == [] and all(add[:-1])
            and saved["additions_count"] == len(add) and saved["additions_sha256"] == digest(add)
            and saved["additions_bytes"] == len(json.dumps(add, separators=(",", ":")).encode()),
            "Refusal proof changes the literal input or its recorded certificate")
    for line in add:
        require(all(type(v) is int and 1 <= abs(v) <= max(names(stage)) + 1 for v in line)
                and conflict(clauses, (-v for v in line)), "A saved proof addition fails reverse-unit propagation")
        clauses.append(tuple(line))
    return "negative_RUP_proofs", len(add)
