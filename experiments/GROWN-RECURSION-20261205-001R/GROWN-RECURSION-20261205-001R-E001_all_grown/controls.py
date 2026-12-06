"""Full signed and matched controls on literal joint returns. No offer generation."""

from contextlib import ExitStack
from functools import cache
from pathlib import Path
from types import SimpleNamespace
import sys

from census import board, flip, need, pins, source_route, stamp


@cache
def inherited():
    root = Path(__file__).resolve().parents[3]
    name = "GROWN-RECURSION-20261205-001J"
    path = root / "experiments" / name / f"{name}-E001_unselected"
    sys.path.insert(0,str(path))
    import receiving
    return receiving


def models(stage, axes, word):
    result = {}
    with board(stage) as sat:
        while sat.solve(assumptions=pins(axes,word)):
            state = sat.get_model()
            full = sum(1 << (v-1) for v in state if v > 0)
            u = full & ((1 << 27)-1)
            need(all(len({(full>>v)&1 for v in k}) == 2 for k in stage) and u not in result,
                 "Bad full-state or projected-original witness")
            result[u] = full
            sat.add_clause([-v for v in state[:27]])
    return result


def flipped(word, slot):
    return word[:slot]+flip(word[slot])+word[slot+1:]


def mate(sat, u, axes, word):
    units = [(v+1) if (u>>v)&1 else -v-1 for v in range(27)] + pins(axes,word)
    if not sat.solve(assumptions=units):
        return None
    return sum(1 << (v-1) for v in sat.get_model() if v > 0)


def export(states):
    return {hex(k):hex(v) for k,v in sorted(states.items())}


def paid_through(origin, events):
    prior = inherited()
    stage = tuple(map(tuple,origin["stage"]))
    arms = prior.engine._arms(origin["paid"])
    cuts = {k:tuple(v) for k,v in origin["cuts"].items()}
    book = prior.sat.gate_book()
    initial = {role:book.check(arm.stage) for role,arm in arms.items()}
    need(set(arms)==set(cuts)==set(origin["primary_paid"]) and all(v["passes"] for v in initial.values()),
         "Missing or unlawful registered source comparison")
    prior.sat.verify_maps(stage,cuts,arms,1+max(map(max,stage)))
    viewer = SimpleNamespace(stage=stage,age=origin["birth"],arms=arms,cuts=cuts,book=book,initial=initial)
    ledger = []
    for event in events:
        age, knot, payer = event.get("absolute_birth",event["birth"]), tuple(event["knot"]), tuple(event["held_pair"])
        need(age == viewer.age+1, "Paid replay skipped a physical write")
        issued = prior.engine.Reader._pay(viewer, age, knot, payer)
        viewer.stage += (knot,)
        viewer.age = age
        need(issued["physical"]["passes"] and stamp(viewer.stage)==event["stage_sha256"],"Actual replay changed")
        ledger.append({"birth":age,"payer":payer,"roles":issued})
    failures = {r:a.first_failure for r,a in viewer.arms.items() if a.first_failure is not None}
    if not failures:
        prior.sat.verify_maps(viewer.stage,viewer.cuts,viewer.arms,1+max(map(max,viewer.stage)))
    return viewer,ledger,failures


def check(origin, events, before, after, row):
    prior = inherited()
    cfg, axes, words = origin["configuration"], tuple(row["axes"]), row["words"]
    g, holders = cfg["g"],row["post_R_older_written_holders"]
    orientations = row["common_exclusive_R_word_for_first_target_sign"]
    width = max(map(max,after))+1
    viewer,ledger,failures = paid_through(origin,events)
    need(viewer.stage==after, "Paid and literal stage disagree")
    clauses = {r:tuple(k for i,k in enumerate(after) if i not in viewer.cuts[r]) for r in prior.RESTORING}
    records, rosters = {}, {}
    with ExitStack() as stack:
        physical = stack.enter_context(board(after))
        for role, stage in clauses.items():
            old_field = prior.RESTORING[role]
            s = stack.enter_context(board(stage))
            records[role] = source_route(s,axes,words,cfg[old_field],cfg[old_field+"_words"])
            rosters[role] = {w:models(stage,axes,w) for w in words}
        need(all(set(rosters["fresh_null"][w]) == set(rosters["bare_R"][w]) for w in words),
             "Bare and subject-matched neutral source give different real inputs")
        good_sign = [a for a in orientations if all(cfg["alignment"][a][prior.RESTORING[r]] in v["exclusive_positive_orientations"]
                                                     for r,v in records.items())]
        pre = {w:models(before,axes,w) for w in words}
        cases = []
        for h in holders:
            signed = {}
            for w in words:
                siblings = {u:mate(physical,u,axes,flipped(w,axes.index(h))) for u in pre[w]}
                siblings = {u:v for u,v in siblings.items() if v is not None}
                immediate = rosters["bare_R"][w]
                mates = {} if g not in axes else {u:mate(physical,u,axes,flipped(w,axes.index(g))) for u in immediate}
                mates = {u:v for u,v in mates.items() if v is not None}
                evidence = {"all_pre_with_opposite_h": bool(pre[w]) and set(pre[w])==set(siblings),
                            "pre":export(pre[w]),"opposite_h":export(siblings),
                            "same_original_h_retained_opposite_source_holder":export(mates)}
                if not failures:
                    def paid_models(role, states):
                        return {hex(u):prior.past.previous.paid_lift(viewer.arms[role],v,width) for u,v in states.items()}
                    evidence["paid_restorations"] = {role:paid_models(role,val[w]) for role,val in rosters.items()}
                    evidence["paid_siblings"] = {r:paid_models(r,siblings) for r in ("physical","intact","fresh_true")}
                    evidence["matched_mates"] = {"fresh_true":paid_models("fresh_true",mates),
                                                  "fresh_null":paid_models("fresh_null",{u:immediate[u] for u in mates})}
                signed[w] = evidence
            passed = bool(good_sign and g in axes and not failures and all(
                v["all_pre_with_opposite_h"] and v["same_original_h_retained_opposite_source_holder"] for v in signed.values()))
            cases.append({"holder":h,"passes":passed,"signs":signed})
        return {"passes":any(v["passes"] for v in cases),"source_holder":g,"role_reversal_defined":g in axes,
                "all_signed_orientations":good_sign,"raw_routes":records,"signed_originals_in_cuts":
                {r:{w:export(val[w]) for w in words} for r,val in rosters.items()},
                "source_gate_initial":viewer.initial,"paid_chronology":ledger,"paid_failures":failures,"holders":cases}
