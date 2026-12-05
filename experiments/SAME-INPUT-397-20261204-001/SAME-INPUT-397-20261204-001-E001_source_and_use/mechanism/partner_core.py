"""Explain the pre-397 partner disequality on the twelve overlapping inputs."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from pysat.solvers import MinisatGH


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FAMILY = Path("artifacts") / HERE.parent.parent.name / HERE.parent.name
OUTPUT = ROOT / FAMILY / "mechanism/partner_core.json"
STREAM = (Path("artifacts/FOLLOW-HOLDER-30-20261204-001")
          / "FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/stream/terminal.json")
STREAM_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
CENSUS = FAMILY / "replay/source.json"
COHORT_SHA = "3a3ee1abc1df2be92c89f7876de9ec4478f06eb37978ebd3fb30232d9cc68e48"
OVERLAP = tuple(int(raw, 16) for raw in (
    "003a53f", "003a73f", "003b53f", "003b73f", "003e73f", "003f73f",
    "7fc08c0", "7fc18c0", "7fc48c0", "7fc4ac0", "7fc58c0", "7fc5ac0",
))
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
PARTNERS = (75, 104)
PRE_USE = 396


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def original_pins(word):
    return {x: (word >> x) & 1 for x in ORIGINALS}


def pins(values):
    return [(name + 1) * (1 if bit else -1) for name, bit in values.items()]


def clauses(knots):
    return [tuple(sign * (x + 1) for x in knot) for knot in knots for sign in (1, -1)]


def propagate(stage, given):
    """When two names agree in a raw NAE knot, its third name must differ."""
    values = dict(given)
    reasons = {}
    while True:
        gained = False
        for i, knot in enumerate(stage):
            shown = [name for name in knot if name in values]
            if len(shown) < 2 or values[shown[0]] != values[shown[1]]:
                continue
            if len(shown) == 3:
                if values[shown[2]] == values[shown[0]]:
                    return values, reasons, i
                continue
            missing = next(name for name in knot if name not in values)
            values[missing] = 1 - values[shown[0]]
            reasons[missing] = (i, shown)
            gained = True
        if not gained:
            return values, reasons, None


def citation(index, stage, base_count):
    label = {"starting_index": index} if index < base_count else {"birth": index - base_count + 1}
    return {**label, "knot": stage[index]}


def compress(stage, base_count, values, reasons, goals):
    needed = set()
    pending = list(goals)
    while pending:
        name = pending.pop()
        require(name in values, ("the deduction lacks a target", name))
        if name not in needed:
            needed.add(name)
            if name in reasons:
                pending.extend(reasons[name][1])
    roots = {name: values[name] for name in sorted(needed - reasons.keys())}
    indices = set()
    steps = []
    for name, (law, antecedents) in reasons.items():
        if name in needed:
            steps.append({**citation(law, stage, base_count),
                          "given": [[x, values[x]] for x in antecedents], "forced": [name, values[name]]})
            indices.add(law)
    return steps, roots, indices


def replay(steps, roots, stage, base_count, *, complement=0):
    values = {x: bit ^ complement for x, bit in roots.items()}
    for step in steps:
        law_index = step["starting_index"] if "starting_index" in step else base_count + step["birth"] - 1
        name, bit = step["forced"]
        a, b = step["given"]
        require(step["knot"] == stage[law_index] and {a[0], b[0], name} == set(step["knot"])
                and a[1] == b[1] == 1 - bit and values.get(a[0]) == (a[1] ^ complement)
                and values.get(b[0]) == (b[1] ^ complement) and name not in values,
                ("invalid recorded unit step", step))
        values[name] = bit ^ complement
    return values


def irreducibility(stage, indices, roots):
    """Replay equality on just the proof; then check every single relaxation."""
    left, right = (name + 1 for name in PARTNERS)
    equality = [(-left, right), (left, -right)]
    chosen = [stage[i] for i in sorted(indices)]
    formula = clauses(chosen) + equality
    with MinisatGH(bootstrap_with=formula) as solver:
        require(not solver.solve(assumptions=pins(roots)), "the displayed core does not exclude equality")
        for name in roots:
            fewer = {x: bit for x, bit in roots.items() if x != name}
            require(solver.solve(assumptions=pins(fewer)), ("redundant core pin", name))
    for i in range(len(chosen)):
        with MinisatGH(bootstrap_with=clauses(chosen[:i] + chosen[i + 1:]) + equality) as relaxed:
            require(relaxed.solve(assumptions=pins(roots)), ("redundant cited law", sorted(indices)[i]))
    return {"unsat_equal_on_core": True, "single_pin_relaxations_sat": len(roots),
            "single_law_relaxations_sat": len(chosen)}


def named_proof(stage, base_count):
    anchor = OVERLAP[0]
    values, reasons, contradiction = propagate(stage, original_pins(anchor))
    require(contradiction is None and [values.get(name) for name in PARTNERS] == [0, 1],
            "the named anchor does not give the direct deduction")
    steps, used, indices = compress(stage, base_count, values, reasons, PARTNERS)
    for complement in (0, 1):
        checked = replay(steps, used, stage, base_count, complement=complement)
        require([checked[name] for name in PARTNERS] == [complement, 1 ^ complement],
                "the named direct deduction failed replay")
    return {"original_word_hex": f"0x{anchor:07x}", "used_original_pins": sorted(used.items()),
            "unit_steps": steps, "forced_partner_word": "01",
            "complement_partner_word": "10", "cited_laws": len(indices),
            "irreducibility": irreducibility(stage, indices, used)}


def common_proof(stage, base_count, aligned):
    common = {x: (aligned[0] >> x) & 1 for x in ORIGINALS if len({(word >> x) & 1 for word in aligned}) == 1}
    cases, proof_pins, proof_laws = [], {}, set()
    for equal in (0, 1):
        hypothesis = dict.fromkeys(PARTNERS, equal)
        values, reasons, contradiction = propagate(stage, {**common, **hypothesis})
        require(contradiction is not None, ("the common equality branch did not close", equal))
        steps, leaves, indices = compress(stage, base_count, values, reasons, stage[contradiction])
        used = {x: bit for x, bit in leaves.items() if x not in PARTNERS}
        for complement in (0, 1):
            checked = replay(steps, {**used, **hypothesis}, stage, base_count, complement=complement)
            require(len({checked[x] for x in stage[contradiction]}) == 1,
                    "the replayed common branch does not violate its cited knot")
        proof_pins.update(used)
        proof_laws.update(indices | {contradiction})
        cases.append({"assumed_partner_word": str(equal) * 2, "used_original_pins": sorted(used.items()),
                      "unit_steps": steps, "contradiction": {**citation(contradiction, stage, base_count),
                                                             "word": [values[x] for x in stage[contradiction]]}})
    return {"all_aligned_original_pins": sorted(common.items()),
            "varying_original_names": sorted(set(ORIGINALS) - common.keys()),
            "used_original_pins": sorted(proof_pins.items()), "branches": cases,
            "cited_laws": [citation(i, stage, base_count) for i in sorted(proof_laws)],
            "contains_holder_30": any(30 in stage[i] for i in proof_laws),
            "contains_birth_198": base_count + 197 in proof_laws,
            "irreducibility": irreducibility(stage, proof_laws, proof_pins)}


def check_twelve(stage, sign_by_word):
    result = []
    with MinisatGH(bootstrap_with=clauses(stage)) as solver:
        for word in OVERLAP:
            rows = {}
            for bits in product((0, 1), repeat=2):
                assumed = {**original_pins(word), **dict(zip(PARTNERS, bits, strict=True))}
                if solver.solve(assumptions=pins(assumed)):
                    state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
                    require(all(((state >> x) & 1) == bit for x, bit in assumed.items())
                            and all(len({(state >> x) & 1 for x in law}) == 2 for law in stage),
                            "a saved partner state fails raw replay")
                    rows["".join(map(str, bits))] = hex(state)
            require(rows and set(rows) <= {"01", "10"}, ("an overlapping input lacks the disequality", word))
            result.append({"original_word_hex": f"0x{word:07x}", "licensed_holder": sign_by_word[word],
                           "allowed_partner_words": list(rows), "state_by_partner_word_hex": rows})
    require({partner for row in result if row["licensed_holder"] == 0
             for partner in row["allowed_partner_words"]} == {"01", "10"},
            "the aligned low inputs do not realize both opposite orientations")
    for first, last in zip(result, reversed(result), strict=True):
        complemented = sorted(word.translate(str.maketrans("01", "10")) for word in first["allowed_partner_words"])
        require(complemented == last["allowed_partner_words"], "the partner table lost complement symmetry")
    return result


def main():
    source_bytes = (ROOT / STREAM).read_bytes()
    require(sha256(source_bytes).hexdigest() == STREAM_SHA, "the saved continuation has changed")
    source = json.loads(source_bytes)
    base = source["base"]
    stage = base + source["births"][:PRE_USE]
    require(len(base) == 33 and len(stage) == 429 and source["births"][PRE_USE] == [21, 30, 157],
            "unexpected pre-use archived stage")
    cohort_bytes = (ROOT / CENSUS).read_bytes()
    cohort = json.loads(cohort_bytes)
    signed = sorted((row["original"], row["licensed"]) for row in cohort["selected"])
    require(len(signed) == 54 and digest(signed) == COHORT_SHA == cohort["source_word_sign_sha256"],
            "unexpected 198 source cohort")
    sign_by_word = dict(signed)
    require(all(word in sign_by_word and word ^ ORIGINAL_MASK in OVERLAP for word in OVERLAP)
            and sum(sign_by_word[word] == 0 for word in OVERLAP) == 6, "the overlap roster differs")
    aligned = [word for word in OVERLAP if sign_by_word[word] == 0]
    result = {
        "schema_version": 1, "partners_in_order": PARTNERS, "pre_use_birth": PRE_USE,
        "source": {"file": str(STREAM), "sha256": STREAM_SHA, "stage_sha256": digest(stage)},
        "source_cohort": {"file": str(CENSUS), "sha256": sha256(cohort_bytes).hexdigest(),
                          "word_sign_sha256": COHORT_SHA},
        "twelve_partner_tables": check_twelve(stage, sign_by_word),
        "common": common_proof(stage, len(base), aligned),
        "named": named_proof(stage, len(base)),
        "scope": ("All steps cite earlier raw knots and condition on indicated original values. "
                  "Single relaxations refer to the displayed proof core. "
                  "The equality hypotheses open the two branches of the refutation."),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(result, indent=2) + "\n").encode()
    with NamedTemporaryFile(dir=OUTPUT.parent, prefix=".partner-core.") as stream:
        stream.write(encoded)
        stream.flush()
        try:
            OUTPUT.hardlink_to(stream.name)
        except FileExistsError:
            require(OUTPUT.read_bytes() == encoded, "the issued partner core differs")
    print(OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
