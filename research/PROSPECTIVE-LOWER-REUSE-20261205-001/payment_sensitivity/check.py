"""Retrospective two-birth payment comparison, with a Git seal between its two phases."""

import argparse
import gzip
import hashlib
import importlib.util
import json
import subprocess
from itertools import combinations, product
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
FAMILY = SCOPE + "-E001_fresh_growth"
ART = Path("artifacts") / SCOPE / FAMILY
OLD_SOURCE_SEAL = "2bfb6fb1a614626637b3d75e3b395944482047d1"
OLD_ENDPOINT_SEAL = "205ebdbc6c475c4e595f9eeefed7f463042c886f"
PLAN_SEAL = "ad8c2cde48c90b507a523b94063f1ecbbe560887"
FILE_HASHES = {
    "donors/group-6.json": "a5532abf856733b41af26ee6832effd3d2e5843e3ca0c40cc2eb0363e64494f3",
    "enrollment/group-6.json": "4db327828537e817efdd370de29b34bce4eb9c162a0dac14bebd7e2916a12f5b",
    "source-control/group-6.json.gz": "e2adbd8c0537ee0ff89a2d3834371f34446b8219bfb41cd572d7d4c7246de107",
    "later/group-6.json": "ca03939119758d50c988e36307324dbeba96151303bdcbc0504706f017cc6f27",
}
CONTROL_PATH = ROOT / "experiments" / SCOPE / FAMILY / "control.py"
CONTROL_HASH = "0c989f4320d5ad181b82418cc09deb6bc6720e16c71acb579641d82553bd953b"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


require(sha(CONTROL_PATH.read_bytes()) == CONTROL_HASH, "public source control changed")
old = module("sealed_payment_control", CONTROL_PATH)
ARMS = old.ARMS


def git_bytes(rev, path):
    return subprocess.check_output(["git", "show", f"{rev}:{path}"], cwd=ROOT)


def archived(rev, name):
    raw = git_bytes(rev, ART / name)
    if name in FILE_HASHES:
        require(sha(raw) == FILE_HASHES[name], f"wrong archived receipt {name}")
    return json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)


def canonical(obj):
    return json.loads(json.dumps(obj))


