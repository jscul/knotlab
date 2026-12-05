"""Check whether 126 can flip alone on each formerly ambiguous original word."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import MinisatGH


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLDER = "RELEASE-SHARED-27-20261204-001"
OLDER_RECORD = Path("artifacts") / OLDER / (OLDER + "-E001_endpoint_and_continuation") / "stream/followup.json"
OLDER_WORDS = Path("research") / OLDER / "independent/terminal_words.json"
FAMILY = Path("artifacts") / HERE.parent.name / HERE.name
SEALED = FAMILY / "stream/history.json"
OUTPUT = ROOT / FAMILY / "reading/solo.json"
OLDER_SHA = "c3974655971c44566ab55394618161085b3f9a139b54730f3783c621421ec2e8"
SEALED_SHA = "516dfaaefa8629046db10d809c5076f44525cab2aa6c56de35f644288ffd7da4"
NAMES = tuple(range(27))
ORIGINAL_MASK = (1 << len(NAMES)) - 1
HOLDER = 126
AGES = (1476, 2034, 2035)
KINDS = ("solo", "joint_only", "fixed0", "fixed1", "absent")
COMPLEMENT = {"fixed0": "fixed1", "fixed1": "fixed0", "solo": "solo",
              "joint_only": "joint_only", "absent": "absent"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def input_hex(word):
    return f"0x{word:07x}"


def read(path, expected=None):
    raw = (ROOT / path).read_bytes()
    stamp = sha256(raw).hexdigest()
    require(expected is None or stamp == expected, ("wrong sealed file", path))
    return json.loads(raw), stamp


def clauses(knots):
    return [tuple(s * (v + 1) for v in knot) for knot in knots for s in (1, -1)]


def census(stage, words):
    pairs = sorted({tuple(v for v in knot if v != HOLDER) for knot in stage if HOLDER in knot})
    ordinary = clauses(stage)
    solo = ordinary + clauses(pairs)
    law_masks = [sum(1 << v for v in knot) for knot in stage]
    statuses, witnesses = {}, {}

    def state(solver, raw_input, holder):
        mask = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
        verify(mask, raw_input, holder)
        return mask

    def verify(mask, raw_input, holder):
        require((mask & ORIGINAL_MASK) == raw_input
                and (holder is None or (mask >> HOLDER) & 1 == holder)
                and all((mask & part) not in (0, part) for part in law_masks),
                ("the full state fails raw replay", input_hex(raw_input)))

    with (MinisatGH(bootstrap_with=ordinary) as basic,
          MinisatGH(bootstrap_with=solo) as flipped):
        for raw_input in words:
            pins = [(v + 1) * (1 if (raw_input >> v) & 1 else -1) for v in NAMES]
            if flipped.solve(assumptions=[*pins, -HOLDER - 1]):
                seed = state(flipped, raw_input, 0)
                verify(seed ^ (1 << HOLDER), raw_input, 1)
                require(all(((seed >> a) ^ (seed >> b)) & 1 for a, b in pairs),
                        "a holder-incident pair agrees on a solo witness")
                statuses[raw_input] = "solo"
                witnesses[raw_input] = {"holder0_hex": hex(seed)}
                continue
            ends = {}
            for sign in (0, 1):
                if basic.solve(assumptions=[*pins, (HOLDER + 1) * (1 if sign else -1)]):
                    ends[f"holder{sign}_hex"] = hex(state(basic, raw_input, sign))
            if len(ends) == 2:
                statuses[raw_input] = "joint_only"
            elif ends:
                statuses[raw_input] = "fixed0" if "holder0_hex" in ends else "fixed1"
            else:
                statuses[raw_input] = "absent"
            witnesses[raw_input] = ends

    require(all(statuses[raw_input ^ ORIGINAL_MASK] == COMPLEMENT[kind]
                for raw_input, kind in statuses.items()), "complementary words disagree")
    count = Counter(statuses.values())
    record = {
        "stage_sha256": digest(stage),
        "holder_partner_pairs": pairs,
        "solo_cnf_sha256": digest(solo),
        "counts": {kind: count[kind] for kind in KINDS},
        "words": {kind: [input_hex(raw_input) for raw_input in words if statuses[raw_input] == kind]
                  for kind in KINDS},
        "witnesses": {input_hex(raw_input): witnesses[raw_input] for raw_input in words},
    }
    return statuses, record


def transitions(before, after):
    by_move = defaultdict(list)
    for word, old in before.items():
        new = after[word]
        if old != new:
            by_move[f"{old}_to_{new}"].append(input_hex(word))
    return {"changes": dict(sorted(by_move.items())),
            "new_joint_only": [input_hex(w) for w in before if before[w] != "joint_only" and after[w] == "joint_only"]}


def main():
    older, older_hash = read(OLDER_RECORD, OLDER_SHA)
    archived, words_hash = read(OLDER_WORDS)
    current, current_hash = read(SEALED, SEALED_SHA)
    require(archived["terminal_committed_sha256"] == older_hash
            and current["base"] == older["base"] and current["births"][:AGES[0]] == older["births"],
            "the new stream does not extend the authenticated 1476 archive")
    require(current["terminal_birth"] == len(current["births"]) == AGES[-1]
            and current["holder"] == HOLDER and current["births"][-1] == [39, 79, 777]
            and current["stage_sha256"] == digest(current["base"] + current["births"]),
            "the terminal birth or stage digest differs from the seal")
    old = archived["independent"]
    table = old["exact_original_word_masks"]
    name, label = table["columns"].index("raw_original_input"), table["columns"].index("mask_at_terminal")
    words = sorted({row[name] for row in table["rows"] if row[label] == 3})
    require(len(words) == 132, "the archived ambiguous word roster differs")

    states, results = {}, {}
    for age in AGES:
        stage = current["base"] + current["births"][:age]
        states[age], results[str(age)] = census(stage, words)
    earlier = old["companion_and_solo_replay"][str(AGES[0])]
    require({word for word in words if states[AGES[0]][word] == "solo"}
            == set(earlier["solo_original_word_identities"])
            and {word for word in words if states[AGES[0]][word] == "joint_only"}
            == {row["raw_input"] for row in earlier["companion_inputs"]}, "archived solo classification disagrees")
    changes = {f"{a}_to_{b}": transitions(states[a], states[b]) for a, b in zip(AGES, AGES[1:])}
    result = {
        "schema_version": 1, "holder": HOLDER, "original_word_mask_order": "least significant bit is name 0",
        "source": {"file": str(SEALED), "sha256": current_hash},
        "prior_source": {"file": str(OLDER_RECORD), "sha256": older_hash},
        "prior_words": {"file": str(OLDER_WORDS), "sha256": words_hash},
        "tested_words": len(words), "stages": results, "transitions": changes,
        "solo_witness_rule": "Flip only bit 126 of each saved solo holder-0 state to obtain its checked holder-1 state.",
        "solo_unsat_rule": "Replay the raw laws with disequality of both partners in each holder-incident knot, original input pins and holder 0.",
        "scope": ("The earlier exact roster contains every word admitting both holder signs at 1476. "
                  "Later laws are appended, so a formerly absent sign cannot return. "
                  "The stages reported here are the three displayed snapshots."),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print({age: result["counts"] for age, result in results.items()})


if __name__ == "__main__":
    main()
