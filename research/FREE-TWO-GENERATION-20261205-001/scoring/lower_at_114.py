"""Exact signed original-input sensitivity to each lower deletion at birth 114."""

import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from time import perf_counter

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
FAMILY = f"artifacts/{SCOPE}/{SCOPE}-E001_free"
SEALED = "893320812319eeeca43a27f781730c11c1330d80"
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
FLIP = str.maketrans("01", "10")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def encode(data):
    return json.dumps(data, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def digest(data):
    return sha256(encode(data)).hexdigest()


def get(path, revision=SEALED):
    raw = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    data = json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)
    return data, {"path": path, "revision": revision, "sha256": sha256(raw).hexdigest()}


def knots(values):
    return tuple(map(tuple, values))


def load():
    future, tape_ref = get(f"{FAMILY}/physical/group-1.json")
    reported, report_ref = get(f"{FAMILY}/readings/group-1.json.gz")
    initial, prior_ref = get(f"research/{SCOPE}/source/group-6-b99.json.gz")
    origin = future["origin"]
    donor, donor_ref = get(origin["donor"]["path"], origin["donor"]["revision"])
    archived, old_ref = get(origin["history"]["path"], origin["history"]["revision"])
    base, old, later = knots(donor["base"]), knots(archived["births"][:99]), knots(future["births"])
    source, target = initial["source"], future["decision"]
    require(len(base) == 30 and len(later) == 15 and tuple(base[4]) == tuple(source["D"]) == (1, 11, 21)
            and initial["base"] == donor["base"] and knots(initial["stage"]) == base + old
            and old[-1] == tuple(source["N"]) and initial["source"] == reported["source"],
            "The sealed donor or physical source differs")
    require(origin["donor"] == donor_ref and origin["history"] == old_ref
            and digest(base + old) == initial["source_stage_sha256"] == origin["stage_sha256"] == future["whole_source_stage"]
            and digest(base + old + later) == future["stage_sha256"], "The independent physical chronology differs from its content digests")
    require(target == reported["decision"] and target["birth"] == reported["end"] == 114 and future["group"] == 1
            and target["axes"] == [60, 1, 45, 10] and target["words"] == ["0000", "1111"]
            and tuple(target["knot"]) == later[-1], "This sensitivity is fixed to the stopped signed reading")
    claim, = [r for r in reported["losses"] if r["birth"] == 114 and r["primary"]]
    refs = {"donor": donor_ref, "old_physical_tape": old_ref, "original_source": prior_ref,
            "stopped_physical_tape": tape_ref, "registered_reading": report_ref}
    return base, old, later, source, target, claim, refs


def bits(state, axes):
    return "".join(str((state >> v) & 1) for v in axes)


def pins(axes, word):
    return [v + 1 if bit == "1" else -(v + 1) for v, bit in zip(axes, word, strict=True)]


def exclusions(axes, patterns):
    return [[-lit for lit in pins(axes, word)] for word in patterns]


def signed_projection(stage, axes, word, restriction=()):
    """Enumerate only distinct 27-name assignments, existentially forgetting every grown name."""
    width = max(v for law in stage for v in law) + 1
    native = [[(v + 1) * polarity for v in law] for law in stage for polarity in (1, -1)]
    assignments, first = set(), None
    with Glucose4(bootstrap_with=native + list(restriction)) as solver:
        solver.add_clause([width, -width])
        while solver.solve(assumptions=pins(axes, word)):
            state = sum(1 << (i - 1) for i in solver.get_model() if i > 0)
            fixed = state & ORIGINAL_MASK
            require(bits(state, axes) == word and fixed not in assignments, "The signed readout changes or repeats an original input")
            assignments.add(fixed)
            if first is None:
                first = hex(state)
            solver.add_clause([-lit for lit in pins(ORIGINALS, bits(fixed, ORIGINALS))])
    return {"count": len(assignments), "original_inputs": sorted(assignments), "complete_witness": first}


