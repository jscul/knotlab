"""Recover arbitrary four-grown readings from the seven sealed strict suffixes."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
N = "GROWN-RECURSION-20261205-001N"
FAMILY = Path("artifacts") / N / f"{N}-E001_strict"
SEAL = "1b50a4bae295536cea01290699c7a4bde2aaefbd"
REPS = tuple(range(1, 8))
ROLES = {"omit_D": "Q", "bare_R": "R"}
HALF_WORDS = tuple("0" + "".join(map(str, bits)) for bits in product((0, 1), repeat=3))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest()


def read(seal, path, references):
    raw = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    references[str(path)] = {"seal": seal, "sha256": sha256(raw).hexdigest()}
    return json.loads(gzip.decompress(raw) if str(path).endswith(".gz") else raw)


def roster(value):
    return tuple(map(tuple, value))


def names(stage):
    return {name for law in stage for name in law}


def pins(axes, word):
    return [v+1 if bit == "1" else -v-1 for v, bit in zip(axes, word, strict=True)]


def inverse(word):
    return word.translate(str.maketrans("01", "10"))


def clauses(knot):
    positive = [v+1 for v in knot]
    return positive, [-v for v in positive]


def solver(stage):
    return Glucose3(bootstrap_with=[clause for law in stage for clause in clauses(law)])


def word_table(board, axes):
    half = [word for word in HALF_WORDS if board.solve(assumptions=pins(axes, word))]
    return sorted(half + [inverse(word) for word in half])


def words_at(stage, axes):
    with solver(stage) as board:
        return word_table(board, axes)


def source(references):
    binding = read(SEAL, FAMILY / "binding.json", references)
    ref = binding["source"]["sealed_L_source"]
    origin = read(ref["seal"], ref["path"], references)["origin"]
    base, start = roster(origin["base"]), roster(origin["stage"])
    require(references[ref["path"]]["sha256"] == ref["sha256"] and start == base + roster(origin["births"])
            and digest(start) == binding["source"]["source_stage_sha256"] and origin["birth"] == 49,
            "N does not bind the archived b49 physical source")
    config = origin["configuration"]
    require(tuple(config["D"]) == base[config["D_index"]] and origin["cuts"]["omit_D"] == [config["D_index"]]
            and origin["cuts"]["bare_R"] == [len(start)-1] and start[-1] == tuple(config["N"]),
            "The literal D and R cuts disagree with the N source")
    require(len(names(base)) == 27, "The donor does not supply the declared original names")
    return origin, base, start


def stage_check(start, suffix, tape, final, stop):
    events = tape["absolute_accepted_events"]
    require(len(suffix) == len(events) == stop["accepted_births"] and final == start+suffix
            and digest(start) == tape["whole_source_stage"] == stop["source_stage_sha256"]
            and digest(final) == tape["stage_sha256"] == stop["end_stage_sha256"]
            and digest(tape["raw"]) == tape["raw_sha256"] == stop["physical_raw_sha256"],
            "The terminal accepted stage differs from the sealed N raw tape")
    stage = start
    for age, event, knot in zip(range(50, stop["end"]+1), events, suffix, strict=True):
        raw = tape["raw"][event["raw_draw"]-1]
        pair = tuple(raw[2])
        require(event["birth"] == age and tuple(event["knot"]) == knot == tuple(raw[4]) and raw[5] == "accepted"
                and any(set(pair) <= set(old) for old in stage) and tuple(event["held_pair"]) == pair,
                "A terminal event does not reproduce its actual N held pair and raw offer")
        stage += (knot,)
        require(digest(stage) == event["stage_sha256"], "An accepted event points to a different physical stage")


def terminal_inventory(stage, original):
    counts, partial = Counter(), []
    grown = sorted(names(stage) - original)
    with solver(stage) as board:
        for axes in combinations(grown, 4):
            table = word_table(board, axes)
            counts[len(table)] += 1
            if len(table) < 16:
                partial.append((axes, table))
    return grown, counts, partial


def first_named_birth(base, births):
    first = {v: 0 for v in names(base)}
    for age, knot in enumerate(births, 1):
        for name in knot:
            first.setdefault(name, age)
    return first


def first_loss(base_size, stage, axes, first, terminal):
    named_at = max(first[v] for v in axes)
    low, high = named_at, len(stage)-base_size
    while low < high:
        mid = (low + high) // 2
        if len(words_at(stage[:base_size+mid], axes)) == 16:
            low = mid + 1
        else:
            high = mid
    after = words_at(stage[:base_size+low], axes)
    before = None if low == named_at else words_at(stage[:base_size+low-1], axes)
    require(set(terminal) <= set(after) and (before is None or len(before) == 16),
            "The first constrained table does not contain the terminal table")
    return low, before, after


def last_fourteen_birth(base_size, stage, axes, start, terminal):
    end = len(stage)-base_size
    if len(terminal) == 14:
        return end
    low, high = start+1, end
    while low < high:
        mid = (low+high)//2
        if len(words_at(stage[:base_size+mid], axes)) < 14:
            high = mid
        else:
            low = mid+1
    return low-1


def model(board):
    return hex(sum(1 << (v-1) for v in board.get_model() if v > 0))


def returns(board, axes, word, ancestor, missing):
    pin = pins(axes, word)
    if not board.solve(assumptions=pin):
        return {"any": False, "signs": {}, "exclusive": None, "bypass": None}
    # Enumerate only the ancestral projection of the fixed returned word.
    # Per target sign, complement symmetry no longer halves these queries.
    signs, bypass = {}, None
    for full in ("".join(map(str, bits)) for bits in product((0, 1), repeat=4)):
        if board.solve(assumptions=pin + pins(ancestor, full)):
            if full in missing:
                signs[full] = model(board)
            elif bypass is None:
                bypass = {"ancestor_word": full, "complete_state": model(board)}
    return {"any": True, "signs": signs, "exclusive": next(iter(signs)) if len(signs) == 1 and bypass is None else None,
            "bypass": bypass}


def replay_cut_payments(origin, suffix_events, strict):
    receipts = {}
    for role in ROLES:
        layout = origin["paid"][role]
        paid = set(roster(layout["roster"]))
        mapped = lambda values: tuple(v + sum(count for pivot, count in layout["shifts"] if v >= pivot) for v in values)
        pairs = {pair for knot in paid for pair in combinations(knot, 2)}
        first, passed = None, 0
        for event in suffix_events:
            needed, law = mapped(event["held_pair"]), mapped(event["knot"])
            if needed not in pairs:
                first = {"birth": event["birth"], "payer": event["held_pair"], "knot": event["knot"],
                         "mapped_payer": needed, "mapped_knot": law}
                break
            require(law not in paid, "A mapped retained knot already exists")
            paid.add(law)
            pairs.update(combinations(law, 2))
            passed += 1
        expected = strict["terminal_first_funding_failures"].get(role)
        require((expected is None) == (first is None) and strict["exact_payer_writes_after_R"][role] == passed,
                f"Funding replay does not agree with sealed {role} receipt")
        if expected is not None:
            require(expected["birth"] == first["birth"] and expected["real_pair"] == first["payer"]
                    and expected["real_knot"] == first["knot"], f"First missing actual payer differs for {role}")
        receipts[role] = {"retained_paid": passed, "first_absent": first}
    return receipts


def assess(origin, stage, axes, lost):
    config = origin["configuration"]
    with ExitStack() as stack:
        results = {}
        for role, relation in ROLES.items():
            omitted, = origin["cuts"][role]
            require(omitted < len(stage), "A candidate predicate predates its required omission")
            cut = stack.enter_context(solver(stage[:omitted]+stage[omitted+1:]))
            results[role] = {word: returns(cut, axes, word, config[relation], config[relation+"_words"]) for word in lost}
    al = config["alignment"]
    for word in lost:
        d, r = (results[role][word] for role in ROLES)
        results.setdefault("cross_aligned_restoration", {})[word] = [sign for sign in r["signs"] if al[sign]["Q"] in d["signs"]]
        results.setdefault("cross_aligned_exclusive", {})[word] = r["exclusive"] is not None and al[r["exclusive"]]["Q"] == d["exclusive"]
    return results


def joint_core(origin, stage, axes, word):
    """Find a small retained set, when both named omissions still forbid the word."""
    excepted = {index for role in ROLES for index in origin["cuts"][role]}
    kept = tuple(law for index, law in enumerate(stage) if index not in excepted)
    selectors = {max(names(stage))+2+i: law for i, law in enumerate(kept)}
    guarded = [[-selection, *clause] for selection, law in selectors.items() for clause in clauses(law)]
    must = pins(axes, word)
    with Glucose3(bootstrap_with=guarded) as board:
        if board.solve(assumptions=must+list(selectors)):
            return {"restored_on_joint_omission": True, "state": model(board)}
        core = sorted(set(board.get_core()) & selectors.keys())
        for choice in tuple(core):
            trial = [member for member in core if member != choice]
            if not board.solve(assumptions=must+trial):
                core = trial
        core = tuple(selectors[v] for v in core)
    with solver(core) as board:
        require(stage[-1] in core and not board.solve(assumptions=must) and not board.solve(assumptions=pins(axes, inverse(word))),
                "The reported retained knots alone must forbid both words")
    return {"restored_on_joint_omission": False, "retained_core": core}


def one(origin, base, start, replicate, references):
    t = perf_counter()
    folder = FAMILY / "suffixes" / f"rep-{replicate}"
    tape = read(SEAL, folder / "physical.json.gz", references)
    stop = read(SEAL, folder / "stop.json", references)
    strict = read(SEAL, folder / "strict.json", references)
    require(stop["evidence_sha256"]["physical.json.gz"] == references[str(folder / "physical.json.gz")]["sha256"]
            and stop["evidence_sha256"]["strict.json"] == references[str(folder / "strict.json")]["sha256"],
            "Stop receipt does not authenticate the terminal tape and funding receipt")
    suffix = roster(tape["births"])
    stage = start+suffix
    stage_check(start, suffix, tape, stage, stop)
    funding = replay_cut_payments(origin, tape["absolute_accepted_events"], strict)
    events = origin["events"] + tape["absolute_accepted_events"]
    first = first_named_birth(base, roster(origin["births"])+suffix)
    original = names(base)
    grown, totals, candidates = terminal_inventory(stage, original)
    done, transient = [], []
    skipped_fourteen = Counter()
    for axes, terminal in candidates:
        age, before, after = first_loss(len(base), stage, axes, first, terminal)
        if len(after) != 14:
            skipped_fourteen[len(after)] += 1
            continue
        now = stage[:len(base)+age]
        knot, event = now[-1], events[age-1]
        lost = tuple(word for word in sorted(HALF_WORDS + tuple(map(inverse, HALF_WORDS))) if word not in after)
        require(len(lost) == 2 and lost[0] == inverse(lost[1]) and event["birth"] == age
                and event["stage_sha256"] == digest(now), "The actual loss birth disagrees with the physical prefix")
        tested = assess(origin, now, axes, lost) if age > origin["birth"] else None
        paid = age > origin["birth"] and all(info["first_absent"] is None or age < info["first_absent"]["birth"] for info in funding.values())
        closure_grew = not original.intersection(knot)
        focus = age > origin["birth"] and before is not None and closure_grew
        row = {"axes": axes, "age": age, "first_births": [first[v] for v in axes], "law": knot,
               "payer": event["held_pair"], "third": event["third"], "birth_has_all_axes_before": before is not None,
               "before": before, "lost": lost, "cut_routes": tested, "both_cuts_still_paid": paid,
               "all_closing_participants_grew": closure_grew, "in_focus_set": focus,
               "last_14_birth": last_fourteen_birth(len(base), stage, axes, age, terminal),
               "terminal_word_count": len(terminal)}
        if focus:
            row["joint_omission"] = joint_core(origin, now, axes, lost[0])
        (done if len(terminal) == 14 else transient).append(row)
    require(len(done) == totals[14] and len(transient)+sum(skipped_fourteen.values()) == sum(v for k, v in totals.items() if k < 14),
            "A terminal sub-14 reading was not tracked back to its first constraint")
    return {"replicate": replicate, "end": stop["end"], "grown_names": grown, "table_counts": totals,
            "funding": funding, "candidates": done, "transient_14": transient,
            "first_constraint_already_below_14": skipped_fourteen, "seconds": perf_counter()-t}


def run(reps):
    began, references = perf_counter(), {}
    origin, base, start = source(references)
    results = [one(origin, base, start, rep, references) for rep in reps]
    totals = Counter()
    primary = []
    for suffix in results:
        totals.update(suffix["table_counts"])
        primary += [{"replicate": suffix["replicate"], "age": row["age"], "axes": row["axes"],
                     "lost": row["lost"], "terminal_word_count": row["terminal_word_count"]}
                    for row in suffix["candidates"]+suffix["transient_14"] if row["in_focus_set"]]
    return {"scope": "all-grown 14-word projections at the sealed terminal physical prefixes",
            "focus": "16→14 at an observed post-R birth on three grown names with four distinct readouts already present",
            "source": origin["configuration"], "table_counts": totals, "focus_cases": primary,
            "terminal_seal": SEAL, "inputs": references, "suffixes": results,
            "new_draws": 0, "seconds": perf_counter()-began}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rep", type=int, choices=REPS)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    value = run((args.rep,) if args.rep else REPS)
    if args.output:
        with args.output.open("x") as target:
            json.dump(value, target, indent=2, sort_keys=True)
            target.write("\n")
    print(json.dumps({"seconds": value["seconds"], "reps": [(x["replicate"], x["end"], len(x["candidates"])) for x in value["suffixes"]]}))
