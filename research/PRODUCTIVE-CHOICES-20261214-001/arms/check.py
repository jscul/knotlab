"""Check unconditioned joint uses on the original physical roster."""

import argparse
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/COMPETING-RETURNS-20261213-001/review"))
from occurrence_control import Birth, MissingQuery


class Numbering:
    def __init__(self):
        self.next = 9

    def issue(self, a, b):
        row = Birth((a, b), tuple(range(self.next, self.next + 6)))
        self.next += 6
        return row


class Tape:
    def __init__(self, rows=()):
        self.rows = list(rows)

    def copy(self):
        return Tape(self.rows)

    def answers(self, rows):
        query = MissingQuery(self.rows)
        assert all(set(row.pair) <= query.live for row in rows)
        return [query.offered(row.pair) for row in rows]

    def pay(self, *rows):
        for row in rows:
            assert self.answers([row]) == [True], (len(self.rows), row)
            self.rows.append(row)
        return self

    def without(self, held):
        result = Tape()
        assert held in self.rows
        for row in self.rows:
            if row != held:
                result.pay(row)
        return result


def joint(tape, a, b, expected):
    assert tape.answers((a,b)) == [True, True]
    for first, second in ((a,b), (b,a)):
        assert tape.copy().pay(first).answers([second]) == [expected]


def stocks(n, numbers):
    tape = Tape()
    first = numbers.issue(1,2)
    tape.pay(first)
    full = [tuple(range(3,9)), first.output]
    triples = []
    while len(full) < n:
        a, b = full.pop(), full.pop()
        for x, y in zip(a[:3], b[:3]):
            row = numbers.issue(x,y)
            tape.pay(row)
            full.append(row.output)
        triples.extend((a[3:], b[3:]))
    return tape, full, triples


def guard(tape, numbers, parent, single):
    u = numbers.issue(*parent[:2])
    v = numbers.issue(*parent[2:4])
    shorten = numbers.issue(parent[4], single)
    tape.pay(u,v,shorten)
    return u.output, v.output, shorten


@dataclass
class Prepared:
    x: Birth
    y: Birth
    query: Birth
    residual: tuple
    private_target: tuple


def prepare(tape, numbers, group):
    t, k = numbers.issue(*group[:2]), numbers.issue(*group[2:4])
    tape.pay(t,k)
    receipts = []
    for a,b in zip(t.output[:3], k.output[:3]):
        row = numbers.issue(a,b)
        tape.pay(row)
        receipts.append(row.output)
    p = group[4:]
    return Prepared(numbers.issue(p[0],t.output[3]), numbers.issue(t.output[4],receipts[0][0]),
                    numbers.issue(p[1],k.output[3]), p, receipts[2])


def one_arm(pilot=False):
    numbers = Numbering()
    tape, full, _ = stocks(4, numbers)
    u,v,shorten = guard(tape,numbers,full[0],full[1][0])
    su = prepare(tape,numbers,u)
    return_v = numbers.issue(v[0],full[2][0])
    joint(tape,su.x,su.y,False)
    joint(tape,su.x,return_v,False)
    joint(tape,su.y,return_v,True)
    first, second = tape.copy().pay(su.x), tape.copy().pay(su.y)
    assert first.answers([return_v]) == [False]
    assert second.answers([return_v,su.query]) == [True,True]
    second.pay(return_v)
    assert second.answers([su.query]) == [False]
    assert tape.without(shorten).pay(su.x).answers([return_v]) == [True]
    out = {"last_preparation_birth":len(tape.rows), "X":su.x.pair, "Y":su.y.pair,
           "initial_V_to_spare":return_v.pair, "after_X_Y":[False,True],
           "witness_lost_by_actual_V_payment_after_Y":su.query.pair}
    if pilot:
        return out
    sv = prepare(tape,numbers,v)
    joint(tape,su.x,sv.x,False)
    joint(tape,su.query,sv.query,False)
    unshortened = tape.without(shorten)
    joint(unshortened,su.x,sv.x,True)
    claims = []
    for side,(won,lost,ans) in enumerate(((su,sv,[True,False]),(sv,su,[False,True]))):
        here = tape.copy().pay(won.x)
        assert here.answers([su.query,sv.query]) == ans
        assert here.answers([numbers.issue(won.residual[1],full[2][1]),
                             numbers.issue(lost.residual[1],full[2][1])]) == [False,False]
        private = numbers.issue(won.residual[1],won.private_target[1])
        assert here.answers([private]) == [True]
        here.copy().pay(private)
        here.pay(won.query)
        assert unshortened.copy().pay(won.x).answers([lost.query]) == [True]
        claims.append({"selected":side,"offered_reports":ans, "private_alternative":private.pair})
    out.update(two_sided=claims, readout_pairs=[su.query.pair,sv.query.pair])
    return out


