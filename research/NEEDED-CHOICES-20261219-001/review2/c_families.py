"""Local exact checks on the two recursively supplied families and the next-touch condition."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "referee"))
from check_matched import Family, Section, build, issue, payment, section_from


def shorter_release():
    plan = [payment("G",2*i,"G",2*i+1,label) for i,label in enumerate(("A","B","C"))]
    plan += [payment("A",i,"B",i,f"F{i}") for i in range(4)]
    cut = section_from(plan)
    fixed = cut.supported("A",1) & cut.supported("B",1) & cut.supported("C",0)
    combined = 0
    for i in range(4):
        combined ^= cut.supported(f"F{i}",1)
    assert cut.by_source[0] == (fixed & combined)
    return {"draws":7, "profiles":cut.nrows,"matching_profiles":cut.by_source[0].bit_count()}


def even_release(k):
    # Grow four + one six, change four + one six into another four + two sixes,
    # then force the last four odd. The registered comparison needs k = 4.
    f = Family("G")
    f.pay(*payment("G",0,"G",1,"H"))
    four = tuple(issue("G")[2:])
    sixes = ["H"]
    pairs = []
    for j in range(k-1):
        h = sixes.pop(0)
        for r in range(2):
            label = f"child{j}.{r}"
            f.pay(four[r],(h,r),label)
            sixes.append(label)
        pairs.append(four[2:])
        four = tuple(issue(h)[2:])
    f.pay(four[0],four[1],"readA")
    f.pay(four[2],four[3],"readB")
    f.pay(*payment("readA",0,"readB",0,"readZ"))
    cut = Section(f)
    ref = cut.every
    for pair in pairs:
        assert len(pair) == 2 and pair[0][0] == pair[1][0]
        ref &= cut.supported(pair[0][0],1)
    target = 0
    for g in sixes:
        target ^= cut.supported(g,1)
    ref &= target if k%2==0 else cut.every ^ target
    side_odd = 0
    for g in ("readA","readB","readZ"):
        side_odd ^= cut.supported(g,1)
        i = cut.labels.index(g)
        # The two five-name remainders must mix even after their one payer is restored.
        for c,cat in enumerate(cut.alphabets[i]):
            if cat.sample in (0,(1<<cut.sizes[i])-1):
                ref &= ~cut.mask[i][c]
    ref &= cut.every ^ side_odd
    assert cut.by_source[0] == ref and ref
    return {"draws":f.draws,"original_sign":"even", "mixed_sixes":len(sixes),
            "combined_sign":int(k%2==0), "separate_pairs":len(pairs),
            "literal_profiles":cut.nrows,"matching_profiles":ref.bit_count()}


def child_fit(left,right):
    # Restore the actual original six after three doubles.
    return tuple(sorted({1 ^ a ^ b ^ c for a,b,c in product(left,right,(0,1))
                         if (a,b,c)!=(1,1,1)}))


@cache
def local(z, allowed_d, erase=False):
    s = build(not z,replace=True,echo="across" if erase else None)
    target = "X1"   # Second child of X, distinct from the one in the erasing match.
    mask = 0
    for d in allowed_d:
        mask |= s.supported("D",d)
    accepted = [rows & mask for rows in s.by_source]
    i = s.labels.index(target)
    common = accepted[0] & s.flip(i,1,accepted[1])
    return tuple(b for b,rows in enumerate(accepted) if rows), bool(common)


def subtree(flags, omit=None):
    # Breadth-first flag order. An omission here is a matched erasure of that switch.
    n = len(flags)
    def process(i):
        if 2*i+1 >= n:
            d = (1,)  # The physical four-payment reader at this leaf has completed.
        else:
            left,_ = process(2*i+1)
            right,_ = process(2*i+2)
            d = child_fit(left,right)
        return local(flags[i],d,erase=i==omit)
    return process(0)


@cache
def independent_idle(depth):
    # The fresh-letter flip is taken down the first of the three new issues.
    if depth==0:
        words = tuple(range(1,63))
        b = {v.bit_count()%2 for v in words}
        both = any(v^1 in words for v in words)
        return tuple(sorted(b)),both
    child, flip = independent_idle(depth-1)
    feasible = child_fit(child,child)
    fixed = [(c,d) for c,d in product(child,repeat=2)
             if all((b,c,d)!=(1,1,1) for b in child)]
    return feasible, bool(flip and fixed)


def evaluate_tree(depth):
    n = (1<<depth)-1
    cases = list(product((0,1),repeat=n))
    mark = []
    for flags in cases:
        support, physical_flip = subtree(flags)
        assert support == ((0,1) if any(flags) else (1,))
        assert physical_flip == bool(any(flags))
        for j in range(n):
            erased, possible = subtree(flags,omit=j)
            assert possible == bool(any(flags[:j]+flags[j+1:]))
            assert erased == ((0,1) if possible else (1,))
        mark.append(physical_flip)
    # A target letter in each family can reverse together. Reserves adjust total.
    pairs = sum(a and b for a,b in product(mark,repeat=2))
    assert pairs == ((1<<n)-1)**2
    assert independent_idle(depth) == ((0,1),True)
    return {"switches_each":n,"single_families":len(cases),"joint_histories":len(cases)**2,
            "offered_final_pairs":pairs,"erased_single_inputs":len(cases)*n}


def raw_waiting():
    # Ten protected named letters once the first double of the six has occurred.
    counts=[]
    for b in (0,1):
        missing=set()
        for old,new in product(range(16),range(64)):
            if new in (0,63):
                continue
            payers = [v for v in range(4) if (v.bit_count()+new.bit_count())%2]
            if all((old*4+v).bit_count()%2==b and old*4+v not in (0,63) for v in payers):
                missing.add(old*64+new)
        pairs = [(i,j) for i,j in combinations(range(10),2)
                 if any((w^(1<<i)^(1<<j)) in missing for w in missing)]
        counts.append([len(missing),len(pairs)])
    assert counts == [[432,45],[496,45]]
    ratio = Fraction(4,10) * Fraction(3,9)
    return {"support_and_pairs":counts,"any_slots_next_touch":str(ratio),
            "three_continuing_children":str(3*ratio)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    args=parser.parse_args()
    start=time.perf_counter()
    result={"families":{},"next_touch":raw_waiting()}
    for d in ((1,) if args.pilot else (1,2,3)):
        result["families"][str(d)] = evaluate_tree(d)
    result["supply"] = even_release(2 if args.pilot else 4)
    result["seven_draw_supply"] = shorter_release()
    result["seconds"] = round(time.perf_counter()-start,4)
    print(json.dumps(result,indent=2))
