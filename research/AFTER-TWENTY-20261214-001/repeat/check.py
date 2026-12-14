"""Exact checks of named returns and whole-family finite-rank bounds."""

import argparse
from fractions import Fraction as F
from math import comb, prod
import json

from tape import C, FRESH, RAW, REFERENCE, RESERVE, candidate, form, fourteen, guarded, load, mark, source, two_copies, two_direct


KINDS = ("G20", "J20", "P20", "guard20", "advance22", "G24", "guardCross20")


def verify_types(tape, opening, targets):
    _, catalogue = C.seed()
    factors = catalogue.entries[0].children
    reference = None
    for row in tape.rows[35:]:
        prior = next(p for p in factors if set(row.pair) <= p.names)
        if row.role == opening:
            reference = prior, row.pair
        if row.role in targets:
            assert C.matching(prior,row.pair,*reference) is not None, row.role
        children = C.split(prior.advance(row))
        factors = tuple(p for p in factors if p is not prior) + children


def physical(fast_first):
    tape, copies = two_copies(fast_first)
    verify_types(tape,"G20",copies)
    _, (core, _) = source("G20")
    first_double = next(r.output for r in tape.rows if r.role == "p I")
    second_double = next(r.output for r in tape.rows if r.role == "p J")
    slow_first = next(r.output for r in tape.rows if r.role == "slow p I")
    slow_second = next(r.output for r in tape.rows if r.role == "slow p J")
    targets = {
        "p": (first_double[1], second_double[1]),
        "G20": (core.neutral[2], core.issuing[2]),
        "slow p": (slow_first[1], slow_second[1]),
        **{label: (entry.neutral[2], entry.issuing[2]) for label, (entry, _) in copies.items()},
    }
    tests = {
        "f": ("p",),
        "p": ("G20",),
        "G20": ("slow p", "fast", "slow"),
        "slow p": ("slow",),
    }
    actual = RAW.raw_tape(tape.rows)
    assert actual[1] is None
    for target, pair in targets.items():
        observed = RAW.raw_comparison(actual, tape.slot(target), pair)["watch_before_after"]
        assert observed == ["written", "refused"]
    results = []
    for omitted, selected in tests.items():
        # Check the entire matched suffix up to the last queried cut even if an older
        # receipt is subsequently used in a different, unqueried part.
        stop = max(tape.slot(target) for target in selected)
        alternative = RAW.raw_tape(tape.rows[:stop], (omitted,))
        assert alternative[1] is None, (omitted, alternative[1])
        for target in selected:
            pair = targets[target]
            probe = RAW.raw_comparison(alternative, tape.slot(target), pair)["watch_before_after"]
            restored = probe == ["written", "written"]
            expected = (omitted, target) != ("G20", "slow")
            expected &= not fast_first or (omitted, target) != ("G20", "slow p")
            assert restored == expected, (omitted, target, fast_first, probe)
            results.append([omitted, target, tape.slot(target), pair, probe])
    return results


