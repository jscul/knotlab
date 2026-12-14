"""Arithmetic on the child-size signatures. No probabilities are sampled."""
from fractions import Fraction as F
from pathlib import Path
from math import comb
import json

HERE = Path(__file__).resolve().parent
SIZES = HERE.parent / "sizes"


def read(name):
    return json.loads(Path(name).read_text())


def schedules(width):
    extra = {(s,inside): {str(x) for x in rows} for s,inside,rows in read(SIZES/"intact20.json")}
    all_rows = read(SIZES/"through20.json")
    assert [(s,i) for s,i,_ in all_rows] == [
        (s,i) for s in range(6,21,2) for i in range(2) if s>8*i]
    for s,inside,rows in all_rows:
        if s>width:
            continue
        narrow = extra[s,inside]
        assert narrow <= set(map(str,rows))
        for index,schedule in enumerate(rows):
            group = ("R" if inside else "F") if str(schedule) in narrow else ("V" if inside else "U")
            yield group+str(s), index, schedule


def price(values, tag, size):
    if tag in "VR" and size<=8:
        return 0
    if tag=="F" and f"F{size}" not in values:
        tag = "U"
    if tag=="R" and f"R{size}" not in values:
        tag = "V"
    return values[f"{tag}{size}"]


def opening(values, old, new, rest):
    """A new comparison. The previous receipt may itself be a companion."""
    if new == 6:
        return 0
    c = new or old
    def discount(s):
        return 1 if c == 8 else 1-F(4*c-34,(c-1)*(c+s))
    fee = price(values, "V" if new else "R", c)
    fee = fee + sum(discount(s)*price(values, "U", s) for s in rest)
    if old and new:
        fee = fee + discount(old)*price(values, "F", old)
    return fee


def bill(values, rho, tag, schedule, unit=None):
    s = int(tag[1:])
    internal = tag[0] in "VR"
    total = 0
    denominator = comb(s,2)
    assert sum(n for _,n in schedule) == comb(s-6*internal,2)
    for (loss,old,new,rest),n in schedule:
        assert n>0 and bool(old)==internal and old+new+sum(rest)==s+4
        assert (new or old)>=6 and (new or old>=12)
        left = ([old-6-6*(not new)] if old else [])+([new-6] if new else [])+rest
        assert min(left)>=0 and loss == (sum(1 for x in left if x)>1)
        continuation = 0
        if old != 6:
            continuation = sum(price(values,"U",x) for x in rest)
            continuation = continuation + price(values,"V" if new else "R",old)
            if new:
                continuation = continuation + price(values,"F",new)
        start = opening(values,old,new,rest)/rho if loss else 0
        if unit is not None:
            assert 0 <= start <= unit
        total = total + n*(continuation + start)
    return total*(F(1,denominator) if internal else F(s,denominator*(s+8)))
