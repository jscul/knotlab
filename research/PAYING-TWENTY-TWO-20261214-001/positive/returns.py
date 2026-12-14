"""Literal reentries from the specified 22-name preparation."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
from math import comb, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EARLIER = HERE.parents[1] / "AFTER-TWENTY-20261214-001"
sys.path.insert(0, str(EARLIER / "repeat"))
from tape import C, RAW, Tape


@dataclass(frozen=True)
class Arm:
    six: tuple
    form: str = "plain"
    first: tuple = ()
    second: tuple = ()

    def groups(self):
        if self.form == "plain":
            return (self.six,)
        if self.form == "once":
            return self.six[2:], self.first
        if self.form == "old":
            return self.six[4:], self.first, self.second
        if self.form == "cross":
            return self.six[3:], self.first[1:], self.second
        assert self.form == "receipt"
        return self.six[2:], self.first[2:], self.second


MARKS = {
    "twins": ((1,0,2,0), (1,0,2,1), (1,1,2,1), (0,0,1,0), (0,0,1,1)),
    "old": ((0,0,1,0), (0,0,2,0), (0,0,2,1)),
    "cross": ((0,0,1,0), (0,0,2,0), (0,0,2,1), (0,0,2,2)),
    "receipt": ((0,0,1,0), (0,0,2,0), (0,0,2,1), (0,0,2,2)),
}


def triple(tape, six, label):
    return [Arm(tape.pay(f"{label} arm {i}", six[i:i+2])) for i in (0,2,4)]


def advance(tape, arms, shape, label):
    c = arms[2]
    first = c.first if c.form == "once" else tape.pay(label+" first", c.six[:2])
    if shape == "twins":
        b = arms[1]
        arms[1] = Arm(b.six, "once", tape.pay(label+" second arm", b.six[:2]))
        arms[2] = Arm(c.six, "once", first)
    else:
        pair = {"old": c.six[2:4], "cross": (c.six[2],first[0]), "receipt": first[:2]}[shape]
        arms[2] = Arm(c.six, shape, first, tape.pay(label+" second",pair))


def mark(tape, arms, form, payment, label):
    i, u, j, v = payment
    other, = set(range(3)) - {i,j}
    left, right = arms[i].groups()[u], arms[j].groups()[v]
    pair = left[0], right[0]
    issue = tape.pay(label, pair)
    watched = tuple(max(arm.groups(), key=len)[-1] for arm in (arms[other], arms[i]))
    assert set(watched).isdisjoint(pair)
    return arms[other], watched, issue


def restart(tape, spectator):
    s = spectator.six
    if spectator.form == "plain":
        return triple(tape,s,"return")
    if spectator.form == "cross":
        old, five, _ = spectator.groups()
        tape.pay("free the pair", (old[0], five[0]))
        q = tape.pay("redeem the pair", old[1:])
        return triple(tape,q,"return")
    if spectator.form == "old":
        return [Arm(spectator.first),Arm(spectator.second),Arm(tape.pay("complete old six",s[4:]))]
    left = tape.pay("second original pair",s[2:4])
    right = tape.pay("third original pair",s[4:])
    if spectator.form == "once":
        return [Arm(left), Arm(right), Arm(spectator.first)]
    assert spectator.form == "receipt"
    return [Arm(left),Arm(right),Arm(spectator.first,"once",spectator.second)]


def physical(form, number, raw):
    tape = Tape()
    arms = triple(tape,tape.entrance,"opening")
    advance(tape,arms,form,"opening")
    spec = MARKS[form][number]
    out, first_watch, _ = mark(tape,arms,form,spec,"source")
    arms = restart(tape,out)
    advance(tape,arms,form,"rebuild")
    _, last_watch, _ = mark(tape,arms,form,spec,"copy")
    first, last = tape.slot("source"),tape.slot("copy")
    assert first == 42
    _, book = C.seed()
    family = book.entries[0].children
    marked = None
    mass = [Fraction(1),Fraction(1)]
    controls = []
    for n,row in enumerate(tape.rows[35:],36):
        prior = next(part for part in family if set(row.pair) <= part.names)
        m = len(prior.names)
        size = sum(len(k.names) for k in family)
        mass[int(n>first)] *= Fraction(2,size*(m-1))
        kids = C.split(prior.advance(row))
        family = tuple(p for p in family if p is not prior)+kids
        if n == first:
            marked = (prior,row.pair)
            family = kids
            assert sorted(map(lambda p:len(p.names),kids)) == sorted([sum(map(len,out.groups())),30-sum(map(len,out.groups()))])
        if n == last:
            assert C.matching(prior,row.pair,*marked) is not None
    if raw:
        for stop,watch,omit in ((first,first_watch,"f"),(last,last_watch,"source")):
            for skipped,expected in (((),["written","refused"]),((omit,),["written","written"])):
                alt = RAW.raw_tape(tape.rows[:stop],skipped)
                assert alt[1] is None, (form,number,skipped,alt[1])
                found = RAW.raw_comparison(alt,stop,watch)["watch_before_after"]
                assert found == expected, (form,number,stop,skipped,watch,found)
                controls.append([stop,skipped,watch,found])
    return marked, {"form":form,"groups":spec,"prepayment_words":marked[0].count,"paid":marked[1],
                    "spectator_size":sum(map(len,out.groups())),"reentry_rank":last-first,
                    "prefix_from_35":[row.pair for row in tape.rows[35:first]],
                    "rebuild":[row.pair for row in tape.rows[first:]], "prefix_probability":mass[0],
                    "named_reentry_probability":mass[1],"controls":controls}


def rates():
    f = Fraction
    value=(f(1),f(1),f(1,3),f(2,9),f(1,9),f(5,63),f(1,21))
    for j in range(2,7):
        def charge(d):
            return ((2*j-2*d)*value[j-1]+d*value[j-2])/(8+2*j-d)
        assert value[j] == max(charge(0),charge(2*(j//2)))
    partitions=[]
    def fill(total, high, used):
        if total==0:
            partitions.append(used)
        else:
            for v in range(1,min(total,high)+1):
                fill(total-v,v,used+(v,))
    fill(6,4,())
    excess=max(sum(value[6-v]-value[6] for v in p) for p in partitions)
    assert excess==f(22,63)
    safe=f(comb(18,2),comb(24,2))
    safe_double=2*comb(6,2)+comb(5,2)
    second_hit=1-f(comb(22,2),comb(28,2))
    exceptional=safe-f(safe_double,comb(24,2))*second_hit
    full=exceptional+value[5]+3*value[6]+f(30-8,4)*value[6]
    normal=5*value[6]+excess+f(30-8,4)*value[6]
    return {"bounded-four-decrements excess":excess, "exceptional supplier":exceptional,
            "largest ordinary ratio":normal, "largest exceptional ratio":full}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--rates",action="store_true")
    args=parser.parse_args()
    if args.rates:
        print(json.dumps(rates(),indent=2,default=str))
        return
    preps=[]
    out=[]
    slots=(("cross",0),) if args.pilot else tuple((form,i) for form,options in MARKS.items() for i in range(len(options)))
    for form,i in slots:
        mark0,result=physical(form,i,True)
        assert all(C.matching(*other,*mark0) is None for other in preps), (form,i)
        preps.append(mark0)
        out.append(result)
    print(json.dumps(out,indent=2,default=str))


if __name__=="__main__":
    main()