def prices():
    def rising(size, n):
        return prod(size+4*i for i in range(n))

    def allocation(sub, whole, n):
        return F(rising(sub, n), rising(whole, n))

    def pin():
        return prod(F(n, comb(12+4*i, 2)) for i, n in enumerate((30, 6, 36, 32)))

    fast = F(5, 66)*F(6, 120)*F(12, 190)
    ordinary = F(6, 45)*F(24, 91)
    slow = pin()*allocation(6, 28, 3)*ordinary*allocation(12, 40, 3)*(2*fast)
    interleavings = 2*comb(6, 3) + 7*comb(5, 2)
    together = interleavings*F(rising(12, 10)*rising(12, 3), rising(24, 13))*fast*slow
    ordinary_from_35 = F(2, 18)*allocation(6, 22, 3)*ordinary
    enter = ordinary_from_35*allocation(12,34,3)*(2*fast)
    original = enter*allocation(24,46,13)*together
    choices = (15,24,15,6,15,6,36,32,15,6,1,45,6,36,32,36)
    beta = prod(F(m,comb(6+4*j,2)) for j,m in enumerate(choices))
    guarded_entry = F(1,9)*allocation(6,22,16)*beta
    guarded_both = comb(33,16)*F(rising(6,16)*rising(2,17),rising(24,33))*beta**2
    advanced = 3*F(5,66)*F(6,120)*F(15,190)*F(12,276)
    pair_price = F(17,41)
    v4 = pair_price/3 + (1-pair_price)/9
    v6 = pair_price/7 + (1-pair_price)/21
    five, even = F(25,154), F(5,2)*v6
    pair_fee = even/5
    ratios = {"G20":five+5*v6,"J20 and p":five+even,"P20 and 35":(2*five+pair_fee)/pair_price,
              "guarded individual":five+2*even,"guarded cross":2*five+even+pair_fee,
              "advance22":2*five+v4+F(7,2)*v6,"G24":five+v4+6*v6,
              "ordinary triple":F(5,14)/pair_price,"older wide and ninth division":F(135,154)}
    assert max(ratios.values()) == F(16825,18942) < F(8,9)
    return {"G20 entrance from 35": enter, "fast conditional local target": 2*fast,
            "three-service G20 event": allocation(12,24,3)*(2*fast),
            "two fresh at own 13": together, "two fresh at original 20": original,
            "marked guarded six entry": beta, "guardCross20 from 35": guarded_entry,
            "two direct at own 33": guarded_both,
            "two direct at original 50": guarded_entry*allocation(24,86,33)*guarded_both,
            "G24 entrance from 35": ordinary_from_35*allocation(12,34,4)*advanced,
            "G24 direct return at own 4": allocation(12,28,4)*advanced, "direct transfer upper ratios":ratios}


def guard_offers():
    tape, (old, k, u, v, _) = source("guardCross20")
    _, cat = C.seed()
    start = cat.entries[0]
    factors, omissions = start.children, ((0,start.acting),)
    for row in tape.rows[35:-1]:
        prior, children, omissions, _ = FRESH.successor(factors, omissions, row)
        assert omissions
        factors = tuple(p for p in factors if p is not prior) + children
    component = next(p for p in factors if old[0] in p.names)
    groups = (old,k,u,v)
    names = ("two","K","U","V")
    out = {}
    for pair, count in C.orbits(component, groups):
        row = C.R.step("proposal", pair, tape.rows[-1].output[0])
        prior, children, _, restored = FRESH.successor(factors, omissions, row)
        losses = C.birth_loss(prior,row,children)
        key = tuple(next(label for label,g in zip(names,groups) if p in g) for p in pair)
        result = bool(losses),bool(restored)
        assert result == (key[0] != key[1], set(key) in ({"two","K"},{"U","V"})), (key,result)
        out[" and ".join(key)] = [count, len(losses), sum(r[1] for r in restored)]
    assert sum(r[0] for r in out.values()) == comb(20,2)
    return out


def guarded_controls(pair_first):
    tape, probes = two_direct(pair_first)
    verify_types(tape,"guardCross20",probes)
    out = []
    for omitted, expected in (((),["written","refused"]), (("guardCross20",),["written","written"])):
        alt = RAW.raw_tape(tape.rows, omitted)
        assert alt[1] is None
        for label, watch in probes.items():
            decision = RAW.raw_comparison(alt,tape.slot(label),watch)["watch_before_after"]
            assert decision == expected, (omitted,label,decision)
            out.append([omitted,label,tape.slot(label),watch,decision])
    return out


