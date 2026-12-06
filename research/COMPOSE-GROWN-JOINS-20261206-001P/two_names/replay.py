"""Replay the four closed two-introduction menus with CaDiCaL."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
import json
import os
from pathlib import Path
import resource
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Cadical195


ROOT = Path(__file__).resolve().parents[3]
OLD = "CHANGING-READINGS-20261206-001D"
FAMILY = OLD + "-E001_two_slots"
FREE = "GROWN-RECURSION-20261205-001"
FREE_ART = Path("artifacts")
EARLY_ART = FREE_ART / (FREE + "L") / (FREE + "L-E001_free_marks")
CLOSE = "db5a613c93"
FREEZE = "dd5a5478a2"
L_SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"
M_SEAL = "9275c95c5332b90255f395e26fe80e6f66269961"
T_SEAL = "e87207de6a03f44e0b1b66416309f61d26861a13"
W16 = tuple(f"{i:04b}" for i in range(16))
W3_HALF = ("000", "001", "010", "011")
FIELDS = ("ordered_introduction_pairs_times_retained_set", "common_old_state_eliminates_masks",
          "already_restricted_prefix_retained_settings", "target_masks_examined_after_filter", "closing_triples_before_full_table")


def require(test, why):
    if not test:
        raise ValueError(why)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def get_bytes(revision, path):
    issued = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    require((ROOT / path).read_bytes() == issued, f"Closed input bytes changed: {path}")
    return issued


def read(revision, path, expected=None):
    raw = get_bytes(revision, path)
    checksum = sha256(raw).hexdigest()
    require(expected is None or expected == checksum, f"File fingerprint changed: {path}")
    return json.loads(gzip.decompress(raw) if Path(path).suffix == ".gz" else raw), checksum


def read_ref(ref):
    return read(ref["seal"], ref["path"], ref["sha256"])[0]


def cuts_ledger():
    archive = Path("artifacts") / OLD / FAMILY
    proof, proof_sha = read(CLOSE, archive / "terminal.json")
    contract_path = Path("experiments") / OLD / FAMILY / "contract.json"
    contract, contract_sha = read(FREEZE, contract_path, proof["preregistration_sha256"])
    definition = contract["preregistration"]
    registered_sha = sha256(get_bytes(FREEZE, definition)).hexdigest()
    require(registered_sha == contract["input_sha256"][definition], "Preregistration is detached from its verified contract")
    published = {p: read(CLOSE, p, checksum) for p, checksum in proof["source_sha256"].items() if p.endswith(".json")}
    info = {"terminal_revision": CLOSE, "terminal_sha256": proof_sha, "contract_revision": FREEZE,
            "contract_path": str(contract_path), "contract_sha256": contract_sha,
            "preregistration_path": definition, "preregistration_sha256": registered_sha,
            "terminal_legacy_preregistration_sha256_hashes": "contract.json"}
    return published, info


def law(k):
    return tuple(sorted(k))


def roster(values):
    return tuple(map(law, values))


def mates(w):
    return w.translate(str.maketrans("01", "10"))


def literals(names, vals):
    return [(v + 1) if x == "1" else -(v + 1) for v, x in zip(names, vals, strict=True)]


def clauses(stage):
    for k in stage:
        yield [v + 1 for v in k]
        yield [-v - 1 for v in k]


def table(board, axes, choices=W16):
    return [w for w in choices if board.solve(assumptions=literals(axes, w))]


def exact_read(stage, axes, forbidden=None):
    extra = [] if forbidden is None else [[-lit for lit in literals(forbidden[0], w)] for w in forbidden[1]]
    with Cadical195(bootstrap_with=[*clauses(stage), *extra]) as board:
        return table(board, axes)


def pairs(stage):
    return tuple(sorted({p for k in stage for p in combinations(k, 2)}))


def stage_gate(stage):
    active = sorted({v for k in stage for v in k})
    written = frozenset(stage)
    queries = 0
    with Cadical195(bootstrap_with=clauses(stage)) as board:
        for axes in combinations(active, 3):
            for w in W3_HALF:
                expected = w != "000" or axes not in written
                queries += 1
                if board.solve(assumptions=literals(axes, w)) != expected:
                    return {"passes": False, "triple": axes, "word": w, "expected": expected, "complement": mates(w), "queries": queries}
    return {"passes": True, "queries": queries}


def check_physical(origin, raw_clock):
    base, stage = roster(origin["base"]), roster(origin["stage"])
    trace = origin["events"]
    births = roster(origin["births"])
    require(stage == base + births and len(trace) == len(births) == origin["birth"], "Wrong physical mark")
    require(len({k for k in stage}) == len(stage), "Repeated physical knot")
    node_roster = list(base)
    available = {v for k in base for v in k}
    old = 0
    with Cadical195(bootstrap_with=clauses(base)) as board:
        for age, (event, k) in enumerate(zip(trace, births, strict=True), 1):
            p = tuple(event["held_pair"])
            payers = [i for i, own in enumerate(node_roster) if set(p) <= set(own)]
            require(event["birth"] == age and event["verdict"] == "accepted" and law(event["knot"]) == k
                    and k == law((*p, event["third"])) and payers and payers == event["payer_roster_indices"], "Raw chronology changed")
            raw, offset = next((rr, after) for maximum, rr, after in raw_clock if age <= maximum)
            require(raw[event["raw_draw"]-1] == [event["raw_draw"], age - offset, list(p), event["third"], list(k),
                                               "accepted", event["gate_reason"]], "Accepted event is not on its sealed raw clock")
            if set(k) <= available:
                require(board.solve(assumptions=literals(k, "000")), "An old write had already suppressed its uniform word")
                old += 1
            else:
                require(set(k) - available == {max(available) + 1}, "Unexpected fresh identity")
            available.update(k)
            node_roster.append(k)
            require(event["stage_sha256"] == digest(node_roster), "Accepted stage has the wrong digest")
            for c in clauses((k,)):
                board.add_clause(c)
    end_gate = stage_gate(stage)
    require(end_gate["passes"], "Closed physical mark fails whole-stage projection")
    before = exact_read(stage[:-1], origin["axes"])
    after = exact_read(stage, origin["axes"])
    require(before == list(W16) and sorted(set(W16) - set(after)) == origin["words"], "Wrong source reading at the two-name start")
    return {"births_verified": len(births), "all_prefix_gates_by_monotonicity": len(births) + 1,
            "old_name_uniform_checks": old, "end_gate": end_gate, "before": before, "after": after,
            "axes": origin["axes"], "missing": origin["words"], "stage_sha256": digest(stage), "actual_last": trace[-1]}


def origins(records):
    for group in (4, 5):
        path = EARLY_ART / "sources" / f"group-{group}.json.gz"
        source, sha = read(L_SEAL, path, records[str(group)]["source_sha256"])
        origin = source["origin"]
        origin["axes"], origin["words"] = (origin["marker"][k] for k in ("axes", "words"))
        yield f"{group}:{origin['birth']}", origin, [(origin["birth"], source["raw_through_R"], 0)], str(path), sha


def later_origins(early):
    root = Path("research")
    path = root / (FREE + "L") / "next_source/source.json.gz"
    record, sha = read(M_SEAL, path)
    later = record["origin"]
    tape = read_ref(later["references"]["physical"])
    first = early[0]
    require(later["events"][:68] == first[1]["events"] and later["events"][68:] == tape["absolute_accepted_events"][:12], "The 80 mark detached from the closed path")
    yield "4:80", later, first[2] + [(80, tape["raw"], 68)], str(path), sha
    path = root / (FREE + "T") / "calibration/science_source.json"
    ticket, sha = read(T_SEAL, path)
    suffix = next(value for label, value in ticket["refs"].items() if label.endswith("suffixes/rep-7/physical.json.gz"))
    tape = read_ref(suffix)
    first = early[1]
    old = first[1]
    births = old["births"] + tape["births"][:9]
    complete = old["base"] + births
    require(digest(complete) == ticket["stage_sha256"] and old["source_stage_sha256"] == tape["whole_source_stage"], "The 58 mark detached from its closed parent")
    later = {"stage": complete, "base": old["base"], "births": births, "birth": 58,
             "events": old["events"] + tape["absolute_accepted_events"][:9], "axes": ticket["T"], "words": ticket["T_words"],
             "T_receipt": ticket}
    yield "5:58", later, first[2] + [(58, tape["raw"], 49)], str(path), sha


def mixed_compatible(stage, held, fixed, width, first_count):
    # One guarded inequality per pair. The guard need only imply mixing for these queries.
    guards = {pair: width + i + 1 for i, pair in enumerate(held)}
    extra = [[-guards[p], polarity * (p[0] + 1), polarity * (p[1] + 1)] for p in held for polarity in (1, -1)]
    with Cadical195(bootstrap_with=[*clauses(stage), *extra]) as board:
        return {(p, q): board.solve(assumptions=fixed + [guards[p], guards[q]])
                for p, q in combinations_with_replacement(held, 2) if min(guards[p], guards[q]) <= width + first_count}


def describe_spells(old, first, second, written, h, k):
    found = {}
    for p in set(old) | set(combinations(first, 2)) | set(combinations(second, 2)):
        thirds = range(k + 1) if p[1] >= h else (h, k)
        for t in thirds:
            triple = law((*p, t))
            if t not in p and triple not in written:
                found.setdefault(triple, []).append((p, t))
    return found


def same_value(model, k):
    return model[k[0]] == model[k[1]] == model[k[2]]


def scan(stage, axes, sign, first_count=None):
    held = pairs(stage)
    first_count = len(held) if first_count is None else first_count
    active = {v for r in stage for v in r}
    h = len(active)
    k = h + 1
    require(active == set(range(h)), "Expected contiguous old names")
    counts, raw = Counter(), []
    written = set(stage)
    for slots in combinations(range(4), 2):
        retained = tuple(axes[i] for i in slots)
        keep = "".join(sign[i] for i in slots)
        target = retained + (h, k)
        compat = mixed_compatible(stage, held, literals(retained, keep), h, first_count)
        for p in held[:first_count]:
            intro = law((*p, h))
            for q in (*held, (p[0], h), (p[1], h)):
                counts[FIELDS[0]] += 1
                nested = q[1] == h
                mixed = compat[(p, p) if nested else tuple(sorted((p, q)))]
                requested = [] if mixed and not nested else ("00",) if mixed else ("00", "01")
                counts[FIELDS[1]] += 2 - len(requested)
                if not requested:
                    continue
                follow = law((*q, k))
                before = stage + (intro, follow)
                with Cadical195(bootstrap_with=clauses(before)) as earlier:
                    opened = table(earlier, target)
                    if opened != list(W16):
                        counts[FIELDS[2]] += 1
                        continue
                    spellings = describe_spells(held, intro, follow, written | {intro, follow}, h, k)
                    for incoming in requested:
                        counts[FIELDS[3]] += 1
                        expected = [keep + incoming, keep + mates(incoming)]
                        states = []
                        for w in expected:
                            require(earlier.solve(assumptions=literals(target, w)), "Unexpected missing before word")
                            states.append([ix > 0 for ix in earlier.get_model()])
                        for close, payer_thirds in spellings.items():
                            if not all(same_value(state, close) for state in states):
                                continue
                            with Cadical195(bootstrap_with=clauses(before + (close,))) as later:
                                if table(later, target, expected):
                                    continue
                                missing = sorted(set(W16) - set(table(later, target)))
                            counts[FIELDS[4]] += 1
                            required = sorted(expected + list(map(mates, expected)))
                            raw.append({"introductions": (intro, follow), "intro_payers": (p, q), "target": target,
                                        "closing": close, "spellings": sorted(payer_thirds), "requested": required,
                                        "missing": missing, "extra": sorted(set(missing) - set(required))})
    return {"held_pairs": len(held), "counts": {k: counts[k] for k in FIELDS}, "raw": raw}


def gates(stage, rows):
    cache = {}
    for row in rows:
        steps = (*row["introductions"], row["closing"])
        result = []
        for end in range(1, 4):
            key = steps[:end]
            if key not in cache:
                cache[key] = stage_gate(stage + key)
            result.append(cache[key])
        row["chronological_gates"] = result
        require(result[0]["passes"] and result[1]["passes"] and not result[2]["passes"], "An issued final-gate negative changed")
        k = row["target"][1], row["target"][2], row["target"][3]
        with Cadical195(bootstrap_with=clauses(stage + steps)) as board:
            require(not table(board, k, ("011", "100")), "Obstruction triple lost a different pair")
        row["common_missing_triple"] = {"names": k, "words": ["011", "100"]}


def sig(new):
    return (*new["introductions"], new["closing"], new["target"], tuple(new["missing"]), tuple(new["spellings"]))


def old_sig(row):
    return (tuple(row["intro"]), tuple(row["second"]), tuple(row["closing"]), tuple(row["axes"]),
            tuple("".join(map(str, w)) for w in row["absent"]),
            tuple(sorted((tuple(s["payer"]), s["third"]) for s in row["spellers"])))


def main(args):
    published, hashes = cuts_ledger()
    census = next(body for path, (body, _) in published.items() if path.endswith("/census.json"))
    original = next(body for path, (body, _) in published.items() if path.endswith("/receipt.json"))
    later = next(body for path, (body, _) in published.items() if path.endswith("/later.json"))
    early = tuple(origins(census))
    latter = tuple(later_origins(early))
    samples = early[:1] if args.pilot else early + latter
    records = {"authority": hashes, "method": "CaDiCaL guarded pair inequalities and literal signed closed-stage SAT",
               "scope": "only the four closed two-name starts; no additional draws or new histories", "groups": {}}
    for label, origin, raw, file, sha in samples:
        start = perf_counter()
        stage = roster(origin["stage"])
        physical = check_physical(origin, raw)
        receipt = scan(stage, origin["axes"], origin["words"][0], first_count=4 if args.pilot else None)
        group, birth = label.split(":")
        if not args.pilot:
            known = original["groups"][group] if birth in ("49", "68") else later["origins"][f"layer_{group}_birth_{birth}"]["result"]
            require(receipt["counts"] == {k: known["counts"].get(k, 0) for k in FIELDS}, f"Filter counts changed on {label}")
            require({sig(r) for r in receipt["raw"]} == {old_sig(r) for r in known["raw"]}, f"Issued survivors changed on {label}")
            gates(stage, receipt["raw"])
        elapsed = perf_counter() - start
        receipt.update(source_file=file, source_sha256=sha, physical=physical, seconds=elapsed,
                       distinct_raw_paths=len(receipt["raw"]), paying_spellings=sum(len(r["spellings"]) for r in receipt["raw"]),
                       exact_four_loss=sum(not r["extra"] for r in receipt["raw"]))
        records["groups"][label] = receipt
        print(label, receipt["counts"], receipt["distinct_raw_paths"], receipt["paying_spellings"], round(elapsed, 3), flush=True)
    records["max_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    records["new_physical_draws"] = 0
    if args.output:
        with args.output.open("x") as out:
            json.dump(records, out, indent=2)
            out.write("\n")


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--output", type=Path)
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(x for x in (soft, hard, 3 * 1024**3) if x >= 0), hard))
    main(ap.parse_args())
