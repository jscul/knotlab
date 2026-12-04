"""Audit saved histories via the issued referee's gate and SAT readings.

Pass JSON records, JSON arrays, or JSONL files. Each record supplies ``base``,
``births``, ``weighting`` (pair or one), and ``cadence`` (1 or 2). The knots
use zero-based distinction names. An optional ``controls`` list supplies a
``birth`` (one-based), the matching ``endpoints``, and ``holding_knots`` for
each candidate's private replacement. Optionally include
``implied_births_relaid`` as one-based earlier birth indices. Results are
JSONL on stdout.
"""

import argparse
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import chain, combinations, product
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
ISSUED = ROOT / "research/HOLD-STRICT-20261203-001/referee-R1"
ALL_WORDS = tuple(map("".join, product("01", repeat=3)))
NAE_WORDS = ALL_WORDS[1:-1]
EQUAL_WORDS = ("00", "11")


@cache
def _issued(name):
    spec = spec_from_file_location(f"reuse_grown_issued_{name}", ISSUED / f"{name}.py")
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _triples(rows):
    knots = []
    for row in rows:
        if len(row) != 3 or any(type(x) is not int or x < 0 for x in row) or len(set(row)) != 3:
            raise ValueError(f"Invalid triple: {row!r}")
        knots.append(tuple(sorted(row)))
    return tuple(knots)


def _groups(base_size):
    if base_size not in (9, 27):
        raise ValueError("The registered start uses 27 names. Short fixtures may use 9.")
    width = base_size // 3
    return tuple(tuple(range(i, i + width)) for i in range(0, base_size, width))


@cache
def _archive_name(base):
    receipt = json.loads(Path(__file__).with_name("starts_check.json").read_text())
    digest = sha256(json.dumps(sorted(base), separators=(",", ":")).encode()).hexdigest()
    return next((name for name, entry in receipt["starts"].items() if entry["knots_sha256"] == digest), None)


def _proposal_scan(base, births, weighting):
    held = {x for knot in base for x in knot}
    held_pairs = {pair for knot in base for pair in combinations(knot, 2)}
    introduced, failures, no_pair = {}, {}, []
    for step, knot in enumerate(births, 1):
        new = set(knot) - held
        pair = any(p in held_pairs for p in combinations(knot, 2))
        if not pair:
            no_pair.append(step)
        if len(new) == 3 or (weighting == "pair" and not pair):
            failures[step] = "missing a previously held pair" if weighting == "pair" else "no previously held distinction"
        elif new != set(range(len(held), len(held) + len(new))):
            failures[step] = "fresh names are not the next unused names"
        introduced.update(dict.fromkeys(new, step))
        held.update(knot)
        held_pairs.update(combinations(knot, 2))
    return introduced, failures, no_pair


@cache
def _stage_gate(knots):
    read = _issued("gate").check_gate(knots, stop_on_failure=True)
    return {"passes": read.passed, "reason": read.reason, "ties": read.ties,
            "unlaid": read.missing, "other_bonds": read.bonds}


def _words(reader, indices, ports):
    return tuple("".join(map(str, word)) for word in reader.words(indices, ports))


def _readers(reader):
    return {(layer, i): literal for layer, literals in enumerate(reader.layers[0][1:], 1)
            for i, literal in enumerate(literals)}


def _holders(reader, readers, nbase, nbirths, introduced):
    terminal = range(nbase + nbirths)
    holders = []
    for output, born in sorted(introduced.items()):
        for (layer, i), reading in readers.items():
            # Complementation supplies the partners of both tested words.
            agrees = reader.sat(terminal, (-output - 1, -reading))
            differs = reader.sat(terminal, (-output - 1, reading))
            if agrees and differs:
                continue
            if not agrees and not differs:
                raise ValueError("The terminal stage failed the two-value distinction check")
            sign = 1 if agrees else -1
            mismatch = (-output - 1, sign * reading)
            # A mismatch can disappear while laws are added. It cannot return.
            lo, hi = born, nbirths
            while lo < hi:
                mid = (lo + hi) // 2
                if reader.sat(range(nbase + mid), mismatch):
                    lo = mid + 1
                else:
                    hi = mid
            holders.append({"output": output, "layer": layer, "index": i, "sign": sign,
                            "introduced_at": born, "held_at": lo})
    return holders