def save(path, obj):
    data = (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if path.exists():
        require(path.read_bytes() == data, f"replay differs from saved {path.name}")
    else:
        with path.open("xb") as file:
            file.write(data)
    return sha(data)


def verify_plan(seal):
    path = (HERE.parent / "payment_sensitivity_plan.md").relative_to(ROOT)
    require(seal == PLAN_SEAL and git_bytes(seal, path) == (ROOT / path).read_bytes(), "wrong plan seal")


def original_source():
    donor = archived(OLD_SOURCE_SEAL, "donors/group-6.json")
    enrolled = archived(OLD_SOURCE_SEAL, "enrollment/group-6.json")
    paid = archived(OLD_SOURCE_SEAL, "source-control/group-6.json.gz")
    require(enrolled["terminal_birth"] == len(enrolled["births"]) == 1, "source-only cutoff failed")
    src = paid["source"]
    require(src["base"] == donor["base"] and src["births"] == enrolled["births"], "different original source")
    control = old.Control(donor["base"], enrolled["births"], src, enrolled["accepted_events"])
    prior = control.prepare()
    require(prior["passes"] and canonical(prior["selection"]) == paid["funded"]["selection"]
            and prior["source_sha256"] == enrolled["stage_sha256"], "original source failed replay")
    return control


def paid_pairs(stage):
    return {p for law in stage for p in combinations(law, 2)}


def lift(state, x, z):
    require(0 <= state < 1 << z, "state overflows private source clock")
    return state | (1 - ((state >> x) & 1)) << z


def local_lift_rows():
    rows = []
    for x, y, c in product(range(2), repeat=3):
        z = 1 - x
        require(len({x, c, z}) == len({x, y, z}) == 2, "local transparency failure")
        rows.append(dict(x=x, y=y, c=c, z=z))
    return rows


def additions(x, y, c, z):
    laws = old.knot((x, c, z)), old.knot((x, y, z))
    pairs = tuple(sorted((x, c))), tuple(sorted((x, z)))
    return laws, pairs


def attempt(stages, x, y, c, z, book):
    laws, pairs = additions(x, y, c, z)
    trial = {"x": x, "y": y, "c": c, "z": z, "laws": laws, "required_pairs": pairs,
             "arms": {}, "passes": True}
    for arm, stage in stages.items():
        events = trial["arms"][arm] = []
        for i, (law, pair) in enumerate(zip(laws, pairs, strict=True)):
            row = book.step(stage, law, z + i, pair, ("introduce_z", "write_missing_real_pair")[i])
            events.append(row)
            if not row["passes"]:
                trial["passes"] = False
                break
            stage += (law,)
    return trial


def complete_lifts(control, stages, x, z):
    witnesses = {}
    for arm in ARMS:
        paid = control.initial_paid[arm]
        examples = old.table(paid, control.Q)
        witnesses[arm] = {}
        for word, model in examples.items():
            if model is None:
                continue
            initial = int(model, 16)
            after = lift(initial, x, z)
            require((after & ((1 << z) - 1)) == initial and all(old.core.fits(initial, k) for k in paid)
                    and all(old.core.fits(after, k) for k in stages[arm]), "old full state did not lift")
            witnesses[arm][word] = {"old_real_and_private": hex(initial), "extended": hex(after)}
    return witnesses


def select():
    control = original_source()
    d, m = control.ctx.base[control.idx], control.ctx.M
    width = control.ctx.width
    stages = control.initial_paid
    z = width + 3
    require(all(set().union(*s) == set(range(z)) for s in stages.values()), "original private clock changed")
    supporting = {pair: [k for k in control.raw["omit_starting"] if set(pair) <= set(k)]
                  for pair in combinations(d, 2)}
    missing = [pair for pair, donors in supporting.items() if not donors]
    result = {"label": "retrospective payment sensitivity, enrolled source only", "plan_seal": PLAN_SEAL,
              "original_source_seal": OLD_SOURCE_SEAL, "source_files": {k: v for k, v in FILE_HASHES.items()
                                                                      if not k.startswith("later/")},
              "source_birth": 1, "base": control.ctx.base, "M": m, "Q": control.Q, "D": d,
              "starting_index": control.idx, "original_template": control.prepare()["selection"],
              "old_source_arm_sha256": {name: old.core.digest(s) for name, s in stages.items()},
              "D_pair_donors_without_D": [{"pair": pair, "donors": vals} for pair, vals in supporting.items()],
              "missing_real_pairs": missing, "attempts": [], "selection": None}
    if len(missing) != 1:
        return {**result, "status": "source_inapplicable_missing_pair_count"}
    pair, = missing
    holds = {arm: paid_pairs(stage) for arm, stage in stages.items()}
    require(pair not in holds["omit_starting"] and all(pair in holds[a] for a in ("actual", "omit_M")),
            "source replacement already changed the missing real pair")
    excluded = set(d + m + control.Q)
    result["excluded_originals"] = sorted(excluded)
    book = old.GateBook()
    for x in pair:
        y, = (v for v in pair if v != x)
        for c in range(width):
            if c in excluded:
                continue
            first = tuple(sorted((x, c)))
            unheld = [arm for arm in ARMS if first not in holds[arm]]
            if unheld:
                result["attempts"].append({"x": x, "y": y, "c": c, "passes": False, "unheld_in": unheld})
                continue
            trial = attempt(stages, x, y, c, z, book)
            result["attempts"].append(trial)
            if not trial["passes"]:
                continue
            after = {arm: stage + trial["laws"] for arm, stage in stages.items()}
            require(all(pair in paid_pairs(s) for s in after.values()), "one source arm is unpaid")
            result.update(status="source_enrolled", selection={k: trial[k] for k in
                          ("x", "y", "c", "z", "laws", "required_pairs")}, paid_source=after,
                          paid_source_sha256={arm: old.core.digest(s) for arm, s in after.items()},
                          local_lift=local_lift_rows(), full_source_lifts=complete_lifts(control, after, x, z),
                          gates=book.proofs)
            return result
    return {**result, "status": "eligible_source_order_exhausted", "gates": book.proofs}


def calibrate():
    base = ((0, 2, 3), (1, 4, 5))
    x, y, c, z = 0, 1, 2, 6
    book = old.GateBook()
    require(book.check(base)["passes"], "toy baseline failed")
    checked = attempt({"toy": base}, x, y, c, z, book)
    require(checked["passes"] and (x, y) not in paid_pairs(base) and
            (x, y) in paid_pairs(base + checked["laws"]), "synthetic two-payment test failed")
    old_count = 0
    for state in range(1 << z):
        if all(old.core.fits(state, law) for law in base):
            old_count += 1
            require(all(old.core.fits(lift(state, x, z), law) for law in base + checked["laws"]), "toy lift failed")
    return {"old_assignments_extended": old_count, "local_rows": len(local_lift_rows()),
            "positive_whole_stages": len(book.proofs)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("calibrate")
    subs.add_parser("select").add_argument("--plan-seal", required=True)
    rep = subs.add_parser("replay")
    rep.add_argument("--plan-seal", required=True)
    rep.add_argument("--source-seal", required=True)
    args = parser.parse_args()
    start = perf_counter()
    if args.command == "calibrate":
        print(json.dumps({**calibrate(), "seconds": round(perf_counter() - start, 5)}))
        return
    verify_plan(args.plan_seal)
    if args.command == "select":
        result = select()
        digest = save(HERE / "source.json", result)
        print(json.dumps({"status": result["status"], "selection": result["selection"], "sha256": digest,
                          "seconds": round(perf_counter() - start, 5)}))
    else:
        import chronology
        result = chronology.replay(args.source_seal)
        digest = save(HERE / "replay.json", result)
        print(json.dumps({"status": result["status"], "last_birth": result["last_birth"], "sha256": digest,
                          "seconds": round(perf_counter() - start, 5)}))


if __name__ == "__main__":
    main()
