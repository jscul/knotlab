"""Read current-only original-law deletions against the intact birth-198 reference."""

from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FAMILY = Path("artifacts") / HERE.parent.parent.name / HERE.parent.name
OUTPUT = ROOT / FAMILY / "intervention/actual.json"
STREAM = (Path("artifacts/FOLLOW-HOLDER-30-20261204-001")
          / "FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/stream/terminal.json")
STREAM_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
ARCHIVE = (Path("artifacts/LOWER-AND-REPEAT-20261204-001")
           / "LOWER-AND-REPEAT-20261204-001-E001_two_tests/replication/followup.json")
ARCHIVE_SHA = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
SUPPORT_ROSTER = FAMILY / "source_roster.json"
SUPPORT_ROSTER_SHA = "ec3ed971f707c245bf346dfffa0c4f63f6e1151a3e8659048687402be3ee6d76"
SOURCE_SEAL = "0059679afd7a2d854e832aabaab53f5dedece7f1"
SUPPORT = (10, 11, 12, 18)
ORIGINALS = tuple(range(27))
ANCHORS = (0x003A53F, 0x7FC5AC0)
HOLDER = 30
REFERENCE_AGE, USE = 198, 348
JOIN = (30, 44, 74)
WORDS = tuple("".join(bits) for bits in product("01", repeat=3))
BIN_BEFORE = [[word for word in WORDS if word[0] == str(bit)] for bit in (0, 1)]
BIN_AFTER = [[word for word in table if len(set(word)) == 2] for table in BIN_BEFORE]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def read(path, expected_hash):
    raw = (ROOT / path).read_bytes()
    require(sha256(raw).hexdigest() == expected_hash, ("source checksum changed", path))
    return json.loads(raw)


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def identity(name):
    return name + 1


def word(mask, names):
    return "".join(str((mask >> x) & 1) for x in names)


def pins(names, bits=(), mapping=identity):
    return [mapping(x) * (1 if bit == "1" else -1) for x, bit in zip(names, bits, strict=True)]


def clauses(knots, mapping=identity):
    return [tuple(sign * mapping(x) for x in knot) for knot in knots for sign in (1, -1)]


def state_from(model, names, mapping):
    return sum(1 << x for x in names if mapping(x) in model)


def masks(knots):
    return [sum(1 << x for x in knot) for knot in knots]


def violates(state, law):
    return (state & law) in (0, law)


def project(solver, ports, fixed=()):
    return ["".join(bits) for bits in product("01", repeat=len(ports))
            if solver.solve(assumptions=[*fixed, *(v * (1 if bit == "1" else -1)
                                                    for v, bit in zip(ports, bits, strict=True))])]


def canonical(rows):
    labels = ("A", "B", "c")
    cnf = "; ".join(" ".join(("~" if bit == "1" else "") + name
                            for name, bit in zip(labels, absent, strict=True))
                    for absent in WORDS if absent not in rows)
    checked = subprocess.run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
                              "--loops", "A", "B", "--contact", "c", "--json"],
                             cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
                             check=True, capture_output=True, text=True)
    report = json.loads(checked.stdout)
    require(report["allowed"] == rows and report["is_knot"], "pooled words failed the canonical knot check")
    return {key: report[key] for key in ("allowed", "binding", "loss_on_erasure", "coexistence", "is_knot")}


def sources():
    archive = read(ARCHIVE, ARCHIVE_SHA)
    stream = read(STREAM, STREAM_SHA)
    roster = read(SUPPORT_ROSTER, SUPPORT_ROSTER_SHA)
    base = [tuple(knot) for knot in archive["base"]]
    births = [tuple(knot) for knot in stream["births"][:USE]]
    require(len(base) == 33 and stream["base"] == archive["base"] and stream["births"][:REFERENCE_AGE] == archive["births"]
            and len(births) == USE and births[-1] == JOIN and tuple(archive["targets"]) == ANCHORS
            and archive["holder"] == stream["holder"] == HOLDER,
            "the actual stream does not extend the older reference")
    require(roster["source_sha256"] == ARCHIVE_SHA and tuple(roster["anchors"]) == ANCHORS
            and sum(1 << x for x in SUPPORT) in roster["ranked_minimal_masks"],
            "the fixed support is absent from the sealed source-only roster")
    require(next(i for i, knot in enumerate(births, 1) if i > REFERENCE_AGE and HOLDER in knot) == USE,
            "the chosen knot is not the first incidence after the reference")
    prior = base + births[:-1]
    require(all(any(x in law for law in prior) for x in JOIN), "a use operand is newly introduced")
    sponsors = []
    for pair in combinations(JOIN, 2):
        index = next((i for i, law in enumerate(prior) if set(pair) <= set(law)), None)
        if index is not None:
            place = {"starting_index": index} if index < len(base) else {"birth": index - len(base) + 1}
            sponsors.append({"pair": pair, "earliest_knot": prior[index], **place})
    require(sponsors, "the real use has no previously held pair")
    return base, births, sponsors