def _deletions(reader, stop, nbase, ports):
    # A deleted law can only enlarge the prior projected relation. Global
    # complementation pairs the zero and one words.
    return [i for i in range(nbase)
            if reader.sat(tuple(j for j in range(stop) if j != i), tuple(-x for x in ports))]


def _ports(reader, endpoints):
    readers = _readers(reader)
    return tuple(p["raw"] + 1 if p["layer"] is None else readers[p["layer"], p["index"]] * p["sign"]
                 for p in endpoints)


def _candidate_events(reader, base, births, holders):
    by_name = defaultdict(list)
    for holder in holders:
        by_name[holder["output"]].append(holder)
    events = []
    for birth, knot in enumerate(births, 1):
        past = [[h for h in by_name[x] if h["held_at"] < birth] for x in knot]
        if not any(past):
            continue
        for choices in product(*([None, *options] for options in past)):
            if not any(choices):
                continue
            endpoints = [{"raw": x, "layer": None, "index": None, "sign": 1} if h is None else
                         {"raw": x, **{key: h[key] for key in ("layer", "index", "sign")}}
                         for x, h in zip(knot, choices)]
            ports = _ports(reader, endpoints)
            if len(set(map(abs, ports))) != 3:
                continue
            stop = len(base) + birth
            pre = _words(reader, range(stop - 1), ports)
            post = _words(reader, range(stop), ports)
            new = pre == ALL_WORDS and post == NAE_WORDS
            needed = _deletions(reader, stop, len(base), ports) if new else []
            events.append({"birth": birth, "endpoints": endpoints, "before": pre,
                           "after": post, "new_binding": new, "needed_start": needed})
    return events


