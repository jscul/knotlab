"""All four-grown projections of the stopped physical tape, in numeric name order."""

from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from itertools import combinations
from math import comb
import json

from pysat.solvers import Minisat22


def need(test, message):
    if not test:
        raise ValueError(message)


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def board(stage):
    clauses = []
    for knot in stage:
        clauses.extend(([v + 1 for v in knot], [-v - 1 for v in knot]))
    return Minisat22(bootstrap_with=clauses)


def pins(axes, word):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(axes, word, strict=True)]


def flip(word):
    return word.translate(str.maketrans("01", "10"))


def representatives(axes, sat):
    return sum(1 << number for number in range(8)
               if sat.solve(assumptions=pins(axes, f"{number:04b}")))


def output_words(mask):
    return sorted(word for i in range(8) if mask & (1 << i) for word in (f"{i:04b}", flip(f"{i:04b}")))


def terminal_candidates(stage):
    """Return every four-tuple missing ANY word at the end, including below 14.

    Each bit in a column names a complete SAT model. Complement symmetry means
    the joint differences from coordinate a certify the two opposite words.
    Uncovered words always get a SAT call. An incomplete quartet is replayed
    in full and retained even when it has lost additional words since formation.
    """
    width = 1 + max(map(max, stage))
    columns, observed = [0] * width, 0
    retained = {}
    calls = 0
    with board(stage) as sat:
        for axes in combinations(range(27, width), 4):
            a, b, c, d = axes
            for pattern in range(8):
                ab, ac, ad = columns[a] ^ columns[b], columns[a] ^ columns[c], columns[a] ^ columns[d]
                agreeing = observed & (ab if pattern & 4 else ~ab)
                agreeing &= ac if pattern & 2 else ~ac
                agreeing &= ad if pattern & 1 else ~ad
                if agreeing:
                    continue
                calls += 1
                if not sat.solve(assumptions=pins(axes, f"{pattern:04b}")):
                    retained[axes] = representatives(axes, sat)
                    need(not retained[axes] & (1 << pattern), "A rejected terminal word returned")
                    break
                bit = observed + 1
                for literal in sat.get_model():
                    if literal > 0:
                        columns[literal - 1] |= bit
                observed |= bit
    return retained, {"quartets": comb(width - 27, 4), "incomplete_quartets": len(retained),
                      "model_bank": observed.bit_length(), "uncovered_queries": calls}


def stage_mask(sat, axes, old, terminal):
    # Every terminal witness restricts to this prefix; missing earlier words stay absent.
    current = old
    todo = old & ~terminal
    while todo:
        bit = todo & -todo
        todo -= bit
        if not sat.solve(assumptions=pins(axes, f"{bit.bit_length() - 1:04b}")):
            current ^= bit
    return current


def source_route(sat, axes, target_words, old_axes, old_words):
    """Which exact old word can accompany each new missing word in this cut?"""
    records = []
    for target in target_words:
        units = pins(axes, target)
        if not sat.solve(assumptions=units):
            records.append({"target": target, "returns": False, "old_words": [], "state": None})
            continue
        witness = hex(sum(1 << (v - 1) for v in sat.get_model() if v > 0))
        prior = [f"{i:04b}" for i in range(16) if sat.solve(assumptions=units + pins(old_axes, f"{i:04b}"))]
        records.append({"target": target, "returns": True, "old_words": prior, "state": witness})
    need(records[0]["returns"] == records[1]["returns"] and
         sorted(flip(w) for w in records[0]["old_words"]) == records[1]["old_words"], "Complemented routes disagree")
    orientations = []
    for i in range(2):
        if all(row["old_words"] == [old_words[(i + sign) % 2]] for sign, row in enumerate(records)):
            orientations.append(old_words[i])
    return {"both_return": records[0]["returns"], "exclusive_positive_orientations": orientations, "signs": records}


def check_source(origin):
    stage = tuple(map(tuple, origin["stage"]))
    base = tuple(map(tuple, origin["base"]))
    cfg = origin["configuration"]
    age = origin["birth"]
    need(set(x for knot in base for x in knot) == set(range(27)), "The 27 original names changed")
    need(len(stage) == len(base) + age and stage[:len(base)] == base and
         stamp(stage) == origin["source_stage_sha256"], "Incorrect source stage or age")
    need(len(set(stage)) == len(stage) and all(tuple(sorted(set(k))) == k and len(k) == 3 for k in stage),
         "Duplicate or malformed source knot")
    for role, expected in (("bare_R", stage[-1]), ("omit_D", tuple(cfg["D"]))):
        index, = origin["cuts"][role]
        need(stage[index] == expected, "Incorrect source or lower omission")
    need(tuple(origin["cuts"]["bare_R"]) == (len(stage)-1,) and
         tuple(origin["cuts"]["omit_D"]) == (cfg["D_index"],), "Incorrect registered omission index")
    return stage


