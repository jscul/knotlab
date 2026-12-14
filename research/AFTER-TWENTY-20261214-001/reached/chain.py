"""A matched 20 to 22 to 24 continuation, with and without the earlier receipt."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("reached_release_for_chain", HERE/"releases.py")
L = module_from_spec(SPEC)
SPEC.loader.exec_module(L)
D,C = L.D,L.C


def actual_update(parts,row):
    acting = next(p for p in parts if set(row.pair) <= p.names)
    children, loss = D.step_factors(acting,row)
    return acting, children, loss, tuple(p for p in parts if p is not acting)+children


def read_actual(root,record):
    parts = root.children
    rows = tuple(C.R.step(f"family {slot}",info["paid"],info["issued"][0])
                 for slot,info in enumerate(record["correspondence"],1))
    for row in rows:
        acting, children, loss, parts = actual_update(parts,row)
    assert loss and list(row.pair) == record["paid"]
    assert sorted(acting.names) == record["prepayment_names"]
    assert acting.count == record["prepayment_missing_count"]
    return C.Candidate(record["type"], acting, row, children, rows, record["replacing_witnesses"])


def from_prepared_ten(pay,recipe):
    exterior, first = recipe["prepared_ten"]
    second = pay(exterior[:2])
    third = pay(exterior[2:])
    private = pay(first[:2])
    left = pay(first[2:4])
    right = pay(first[4:])
    i = pay(private[:2])
    j = pay(private[2:4])
    n = pay((i[0],j[0]))
    pay((private[4],n[1]))
    pay((left[0],right[0]))
    return (second[1],third[1])


def recipe(entry,first_name,pilot):
    rows,pay = L.writer(entry.tail,first_name)
    q = min((tuple(sorted(p.names)) for p in entry.children if len(p.names)==6))
    at_22 = L.make_twenty_two(pay,q)
    marked22 = rows[-1]
    if pilot:
        return tuple(rows), ((marked22,at_22["watch"]),), None
    watch24 = from_prepared_ten(pay,at_22)
    marked24 = rows[-1]
    retired = C.R.step("retire earlier receipt",entry.paid.output[:2],marked24.output[-1]+1)
    return tuple(rows), ((marked22,at_22["watch"]),(marked24,watch24)), retired


def summary(source,tape,marks,hold):
    parts = source.children
    weight = Fraction(1)
    steps = {}
    for row in tape[len(source.tail):]:
        total = sum(len(p.names) for p in parts)
        before_parts = D.factor_sizes(parts)
        acting,children,loss,next_parts = actual_update(parts,row)
        weight *= Fraction(2,total*(len(acting.names)-1))
        if row.role in marks:
            watch, reference = marks[row.role]
            assert tuple(sorted(watch)) in loss
            mapping = C.matching(acting,row.pair,reference.acting,reference.paid.pair)
            assert mapping is not None
            steps[row.role] = {"type":reference.number,"watch":watch,"acting":sorted(acting.names),
                               "x_before":before_parts,"y_after":D.factor_sizes(next_parts),
                               "resulting_parts":[sorted(p.names) for p in children],
                               "paid":C.serial(row),"actual_lost_meetings":len(loss),"full_name_match":mapping,
                               "named_probability_since_20":weight}
        if row == hold:
            assert not loss
        parts = next_parts
    return steps,parts


def physical(base,rows,marked,labels):
    full = base+rows
    actual = C.CHECK.raw_tape(full)
    assert actual[1] is None
    slots = {row.role:i for i,row in enumerate(full,1)}
    answer = {}
    for remove in labels:
        alternate = C.CHECK.raw_tape(full,(remove,))
        for target,watch in marked:
            slot = slots[target.role]
            if slots[remove] >= slot:
                continue
            given = C.CHECK.raw_comparison(actual,slot,watch)
            assert given["watch_before_after"] == ["written","refused"]
            omitted = C.CHECK.raw_comparison(alternate,slot,watch)
            answer.setdefault(target.role,{})[remove] = omitted
    return answer


def further(base,tape,targets,parts):
    previous, newest = (row for row,_ in targets)
    watch = targets[-1][1]
    # The old and new receipts are still intact and belong to different parts.
    old_part = next(p for p in parts if set(previous.output) <= p.names)
    new_part = next(p for p in parts if set(newest.output) <= p.names)
    assert old_part is not new_part
    total = sum(len(p.names) for p in parts)
    fresh_leaf = next(p for p in parts if len(p.names)==6 and p not in (old_part,new_part))
    purpose = {"keep both receipts": tuple(sorted(fresh_leaf.names))[:2],
               "test fifteen equivalent doubles": newest.output[:2]}
    result = {}
    for label,pair in purpose.items():
        payment = C.R.step(label,pair,max(n for row in tape for n in row.output)+1)
        acting,children,loss,_ = actual_update(parts,payment)
        full = base+tape+(payment,)
        actual = C.CHECK.raw_tape(full)
        missing = C.CHECK.raw_tape(full,(previous.role,))
        assert actual[1] is None and missing[1] is None
        record = {"paid":C.serial(payment),"acting_width":len(acting.names),
                  "new_sizes":D.factor_sizes(children),"lost_survivor_meetings":len(loss),
                  "old_receipt_part":sorted(old_part.names),"new_receipt_part":sorted(new_part.names),
                  "watch_after_omitting_22":C.CHECK.MissingQuery(missing[0][-1]).offered(watch)}
        if label.startswith("test"):
            assert all(C.READER.exchangeable(acting.diagram,acting.missing,newest.output[0],n)
                       for n in newest.output[1:])
            record["pairs"] = 15
            record["total_probability"] = Fraction(30,total*(len(acting.names)-1))
        result[label] = record
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    options = parser.parse_args()
    base,book = C.seed()
    root = book.entries[0]
    first_name = base[-1].output[-1]+1
    ledger = json.loads((HERE/"reachable.json").read_text())
    known = {len(info["prepayment_names"]): read_actual(root,info)
             for info in ledger["candidates"] if str(info["type"]) in ledger["raw_witness_controls"]}
    source = known[20]
    rows, targets, retirement = recipe(source,first_name,options.pilot)
    marks = {row.role:(watch,known[22 if i==0 else 24]) for i,(row,watch) in enumerate(targets)}
    steps,_ = summary(source,rows,marks,None)
    labels = (source.paid.role,)
    if not options.pilot:
        labels += (targets[0][0].role,)
    controls = physical(base,rows,targets,labels)
    assert controls[targets[0][0].role][source.paid.role]["watch_before_after"] == ["written","written"]
    out = {"20_issuance": source.paid.role, "unretired_rows":[C.serial(r) for r in rows],
           "unretired_steps":steps,"unretired_omissions":controls}
    if not options.pilot:
        marked22,marked24 = (row for row,_ in targets)
        assert controls[marked24.role][marked22.role]["watch_before_after"] == ["written","written"]
        index = rows.index(marked22)+1
        other = rows[:index]+(retirement,)+rows[index:]
        alternate_steps, other_parts = summary(source,other,marks,retirement)
        alternate = physical(base,other,targets,labels)
        assert alternate[marked24.role][marked22.role]["watch_before_after"] == ["written","written"]
        assert alternate[marked24.role][source.paid.role]["blocked"]["status"] == "unavailable"
        out.update(retirement=C.serial(retirement),retirement_after=marked22.role,
                   retired_steps=alternate_steps,retired_omissions=alternate,
                   one_more_service=further(base,other,targets,other_parts))
    print(json.dumps(out,indent=2,default=str))


if __name__ == "__main__":
    main()
