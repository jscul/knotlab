"""Visit physical offers in the preregistered order and stop on a controlled use."""
from collections import Counter
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUTPUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name


def load(name, relative):
    spec = spec_from_file_location(name, FAMILY / relative)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def store(relative, data):
    blob = (json.dumps(data, separators=(",",":"), sort_keys=True) + "\n").encode()
    path = OUTPUT / relative
    if path.suffix == ".gz":
        blob = gzip.compress(blob, compresslevel=6, mtime=0)
    if path.exists():
        if path.read_bytes() != blob:
            raise RuntimeError(f"Different result on replay: {path}")
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as out:
            out.write(blob)
    return {"path":str(path.relative_to(ROOT)),"sha256":sha256(blob).hexdigest()}


def run():
    contract = json.loads((FAMILY/"contract.json").read_bytes())
    for path, digest in contract["input_sha256"].items():
        assert sha256((ROOT/path).read_bytes()).hexdigest() == digest, path
    gates = load("b360_gates","gates/menu.py").OfferMenu()
    reader = load("b360_semantics","readings/reader.py").Reader()
    comparator = load("b360_paid_readout","paid.py").PaidComparison()
    assert tuple(reader.stage) == gates.stage
    for label, stage in gates.private_stages.items():
        assert tuple(stage) == comparator.stages[label.replace("cut13_", "lower_")]
    census, losses, finalists, canonical = [], [], [], {}
    counts = Counter()
    closest = {}
    winner = None
    for row in gates.old_offers():
        rank = row["rank"]
        gate = gates.gate(row)
        if not gate["passes"]:
            continue
        observed = reader.score_arm(row, gate)
        counts.update(observed["counts"])
        panels = []
        for panel in observed["readings"]:
            panels.append({k:panel[k] for k in ("holder","replaced_slot","axes","before_mask","after_mask","classification")})
            if "canonical" in panel:
                key = f"{panel['replaced_slot']}-{panel['after_mask']}"
                canonical.setdefault(key,panel["canonical"])
            for loss in panel["losses"]:
                summary = {"rank":rank,"knot":row["knot"],"axes":panel["axes"],"holder":panel["holder"],
                           "replaced_slot":panel["replaced_slot"],"after_mask":panel["after_mask"],**loss}
                losses.append(summary)
                label = loss["outcome"]
                order = (loss["old_quartet_only_cuts"],loss["old_quartet_restoring_cuts"],loss["restoring_cuts"])
                if label not in closest or order > closest[label][0]:
                    closest[label] = (order,len(losses)-1)
        census.append({"rank":rank,"knot":row["knot"],"counts":observed["counts"],"readings":panels})
        for candidate in observed["candidates"]:
            paid_gate = gates.control(row)
            name = f"rank-{rank:04d}-h{candidate['holder']}-slot{candidate['replaced_slot']}-{candidate['lost_by_bin'][0]}"
            record = {"rank":rank, "knot":row["knot"], "holder":candidate["holder"],"axes":candidate["axes"],
                      "replaced_slot":candidate["replaced_slot"],"lost":candidate["lost_by_bin"],
                      "raw":store("finalists/"+name+"-raw.json.gz",candidate),
                      "paid_gates_pass":paid_gate["passes"],"paying_pair":paid_gate["selected_paying_pair"],
                      "passes":False}
            if paid_gate["passes"]:
                result = comparator.check(candidate)
                record["paid"] = store("finalists/"+name+"-paid.json.gz", result)
                record.update({k:result[k] for k in ("tables_match","relevant_intact_preserved",
                                                      "all_restoration_switches","passes")})
            finalists.append(record)
            if record["passes"]:
                winner = record
                break
        if winner is not None:
            break

    gates_receipt = gates.issue()
    assert len(census) == gates_receipt["accepted"]
    assert counts["readings"] == 12*len(census)
    assert counts["complementary_word_losses"] == len(losses)
    assert winner or gates_receipt["tested"] == 2508
    refs = {
        "physical_and_paid_gates":gates_receipt,
        "readings":store("scored/observations.json.gz",{"baseline":reader.baseline(),"arms":census,"canonical":canonical}),
        "losses":store("scored/losses.json.gz",losses),
    }
    nearest = {
        label:{k:losses[i][k] for k in ("rank","knot","axes","lost_by_bin","restoring_cuts",
                                         "old_quartet_restoring_cuts","old_quartet_only_cuts")}
        for label,(_,i) in closest.items()
    }
    result = {"stop":"first fully controlled occurrence" if winner else "ordered menu exhausted",
              "offered":gates_receipt["tested"],"lawful":len(census),"refused":gates_receipt["rejected"],
              "unexamined":gates_receipt["untested"],"counts":dict(counts),"nearest_by_outcome":nearest,
              "finalists":finalists,"winner":winner,"evidence":refs}
    store("result.json",result)
    return result


if __name__ == "__main__":
    data = run()
    print(json.dumps({k:data[k] for k in ("stop","offered","lawful","unexamined","counts","winner")},indent=2))
