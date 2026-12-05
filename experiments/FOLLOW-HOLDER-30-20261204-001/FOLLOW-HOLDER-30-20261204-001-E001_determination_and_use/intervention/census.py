"""Track the exact birth-198 original-word cohort through sealed checkpoints."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from pysat.solvers import Cadical195, Glucose3, Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLDER = "LOWER-AND-REPEAT-20261204-001"
OLDER_ROOT = Path("artifacts") / OLDER / (OLDER + "-E001_two_tests") / "replication"
ARCHIVE = OLDER_ROOT / "followup.json"
PUBLISHED = OLDER_ROOT / "endpoint_census.json"
OUTPUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "intervention/census"
ARCHIVE_SHA = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
PUBLISHED_SHA = "7e04fce2f1ee68ac1591c676cf26c29b181b779557dcaacef67cd920db00e596"
BASE_AGE = 198
HOLDER = 30
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
MASK_NAMES = ("absent", "fixed0", "fixed1", "ambiguous")
COMPLEMENT_MASK = (0, 2, 1, 3)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def _read(path, expected):
    path = (ROOT / path).resolve()
    source = str(path.relative_to(ROOT))
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, ("unexpected source checksum", source))
    return json.loads(raw), source


def laws(stage):
    return [tuple(sign * (x + 1) for x in knot) for knot in stage for sign in (1, -1)]


def word_pins(raw):
    return [(x + 1) * (1 if (raw >> x) & 1 else -1) for x in ORIGINALS]


def solo_pairs(stage):
    return sorted({tuple(sorted(x for x in knot if x != HOLDER)) for knot in stage if HOLDER in knot})


def solo_formula(stage):
    # NAE on a pair is its disequality. Both values of the holder are
    # available on the same other values exactly when every such pair differs.
    return laws(stage) + laws(solo_pairs(stage))


def _model(solver, raw, mask_rows, sign=None):
    mask = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
    _verify(mask, raw, mask_rows, sign)
    return mask


def _verify(state, raw, mask_rows, sign=None):
    require((state & ORIGINAL_MASK) == raw and (sign is None or ((state >> HOLDER) & 1) == sign)
            and all((state & part) not in (0, part) for part in mask_rows),
            ("full-state replay failed", f"0x{raw:07x}", sign))


def _rup(rows, proof):
    if not proof or proof[-1] != []:
        return False
    with Glucose3(bootstrap_with=rows) as checker:
        for clause in proof:
            consistent, _ = checker.propagate(assumptions=[-lit for lit in clause])
            if consistent:
                return False
            checker.add_clause(clause)
    return True


def domain_exclusion_formula(stage, words):
    """SAT here means the claimed complete original-word roster misses a word."""
    return laws(stage) + [tuple(-lit for lit in word_pins(raw)) for raw in sorted(words)]


def original_domain(stage):
    words = set()
    mask_rows = [sum(1 << x for x in knot) for knot in stage]
    with Cadical195(bootstrap_with=laws(stage)) as solver:
        while solver.solve():
            mask = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
            raw = mask & ORIGINAL_MASK
            _verify(mask, raw, mask_rows)
            require(raw not in words, "an original-word blocking clause failed")
            words.add(raw)
            solver.add_clause([-lit for lit in word_pins(raw)])

    cnf = domain_exclusion_formula(stage, words)
    with Glucose4(bootstrap_with=cnf, with_proof=True) as checker:
        require(not checker.solve(), "a second solver found an omitted original word")
        additions = [line for line in (checker.get_proof() or ()) if not line.startswith("d ")]
    certificate = {"exclusion_cnf_sha256": digest(cnf), "exclusion_cnf_clause_count": len(cnf),
                   "independent_solver": "Glucose4", "outside_word_result": "unsat", "rup_additions": None}
    if len(additions) <= 4096:
        parsed = [list(map(int, line.split())) for line in additions]
        if all(clause and clause[-1] == 0 for clause in parsed):
            proof = [clause[:-1] for clause in parsed]
            if not proof or proof[-1] != []:
                proof.append([])
            if _rup(cnf, proof):
                certificate["rup_additions"] = proof
    return sorted(words), certificate


def census(stage, words):
    """Read both signs, plus the solo test only when both signs are feasible."""
    mask_rows = [sum(1 << x for x in knot) for knot in stage]
    coupled = solo_formula(stage)
    rows = []
    with (Cadical195(bootstrap_with=laws(stage)) as basic,
          Cadical195(bootstrap_with=coupled) as alone):
        for raw in words:
            pins = word_pins(raw)
            states = []
            for sign in (0, 1):
                holder = (HOLDER + 1) * (1 if sign else -1)
                state = _model(basic, raw, mask_rows, sign) if basic.solve(assumptions=[*pins, holder]) else None
                states.append(None if state is None else hex(state))
            mask = sum(1 << sign for sign, state in enumerate(states) if state is not None)
            row = {"original_input": raw, "mask": mask, "states_by_sign_hex": states}
            if mask == 3:
                is_solo = alone.solve(assumptions=[*pins, -HOLDER - 1])
                row["can_flip_alone"] = is_solo
                if is_solo:
                    zero = _model(alone, raw, mask_rows, 0)
                    _verify(zero ^ (1 << HOLDER), raw, mask_rows, 1)
                    row["solo_holder0_hex"] = hex(zero)
            rows.append(row)
    mapping = {row["original_input"]: row for row in rows}
    for raw, row in mapping.items():
        other = mapping.get(raw ^ ORIGINAL_MASK)
        require(other is not None and other["mask"] == COMPLEMENT_MASK[row["mask"]]
                and other.get("can_flip_alone") == row.get("can_flip_alone"),
                ("a complementary pair disagrees", raw))
    return rows, digest(coupled)


def _checkpoint(base, births, age, words, initial_rows=None):
    stage = base + births[:age]
    rows, solo_sha = census(stage, words)
    if initial_rows is None:
        initial_rows = rows
    initial = {row["original_input"]: row["mask"] for row in initial_rows}
    require(sorted(initial) == list(words), "the reference input identities differ from the census roster")
    cohorts = {MASK_NAMES[m]: {name: [] for name in MASK_NAMES} for m in (1, 2, 3)}
    for row in rows:
        raw, mask = row["original_input"], row["mask"]
        old = initial[raw]
        require(old in (1, 2, 3) and (mask & old) == mask, ("an earlier excluded sign returned", raw))
        cohorts[MASK_NAMES[old]][MASK_NAMES[mask]].append(raw)
    counts = Counter(MASK_NAMES[row["mask"]] for row in rows)
    freedom = {name: [row["original_input"] for row in rows if row.get("can_flip_alone") is bit]
               for name, bit in (("solo", True), ("joint_only", False))}
    return {"birth": age, "stage_sha256": digest(stage), "stage_knots": len(stage),
            "counts": {name: counts[name] for name in MASK_NAMES},
            "signed_original_outputs": sum(row["mask"].bit_count() for row in rows),
            "cohorts_from_198": cohorts, "surviving_ambiguous": freedom,
            "holder_incidences": [{"birth": j, "knot": knot} for j, knot in enumerate(births[:age], 1)
                                  if HOLDER in knot],
            "solo_partner_pairs": solo_pairs(stage), "solo_cnf_sha256": solo_sha, "rows": rows}


def _archive():
    history, source = _read(ARCHIVE, ARCHIVE_SHA)
    base, births = history["base"], history["births"]
    require((len(base), len(births), history["holder"], history["terminal_birth"])
            == (33, BASE_AGE, HOLDER, BASE_AGE)
            and digest(base + births) == history["stage_sha256"], "the archived birth-198 stage differs")
    return base, births, source


def baseline_report():
    base, births, source = _archive()
    published, paper = _read(PUBLISHED, PUBLISHED_SHA)
    print_row = published["observations"]["by_birth"][str(BASE_AGE)]
    words, proof = original_domain(base + births)
    checked = _checkpoint(base, births, BASE_AGE, words)
    require(len(words) == print_row["feasible_full_originals"] == 754
            and checked["counts"] == {"absent": 0, "fixed0": print_row["fixed_0"],
                                      "fixed1": print_row["fixed_1"], "ambiguous": print_row["open"]}
            and checked["signed_original_outputs"] == print_row["signed_original_outputs"] == 874,
            "the reconstructed baseline differs from the published census")
    return {"schema_version": 1, "holder": HOLDER, "original_names": list(ORIGINALS),
            "baseline_source": {"file": source, "sha256": ARCHIVE_SHA},
            "published_census": {"file": paper, "sha256": PUBLISHED_SHA},
            "original_word_count": len(words), "original_word_domain": words, "domain_exhaustion": proof,
            **checked}


def checkpoint_report(history_path, expected_sha256, birth, baseline):
    """Use only a sealed history extending every archived birth through 198."""
    base, prefix, _ = _archive()
    received, label = _read(history_path, expected_sha256)
    births = received["births"]
    require(received["base"] == base and births[:BASE_AGE] == prefix
            and type(birth) is int and BASE_AGE <= birth <= len(births)
            and received.get("holder", HOLDER) == HOLDER, "the requested stage is outside the sealed continuation")
    require(baseline["baseline_source"]["sha256"] == ARCHIVE_SHA
            and baseline["stage_sha256"] == digest(base + prefix), "the supplied baseline does not match the archive")
    words = baseline["original_word_domain"]
    require(len(words) == 754 and words == sorted(set(words)), "the baseline needs the full archived input roster")
    checked = _checkpoint(base, births, birth, words, baseline["rows"])
    return {"schema_version": 1, "holder": HOLDER, "baseline_birth": BASE_AGE,
            "baseline_stage_sha256": baseline["stage_sha256"],
            "source": {"file": label, "sha256": expected_sha256}, **checked}


def _write(name, record):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT / name
    raw = (json.dumps(record, indent=2) + "\n").encode()
    with NamedTemporaryFile(dir=OUTPUT, prefix=f".{name}.") as output:
        output.write(raw)
        output.flush()
        try:
            destination.hardlink_to(output.name)
        except FileExistsError:
            require(destination.read_bytes() == raw, ("issued census disagrees", str(destination)))
    print(destination.relative_to(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--birth", type=int, action="append")
    args = parser.parse_args()
    if args.history is None:
        require(args.sha256 is None and not args.birth, "history and checksum are required for a checkpoint")
        _write("baseline.json", baseline_report())
        return
    require(args.sha256 is not None and args.birth, "supply a sealed checksum and at least one checkpoint")
    baseline = json.loads((OUTPUT / "baseline.json").read_bytes())
    for birth in sorted(set(args.birth)):
        checked = checkpoint_report(args.history, args.sha256, birth, baseline)
        _write(f"birth-{birth:04d}.json", checked)


if __name__ == "__main__":
    main()