def delivery_fixture(tape, num, arm_parents, anchor, triple, receivers):
    guarded = [guard(tape,num,q,anchor[i]) for i,q in enumerate(arm_parents)]
    decisions = [num.issue(g[0][0],triple[i]) for i,g in enumerate(guarded)]
    reports = [num.issue(g[1][0],receivers[i][0]) for i,g in enumerate(guarded)]
    return decisions,reports


def sender(tape, num, receivers):
    # Common receiver conversion. D^0 issues from receiver 1, D^1 from receiver 0.
    zero, one = receivers
    crosses = [num.issue(one[i],zero[i]) for i in (1,2)]
    ds = [num.issue(*r[4:6]) for r in (one,zero)]
    tape.pay(*crosses,*ds)
    return [d.output for d in ds]


def export_and_combine():
    num = Numbering()
    tape, full, triples = stocks(9,num)
    modules = []
    for i in (0,1):
        receivers = full[4+2*i:6+2*i]
        decisions,reports = delivery_fixture(tape,num,full[2*i:2*i+2],full[8][2*i:2*i+2],
                                             triples[i],receivers)
        modules.append((decisions,reports,receivers))
    for decisions,reports,_ in modules:
        joint(tape,*decisions,False)
        joint(tape,*reports,True)
    cases = []
    for choice in product(range(2),repeat=2):
        here = tape.copy()
        selected = [module[0][i] for module,i in zip(modules,choice)]
        joint(here,*selected,True)
        here.pay(*selected)
        delivered = tuple(1-i for i in choice)
        for (_,reports,_), bit in zip(modules,delivered):
            assert here.answers(reports) == [v == bit for v in (0,1)]
        real = [module[1][bit] for module,bit in zip(modules,delivered)]
        joint(here,*real,True)
        here.pay(*real)
        # Number the following operations identically on every branch.
        common = Numbering()
        common.next = 1000
        d = [sender(here,common,m[2]) for m in modules]
        tests = [common.issue(d[0][a][0],d[1][b][0]) for a,b in product(range(2),repeat=2)]
        offers = here.answers(tests)
        assert offers == [bits==delivered for bits in product(range(2),repeat=2)]
        here.pay(tests[offers.index(True)])
        cases.append({"choices":choice,"delivered":delivered,"four_orders_00_01_10_11":offers,
                      "paid_result":tests[offers.index(True)].pair})
    return cases


def named_conjunction():
    num = Numbering()
    tape, full, _ = stocks(4,num)
    sides = []
    for i in range(2):
        u,v,_ = guard(tape,num,full[i],full[2][i])
        sides.append((prepare(tape,num,u),v))
    pair = num.issue(sides[0][1][0],sides[1][1][0])
    assert tape.answers([pair]) == [True]
    selected_knots = []
    preset_old = set()
    for i,(_,v) in enumerate(sides):
        parent = next(row for row in tape.rows if row.output==full[i])
        child = next(row for row in tape.rows if row.output==v)
        parent_names, child_names = set(parent.pair+parent.output), set(child.pair+child.output)
        assert len(parent_names & child_names) == 2 and child_names & parent_names == set(child.pair)
        selected_knots.append(parent_names | child_names)
        preset_old.update(parent.pair)
    assert selected_knots[0].isdisjoint(selected_knots[1]) and len(preset_old)==4
    def accepts(count):
        return count % 2 or count in (0,8)
    available = sum(any(accepts(sum(row[:6])+q) and accepts(sum(row[6:])+q)
                        for q in (0,1,2)) for row in product(range(2),repeat=12))
    assert available == 2176
    states = []
    for selected in product(range(2), repeat=2):
        here = tape.copy()
        chosen = [(test.x,test.y)[index] for (test,_),index in zip(sides,selected)]
        joint(here,*chosen,True)
        here.pay(*chosen)
        answer = here.answers([pair])[0]
        assert answer == (selected == (1,1))
        if answer:
            watches = [sides[i][0].query for i in range(2)]
            assert here.answers(watches) == [True,True]
            here.pay(pair)
            assert here.answers(watches) == [False,False]
        else:
            for i, value in enumerate(selected):
                if value == 0:
                    restore = here.without(chosen[i]).answers([pair])[0]
                    assert restore == (selected[1-i] == 1)
        states.append(answer)
    return {"choices_in_order":["XX","XY","YX","YY"], "same_pair":pair.pair,
            "offers":states, "two_watches_lost_at_paid_YY":[s[0].query.pair for s in sides],
            "joint_allowed_words_on_two_selected_local_readings":available**2}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = {"one_guard":one_arm(args.pilot)}
    if not args.pilot:
        result["asymmetric_conjunction"] = named_conjunction()
        result["two_exported_inputs"] = export_and_combine()
    print(json.dumps(result,indent=2))
