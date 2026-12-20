"""Exact word and common-exterior checks for the six-slot common birth."""

from itertools import product
from pathlib import Path
from fractions import Fraction
import argparse
import json
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2] / "NEEDED-CHOICES-20261219-001" / "referee"))
from check_matched import Family, Section, issue, payment, schedule


def make(copy,reverse=False,omit=None):
    f=Family("G")
    for j,g in enumerate("ABC"):
        f.pay(("G",2*j),("G",2*j+1),g)
    if copy:
        matches = [payment("A",0,"A",1,"X"),payment("B",0,"C",0,"Y"),payment("B",1,"C",1,"Z")]
    else:
        matches = [payment("A",0,"B",0,"X"),payment("C",1,"C",0,"Y"),payment("B",1,"A",1,"Z")]
    for p in reversed(matches) if reverse else matches:
        f.pay(*p)
    for j,g in enumerate("UV"):
        if omit!=g and omit!="both":
            f.pay(("X",j),("A",2+j),g)
    f.pay(("A",4),("A",5),"D")
    return f


def probe(f,g,n):
    ops=[payment(g,0,g,1,"readP"),payment(g,2,g,3,"readQ"),
         payment(g,4,"readP",0,"readZ"),payment(g,5,"readQ",0,"readT")]
    for step in ops[:n]:
        f.pay(*step)


def formulas(s,copy):
    masks={g:s.supported(g,1) for g in s.labels}
    mix={}
    for i,g in enumerate(s.labels):
        mix[g]=sum(s.mask[i][j] for j,cls in enumerate(s.alphabets[i])
                   if cls.sample not in (0,(1<<s.sizes[i])-1))
    q=masks['X']^masks['U']^masks['V']
    o=masks['B']^masks['C']^masks['Y']^masks['Z']
    d=masks['D']
    total=q^o^d
    expected=[]
    for h in (0,1):
        rows=(total if h==0 else s.every^total) & mix['X'] & mix['B']
        if copy:
            rows &= mix['C']
            rows &= s.every^(d & (s.every^(q^d)))
            if h==0:
                rows &= s.every^(q^d)
        else:
            rows &= s.every^d
            if h==0:
                rows &= masks['C']^masks['Y']
            rows &= mix['C'] | (s.every^masks['Y'])
        expected.append(rows)
    assert tuple(expected)==s.by_source


def answers(s):
    return [bool(rows) for rows in s.by_source]


def disjunction(within):
    family=Family("G")
    for step in schedule(not within)[:5]:
        family.pay(*step)
    return Section(family)


def outside_probe(first,copy):
    saved={h for h in (0,1) if first.by_source[0]&first.supported("D",h)}
    # A is L, the first child of the earlier two-double disjunction.
    old_companion=first.labels.index("A")
    can_change_entrance=0 in first.two(old_companion,first.labels.index("D"))
    f=make(copy)
    f.pay(("B",2),("C",2),"BC")
    second=Section(f)
    first_offer=any(second.by_source[h] for h in saved)
    change=bool(second.by_source[0]&second.flip(second.labels.index("X"),1,second.by_source[1]))
    return first_offer, bool(change and can_change_entrance)


def named_price(section,h,left,right,n_out):
    groups=range(len(section.labels))
    degrees=[]
    for a in groups:
        degrees.append(sum(section.sizes[b]-(a==b) for b in groups if h in section.two(a,b)))
    eligible=n_out+sum(n for n,d in zip(section.sizes,degrees) if d)
    a,b=(section.labels.index(label) for label in (left,right))
    return ((Fraction(1,degrees[a])+Fraction(1,degrees[b]))/eligible
            if h in section.two(a,b) else Fraction(0))


def composed_reader_price(first,second,n_out):
    # At a fixed older exterior the original D is a whole mixed parity class.
    old_d=first.labels.index("D")
    entrance={h for h in (0,1) if first.by_source[0]&first.supported("D",h)}
    outside=sum(n for i,n in enumerate(first.sizes) if i!=old_d)
    eligible=n_out+outside+sum(second.sizes)
    left,right=(second.labels.index(g) for g in ("D","readQ"))
    degrees=[]
    for name in (left,right):
        inner=sum(n-(j==name) for j,n in enumerate(second.sizes)
                  if second.two(name,j)&entrance)
        outer=0
        if second.by_source[0]&second.flip(name,1,second.by_source[1]):
            outer=sum(n for j,n in enumerate(first.sizes) if j!=old_d and 0 in first.two(old_d,j))
        degrees.append(inner+outer)
    price=Fraction(0)
    if second.two(left,right)&entrance:
        price=(Fraction(1,degrees[0])+Fraction(1,degrees[1]))/eligible
    return {"eligible":eligible,"degrees":degrees,"price":str(price)}