def scan(origin, events, *, complete=None, direct_check=False):
    start = check_source(origin)
    cfg, start_age = origin["configuration"], origin["birth"]
    events = list(events)
    terminal_stage = start + tuple(tuple(e["knot"]) for e in events)
    terminal, terminal_totals = terminal_candidates(terminal_stage)
    previous = {}
    born = {v: i + 1 - len(origin["base"]) for i, law in reversed(list(enumerate(start))) for v in law if v >= 27}
    rows, stages, counts, stage = [], [], Counter(), start
    active = set()
    for step in range(len(events) + 1):
        age = start_age + step
        before, width = stage, 1 + max(map(max, stage))
        knot = pair = None
        if step:
            event = events[step-1]
            knot = tuple(event["knot"])
            pair = tuple(event["held_pair"])
            need(event.get("absolute_birth", event["birth"]) == age and knot == tuple(sorted(set(knot))) and
                 len(knot) == 3 and knot not in stage and len(pair) == 2 and set(pair) <= set(knot)
                 and event["third"] in set(knot) - set(pair) and any(set(pair) <= set(law) for law in stage),
                 "The stopped tape skipped an actual, distinct, funded birth")
            need(max(knot) <= width, "Fresh names are not contiguous")
            stage += (knot,)
            need(event["stage_sha256"] == stamp(stage), "Wrong physical stage hash")
            if max(knot) == width:
                born[width] = age
        present = 1 + max(map(max, stage))
        opened = []
        with ExitStack() as stack:
            post = stack.enter_context(board(stage))
            raw = {}
            active = set()
            for axes, last in terminal.items():
                if axes[-1] >= present:
                    continue
                old = previous.get(axes, 255)
                current = stage_mask(post, axes, old, last)
                previous[axes] = current
                if current.bit_count() != 7:
                    continue
                active.add(axes)
                if step and old == current:
                    continue
                need(old == 255, "A monotonically narrowing projection increased to fourteen")
                kind = "present_at_R" if step == 0 else "fresh_at_write" if axes[-1] >= width else "existing_16_to_14"
                if not raw:
                    for role in ("omit_D", "bare_R"):
                        cut = origin["cuts"][role]
                        raw[role] = stack.enter_context(board([k for i,k in enumerate(stage) if i not in cut]))
                missing = output_words(255 ^ current)
                d = source_route(raw["omit_D"], axes, missing, cfg["Q"], cfg["Q_words"])
                r = source_route(raw["bare_R"], axes, missing, cfg["R"], cfg["R_words"])
                orientations = [w for w in r["exclusive_positive_orientations"]
                                if cfg["alignment"][w]["Q"] in d["exclusive_positive_orientations"]]
                holders = sorted(v for v in axes if knot and v in knot and start_age < born[v] < age)
                row = {"birth": age, "kind": kind, "axes": axes, "words": missing, "writer": knot, "payer": pair,
                       "all_writers_grown": bool(knot and min(knot) >= 27), "post_R_older_written_holders": holders,
                       "contains_source_holder": cfg["g"] in axes, "D": d, "R": r,
                       "joint_literal": d["both_return"] and r["both_return"],
                       "common_exclusive_R_word_for_first_target_sign": orientations}
                if row["joint_literal"] and kind == "existing_16_to_14" and complete:
                    row["full"] = complete(origin, events[:step], before, stage, row)
                rows.append(row)
                opened.append(axes)
                counts[kind] += 1
                if kind == "existing_16_to_14":
                    for tag, yes in (("all_writers_grown",row["all_writers_grown"]),("D_literal",d["both_return"]),
                                     ("R_literal",r["both_return"]),("R_exclusive",bool(r["exclusive_positive_orientations"])),
                                     ("both_literal",row["joint_literal"]),("both_aligned",bool(orientations)),
                                     ("full",row.get("full",{}).get("passes",False))):
                        counts[tag] += int(yes)
            if direct_check:
                slow = {axes for axes in combinations(range(27,present),4) if representatives(axes,post).bit_count()==7}
                need(slow == active, "Independent full enumeration differs on an attained prefix")
        stages.append({"birth":age,"stage_sha256":stamp(stage),"grown":present-27,"quartets":comb(present-27,4),
                       "fourteen":len(active),"first_fourteen":len(opened)})
    need(all(previous[k] == mask for k,mask in terminal.items()), "Terminal replay changed a projection")
    return {"source_birth": start_age, "terminal_birth": start_age+len(events), "stages": stages,
            "terminal_candidate_filter": terminal_totals, "counts": dict(counts), "rows": rows,
            "transient": [r["axes"] for r in rows if tuple(r["axes"]) not in active]}