def observed_tables(base, births):
    prior = base + births[:-1]
    raw_ports = [identity(x) for x in JOIN]
    before_bins, after_bins, anchor_rows = [], [], []
    with (Glucose3(bootstrap_with=clauses(prior)) as before,
          Glucose3(bootstrap_with=clauses(prior + [JOIN])) as after,
          Glucose3(bootstrap_with=clauses(base + births[:REFERENCE_AGE - 1] + births[REFERENCE_AGE:USE - 1])) as withdrawn):
        raw_before, raw_after = project(before, raw_ports), project(after, raw_ports)
        for target in ANCHORS:
            fixed = pins(SUPPORT, word(target, SUPPORT))
            before_bins.append(project(before, raw_ports, fixed))
            after_bins.append(project(after, raw_ports, fixed))
            all_pins = pins(ORIGINALS, word(target, ORIGINALS))
            anchor_rows.append({"original_word_hex": f"0x{target:07x}",
                                "before": project(before, raw_ports, all_pins),
                                "after": project(after, raw_ports, all_pins),
                                "holder_before_without_birth_198": project(withdrawn, [identity(HOLDER)], all_pins)})
    require(raw_before == list(WORDS) and raw_after == list(WORDS[1:-1])
            and before_bins == BIN_BEFORE and after_bins == BIN_AFTER,
            "the use does not meet the exact raw and two-bin eligibility")
    require(all(row["before"] and row["after"] for row in anchor_rows), "the actual use erased an anchor")
    return {"unrestricted": {"before": raw_before, "after": raw_after}, "before_by_bin": before_bins,
            "after_by_bin": after_bins, "anchors": anchor_rows}