def _nearest(reader, base, births, base_size, introduced, holders):
    counts = Counter()
    for knot in births:
        for output in set(knot) & introduced.keys():
            a, b = (x for x in knot if x != output)
            if a // 3 == b // 3 and b < base_size:
                counts[output, a // 3] += 1
    strongest = max(counts.values(), default=0)
    evidence = {"most_same_block_pairs": strongest, "possible_same_block_pairs": 3}
    if strongest:
        output, block = min(k for k, count in counts.items() if count == strongest)
        evidence["example_output_and_block"] = (output, block)
        evidence["example_joint_words"] = _words(
            reader, range(len(base) + len(births)), (output + 1, _readers(reader)[1, block]))
    earliest_holds = {}
    for h in holders:
        output, step = h["output"], h["held_at"]
        earliest_holds[output] = min(earliest_holds.get(output, step), step)
    reuse = Counter()
    for step, knot in enumerate(births, 1):
        prior = [x for x in knot if introduced.get(x, step) < step]
        reusable = [x for x in prior if earliest_holds.get(x, step) < step]
        reuse[len(prior)] += 1
        if prior and not reusable and "first_raw_only_reuse" not in evidence:
            stop = len(base) + step
            ports = tuple(x + 1 for x in knot)
            evidence["first_raw_only_reuse"] = {
                "birth": step, "knot": knot, "reused": prior,
                "before": _words(reader, range(stop - 1), ports),
                "after": _words(reader, range(stop), ports),
                "needed_start": _deletions(reader, stop, len(base), ports),
            }
    evidence["births_by_number_of_prior_fresh_names"] = [reuse[n] for n in range(4)]
    return evidence


def _private_control(base, prefix, groups, event, controls):
    matches = [c for c in controls if c["birth"] == event["birth"] and c["endpoints"] == event["endpoints"]]
    if len(matches) != 1:
        return {"verified": False, "reason": "expected one matching private replacement", "matches": len(matches)}
    ends = event["endpoints"]
    outputs = {p["raw"] for p in ends if p["layer"] is not None}
    old_names = {x for knot in base + prefix for x in knot}
    base_names = {x for group in groups for x in group}
    holding = _triples(matches[0]["holding_knots"])
    fresh = {x for knot in holding for x in knot} - old_names
    removed = {step: knot for step, knot in enumerate(prefix[:-1], 1) if not outputs.isdisjoint(knot)}
    retained = tuple(knot for step, knot in enumerate(prefix[:-1], 1) if step not in removed)
    unanchored = base + retained + holding
    if (not fresh or len(set(unanchored + prefix[-1:])) != len(unanchored) + 1
            or any(x in old_names - base_names - outputs for knot in holding for x in knot)):
        return {"verified": False, "reason": "private replacement has no fresh names, duplicates a law, or reuses other outside names"}
    # The private parts may refer to the same original readings. Their newly
    # used distinctions and retained output IDs must remain separate.
    private_parts = [set(knot) - base_names for knot in holding]
    parts = []
    for part in private_parts:
        if not part:
            return {"verified": False, "reason": "replacement adds a law on starting names alone"}
        touches = [old for old in parts if not part.isdisjoint(old)]
        parts = [old for old in parts if part.isdisjoint(old)]
        parts.append(part.union(*touches))
    fresh_pairs = {pair for knot in holding for pair in combinations(knot, 2) if set(pair) <= fresh}
    if len(parts) != len(outputs) or any(len(part & outputs) != 1 or not any(set(p) <= part for p in fresh_pairs)
                                          for part in parts):
        return {"verified": False, "reason": "private laws do not have one separate fresh part per replaced output"}

    control_inputs = {}
    for p in (port for port in ends if port["layer"] is not None):
        output, layer, index = p["raw"], p["layer"], p["index"]
        component = next(part for part in parts if output in part)
        component_knots = tuple(knot for knot in holding if not component.isdisjoint(knot))
        size = 3 ** layer
        inputs = tuple(range(index * size, (index + 1) * size))
        if any(x in base_names and x not in inputs for knot in component_knots for x in knot):
            return {"verified": False, "reason": "a private holder uses starting names beyond its own reading"}
        with _issued("tower").Readings(component_knots, groups) as read:
            active = range(len(component_knots))
            signed = _readers(read)[layer, index] * p["sign"]
            fits = read.equivalent(active, output + 1, signed)
            words = _words(read, active, tuple(x + 1 for x in inputs))
        control_inputs[output] = len(words)
        if not fits or len(words) != 2 ** size:
            return {"verified": False, "reason": "private laws alone do not hold this reading on every input",
                    "private_input_words": control_inputs}

    anchor_steps = matches[0].get("implied_births_relaid", ())
    if len(set(anchor_steps)) != len(anchor_steps) or any(step not in removed for step in anchor_steps):
        return {"verified": False, "reason": "a re-laid anchor is not a distinct removed birth"}
    anchors = tuple(removed[step] for step in anchor_steps)
    if set(anchors).intersection(unanchored):
        return {"verified": False, "reason": "a re-laid anchor duplicates a private holding law"}
    if anchors:
        with _issued("tower").Readings(unanchored, groups) as read:
            for step, anchor in zip(anchor_steps, anchors):
                # Re-laying changes no control relation, including under the
                # same single-start deletions used to measure necessity.
                pins = tuple(-x - 1 for x in anchor)
                if any(read.sat(tuple(i for i in range(len(unanchored)) if i != omitted), pins)
                       for omitted in range(len(base))):
                    return {"verified": False, "reason": "re-laid anchor can change the matched deletion",
                            "anchor_birth": step, "private_input_words": control_inputs}
    pre = unanchored + anchors
    post = pre + prefix[-1:]
    gate_pre, gate_post = _stage_gate(pre), _stage_gate(post)
    with _issued("tower").Readings(post, groups) as read:
        full, before = range(len(post)), range(len(pre))
        ports = _ports(read, ends)
        readers = _readers(read)
        holders = {
            p["raw"]: _words(read, before, (p["raw"] + 1, readers[p["layer"], p["index"]] * p["sign"]))
            for p in ends if p["layer"] is not None
        }
        pre_words, post_words = _words(read, before, ports), _words(read, full, ports)
        needed = _deletions(read, len(post), len(base), ports) if post_words == NAE_WORDS else None
    verified = (gate_pre["passes"] and gate_post["passes"] and pre_words == ALL_WORDS
                and post_words == NAE_WORDS and all(w == EQUAL_WORDS for w in holders.values()) and needed == [])
    return {"verified": verified, "pre_gate": gate_pre, "post_gate": gate_post, "holders_before_join": holders,
            "before": pre_words, "after": post_words, "needed_start": needed,
            "replaced_births": sorted(removed), "implied_births_relaid": anchor_steps,
            "private_input_words": control_inputs, "fresh_names": sorted(fresh), "holding_knots": holding}


def _knotlab(allowed):
    names = ("A", "B", "c")
    cnf = "; ".join(" ".join(name if bit == "0" else f"-{name}" for name, bit in zip(names, word))
                    for word in ALL_WORDS if word not in allowed)
    check = subprocess.run(
        [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
         "--loops", "A", "B", "--contact", "c", "--erasure", "forgetting", "--json"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
        text=True, capture_output=True, check=True,
    )
    result = json.loads(check.stdout)
    if tuple(result["allowed"]) != allowed:
        raise ValueError("Canonical knotlab check did not receive the exact projected words")
    return {"cnf_for_projected_words": cnf, **result}


def _continuation(stage, groups, new_outputs, weighting, endpoints):
    if not new_outputs:
        return {"status": "the binding uses already-held names only", "new_outputs": []}
    held = {x for knot in stage for x in knot}
    pairs = {pair for knot in stage for pair in combinations(knot, 2)}
    used = set(stage)
    fresh = max(held) + 1
    output_checks = []
    for output in new_outputs:
        if weighting == "pair":
            first = (tuple(sorted((*p, fresh))) for p in sorted(pairs) if output in p)
            rest = (tuple(sorted((*p, output))) for p in sorted(pairs) if output not in p)
        else:
            first = iter(((output, fresh, fresh + 1),))
            others = sorted((held - {output}) | {fresh})
            rest = (tuple(sorted((a, b, output))) for a, b in combinations(others, 2))
        tested = 0
        passing = None
        for candidate in chain(first, rest):
            if candidate in used:
                continue
            tested += 1
            extended = stage + (candidate,)
            if _stage_gate(extended)["passes"]:
                with _issued("tower").Readings(extended, groups) as read:
                    words = _words(read, range(len(extended)), _ports(read, endpoints))
                passing = {"birth": candidate, "projected_words": words, "retains_binding": words == NAE_WORDS}
                break
        output_checks.append({"output": output, "eligible_births_tested": tested, "first_gate_passing_birth": passing})
    return {"status": "tested one further free birth at a time", "new_outputs": output_checks}


def audit(record):
    """Independently check one admitted history and any supplied private controls."""
    base, births = (_triples(record[field]) for field in ("base", "births"))
    weighting = {"W_pair": "pair", "W_one": "one"}.get(record.get("weighting"), record.get("weighting", "pair"))
    cadence, base_size = record["cadence"], record.get("base_size", 27)
    if weighting not in ("pair", "one") or type(cadence) is not int or cadence not in (1, 2):
        raise ValueError("Expected pair or one weighting and cadence 1 or 2")
    if {x for knot in base for x in knot} != set(range(base_size)):
        raise ValueError("Starting names must cover the registered zero-based range")
    if len(set(base + births)) != len(base) + len(births):
        raise ValueError("Repeated law in accepted history")
    groups = _groups(base_size)
    archive = _archive_name(base) if base_size == 27 else None
    if base_size == 27 and archive is None:
        raise ValueError("The starting laws do not match either checked archive")
    introduced, proposals, no_pair = _proposal_scan(base, births, weighting)
    gate = _issued("gate")
    base_gate = _stage_gate(base)
    # The issued referee tests the endpoint directly, then checks absent
    # words on later laws only while all their names are already held.
    verdicts = tuple(gate.prefix_gates(base, births))
    refused = {step: result.reason for step, result in enumerate(verdicts, 1) if not result.passed}
    stops = tuple(sorted(set(range(cadence, len(births) + 1, cadence)) | ({len(births)} if births else set())))
    result = {
        "archive": archive, "weighting": weighting, "cadence": cadence,
        "births": len(births), "fresh_names": len(introduced),
        "proposal_failures": proposals, "births_without_held_pair": no_pair,
        "base_gate": base_gate, "admitted_cadence_checks": len(stops),
        "admitted_cadence_refusals": {step: refused[step] for step in stops if step in refused},
        "single_prefixes_checked": len(verdicts), "single_prefix_refusals": refused,
        "endpoint_passes": verdicts[-1].passed if births else base_gate["passes"],
        "primary_verified": False,
    }
    if births and not verdicts[-1].allowed:
        return {**result, "reading_status": "endpoint has no allowed state"}
    with _issued("tower").Readings(base + births, groups) as reader:
        top = reader.layers[0][-1]
        start_words = _words(reader, range(len(base)), top)
        result["starting_top"] = {"words": start_words, "needed_start":
                                  _deletions(reader, len(base), len(base), top) if start_words == NAE_WORDS else None}
        readings = _readers(reader)
        holders = _holders(reader, readings, len(base), len(births), introduced)
        events = _candidate_events(reader, base, births, holders)
        result["signed_terminal_checks"] = len(introduced) * len(readings) * 2
        result["holders"] = holders
        result["events"] = events
        result["nearest"] = _nearest(reader, base, births, base_size, introduced, holders)

    for event in (e for e in events if e["needed_start"]):
        birth = event["birth"]
        stop = next(step for step in stops if step >= birth)
        event["through_admitted_cadence_step"] = stop
        event["all_prefixes_legal"] = (base_gate["passes"] and not any(step <= stop for step in refused)
                                       and not any(step <= stop for step in proposals))
        event["private_control"] = _private_control(base, births[:birth], groups, event, record.get("controls", ()))
        starting_deletions = result["starting_top"]["needed_start"]
        if (archive and starting_deletions == list(range(len(base))) and event["all_prefixes_legal"]
                and event["private_control"]["verified"]):
            event["knotlab"] = _knotlab(event["after"])
            if event["knotlab"]["is_knot"]:
                result["primary_verified"] = True
                outputs = sorted(x for x in births[birth - 1] if introduced.get(x) == birth)
                event["continuation"] = _continuation(base + births[:stop], groups, outputs, weighting, event["endpoints"])
    return result


def _records(source):
    data = sys.stdin.read() if source == "-" else Path(source).read_text()
    try:
        value = json.loads(data)
    except json.JSONDecodeError:
        value = [json.loads(line) for line in data.splitlines() if line.strip()]
    return value if isinstance(value, list) else [value]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("histories", nargs="+", help="JSON/JSONL paths or - for stdin")
    for source in parser.parse_args().histories:
        for index, record in enumerate(_records(source)):
            result = audit(record)
            print(json.dumps({"source": source, "row": index, "id": record.get("id"), **result}), flush=True)


if __name__ == "__main__":
    main()
