"""Raw named controls for the alternate paid marks on the three preparations."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path,label):
    spec = spec_from_file_location(label,path)
    out = module_from_spec(spec)
    spec.loader.exec_module(out)
    return out


D = load(HERE/"discover.py","reached_catalogue_for_alternate_marks")
C = D.C


def suffix_rows(record):
    return tuple(C.R.step(f"family {i}",r["paid"],r["issued"][0])
                 for i,r in enumerate(record["correspondence"],1))


def actual_factor(root,suffix):
    parts = root.children
    for row in suffix:
        before = next(p for p in parts if set(row.pair) <= p.names)
        children, losses = D.step_factors(before,row)
        parts = tuple(p for p in parts if p is not before)+children
    return before,children,losses


def physical(base,suffix,pre,children,causes,unavailable_control):
    full = base+suffix
    actual = C.CHECK.raw_tape(full)
    assert actual[1] is None
    actual_state,_ = C.ADV.BASE.turn(C.R.POLICY.seed(),full,())
    assert len(actual_state)==len(full)+1
    shape_before = C.Reading(pre.names,*C.ADV.BASE.FAN.local_factor(actual_state[-2],pre.names))
    assert C.same_relation(shape_before,pre,{n:n for n in pre.names})
    inside = C.joined(children)
    shape_after = C.Reading(inside.names,*C.ADV.BASE.FAN.local_factor(actual_state[-1],inside.names))
    assert C.same_relation(shape_after,inside,{n:n for n in inside.names})
    output = []
    for source,claimed_count,watch in causes:
        role = "f" if source==0 else suffix[source-1].role
        alternate = C.CHECK.raw_tape(full,(role,))
        assert alternate[1] is None
        x = C.CHECK.raw_comparison(actual,len(full),watch)["watch_before_after"]
        y = C.CHECK.raw_comparison(alternate,len(full),watch)["watch_before_after"]
        assert x == ["written","refused"] and y == ["written","written"]
        output.append({"withheld_family_service":source,"watch":watch,"actual":x,"withheld":y,
                       "reported_total_restored":claimed_count})
    negative = None
    if unavailable_control:
        _,negative = C.CHECK.raw_tape(full,(suffix[0].role,))
        assert negative and negative["status"]=="unavailable"
    return output,negative


def run(limit):
    base,book = C.seed()
    root = book.entries[0]
    ledger = json.loads((HERE/"reachable.json").read_text())
    experiment = json.loads((HERE.parent/"ranks/remaining.json").read_text())
    repeat = load(HERE.parent/"repeat/tape.py","g24_for_alternate_marks")
    full_g24,_ = repeat.source("G24")
    assert [C.serial(r) for r in full_g24.rows[:35]] == [C.serial(r) for r in base]
    g24 = tuple(full_g24.rows[35:])
    controls = {kind:suffix_rows(ledger["candidates"][kind]) for kind in (124,125)}
    controls[126] = g24
    earlier = {}
    for record in ledger["candidates"]:
        width = len(record["prepayment_names"])
        if width not in (22,24):
            continue
        tail = suffix_rows(record)
        pre,children,old = actual_factor(root,tail)
        assert pre.count==record["prepayment_missing_count"] and old
        earlier.setdefault(width,[]).append((record["type"],pre,tail[-1].pair))
    original126,children,lost = actual_factor(root,g24)
    assert lost and len(original126.names)==24
    assert all(C.matching(original126,g24[-1].pair,older,pair) is None for _,older,pair in earlier[24])
    earlier[24].append((126,original126,g24[-1].pair))

    results = {}
    negative_cuts = set()
    for item in experiment["new"][:limit]:
        info = item["record"]
        number = info["type"]
        related = [c["mark"] for c in experiment["cuts"] if any(
            a["kind"]==number and a["pair"]==info["paid"] for a in c["cases"])]
        parent, = related
        unchanged = controls[parent]
        tail = suffix_rows(info)
        assert [C.serial(r) for r in tail[:-1]] == [C.serial(r) for r in unchanged[:-1]]
        assert tail[-1].output == unchanged[-1].output and set(tail[-1].pair) != set(unchanged[-1].pair)
        pre,children,losses = actual_factor(root,tail)
        assert sorted(pre.names)==info["prepayment_names"] and pre.count==info["prepayment_missing_count"]
        assert sorted((sorted(p.names) for p in children),key=lambda g:(len(g),g))==info["resulting_parts"]
        assert all(tuple(watch) in losses for _,_,watch in info["replacing_witnesses"])
        width = len(pre.names)
        assert all(C.matching(pre,tail[-1].pair,old,pair) is None for _,old,pair in earlier[width])
        earlier[width].append((number,pre,tail[-1].pair))
        checked,negative = physical(base,tail,pre,children,info["replacing_witnesses"],parent not in negative_cuts)
        negative_cuts.add(parent)
        results[number] = {"original_mark":parent,"paid_pair":tail[-1].pair,"absolute_birth":35+len(tail),
                           "missing_words_before":pre.count,"resulting_sizes":D.factor_sizes(children),
                           "physical_loss_pairs":len(losses),"checked_watches":checked,
                           "omit_redemption_control":negative}
    if limit >= len(experiment["new"]):
        retained = controls[125]
        cut = next(p for p in experiment["cuts"] if p["mark"] == 125)
        same_kind = next(row for row in cut["cases"] if row["kind"] == 125
                         and set(row["pair"]) != set(retained[-1].pair))
        changed = C.R.step(retained[-1].role,same_kind["pair"],retained[-1].output[0])
        tail = retained[:-1]+(changed,)
        pre,children,losses = actual_factor(root,tail)
        match = C.matching(pre,changed.pair,pre,retained[-1].pair)
        assert match is not None and losses
        checked,_ = physical(base,tail,pre,children,same_kind["restored"],False)
        results["same_kind_control"] = {"original_mark":125,"paid_pair":changed.pair,
                                        "full_name_match":match,"checked_watches":checked}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit",type=int,default=6)
    options = parser.parse_args()
    print(json.dumps(run(options.limit),indent=2))