def with_modes(stage, axes, signs, modes):
    data = {mode: {word: signed_projection(stage, axes, word, reimpose) for word in signs} for mode, reimpose in modes.items()}
    for mode, words in data.items():
        forward, reverse = (set(words[word]["original_inputs"]) for word in signs)
        require({value ^ ORIGINAL_MASK for value in forward} == reverse, f"Signed original cohorts fail global complementation in {mode}")
    return data


def compare_ages(final, old, final_axes, source_axes, final_words, source_words):
    pairs = []
    for word in final_words:
        held = {value: bit for value, bit in zip(final_axes, word, strict=True) if value in source_axes}
        candidates = [w for w in source_words if all(w[source_axes.index(v)] == bit for v, bit in held.items())]
        require(len(candidates) == 1, "The target sign does not identify its unique retained source sign")
        prior, = candidates
        at_end = set(final[word]["original_inputs"])
        at_source = set(old[prior]["original_inputs"])
        pairs.append({"final_word": word, "source_word": prior, "at_114": len(at_end), "at_99": len(at_source),
                      "overlap": len(at_end & at_source), "subset": at_end <= at_source,
                      "historical_only": sorted(at_source - at_end), "final_only": sorted(at_end - at_source)})
    return pairs


def run():
    start = perf_counter()
    base, old, later, source, target, claim, refs = load()
    r, old_words = tuple(source["R"]), tuple(source["R_words"])
    q, q_words = tuple(source["Q"]), tuple(source["Q_words"])
    axes, words = tuple(target["axes"]), tuple(target["words"])
    mode = {"free": (), "R_reimposed": exclusions(r, old_words), "Q_reimposed": exclusions(q, q_words)}
    rows = []
    for index, knot in enumerate(base):
        cut = base[:index] + base[index+1:]
        at99 = with_modes(cut + old, r, old_words, {"free": (), "Q_reimposed": mode["Q_reimposed"]})
        at114 = with_modes(cut + old + later, axes, words, mode)
        count = {label: data[words[0]]["count"] for label, data in at114.items()}
        restores = count["free"] > 0
        overlap = compare_ages(at114["free"], at99["free"], axes, r, words, old_words)
        if restores and count["R_reimposed"] == 0:
            require(all(o["subset"] for o in overlap), "A strict R restoration contains an input absent from the matching earlier source cut")
        rows.append({"starting_index": index, "starting_knot": knot, "registered_D": index == source["D_index"],
                     "restores_final": restores, "only_R": restores and count["R_reimposed"] == 0,
                     "only_Q": restores and count["Q_reimposed"] == 0, "source_R_at99": at99,
                     "final_target_at114": at114, "linked_signed_originals": overlap})
    intact_before = with_modes(base + old + later[:-1], axes, words, {"free": ()})["free"]
    intact_source = with_modes(base + old[:-1], r, old_words, {"free": ()})["free"]
    choices = rows[source["D_index"]]
    for word in words:
        require(choices["final_target_at114"]["free"][word]["original_inputs"] == claim["returning_original_inputs"]["omit_D"][word]["inputs"],
                "The designated lower deletion does not reproduce the registered signed original inputs")
    return {"artifacts": refs, "R": r, "R_words": old_words, "Q": q, "Q_words": q_words, "target": target,
            "all_lower_deletions": rows,
            "intact_support_overlap_before_99_and_114": compare_ages(intact_before, intact_source, axes, r, words, old_words),
            "seconds": perf_counter() - start}


if __name__ == "__main__":
    report = run()
    with (HERE / "lower_at_114.json").open("x") as issued:
        json.dump(report, issued, indent=2)
        issued.write("\n")
    for row in report["all_lower_deletions"]:
        if row["restores_final"]:
            print(row["starting_index"], row["starting_knot"], "99,114,intersection", [(x["at_99"], x["at_114"], x["overlap"]) for x in row["linked_signed_originals"]],
                  "114 per sign free,R,Q", [next(iter(x.values()))["count"] for x in row["final_target_at114"].values()])
    print("intact", [(x["at_99"], x["at_114"], x["overlap"]) for x in report["intact_support_overlap_before_99_and_114"]])
    print(f"{report['seconds']:.2f} seconds")