def run(pilot):
    result={}
    for copy in (True,False):
        key="Copy" if copy else "Clear"
        sec=Section(make(copy))
        formulas(sec,copy)
        assert make(copy).groups["D"]==issue("D")
        if pilot:
            result[key]={"profiles":sec.nrows}
            continue
        assert sec.names==Section(make(copy,reverse=True)).names
        assert sec.by_source==Section(make(copy,reverse=True)).by_source
        d=[(s & sec.supported('D',1)).bit_count() for s in sec.by_source]
        assert [bool(w) for w in d]==[False,copy]
        f=make(copy)
        probe(f,"D",3)
        before=Section(f)
        assert answers(before)==[True,True]
        actual=[bool(before.two(before.labels.index("D"),before.labels.index("readQ")) & {h})
                for h in (0,1)]
        assert actual==[False,copy]
        f=make(copy)
        probe(f,"D",4)
        assert answers(Section(f))==actual
        f=make(copy)
        f.pay(("X",2),("C",2),"XC")
        xcase=answers(Section(f))
        assert xcase==[False,True]
        f=make(copy)
        cup=[]
        for j in range(3):
            f.pay(("C",j+2),("U",j),f"CU{j}")
            cup.append(answers(Section(f)))
        assert cup[-1]==[False,not copy]
        direct={}
        for g in ('Y','Z','U','V'):
            direct[g] = [bool(r & sec.supported(g,1)) for r in sec.by_source]
        f=make(copy)
        f.pay(("X",2),("Y",0),"XY")
        f.pay(("Y",1),("Z",0),"YZ")
        merged=Section(f)
        if copy:
            to_compare=(merged.labels,merged.by_source)
        else:
            assert (merged.labels,merged.by_source)==to_compare
        omissions={}
        for g in ("U","V","both"):
            section=Section(make(copy,omit=g))
            omissions[g]=[bool(r&section.supported('D',1)) for r in section.by_source]
        # One released even six after four seed crossings and one opposed-pair birth.
        # All 26 exterior names are eligible, and no cross to this component is legal.
        result[key]={"literal_counts":[str(sec.weight(r)) for r in sec.by_source],
                     "odd_D_profiles":d,"D_reader":actual,"positive_XC":xcase,
                     "C_U_prefixes":cup,"other_intact_six_odd":direct,
                     "after_joining_XYZ":answers(merged),"omission_odd_D":omissions,
                     "released_even_26_exterior_D_double":str(named_price(sec,0,"D","D",26))}
    if not pilot:
        result["two_products"]={}
        result["outside_bypass"]={}
        result["composed_last_reader"]={}
        for within,copy in product((False,True),repeat=2):
            first=disjunction(within)
            entrance=[b for b in (0,1) if first.by_source[0]&first.supported("D",b)]
            second=Section(make(copy))
            assert all(second.by_source[h] for h in entrance)
            positive=any(second.by_source[h]&second.supported("D",1) for h in entrance)
            assert positive==(within and copy)
            result["two_products"][f"{within},{copy}"]=positive
            first_offer, complete=outside_probe(first,copy)
            assert first_offer==(within or copy)
            assert complete==positive
            result["outside_bypass"][f"{within},{copy}"]={"first_paid":first_offer,"both_paid":complete}
            f=make(copy)
            probe(f,"D",3)
            priced=composed_reader_price(first,Section(f),26)
            assert (priced["price"]!="0")==positive
            result["composed_last_reader"][f"{within},{copy}"]=priced
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot",action="store_true")
    args=p.parse_args()
    start=time.perf_counter()
    data=run(args.pilot)
    data["seconds"]=round(time.perf_counter()-start,4)
    print(json.dumps(data,indent=2))
