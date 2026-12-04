"""Account for every original word on which distinction 126 could change at birth 275."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from time import perf_counter

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
HISTORY = OUT / "growth/history.json"
PARENT = "PROSPECTIVE-HOLDER-20261204-001"
EARLIER = ROOT / "artifacts" / PARENT / (PARENT + "-E001_first_determination")
COHORT_SOURCE = EARLIER / "inputs/followup_inputs.json.gz"
COHORT_SHA = "bbd690a4c49627b05f36d8e3dc9a9bf4c62a5b7466a59834cf72e1e1f2b022be"
START_SOURCE = EARLIER / "continuation/first_use.json"
START_SHA = "bbf0430942ac382839ecd7347e5c5b6d24b5f263d3416fbb516ae6dfa513a3f1"
START = 275
HOLDER = 126
ORIGINAL = range(27)
LABELS = ["absent", "0", "1", "both"]


def read_pinned(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Changed input: {path}")
    return data


def starting_words():
    recorded = json.loads(gzip.decompress(read_pinned(COHORT_SOURCE, COHORT_SHA)))
    words = {}
    for word, at_274, before_275, after_275 in recorded:
        if word in words or not (at_274 == before_275 == after_275 and after_275 in (1, 2)):
            raise ValueError("The starting input ledger is not the sealed pre-use reading")
        d3, h27 = (word >> 3) & 1, after_275 - 1
        words[word] = 3 if d3 != h27 else 1 << (1 - d3)
    if Counter(words.values()) != {1: 250, 2: 250, 3: 326}:
        raise ValueError("The cohorts of fixed complete original inputs differ from the earlier study")
    return words


def pins_for(word):
    return [(name + 1) if word & (1 << name) else -(name + 1) for name in ORIGINAL]


def clauses(laws):
    for knot in laws:
        row = [name + 1 for name in knot]
        yield row
        yield [-lit for lit in row]


class PrefixReader:
    """One exact solver for all consecutive prefixes, using ordered activation assumptions."""

    def __init__(self, base, births):
        self.first_guard = 2 + max(name for knot in base + births for name in knot)
        self.terminal = len(births)
        self.solver = Minisat22(bootstrap_with=clauses(base + births[:START]))
        for offset, knot in enumerate(births[START:]):
            guard = self.first_guard + offset
            if offset:
                self.solver.add_clause([-guard, guard - 1])
            for row in clauses([knot]):
                self.solver.add_clause([-guard, *row])

    def permits(self, pins, sign, step):
        if not START <= step <= self.terminal:
            raise ValueError("birth outside the observed continuation")
        active = []
        if step > START:
            active.append(self.first_guard + step - START - 1)
        if step < self.terminal:
            active.append(-(self.first_guard + step - START))
        return self.solver.solve(assumptions=[*pins, HOLDER + 1 if sign else -HOLDER - 1, *active])

    def first_loss(self, pins, sign, initially_possible):
        if self.permits(pins, sign, START) != initially_possible:
            raise ValueError("Direct SAT at birth 275 differs from the reconstructed holder values")
        if not initially_possible:
            return START
        if self.permits(pins, sign, self.terminal):
            return None
        lo, hi = START, self.terminal
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.permits(pins, sign, mid):
                lo = mid
            else:
                hi = mid
        if not self.permits(pins, sign, hi - 1) or self.permits(pins, sign, hi):
            raise ValueError("Loss of a holder value lacks an adjacent-prefix certificate")
        return hi


def marker(sign_losses, step):
    return sum(1 << sign for sign, loss in enumerate(sign_losses) if loss is None or step < loss)


def summarize_stage(rows, step):
    tally = {"initially_open": Counter(), "initially_single": Counter()}
    for _, initial, losses in rows:
        current = marker(losses, step)
        group = "initially_open" if initial == 3 else "initially_single"
        tally[group][LABELS[current]] += 1
    return {group: {key: count[key] for key in LABELS} for group, count in tally.items()}


def full_state(solver, width):
    return sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= width)


def valid(state, laws):
    return all(0 < sum((state >> name) & 1 for name in knot) < 3 for knot in laws)


def solo_changes(laws, words):
    """Both signs work on a single completion iff the other pair of every incident knot differs."""
    if not words:
        return None, {}
    width = max(name for knot in laws for name in knot) + 1
    pairs = sorted({tuple(name for name in knot if name != HOLDER) for knot in laws if HOLDER in knot})
    result = {}
    examples = {}
    with Minisat22(bootstrap_with=clauses(laws)) as sat, Minisat22(bootstrap_with=clauses(laws)) as unrestricted:
        for a, b in pairs:
            sat.add_clause([a + 1, b + 1])
            sat.add_clause([-a - 1, -b - 1])
        for word in words:
            pins = pins_for(word)
            alone = sat.solve(assumptions=[*pins, -HOLDER - 1])
            result[word] = alone
            kind = "only_126_changes" if alone else "a_companion_must_change"
            if kind in examples:
                continue
            if alone:
                left = full_state(sat, width)
                right = left ^ (1 << HOLDER)
            else:
                if not unrestricted.solve(assumptions=[*pins, -HOLDER - 1]):
                    raise ValueError("Missing zero witness")
                left = full_state(unrestricted, width)
                if not unrestricted.solve(assumptions=[*pins, HOLDER + 1]):
                    raise ValueError("Missing one witness")
                right = full_state(unrestricted, width)
            if (not valid(left, laws) or not valid(right, laws) or (left & ((1 << 27) - 1)) != word
                    or (right & ((1 << 27) - 1)) != word or not ((left ^ right) & (1 << HOLDER))):
                raise ValueError("Endpoint example fails the original laws")
            examples[kind] = {"original": f"0x{word:07x}", "holder0_state": hex(left), "holder1_state": hex(right),
                              "changed_names": [n for n in range(width) if ((left ^ right) >> n) & 1]}
    return {"joined_pairs": pairs, "solo_possible": sum(result.values()),
            "requires_some_other_change": len(words) - sum(result.values()), "examples": examples}, result


def audit(base, births, determination, use, history_sha):
    start = json.loads(read_pinned(START_SOURCE, START_SHA))
    if base != start["base"] or births[:START] != start["births"] or births[START - 1] != [3, 27, 126]:
        raise ValueError("The roster does not continue the sealed actual birth 275")
    end = len(births)
    if not START < end <= START + 600 or (use is None and end != START + 600):
        raise ValueError("The recorded end is outside the one allowed window")
    rows = []
    reader = PrefixReader(base, births)
    try:
        for word, initial in starting_words().items():
            pins = pins_for(word)
            losses = [reader.first_loss(pins, bit, bool(initial & (1 << bit))) for bit in (0, 1)]
            rows.append([word, initial, losses])
    finally:
        reader.solver.delete()
    initially_open = [row for row in rows if row[1] == 3]
    first_change = [min((t for t in losses if t is not None), default=None) for _, _, losses in initially_open]
    projected_determination = max(first_change) if None not in first_change else None
    if projected_determination != determination:
        raise ValueError("Projected domain and growth record disagree on first determination")
    open_at_end = [word for word, _, losses in rows if marker(losses, end) == 3]
    solo, by_word = solo_changes(base + births, open_at_end)
    tracked = {START, end, *range(START + 100, end, 100)}
    if determination is not None:
        tracked.update((determination - 1, determination))
    if use is not None:
        tracked.update((use - 1, use))
    milestones = {str(t): summarize_stage(rows, t) for t in sorted(tracked)}
    lost = [losses for _, _, losses in initially_open if marker(losses, end) == 0]
    changing = Counter()
    for _, _, losses in initially_open:
        for sign, t in enumerate(losses):
            if t is not None:
                changing[t, sign] += 1
    out = OUT / "inputs"
    out.mkdir(parents=True, exist_ok=True)
    data = [[word, initial, *losses, by_word.get(word)] for word, initial, losses in rows]
    encoded = json.dumps(data, separators=(",", ":")).encode()
    (out / "all_inputs.json.gz").write_bytes(gzip.compress(encoded, mtime=0))
    lines = [
        "The 326 complete original inputs allowing both values of 126 at birth 275.",
        "Name 0 is the least significant bit in each hexadecimal original input.",
        "A dash means the value still occurs at the observed end. Both means both holder values.",
        "Solo indicates whether 126 can change while every other name stays fixed at that endpoint.",
        "",
        "Original     First loss of 0   First loss of 1   At determination   At endpoint   Solo at endpoint",
    ]
    for word, _, losses in initially_open:
        d = LABELS[marker(losses, determination)] if determination is not None else "unobserved"
        a, b = (str(loss) if loss is not None else "-" for loss in losses)
        one = "yes" if by_word.get(word) else "no" if word in by_word else "-"
        lines.append(f"0x{word:07x}    {a:15}   {b:15}   {d:16}   {LABELS[marker(losses,end)]:11}   {one}")
    (out / "original_326.txt").write_text("\n".join(lines) + "\n")
    result = {
        "growth_sha256": history_sha, "input_source_sha256": COHORT_SHA,
        "original_names": list(ORIGINAL), "holder": HOLDER, "starting_birth": START,
        "determining_birth": determination, "first_later_use": use, "endpoint": end,
        "initial_counts": {"both": 326, "only_zero": 250, "only_one": 250},
        "milestones": milestones, "initially_open_final": milestones[str(end)]["initially_open"],
        "lost_without_a_single_valued_prefix": sum(a == b for a, b in lost),
        "resolved_at_an_earlier_prefix_then_lost": sum(a != b for a, b in lost),
        "open_cohort_sign_losses_by_birth": [[t, sign, count] for (t,sign),count in sorted(changing.items())],
        "solo_at_endpoint": solo, "rows_uncompressed_sha256": sha256(encoded).hexdigest(),
        "all_input_columns": ["raw_original_input", "mask_at_275", "first_loss_of_0", "first_loss_of_1", "solo_at_endpoint"],
        "all_input_encoding": "Masks 1,2,3 signify only 0, only 1, both. Loss 275 means the sign was already absent. Null means no loss by the recorded endpoint. Solo is null when both signs do not survive.",
    }
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"determined_at": determination, "use": use, "end": end, "milestones": milestones,
                      "solo_count": None if solo is None else solo["solo_possible"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history_commit", nargs="?")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        start = json.loads(read_pinned(START_SOURCE, START_SHA))
        r = PrefixReader(start["base"], start["births"])
        before = perf_counter()
        try:
            for word, initial in starting_words().items():
                for sign in (0,1):
                    assert r.permits(pins_for(word), sign, START) == bool(initial & (1 << sign))
        finally:
            r.solver.delete()
        print("Verified 1,652 signed tests on the 826 inputs at birth 275 in", round(perf_counter()-before, 3), "seconds")
        return
    if not args.history_commit:
        parser.error("provide the actual growth seal or --pilot")
    frozen = subprocess.check_output(["git", "show", f"{args.history_commit}:{HISTORY.relative_to(ROOT)}"], cwd=ROOT)
    if HISTORY.read_bytes() != frozen:
        raise ValueError("The working history differs from its seal")
    h = json.loads(frozen)
    if h["holder"] != HOLDER:
        raise ValueError("Wrong registered holder")
    audit(h["base"], h["births"], h["determined_at"], h["use"], sha256(frozen).hexdigest())


if __name__ == "__main__":
    main()
