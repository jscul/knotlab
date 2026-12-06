"""Replay licensed 99 through the dynamic reader and the two sealed A refusal pilots."""

from copy import deepcopy
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_shortest" / "third.py"
A = "GROWN-RECURSION-20261205-001A"
SCIENCE = "47e9b9bc00743268ea4eabe4e521611ef6acf05d"
STATIC = "2c22ba9733989e67a9dcc9f9e28c8c138f71a558"
CORRESPONDING = {"omit_second": "omit_99", "fresh_true_second": "fresh_true_99", "fresh_null_second": "fresh_null_99",
                 "omit_mark": "omit_65", "fresh_true_mark": "fresh_true_65", "fresh_null_mark": "fresh_null_65"}


def module():
    spec = spec_from_file_location("b394_third_calibration", CODE)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


third = module()
receiving, read, require = third.receiving, third.read, third.require


def archived(seal, path):
    blob = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(blob) if path.endswith(".gz") else blob), {
        "seal": seal, "path": path, "sha256": sha256(blob).hexdigest()}


def root():
    fixed = third.all_grown.archived_prefix()
    base, births, events = fixed["base"], fixed["births"], fixed["events"]
    initial = receiving.first_start(base, births[:58], events[:58])
    stage = initial.stage
    for age in range(59, 66):
        stage += (births[age - 1],)
        first = initial.observe(age, births[age - 1], stage, offer=events[age - 1])
        require(bool(first) == (age == 65), "The archived first mark differs")
    prepared = receiving._prepare(base, births[:65], events[:65], initial, first, archived_fixture=True)
    receiver = prepared["reader"]
    require(prepared["passes"], "The archived first source failed preparation")
    for age in range(66, 100):
        stage += (births[age - 1],)
        second = receiver.observe(age, births[age - 1], stage, offer=events[age - 1])
        require(bool(second) == (age == 99), "The archived second mark differs")
    licensed = third.prepare(base, births, events, receiver, second, archived_fixture=True)
    require(licensed["passes"] and not licensed["enrollment"]["observed_mark"], "Dynamic third preparation failed its archive fixture")
    reader = licensed["reader"]
    fork, reference = archived(SCIENCE, f"research/{A}/reader/fork.json")
    for name, arm in reader.arms.items():
        old_name = CORRESPONDING.get(name, name)
        old = {k: fork["paid"][old_name][k] for k in arm.export()}
        require(receiving.previous.canonical(old) == receiving.previous.canonical(arm.export())
                and tuple(fork["cuts"][old_name]) == tuple(reader.cuts[name]), "The normalized third fork changes an archived paid layout")
    require(licensed["enrollment"]["local_preparation"] == fork["local_preparation"]
            or receiving.previous.canonical(licensed["enrollment"]["local_preparation"]) == receiving.previous.canonical(fork["local_preparation"]),
            "The dynamic source changed the archived first lawful local preparation")
    return reader, reference


def test_refusal(fork, stream, age, h):
    reader = deepcopy(fork, {id(fork.book): fork.book})
    folder = f"artifacts/{A}/{A}-E001_free/streams/stream-{stream}"
    tape, reference = archived(SCIENCE, f"{folder}/physical.json")
    recorded = tape["accepted_events"][:age - 100]
    stage = fork.stage
    for event in recorded:
        law = tuple(event["knot"])
        stage += (law,)
        result = reader.observe(event["birth"], law, stage, offer=event)
        require(result is None, "The archived four-grown negative has a scored real witness")
    book = third.sat.gate_book()
    options = third.menu(reader, book=book)
    knot, payer = (3, 4, h), (4, h)
    raw = next(r for r in options["pure_signed"] if r["knot"] == knot)
    panel = next(r for r in raw["panels"] if r["holder"] == h)
    proof = next(r for r in options["refused_signed_spellings"] if r["knot"] == knot and r["payer"] == payer)
    expected, payment_ref = archived(STATIC, f"research/{A}/one_birth_payment/receipts.json.gz")
    known = next(r for r in expected
                 if (r["stream"], r["birth"], tuple(r["knot"]), tuple(r["payer"])) == (stream, age, knot, payer))
    require(panel["raw_strongest"] and not options["qualified"] and not proof["physical"]
            and all(receiving.previous.canonical(info["gate"]) == receiving.previous.canonical(known["arms"][CORRESPONDING.get(role, role)]["gate"])
                    for role, info in proof["arms"].items()), "The dynamic menu did not reproduce a known all-arm refusal")
    return {"stream": stream, "birth": age, "knot": knot, "payer": payer, "physical_gate": proof["arms"]["physical"]["gate"],
            "retained_originals_per_sign": {word: sign["intact_siblings"]["cohort"] for word, sign in panel["signed"].items()},
            "input_references": (reference, payment_ref), "full_menu": options}


def main():
    started = perf_counter()
    reader, reference = root()
    ready = perf_counter()
    source = third.source_overlap(reader)
    for sign in source.values():
        require([row["count"] for row in sign["routes"].values()] == [91, 104, 12, 1, 1]
                and all(row["only_aligned"] for row in sign["routes"].values()), "The inherited sources changed their literal cohorts")
    checked = [test_refusal(reader, i, birth, h) for i, birth, h in ((6, 112, 63), (7, 104, 60))]
    shape = {"T": (3, 73, 44, 68), "slot": 0, "T_words": ("0010", "1101")}
    require(third.aligned(shape, (90, 73, 44, 68), "1010") == "0010" and third.aligned(shape, (90, 73, 44, 68), "1000") is None,
            "One synthetic positional orientation still requires the archived physical labels")
    absent = third.prepare((), (), (), None, None)
    require(not absent["passes"] and absent["reader"] is None, "An absent second mark enrolled a comparison")
    full = {"archive_origin": reader.menu_state(), "source_sets_and_overlap": source, "pilots": checked}
    compressed = gzip.compress(json.dumps(full, separators=(",", ":")).encode(), mtime=0)
    (HERE / "evidence.json.gz").write_bytes(compressed)
    result = {"scope": "licensed A source and two previously scored A refusal prefixes only", "no_new_draws": True,
              "third_sha256": sha256(CODE.read_bytes()).hexdigest(), "verified_source": reference,
              "source_counts": {word: {role: row["count"] for role, row in record["routes"].items()} for word, record in source.items()},
              "overlap_limit": {word: max(len(row["originals"]) for row in sign["overlap"]) for word, sign in source.items()},
              "archive_refusals": [{key: value for key, value in row.items() if key != "full_menu"} for row in checked],
              "no_second_mark_status": absent["status"], "complete_evidence_sha256": sha256(compressed).hexdigest(),
              "seconds": {"source_preparation": round(ready - started, 3), "complete": round(perf_counter() - started, 3)}}
    (HERE / "calibration.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