def counterfactuals(base, births):
    current = base + births
    reference = base + births[:REFERENCE_AGE]
    current_names = sorted({x for knot in current for x in knot})
    reference_names = sorted({x for knot in reference for x in knot})
    width = current_names[-1] + 1

    def reference_id(name):
        return name + 1 if name in SUPPORT else width + name + 1

    original_guards = list(range(width + reference_names[-1] + 2,
                                 width + reference_names[-1] + 2 + len(base)))
    turn = original_guards[-1] + 1
    formula = clauses(births[:-1]) + clauses(reference, reference_id)
    for guard, knot in zip(original_guards + [turn], base + [JOIN], strict=True):
        formula.extend((-guard, *row) for row in clauses([knot]))

    reference_holder = reference_id(HOLDER)
    actual_ports = tuple(identity(x) for x in JOIN)
    substituted = (reference_holder, *actual_ports[1:])
    bin_pins = [pins(SUPPORT, word(anchor, SUPPORT)) for anchor in ANCHORS]
    before_mask, after_mask = masks(current[:-1]), masks(current)
    reference_mask = masks(reference)
    original_mask = (1 << len(ORIGINALS)) - 1
    cut_rows, released = [], []
    positive_singles = [set(), set()]
    pilots = {}
    with Glucose3(bootstrap_with=formula) as both:
        intact_before, intact_after = [], []
        for i, fixed in enumerate(bin_pins):
            for join_pin, tables in ((-turn, intact_before), (turn, intact_after)):
                control = [*original_guards, *fixed, join_pin]
                tables.append(project(both, substituted, control))
                for a, b in ((1, -1), (-1, 1)):
                    require(not both.solve(assumptions=[*control, a * identity(HOLDER), b * reference_holder]),
                            ("raw and reference holders disagree in the intact bin", i))
        require(intact_before == BIN_BEFORE and intact_after == BIN_AFTER,
                "the independent 198-holder gives a different joint table")

        for size in (1, 2):
            pilot_started = perf_counter()
            for tested, deleted in enumerate(combinations(range(len(base)), size), 1):
                cut = set(deleted)
                active = [g if i not in cut else -g for i, g in enumerate(original_guards)]
                result, classes, indices = [], [], []
                for i, fixed in enumerate(bin_pins):
                    equal = "1" * 3 if i else "0" * 3
                    previously = sorted(cut & positive_singles[i]) if size == 2 else []
                    equal_pins = [port * (1 if i else -1) for port in substituted]
                    admit = both.solve(assumptions=[*active, turn, *fixed, *equal_pins])
                    result.append(admit)
                    require(not previously or admit, ("a releasing singleton ceased under further deletion", deleted))
                    if not admit:
                        classes.append(None)
                        continue
                    if size == 1:
                        status = "single"
                        positive_singles[i].add(deleted[0])
                    else:
                        status = "singleton_superset" if previously else "inclusion_minimal_pair"
                    classes.append(status)
                    model = {v for v in both.get_model() if v > 0}
                    current_state = state_from(model, current_names, identity)
                    reference_state = state_from(model, reference_names, reference_id)
                    bad = [j for j, law in enumerate(after_mask) if violates(current_state, law)]
                    require(bad and set(bad) <= cut and not any(violates(reference_state, law) for law in reference_mask)
                            and not any(violates(current_state, law) for j, law in enumerate(before_mask) if j not in cut),
                            ("a paired release fails raw replay", deleted, i))
                    require(status == "singleton_superset" or bad == list(deleted),
                            ("a claimed minimal release violates fewer laws", deleted, i))
                    support_word = word(ANCHORS[i], SUPPORT)
                    require(word(current_state, SUPPORT) == word(reference_state, SUPPORT) == support_word
                            and word(reference_state, (HOLDER,)) + word(current_state, JOIN[1:]) == equal
                            and ((current_state >> HOLDER) & 1) == 1 - i and not violates(current_state, after_mask[-1]),
                            ("the released equal word disagrees with its reference, bin or real upper knot", deleted, i))
                    indices.append(len(released))
                    released.append({
                        "deleted_start_indices": list(deleted), "bin_index": i, "equal_word": equal,
                        "actual_state_hex": hex(current_state), "reference_state_hex": hex(reference_state),
                        "actual_original_word_hex": f"0x{current_state & original_mask:07x}",
                        "reference_original_word_hex": f"0x{reference_state & original_mask:07x}",
                        "actual_holder": 1 - i, "reference_holder": i, "actual_join_word": word(current_state, JOIN),
                        "violated_start_indices": bad, "support_word": support_word, "class": status,
                        "covering_singletons": previously,
                        "actual_full_original_word_feasible_intact": False,
                    })
                require(result[0] == result[1] and classes[0] == classes[1],
                        ("the complemented equal words disagree", deleted))
                cut_rows.append({"deleted_start_indices": list(deleted), "equal_word_allowed": result,
                                 "class_by_bin": classes, "release_witness_indices": indices})
                if tested == 4:
                    duration = perf_counter() - pilot_started
                    pilots[str(size)] = {"cuts": tested, "seconds": round(duration, 6)}
                    print(f"{size}-law pilot: {tested} cuts in {duration:.4f} seconds", flush=True)

    summary = {str(i): {label: sum(row["class_by_bin"][i] == label for row in cut_rows)
                        for label in ("single", "inclusion_minimal_pair", "singleton_superset")} for i in (0, 1)}
    return {"substituted_before_by_bin": intact_before, "substituted_after_by_bin": intact_after,
            "pooled_canonical": canonical(sorted(set().union(*intact_after))),
            "cut_rows": cut_rows, "release_witnesses": released, "counts_by_bin": summary, "pilots": pilots,
            "reference_stage_sha256": digest(reference), "actual_before_sha256": digest(current[:-1]),
            "actual_after_sha256": digest(current), "guarded_formula_sha256": digest(formula)}


def run():
    base, births, sponsors = sources()
    direct = observed_tables(base, births)
    result = counterfactuals(base, births)
    require(len(result["cut_rows"]) == len(base) + len(base) * (len(base) - 1) // 2,
            "the registered single/pair panel is incomplete")
    return {"schema_version": 1, "holder": HOLDER, "use_birth": USE, "join": JOIN,
            "support": SUPPORT, "anchors": [f"0x{word:07x}" for word in ANCHORS],
            "held_pair_sponsors": sponsors, "raw": direct,
            "source": {"file": str(STREAM), "sha256": STREAM_SHA},
            "reference": {"file": str(ARCHIVE), "sha256": ARCHIVE_SHA, "birth": REFERENCE_AGE},
            "support_source": {"file": str(SUPPORT_ROSTER), "sha256": SUPPORT_ROSTER_SHA, "seal": SOURCE_SEAL},
            **result}


def main():
    report = run()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(report, indent=2) + "\n").encode()
    with NamedTemporaryFile(dir=OUTPUT.parent, prefix=".actual.") as stream:
        stream.write(encoded)
        stream.flush()
        try:
            OUTPUT.hardlink_to(stream.name)
        except FileExistsError:
            previous = json.loads(OUTPUT.read_bytes())
            del previous["pilots"], report["pilots"]
            require(previous == json.loads(json.dumps(report)), "issued actual record disagrees")
    print(OUTPUT.relative_to(ROOT), report["counts_by_bin"])


if __name__ == "__main__":
    main()