def short_return(kind):
    tape, detail = source(kind)
    if kind in ("J20","P20"):
        core = detail[0]
        new = core.issuing if kind == "J20" else tape.pay("redeem test pair",core.old)
        a,b,w,other = fourteen(tape,new,"next p")
        next_core = form(tape,a,b,w,"next")
        mark(tape,next_core,kind,"return")
        watch = ((next_core.issuing[2],next_core.neutral[2]) if kind == "J20"
                 else (next_core.old[1],next_core.issuing[2]))
        checks = [(kind,"next p",(b[1],other[1])),("next p","return",watch)]
    elif kind == "G24":
        core, issued = detail
        new = form(tape,core.old[1],core.issuing[1:],issued,"next")
        tape.pay("advance next neutral",new.neutral[:2])
        mark(tape,new,kind,"return")
        checks = [(kind,"return",(new.neutral[3],new.issuing[2]))]
    elif kind == "advance22":
        rows = {r.role:r for r in tape.rows}
        original, first = rows["arm0"].output, rows["advance"].output
        second = tape.pay("second remaining double",original[2:4])
        third = tape.pay("third remaining double",original[4:])
        tape.pay("advance once again",first[:2])
        tape.pay("return",(second[0],third[0]))
        checks = [(kind,"return",(first[2],second[1]))]
    elif kind == "guard20":
        entering = detail[2]
        old,k,u,v = guarded(tape,entering,"next")
        tape.pay("return",(old[0],k[0]))
        checks = [(kind,"return",(u[1],v[1]))]
    verify_types(tape,kind,("return",))
    out = []
    for omit, target, watch in checks:
        slot = tape.slot(target)
        for alternative, expected in (((),["written","refused"]),((omit,),["written","written"])):
            prefix = RAW.raw_tape(tape.rows[:slot],alternative)
            assert prefix[1] is None
            assert RAW.raw_comparison(prefix,slot,watch)["watch_before_after"] == expected, (kind,omit,target)
        out.append([omit,target,slot,watch])
    return {"starting birth":tape.slot(kind), "own rank":len(tape.rows)-tape.slot(kind), "comparisons":out}


def census(kind, previous, horizon):
    root = candidate(kind)
    compatible = [r for r in previous if len(r.acting.names) == len(root.acting.names)]
    for known in compatible:
        assert C.matching(root.acting, root.paid.pair, known.acting, known.paid.pair) is None, kind
    rank_test = FRESH.FixedRank(root, 3, max(root.paid.output)+1).run()
    assert not any(rank_test["fresh_means"][:3])
    live = load("horizons/live.py", "recursive_live").live(root)
    n, total, blocked = RESERVE.service(root)
    a = len(root.acting.names)
    data = RESERVE.table(a, (n, total, blocked))
    def bound(rank):
        return live["upper_share"]*RESERVE.cap(a, data, rank)
    best = F(0)
    unpaid = None
    for rank in range(3,horizon+1):
        charge = bound(rank)
        if charge >= 1:
            unpaid = (rank, charge)
            break
        best = max(best, charge)
    return {"width": a, "birth": 35+len(root.tail), "incoming": root.causes,
            "old width-compatible types checked": len(compatible), "missing words": root.acting.count,
            "daughters": sorted(len(p.names) for p in root.children), "marked pairs": (n, total),
            "three-service means": rank_test["fresh_means"], "share after two": live["upper_share"],
            "through": unpaid[0]-1 if unpaid else horizon, "largest upper through": best, "unpriced": unpaid,
            "reservations": blocked}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("named", "guarded", "short", "cost", "table"))
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--types", nargs="+", choices=KINDS, default=KINDS)
    p.add_argument("--horizon", type=int, default=1024)
    args = p.parse_args()
    if args.mode == "named":
        out = {"slow first": physical(False)}
        if not args.pilot:
            out["fast first"] = physical(True)
    elif args.mode == "guarded":
        out = {"actual and restored proposals": guard_offers()}
        if not args.pilot:
            out["six first"] = guarded_controls(False)
            out["pair first"] = guarded_controls(True)
    elif args.mode == "short":
        tested = ("G24",) if args.pilot else ("J20","P20","G24","advance22","guard20")
        out = {kind: short_return(kind) for kind in tested}
    elif args.mode == "cost":
        out = prices()
    else:
        ledger = json.loads((REFERENCE / "roster/results.json").read_text())
        _, catalogue = FRESH.reload_candidates(ledger)
        out = {kind: census(kind, catalogue.entries, 12 if args.pilot else args.horizon)
               for kind in (("G20",) if args.pilot else args.types)}
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
