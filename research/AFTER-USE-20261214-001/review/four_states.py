"""Price whole draws by exact factor symmetries, scoring by physical incidences."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from unittest.mock import patch

from suppliers import RESEARCH, parts, offered, payment_price, sys
from short_tapes import Row

sys.path.insert(0, str(RESEARCH / "CHANGING-ODDS-20261214-001/transport"))
import verify as v


WORDS = ("110000","000101","010001","010100")


def fresh(j):
    return tuple(range(8000 + 6*j, 8006 + 6*j))


def phys(pair, output):
    return next(Row.read([(*pair,output)]))


def record(word):
    class End(Exception):
        pass

    def capture(rows,_):
        raise End(tuple(rows[:228]))

    try:
        with patch.object(v.MASK, "inspect", capture):
            v.MASK.example(tuple(map(int,word)), (1,0,0))
    except End as captured:
        rows = captured.args[0]
    factors = v.all_steps(rows, [228])[228]
    tape = tuple(phys(b.pair,b.output) for b in rows)
    check(factors,tape)
    assert len(tape) == 228
    prefix_price = Fraction(1)
    for i,b in enumerate(rows):
        assert offered(tape[:i],b.pair) == "yes"
        prefix_price *= payment_price(tape[:i],b.pair)
    return tape,factors,prefix_price


def check(factors,tape):
    assert set(parts(tape)) == {frozenset(p.names) for p in factors}


def variables(block):
    return [tuple(v.LAW.var_names(a)) for a in block.vars]


def block_key(block,marks):
    groups = variables(block)
    return (tuple(len(g) for g in groups), tuple(sorted(block.words)),
            tuple(len(set(g) & marks) for g in groups))


def part_key(p,marks):
    return p.parity,tuple(sorted(block_key(b,marks) for b in p.blocks))


def full_match(first,second,left_mark,right_mark):
    def ordered(f,m):
        return sorted(f,key=lambda p:(part_key(p,m),min(p.names)))

    mapping = {}
    for p,q in zip(ordered(first,left_mark),ordered(second,right_mark),strict=True):
        assert part_key(p,left_mark) == part_key(q,right_mark)
        blocks = sorted(p.blocks,key=lambda b:(block_key(b,left_mark),variables(b)))
        oth = sorted(q.blocks,key=lambda b:(block_key(b,right_mark),variables(b)))
        for a,b in zip(blocks,oth,strict=True):
            for aa,bb in zip(variables(a),variables(b),strict=True):
                a_order = sorted(aa,key=lambda n:(n in left_mark,n))
                b_order = sorted(bb,key=lambda n:(n in right_mark,n))
                mapping.update(zip(a_order,b_order,strict=True))
    assert set(mapping.values()) == v.live(second)
    assert {mapping[n] for n in left_mark} == right_mark
    assert v.description(first,mapping) == v.description(second)
    return mapping


def next_cut(tape,factors,p,j):
    before = payment_price(tape,p)
    new = fresh(j)
    issued = v.RAW.Birth(p,new)
    factors = v.write(factors,issued)
    tape += (phys(p,new),)
    check(factors,tape)
    return tape,factors,before


def raw_loss(tape,p,j,old):
    new = tape + (phys(p,fresh(j)),)
    return sum(bool(a & old) for a in parts(new)) > 1


def partner_classes(part,mark):
    bins = defaultdict(list)
    for b in part.blocks:
        kind = block_key(b,mark)
        for i,g in enumerate(variables(b)):
            bins[kind,i].extend(x for x in g if x not in mark)
    return [bucket for bucket in bins.values() if bucket]


def service(tape,factors,x,j,twice=False):
    old, = [p for p in factors if x[0] in p.names]
    m = len(old.names)
    n = sum(map(len,parts(tape)))
    unit = Fraction(2,n*(m-1))
    first = second = total = both = Fraction()
    for group in partner_classes(old,set(x)):
        p = (x[0],group[0])
        mass = len(x) * len(group) * unit
        total += mass
        if raw_loss(tape,p,j,set(old.names)):
            first += mass
        elif twice:
            nxt, nf, _ = next_cut(tape,factors,p,j)
            ns, nl, _, _ = service(nxt,nf,fresh(j),j+1)
            second += mass * nl
            both += mass * ns
    assert total == unit*len(x)*(m-len(x))
    return total,first,second,both


def unlabelled(tape,factors,j):
    n = sum(map(len,parts(tape)))
    summary = Counter()
    held = {}
    for old in factors:
        entry = held.setdefault(part_key(old,set()),[old,0])
        entry[1] += 1
    per_part = []
    for old,copies in held.values():
        stats = Counter()
        old_names = set(old.names)
        groups = [(block_key(b,set()),i,g,ib) for ib,b in enumerate(old.blocks)
                  for i,g in enumerate(variables(b))]
        candidates = {}
        for (ak,ai,a,ab),(bk,bi,b,bb) in combinations_with_replacement(groups,2):
            same = a is b
            count = len(a)*(len(a)-1)//2 if same else len(a)*len(b)
            if not count:
                continue
            key = (tuple(sorted(((ak,ai),(bk,bi)))), ab == bb)
            pair = (a[0], a[1] if same else b[0])
            exists = candidates.setdefault(key,[0,pair])
            exists[0] += count
        unit = Fraction(2,n*(len(old.names)-1))
        for count,pair in candidates.values():
            mass = count*unit
            stats["total"] += mass
            if raw_loss(tape,pair,j,old_names):
                stats["first_loss"] += mass
                stats["first_loss_pairs"] += count
            else:
                nxt, nf, _ = next_cut(tape,factors,pair,j)
                ns, nl, _, _ = service(nxt,nf,fresh(j),j+1)
                stats["later_service"] += mass * ns
                stats["later_loss"] += mass * nl
        per_part.append({"part_size":len(old_names),"multiplicity":copies,
                         **{k:str(v) for k,v in stats.items()}})
        for k,x in stats.items():
            if k != "first_loss_pairs":
                summary[k] += copies*x
    assert summary["total"] == 1
    return {k:str(v) for k,v in summary.items()},sorted(per_part,key=lambda d:d["part_size"])


def verify(words):
    result = {}
    baseline = baseline_w = None
    for word in words:
        tape,factors,cost = record(word)
        w = tape[-1].fresh
        c0,c1,c2,c3 = (tape[i-1].fresh for i in (87,88,124,125))
        if baseline is None:
            baseline,baseline_w = factors,w
        full_match(baseline,factors,set(baseline_w),set(w))
        old = next(p for p in factors if w[0] in p.names)
        wp = next(b for b in old.blocks if w[0] in set().union(*variables(b)))
        ordinary = {frozenset(r.fresh) for r in tape[:-1]}
        spares = [g for b in old.blocks if block_key(b,set()) == block_key(wp,set())
                  for g in variables(b) if frozenset(g) in ordinary and
                  not set(g).intersection((*c0,*c1,*c2,*c3))]
        assert spares
        full_match(factors,factors,set(w),set(spares[0]))
        named, named_f = tape,factors
        for j,p in enumerate([(a[i],b[i]) for a,b in ((c0,c1),(c2,c3)) for i in (1,2)]):
            named,named_f,_ = next_cut(named,named_f,p,j)
        watch = (c0[3],c2[3])
        assert offered(named,watch) == "yes"
        nm = Fraction()
        for q in (c0[4],c2[4],c2[5]):
            answers = []
            for x in (w,spares[0]):
                p = (x[0],q)
                assert offered(named,p) == "yes"
                after = named + (phys(p,fresh(4)),)
                answers.append(offered(after,watch))
            assert len(set(answers)) == 1
            if answers[0] == "refused":
                nm += 6 * payment_price(named,(w[0],q))
        raw,nf = tape,factors
        cum = Fraction(1)
        for j,p in enumerate(((w[0],c0[1]),(w[1],c0[2]),(w[2],c2[1]))):
            raw,nf,c = next_cut(raw,nf,p,j)
            cum *= c
        s,loss_now,loss_later,service_later = service(raw,nf,fresh(2),3,True)
        unmarked, by_part = unlabelled(raw,nf,3)
        finished = raw
        final_f = nf
        for j,p in enumerate(((w[3],267),(w[4],w[5])),3):
            finished,final_f,_ = next_cut(finished,final_f,p,j)
        assert not v.live(final_f).intersection(w)
        fully_spent, _ = unlabelled(finished,final_f,5)
        result[word] = dict(cut_names=sum(map(len,parts(tape))), payment=[tape[-1].x,tape[-1].y],
                            cost=str(cost), interchangeable_spares=len(spares), watch_chance=str(nm),
                            three_payments=str(cum), service=str(s), X_and_loss=str(loss_now),
                            nonloss_then_fresh_use=str(loss_later), nonloss_then_service=str(service_later),
                            unmarked=unmarked, individual_parts=by_part, after_W_spending=fully_spent)
    return result


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--pilot",action="store_true")
    print(json.dumps(verify(WORDS[:1] if a.parse_args().pilot else WORDS),indent=2))
