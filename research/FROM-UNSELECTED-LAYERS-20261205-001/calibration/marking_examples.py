"""Compare prospective marking rules on the closed birth-51, 99, and 114 histories."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
OLD = "DIRECT-DEEP-REUSE-20261205-001"
PAIRED = "PAIRED-SOURCE-GROWTH-20261205-001"
REQUESTED = "REQUEST-AND-FURTHER-USE-20261205-001"
FREE = "FREE-TWO-GENERATION-20261205-001"
# These revisions are the published replay archives of the four studies.
OLD_STOP = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
OLD_PAIRED = "1892d54410f291b4dda81eb3b2bc5326ce3a0267"
PAIRED_STOP = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
PAIRED_DONOR = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
REQUESTED_STOP = "26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6"
FREE_STOP = "893320812319eeeca43a27f781730c11c1330d80"


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def archive(refs, revision, path):
    raw = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    refs[path] = {"revision": revision, "sha256": sha256(raw).hexdigest()}
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def family(scope, slug):
    return f"artifacts/{scope}/{scope}-E001_{slug}"


def accepted(events, stop):
    """Read accepted births starting at zero, including any supplied parent prefix."""
    known = set(range(27))
    rows = []
    for age, event in enumerate(events[:stop], 1):
        knot, payer = tuple(event["knot"]), tuple(event["held_pair"])
        need(event.get("absolute_birth", event["birth"]) == age and event["verdict"] == "accepted"
             and len(knot) == 3 and len(set(knot)) == 3 and set(payer) <= known, "Malformed accepted history")
        introduced = set(knot) - known
        fresh = len(known) if introduced else None
        need(introduced == ({len(known)} if fresh is not None else set())
             and bool(introduced) == (event["gate_reason"] == "fresh"), "A marking would use the wrong introduction")
        rows.append({"birth": age, "knot": knot, "payer": payer, "new_name": fresh})
        known.update(introduced)
    need(len(rows) == stop, "The accepted history ends before the declared comparison")
    return rows


def births_of(rows):
    return {r["new_name"]:r["birth"] for r in rows if r["new_name"] is not None}


def markings(rows, marked_after, read_after, hit_holder):
    birth_of = births_of(rows)
    marks = [r for r in rows if r["birth"] > marked_after and r["new_name"] is not None]
    first = marks[0]
    one = first["new_name"]
    all_names = {r["new_name"] for r in marks}
    summary = {"mark_after": marked_after, "read_after": read_after, "first_mark": first}
    if hit_holder is not None:
        summary["holder_of_archived_win"] = {"name": hit_holder, "introduced": birth_of[hit_holder]}
    for rule, holders in (("all_marks", all_names), ("first_only", {one})):
        time = 0
        direct = []
        for row in rows[read_after:]:
            age = row["birth"]
            earlier = {h for h in holders if birth_of[h] < age}
            time += len(earlier)
            direct.extend((age, h) for h in sorted(earlier.intersection(row["knot"])))
        summary[rule] = {"marked_holders": len(holders), "direct_four_slot_panels": 4*len(direct),
                         "four_slot_panels_if_also_reading_indirect": 4*time,
                         "first_direct_attempt": list(direct[0]) if direct else None,
                         "win_holder_eligible": hit_holder in holders if hit_holder is not None else None}
        if rule == "first_only":
            summary[rule]["direct_attempt_births"] = [age for age,_ in direct]
    return summary


def original_shapes(rows, data, end):
    born = births_of(rows)
    shapes = []
    for panel in data["readings"]:
        if panel["birth"] > end:
            break
        for loss in panel["losses"]:
            if loss["offer_contains_holder"] and loss["exact_16_to_14"]:
                h = loss["holder"]
                need(h in rows[loss["birth"]-1]["knot"] and born[h] < loss["birth"], "An exact reading changes its direct role")
                shapes.append({"birth": loss["birth"], "holder": h, "holder_birth": born[h], "slot": loss["replaced_slot"],
                               "axes": loss["axes"], "lost": loss["lost_by_bin"],
                               "full_survival": loss["every_supporting_original_survives"],
                               "D_restores": "omit_lower" in loss["restoring_cuts"]})
    return sorted(shapes,key=lambda row: (row["birth"],row["holder"],row["slot"],row["lost"][0]))


def first_local(shapes):
    return {"shape": next(iter(shapes),None), "shape_and_full_survival": next((r for r in shapes if r["full_survival"]),None)}


def old_example(refs):
    base = family(OLD, "direct")
    physical = archive(refs,OLD_STOP,f"{base}/later/group-6.json")
    readings = archive(refs,OLD_STOP,f"{base}/later-readings/group-6.json.gz")
    qualifying = archive(refs,OLD_PAIRED,f"research/{OLD}/independent_payments/paired_source_replay.json.gz")
    rows = accepted(physical["accepted_events"],99)
    shapes = original_shapes(rows,readings,99)
    need([r["birth"] for r in shapes] == [35,43,44,66,97,99], "The old direct shape census changed")
    j_uses = {(r["birth"],tuple(r["axes"])):r for r in readings["J"]["uses"] if r["birth"] <= 99}
    for shape in shapes[:-1]:
        j = j_uses[shape["birth"],tuple(shape["axes"])]
        fail = []
        if not shape["full_survival"]:
            fail.append("incomplete original survival")
        if not shape["D_restores"]:
            fail.append("D misses the signed pair")
        if not j["J_restores_both"]:
            fail.append("J does not restore both signs")
        elif not j["J_Q_exclusive"]:
            fail.append("J restoration bypasses Q")
        need(fail,"An earlier shape might satisfy the stronger test")
        shape["ancestry_obstructions"] = fail
    win = shapes[-1]
    need(win["holder"] == 45 and win["holder_birth"] == 62 and win["axes"] == qualifying["target"]
         and win["full_survival"] and all(qualifying["actual_pair_held_and_used"].values()), "The paired birth-99 win differs")
    restoring = {arm for arm,item in qualifying["endpoint"].items() if set(win["lost"]) <= item["after"]["target"]["raw"].keys()}
    need(restoring == {"omit_M_K","omit_D","omit_J"}
         and all(not (set(win["lost"]) & item["after"]["target"]["raw_Q_reimposed"].keys()) for item in qualifying["endpoint"].values()),
         "The paired birth-99 signed ancestries differ")
    comparisons = {}
    for start in (18,22):
        cases = markings(rows,start,22,45)
        first = cases["first_mark"]["new_name"]
        cases["all_marks"]["first_local"] = first_local([r for r in shapes if r["holder_birth"] > start])
        cases["first_only"]["first_local"] = first_local([r for r in shapes if r["holder"] == first])
        comparisons[str(start)] = cases
    return physical["accepted_events"][:99], rows, {"direct_shape_census": shapes,"unfiltered_first_local":first_local(shapes),
                                                   "first_full_paid_ancestral_shape":win,"marking":comparisons}


def clauses(stage):
    return [p for k in stage for p in (tuple(x+1 for x in k), tuple(-x-1 for x in k))]


def signed(axes, word):
    return [n+1 if v == "1" else -n-1 for n,v in zip(axes,word,strict=True)]


ALL4 = {f"{word:04b}" for word in range(16)}


def table(solver, axes):
    return {w for w in ALL4 if solver.solve(assumptions=signed(axes,w))}


def exact_survival(before,after,axes):
    result, sets = {}, []
    for lost,sibling in (("0000","0001"),("1111","1110")):
        supporting, surviving = set(),set()
        with Minisat22(bootstrap_with=clauses(before)) as pre, Minisat22(bootstrap_with=clauses(after)) as post:
            while pre.solve(assumptions=signed(axes,lost)):
                original = [x for x in pre.get_model() if abs(x) <= 27]
                need(len(original) == 27, "The original input is incomplete")
                word = sum(1 << (x-1) for x in original if x > 0)
                need(word not in supporting, "The same original input was counted twice")
                supporting.add(word)
                if post.solve(assumptions=original+signed(axes,sibling)):
                    surviving.add(word)
                pre.add_clause([-x for x in original])
        sets.append((supporting,surviving))
        result[lost] = {"before":len(supporting),"same_input_sibling":len(surviving),
                        "support_sha256":sha256(json.dumps(sorted(supporting),separators=(",", ":")).encode()).hexdigest(),
                        "survivor_sha256":sha256(json.dumps(sorted(surviving),separators=(",", ":")).encode()).hexdigest()}
    full = (1 << 27)-1
    need(all({full^u for u in a} == b for a,b in zip(*sets,strict=True)),"The exact support differs across complementary signs")
    return result


def paired_example(refs):
    root = family(PAIRED,"free")
    physical = archive(refs,PAIRED_STOP,f"{root}/later/group-1.json")
    donor = archive(refs,PAIRED_DONOR,f"{root}/donors/group-1.json")["base"]
    readings = archive(refs,PAIRED_STOP,f"{root}/later-readings/group-1.json.gz")
    paid = archive(refs,REQUESTED_STOP,f"research/{REQUESTED}/request/receipt.json.gz")
    rows = accepted(physical["accepted_events"],51)
    begun = births_of(rows)
    between = [(i,h) for i in range(23,31) for h in rows[i-1]["knot"] if 22 < begun.get(h,0) < i]
    need(between == [(25,32)], "Pre-K marking has another earlier eligible attempt")
    q = (0,3,8,15)
    before, after = donor + physical["births"][:24], donor + physical["births"][:25]
    with Minisat22(bootstrap_with=clauses(before)) as pre, Minisat22(bootstrap_with=clauses(after)) as post:
        local = []
        for slot in range(4):
            axes = q[:slot]+(32,)+q[slot+1:]
            old, new = table(pre,axes),table(post,axes)
            need(old == ALL4, "A proposed early exact shape already lacks a word")
            if len(new) == 14:
                local.append((slot,axes,sorted(old-new)))
    need(local == [(3,(0,3,8,32),["0000","1111"])],"Wrong early reading")
    slot, axes, lost = local[0]
    support = exact_survival(before,after,axes)
    need(all(r["before"] == 684 and r["same_input_sibling"] == 440 for r in support.values()),"Wrong pre-K fixed-input support")
    early = {"birth":25,"holder":32,"holder_birth":24,"slot":slot,"axes":axes,"lost":lost,
             "original_support":support,"full_survival":False,"knot":rows[24]["knot"]}
    wins = original_shapes(rows,readings,51)
    need(len(wins) == 1 and wins[0]["birth"] == 51 and wins[0]["holder"] == 32 and wins[0]["full_survival"]
         and paid["status"] == "matched_paid_at_51" and paid["paid_passes"] and paid["all_controls_augmented"]["passes"]
         and paid["registered_raw_result"]["axes"] == wins[0]["axes"],"Wrong physical candidate or B375 paid counterpart")
    m_mark,k_mark = markings(rows,22,30,32),markings(rows,30,30,32)
    return {"first_local_when_marking_from_M_and_allowing_pre_K_reading":first_local([early,*wins]),
            "first_local_in_the_registered_post_K_reading_window":first_local(wins),
            "first_fully_qualified_with_B375_paid_replay":wins[0],"marking_from_M":m_mark,"marking_from_K":k_mark}


def free_examples(refs, old_events, old_rows):
    root = family(FREE,"free")
    groups = []
    for group, stop in ((0,195),(1,114)):
        upper = archive(refs,FREE_STOP,f"{root}/physical/group-{group}.json")
        given = archive(refs,FREE_STOP,f"{root}/readings/group-{group}.json.gz")
        need(upper["terminal_absolute_birth"] == given["end"] == stop and upper["birth_offset"] == 99,"Wrong opened future")
        physical = accepted(old_events+upper["accepted_events"][:stop-99],stop)
        need(physical[:99] == old_rows and upper["origin"]["stage_sha256"] == old_events[-1]["stage_sha256"],
             "The future comes from a different marked source")
        mark = markings(physical,99,99,60 if group == 1 else None)
        first = mark["first_mark"]["new_name"]
        exact = [{key:r[key] for key in ("birth","holder","holder_birth","slot","axes","words","all_survive",
                                        "local_paid","ancestral_paid","primary")} for r in given["losses"] if r["holder_born_after_mark"]]
        need(len(exact) == given["by_holder_birth"]["post_mark"]["exact"] and all(r["all_survive"] for r in exact)
             and mark["all_marks"]["direct_four_slot_panels"] == given["by_holder_birth"]["post_mark"]["panels"],"The direct exposure changed")
        first_exact = [r for r in exact if r["holder"] == first]
        groups.append({"group":group,"end":stop,"marking":mark,"exact_postmark_shapes":exact,
                       "first_only_exact":first_exact})
    need([(g["marking"]["all_marks"]["direct_four_slot_panels"],g["marking"]["first_only"]["direct_four_slot_panels"]) for g in groups]
         == [(244,4),(12,8)] and [(r["birth"],r["holder"],r["local_paid"],r["ancestral_paid"],r["primary"])
                                for g in groups for r in g["first_only_exact"]] == [(107,58,True,False,False)],"Wrong first-holder exposure or outcome")
    ordered = [r for g in groups for r in sorted(g["exact_postmark_shapes"], key=lambda x:(x["birth"],x["holder"],x["slot"],x["words"][0]))]
    win, = [r for r in ordered if r["primary"]]
    need((win["birth"],win["holder"],win["holder_birth"]) == (114,60,104),"Wrong primary on the opened continuation")
    return {"started_from_R":99,"first_shape_with_full_survival_in_group_order":ordered[0],"first_full_paid_ancestral":win,
            "first_paid_local_only":next(r for r in ordered if r["local_paid"] and not r["ancestral_paid"]),
            "direct_panels_all_marks":256,"direct_panels_first_only":12,"futures":groups}


def run():
    refs = {}
    old_events, timeline, old = old_example(refs)
    return {"inputs":refs,"B373_birth99":old,"B374_B375_birth51":paired_example(refs),"B379_birth114":free_examples(refs,old_events,timeline),
            "exposure_scope":"Accepted-prefix filters applied to the same historical physical histories. Four slots per previously marked holder. The direct counts condition on occurrence in the written knot."}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    opts = cli.parse_args()
    data = (json.dumps(run(),indent=2,sort_keys=True)+"\n").encode("ascii")
    if opts.write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            need(path.read_bytes() == data,"The saved marking calibration differs")
        else:
            with path.open("xb") as f:
                f.write(data)
    print(f"Marking calibration replay SHA-256 {sha256(data).hexdigest()}")
