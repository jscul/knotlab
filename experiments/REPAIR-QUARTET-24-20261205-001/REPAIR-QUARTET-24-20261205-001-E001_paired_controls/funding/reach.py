"""Exact chronological payment, supplied-copy prefixes, and unpinned gates for the two repairs."""

import argparse
from collections import defaultdict
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "funding"
B356 = "UNPINNED-PAID-24-20261205-001"
LAST = Path(B356) / (B356 + "-E001_quartet")
PREVIOUS = ROOT / "experiments" / LAST / "compare.py"
RESULT = ROOT / "artifacts" / LAST / "result.json"
PREVIOUS_SEAL = "88af76ec8d2988b0e73816354b0675625db2dd20"
OLD_CHECK = ROOT / "research/IMMEDIATE-JOINT-23-20261204-001/independent/paid_replay.json"
SHARED = (3, 6, 22)
AXES = (3, 22, 28, 24)
EXTRAS = tuple(sorted(set(range(31)) - set(SHARED) - set(AXES) - {30}))
CONTEXTS = ("intact", "cut13")
WINNER = (5, 22, 28)


def encoded(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def digest(value):
    return sha256(encoded(value)).hexdigest()


def ref(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def upstream():
    for path in (PREVIOUS, RESULT, OLD_CHECK):
        frozen = subprocess.check_output(["git", "show", f"{PREVIOUS_SEAL}:{path.relative_to(ROOT)}"], cwd=ROOT)
        if frozen != path.read_bytes():
            raise ValueError(f"archived predecessor differs from its seal: {path}")
    archive = load_module("_archived_unpinned_paid_24", PREVIOUS)
    source, archived_mapping, stages = archive.material()
    raw_with_23 = stages["before_24"]["actual"]
    base = source[:32]
    births = raw_with_23[len(base):] + (WINNER,)
    assert source == base + births[:21] and len(base) == 32 and births[-2:] == ((5, 24, 30), WINNER)
    assert base[13] == (3, 14, 22) and base[18] == (5, 12, 22)
    return base, births, source, archived_mapping, stages


def layout(holder, extra_shared=None):
    """Construct the literal rosters without reading a single candidate gate or signed outcome."""
    if not ((holder == 14 and extra_shared is None) or
            (holder == 30 and (extra_shared is None or extra_shared in EXTRAS))):
        raise ValueError("expected source 14, the published source 30, or one registered extra shared source name")
    base, births, source, historical, archived = upstream()
    shared = tuple(sorted((*SHARED, extra_shared))) if extra_shared is not None else SHARED
    hidden = tuple(sorted(set(range(31)) - set(shared)))
    renaming = {**{n: n for n in shared}, **{n: 31 + i for i, n in enumerate(hidden)}}
    q = renaming[holder]
    h = max(renaming.values()) + 1
    copied = tuple(tuple(sorted(renaming[x] for x in law)) for law in source)
    assert len(set(renaming.values())) == len(renaming) == 31
    assert set(renaming.values()) & set(range(31)) == set(shared)
    assert set(renaming.values()) - set(shared) == set(range(31, h))
    assert len(copied) == 53 and set().union(*copied) == set(renaming.values())
    if extra_shared is None:
        assert renaming == historical
    paid = ((5, 24, h), (5, q, h), (5, 24, q))
    raw = {"intact": base + births[:22], "cut13": base[:13] + base[14:] + births[:22]}
    assert raw["intact"] == archived["before_24"]["omit_23"] and WINNER not in raw["intact"]
    if holder == 30 and extra_shared is None:
        assert (q, h) == (58, 59)
        for kind, prefix in raw.items():
            label = "private_lower" if kind == "cut13" else "private"
            for switch, laws in (("off", paid[:2]), ("on", paid)):
                assert prefix + copied + laws == archived["before_24"][label + "_" + switch]
                assert prefix + copied + laws + (WINNER,) == archived["after_24"][label + "_" + switch]
    return {"holder": holder, "extra_shared": extra_shared, "shared": shared, "renaming": renaming,
            "copied": copied, "q": q, "h": h, "paid": paid, "winner": WINNER, "base": base, "births": births,
            "raw": raw, "source": source}


def structure(model):
    base, copied, q = model["base"], model["copied"], model["q"]
    fresh = set(model["renaming"].values()) - set(model["shared"])
    uses = defaultdict(list)
    neighbors = defaultdict(set)
    indices = defaultdict(list)
    for i, law in enumerate(copied):
        indices[law].append(i)
        for a, b in combinations(sorted(set(law) & fresh), 2):
            neighbors[a].add(b)
            neighbors[b].add(a)
            uses[a, b].append(i)
    component, pending = {q}, [q]
    while pending:
        new = neighbors[pending.pop()] - component
        component.update(new)
        pending.extend(new)
    repeated = [{"fresh_pair": list(pair), "source_indices": uses[pair]} for pair in sorted(uses) if len(uses[pair]) >= 2]
    connected = [row for row in repeated if row["fresh_pair"][0] in component]
    lower_hits = [{"starting_index": i, "knot": k, "copy_indices": indices[k]}
                  for i, k in enumerate(base) if k in indices]
    collisions = {kind: [{"raw_index": i, "knot": k, "copy_indices": indices[k]}
                         for i, k in enumerate(raw) if k in indices] for kind, raw in model["raw"].items()}
    damaged = [{"copy_index": i, "knot": law} for i, law in enumerate(copied) if len(set(law)) != 3]
    duplicates = [{"knot": law, "copy_indices": ix} for law, ix in indices.items() if len(ix) > 1]
    fault = None
    if damaged:
        fault = {"kind": "collapsed_members", "rows": damaged}
    elif duplicates:
        fault = {"kind": "repeated_imported_law", "rows": duplicates}
    elif lower_hits:
        fault = {"kind": "literal_copy_of_original_starting_knot", "rows": lower_hits,
                 "already_written": collisions, "omitted_starting_indices_reintroduced_in_cut13":
                     [row["starting_index"] for row in lower_hits if row["starting_index"] == 13]}
    elif any(collisions.values()):
        fault = {"kind": "imported_law_already_written_in_supplied_context", "rows": collisions}
    elif not connected:
        fault = {"kind": "no_repeated_wholly_private_pair_in_holder_component"}
    return {"passes": fault is None, "first_failure": fault, "literal_lower_hits": lower_hits,
            "raw_collisions": collisions, "collapsed_members": damaged, "duplicate_imported_laws": duplicates,
            "private_repeated_pairs": repeated, "q_component_repeated_pairs": connected,
            "component_required": True}


def funding(stage, law, pair, third, fresh):
    known = set().union(*stage)
    new = sorted(set(law) - known)
    donors = [{"index_in_current_stage": i, "law": k} for i, k in enumerate(stage) if set(pair) <= set(k)]
    error = None
    if tuple(sorted((*pair, third))) != law or len(set(law)) != 3:
        error = "collapsed_or_mismatched_triple"
    elif law in stage:
        error = "identical_knot_already_written"
    elif not donors:
        error = "specified_pair_unheld"
    elif new != ([max(known) + 1] if fresh else []) or (fresh and third != new[0]):
        error = "third_not_next_fresh" if fresh else "old_third_or_other_name_missing"
    return {"funded": error is None, "reason": error, "law": law, "specified_pair": pair, "third": third,
            "fresh_third_required": fresh, "introduced": new, "next_fresh": max(known) + 1, "donors": donors}


@cache
def gates():
    return load_module("_quartet_private_prefix_gates", HERE / "prefix_gate.py")


def branches(model, raw):
    q, h = model["q"], model["h"]
    one, two, join = model["paid"]
    supplied = raw + model["copied"]
    off = supplied + (one, two)
    on = off + (join,)
    return off, on, (("sponsor_1", supplied, one, (5, 24), h, True),
                     ("sponsor_2", supplied + (one,), two, (5, h), q, False),
                     ("join_on", off, join, (5, q), 24, False),
                     ("winner_on", on, WINNER, (5, 22), 28, False),
                     ("winner_off", off, WINNER, (5, 22), 28, False))


def check(holder, extra_shared=None):
    """Read one nominated candidate. The source and each private context retain their written order."""
    model = layout(holder, extra_shared)
    structural = structure(model)
    result = {"layout": model, "structural": structural, "passes": False, "first_failure": None,
              "contexts": {k: {"status": "not_reached", "paid": []} for k in CONTEXTS},
              "checked_paid_gates": 0}
    if not structural["passes"]:
        result["first_failure"] = {"phase": "source_structure", **structural["first_failure"]}
        return result
    reader = gates()
    for kind in CONTEXTS:
        current = result["contexts"][kind]
        raw, copy = model["raw"][kind], model["copied"]
        imported = reader.check_supplied(raw, copy)
        current.update({"status": "started", "raw_sha256": digest(raw), "copied_sha256": digest(copy),
                        "checked_supplied": imported, "supplied_sha256": digest(raw + copy)})
        if not imported["passes"]:
            current["status"] = "failed"
            result["first_failure"] = {"context": kind, "phase": "supplied_copy", "copy_position": imported["failed_prefix"],
                                       "kind": "failed_unpinned_gate", "missing_triple": imported.get("missing_triple"),
                                       "missing_word": imported.get("missing_word")}
            return result
        off, on, steps = branches(model, raw)
        for name, before, law, pair, third, fresh in steps:
            payment = funding(before, law, pair, third, fresh)
            row = {"step": name, "before_sha256": digest(before), "funding": payment}
            current["paid"].append(row)
            if not payment["funded"]:
                current["status"] = "failed"
                result["first_failure"] = {"context": kind, "phase": name, "kind": "failed_funding",
                                           "reason": payment["reason"], "law": law}
                return result
            verdict = reader.check_append(before, law)
            row.update({"gate": verdict, "after_sha256": digest(before + (law,))})
            result["checked_paid_gates"] += 1
            if not verdict["passes"]:
                current["status"] = "failed"
                result["first_failure"] = {"context": kind, "phase": name, "kind": "failed_unpinned_gate",
                                           "law": law, "missing_triple": verdict["missing_triple"],
                                           "missing_word": verdict["missing_word"]}
                return result
        current.update({"status": "passed", "before_24": {"off": digest(off), "on": digest(on)},
                        "after_24": {"off": digest(off + (WINNER,)), "on": digest(on + (WINNER,))}})
    result["passes"] = True
    return result


def replay(result):
    """Verify each issued certificate through the first recorded failure; never append another law."""
    saved = json.loads(encoded(result))
    model = layout(saved["layout"]["holder"], saved["layout"]["extra_shared"])
    assert json.loads(encoded(model)) == saved["layout"]
    structural = structure(model)
    assert json.loads(encoded(structural)) == saved["structural"]
    fault = None if structural["passes"] else {"phase": "source_structure", **structural["first_failure"]}
    paid_count = 0
    copy_prefix_count = 0
    reader = gates()
    for kind in CONTEXTS:
        row = saved["contexts"][kind]
        if fault is not None:
            assert row == {"status": "not_reached", "paid": []}
            continue
        raw, copy = model["raw"][kind], model["copied"]
        assert row["raw_sha256"] == digest(raw) and row["copied_sha256"] == digest(copy)
        assert row["supplied_sha256"] == digest(raw + copy)
        copied_verdict = reader.verify_supplied(raw, copy, row["checked_supplied"])
        copy_prefix_count += copied_verdict["prefixes_certified"] - 1
        if not copied_verdict["passes"]:
            fault = {"context": kind, "phase": "supplied_copy", "copy_position": copied_verdict["failed_prefix"],
                     "kind": "failed_unpinned_gate", "missing_triple": copied_verdict["missing_triple"],
                     "missing_word": copied_verdict["missing_word"]}
            assert not row["paid"] and row["status"] == "failed"
            continue
        off, on, steps = branches(model, raw)
        reached = 0
        for name, before, law, pair, third, fresh in steps:
            assert reached < len(row["paid"])
            item = row["paid"][reached]
            reached += 1
            payment = funding(before, law, pair, third, fresh)
            assert item["step"] == name and item["before_sha256"] == digest(before)
            assert item["funding"] == json.loads(encoded(payment))
            if not payment["funded"]:
                assert "gate" not in item
                fault = {"context": kind, "phase": name, "kind": "failed_funding", "reason": payment["reason"], "law": law}
                break
            assert item["after_sha256"] == digest(before + (law,))
            paid_count += 1
            gate = reader.verify_append(before, law, item["gate"])
            if not gate["passes"]:
                fault = {"context": kind, "phase": name, "kind": "failed_unpinned_gate", "law": law,
                         "missing_triple": gate["missing_triple"], "missing_word": gate["missing_word"]}
                break
        assert reached == len(row["paid"]) and row["status"] == ("failed" if fault else "passed")
        if not fault:
            assert row["before_24"] == {"off": digest(off), "on": digest(on)}
            assert row["after_24"] == {"off": digest(off + (WINNER,)), "on": digest(on + (WINNER,))}
    assert saved["passes"] == (fault is None) and json.loads(encoded(fault)) == saved["first_failure"]
    assert saved["checked_paid_gates"] == paid_count
    return {"passes": saved["passes"], "first_failure": saved["first_failure"], "paid_gate_certificates": paid_count,
            "passed_supplied_additions_across_contexts": copy_prefix_count}


def calibration():
    start = perf_counter()
    result = check(30)
    assert result["passes"] and result["checked_paid_gates"] == 10
    verified = replay(result)
    assert verified["paid_gate_certificates"] == 10 and verified["passed_supplied_additions_across_contexts"] == 106
    archived = json.loads(OLD_CHECK.read_bytes())["chronological_paid_winner_gates"]
    off = json.loads(RESULT.read_bytes())["gate_checks"]["off_path_winner"]
    summaries = {}
    for kind, legacy in zip(CONTEXTS, archived, strict=True):
        current = result["contexts"][kind]
        checked = current["checked_supplied"]
        assert checked["passes"] and checked["prefixes_certified"] == 54
        assert legacy["deletion"] == (None if kind == "intact" else 13)
        assert legacy["all_written_prefixes"]["verified_written_additions"] == 57
        for row, old_row in zip(current["paid"][:4], legacy["paid_offers"], strict=True):
            p = row["funding"]
            assert list(p["law"]) == old_row["proposal"] and list(p["specified_pair"]) == old_row["specified_held_pair"]
            assert [list(d["law"]) for d in p["donors"]] == old_row["existing_sponsor_knots"]
            assert p["introduced"] == old_row["introduces"] and row["gate"]["passes"] == old_row["exact_gate"]["passes"]
        key = "private_off" if kind == "intact" else "private_lower_off"
        last = current["paid"][-1]
        assert last["gate"]["passes"] == off[key]["gate"]["passes"]
        assert [list(d["law"]) for d in last["funding"]["donors"]] == off[key]["funding"]["existing_sponsor_knots"]
        summaries[kind] = {"source_prefixes": checked["prefixes_certified"] - 1,
                           "paid_gates_on": 4, "paid_winner_off": 1,
                           "before_24": current["before_24"], "after_24": current["after_24"]}
    expected = {"archived_checks": [ref(OLD_CHECK), ref(RESULT)], "holder": 30, "q": 58, "h": 59,
                "passes": True, "paid_gates": 10, "contexts": summaries}
    elapsed = round(perf_counter() - start, 6)
    out = OUT / "calibration.json"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("xb") as handle:
            handle.write(encoded({**expected, "seconds": elapsed}) + b"\n")
    earlier = json.loads(out.read_bytes())
    assert all(earlier[k] == v for k, v in expected.items())
    return {"record": ref(out), "seconds": elapsed, "paid_gates": 10, "source_prefixes_in_each_context": 53}


def issue(result):
    """Persist only a candidate already examined by the calling driver."""
    model = result["layout"]
    tag = f"holder-{model['holder']}" + (f"-share-{model['extra_shared']:02d}" if model["extra_shared"] is not None else "")
    out = OUT / (tag + ".json.gz")
    out.parent.mkdir(parents=True, exist_ok=True)
    data = gzip.compress(encoded(result) + b"\n", mtime=0)
    if out.exists():
        if out.read_bytes() != data:
            raise ValueError(f"existing distinct candidate receipt at {out}")
    else:
        with out.open("xb") as handle:
            handle.write(data)
    return ref(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("calibrate")
    check_file = modes.add_parser("verify")
    check_file.add_argument("receipt", type=Path)
    args = parser.parse_args()
    answer = calibration() if args.mode == "calibrate" else replay(json.loads(gzip.decompress(args.receipt.read_bytes())))
    print(json.dumps(answer), flush=True)
