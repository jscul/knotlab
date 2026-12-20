"""Small literal replays and factored counts for the preregistered A/B checks."""

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb, prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-BOTH-20261219-001/replayA"))
from literal_parts import fixed_word, ledger, project, project_counts, require, resources, seed_check_and_state, words
from replay import read


@cache
def mixed(size):
    counts = [0, 0]
    for word in range(1,(1<<size)-1):
        counts[word.bit_count()%2] += 1
    return tuple(counts)


@cache
def guard(size):
    counts = [0, 0]
    for head in range(1,63):
        odd = head.bit_count()%2
        for remainder in range(1<<size):
            if not odd or 0 < remainder < (1<<size)-1:
                counts[(odd+remainder.bit_count())%2] += 1
    return tuple(counts)


def parity_product(counts):
    even, odd = 1, 0
    for e,o in counts:
        even,odd = even*e+odd*o, even*o+odd*e
    return even,odd


def family(k):
    even,odd = mixed(6)
    return even**k, k*odd*even**(k-1)


def sign(factor):
    return int(factor.even_odd[1] > 0)


def check_factor(state, ordinary=(), free=(), families=(), guards=(), total=None):
    roots = [*ordinary, *((n,) for n in free), *(g for unit in families for g in unit),
             *(g for pair in guards for g in pair)]
    names = {n for group in roots for n in group}
    assert len(names) == sum(map(len,roots))
    component = state.at(min(names))
    assert component.names == names
    observed_sign = sign(component)
    if total is not None:
        assert total == observed_sign
    for group in [*ordinary, *(g for unit in families for g in unit), *(x for r,x in guards)]:
        assert all(not fixed_word(component.root, tuple((n,bit) for n in group)) for bit in (0,1))
    for unit in families:
        for g,h in combinations(unit,2):
            assert 3 not in project(state,(g,h))[0]
    for remainder,head in guards:
        for bit in (0,1):
            root = fixed_word(component.root,tuple((n,bit) for n in remainder))
            assert project_counts(root,head)[1] == 0
    tally = parity_product([*(mixed(len(g)) for g in ordinary), *((1,1) for n in free),
                            *(family(len(unit)) for unit in families), *(guard(len(r)) for r,x in guards)])
    assert tally[observed_sign] == component.words
    return {"names":sorted(names),"ordinary":ordinary,"free":free,"families":families,"guards":guards,
            "sign":observed_sign,"word_count":component.words,"unconditioned_parity_counts":tally}


def check_interchanges(state, cert):
    classes = [*cert["ordinary"],*(g for unit in cert["families"] for g in unit),
               *(g for pair in cert["guards"] for g in pair)]
    if cert["free"]:
        classes.append(cert["free"])
    root = state.at(cert["names"][0]).root
    assert all(not words.swap(root,g[0],h[0]) for g,h in combinations(classes,2))
    return {"sizes":sorted(map(len,classes)),"between_class_swaps":comb(len(classes),2)}


def update(before, pair, main, extras, stage):
    after, receipt = before.copy(), []
    active = before.at(pair[0])
    old = {f.root for f in before.factors if f is not active}
    issue = require(after, pair, receipt, stage)
    confirmed = check_factor(after, **main(issue))
    detached = [check_factor(after, ordinary=(group,), total=bit) for group,bit in extras]
    new = {after.at(f["names"][0]).root for f in [confirmed, *detached]}
    assert len(new) == 1+len(detached) and old.isdisjoint(new) and old|new == {f.root for f in after.factors}
    return after, {"main":confirmed,"detached":detached,"receipt":receipt[0],"menu":ledger(after)}


def launch(batches):
    state,twelve = seed_check_and_state()
    steps = []
    q = require(state,(1,2),steps,"seed")
    p = tuple(range(3,9))
    triples, sixes = [], []
    for j in range(batches):
        a,b,c = [require(state,(p[i],q[i]),steps,"prepare ordinary triple") for i in range(3)]
        triples.extend((p[3:],q[3:]))
        sixes.append(c)
        p,q = a,b
    sixes.extend((p,q))
    return state,triples,sixes,steps,twelve


def integer_return(state, source, steps):
    a,b,c = [require(state,source[i:i+2],steps,"terminal return double") for i in (0,2,4)]
    crossing = [require(state,(a[i],b[i]),steps,"terminal return opening cross") for i in range(3)]
    for child in crossing:
        assert read(state,child,steps)
    d = require(state,(a[3],b[3]),steps,"terminal return last cross")
    return c,d


def terminal_replay(pilot):
    state,triples,sixes,steps,twelve = launch(3)
    outside = triples+[sixes[-1]]
    families = [[g] for g in sixes[:4]]
    for i in ([0] if pilot else [0,0,1]):
        source = families[i].pop()
        families[i].extend(integer_return(state,source,steps))
    original = check_factor(state,outside,families=families)
    original["maximal_interchangeable"] = check_interchanges(state,original)
    initial = ledger(state)
    terminal_total = sum(map(len,families))
    outside_total = sum(map(len,outside))
    c,n = len(original["names"]),initial["eligible"]
    counts = {"terminal double":15*terminal_total,
              "same-family terminal cross":36*sum(comb(len(u),2) for u in families),
              "different-family terminal cross":36*sum(len(u)*len(v) for u,v in combinations(families,2)),
              "terminal with ordinary":6*terminal_total*outside_total,
              "ordinary with ordinary":comb(outside_total,2)}
    assert sum(counts.values()) == comb(c,2)
    unit_price = Fraction(2,n*(c-1))
    rates = {k:str(v*unit_price) for k,v in counts.items()}
    assert sum(Fraction(p) for p in rates.values())+Fraction(n-c,n)==1
    tested = []
    for name,i,j in (("same family",0,0),("different families",0,1)):
        a,b = (families[i][:2] if i==j else (families[i][0],families[j][0]))
        others = [u for k,u in enumerate(families) if k not in (i,j)]
        fixed_even = [(g,0) for k in sorted({i,j}) for g in families[k] if g not in (a,b)]
        pair = a[0],b[0]
        if i!=j:
            _, receipt = update(state,pair,lambda f: {"ordinary":[*outside,a[1:],b[1:],f],"families":others},
                                fixed_even,name)
        else:
            stage, receipts = state.copy(), []
            f = require(stage,pair,receipts,name)
            local = check_factor(stage,ordinary=(a[1:],b[1:],f),total=0)
            main = check_factor(stage,outside,families=others)
            singles = [check_factor(stage,ordinary=(g,),total=bit) for g,bit in fixed_even]
            assert len(stage.factors) == len(state.factors)+1+len(fixed_even)
            assert {g.root for g in state.factors if g is not state.at(a[0])} <= {g.root for g in stage.factors}
            receipt = {"main":main,"local_sixteen":local,"detached":singles,"receipt":receipts[0],"menu":ledger(stage)}
        tested.append(receipt)

    a = families[0][0]
    fixed_even = [(g,0) for g in families[0][1:]]
    for partner in (outside[-1],outside[0]):
        other = [g for g in outside if g!=partner]
        tail = partner[1:]
        if len(tail)==2:
            extra = [(tail,1)]
        else:
            other.append(tail)
            extra = []
        _, row = update(state,(a[0],partner[0]),lambda f: {"ordinary":[*other,a[1:],f],"families":families[1:]},
                        fixed_even+extra,f"terminal with ordinary {len(partner)}")
        tested.append(row)

    for partner,kind in ((outside[0],"free singleton"),(outside[-1],"guard remainder")):
        if pilot and len(partner)>3:
            continue
        after, receipts = state.copy(), []
        issue = require(after,partner[:2],receipts,f"prepare {kind}")
        other = [g for g in outside if g!=partner]
        tail = partner[2:]
        if len(tail)==1:
            check_factor(after,other,free=tail,families=families)
            check_factor(after,ordinary=(issue,),total=0)
            overlap = ()
        else:
            check_factor(after,other,families=families,guards=((tail,issue),))
            overlap = ((tail[1:],issue),)
        _, row = update(after,(a[0],tail[0]),lambda f: {"ordinary":[*other,a[1:],f],"families":families[1:],"guards":overlap},
                        fixed_even,f"terminal with {kind}")
        row["preparation"] = receipts
        tested.append(row)

    after, receipts = state.copy(), []
    new = require(after,a[:2],receipts,"double in one terminal")
    siblings = families[0][1:]
    measured = project(after,(a[2:],new,*siblings))[0]
    valid = {r | out<<1 | sum(x<<(i+2) for i,x in enumerate(sibling_bits))
             for r,out in product((0,1),repeat=2) for sibling_bits in product((0,1),repeat=len(siblings))
             if (1^r^out)+sum(sibling_bits) <= 1}
    assert measured == valid and len(state.factors) == len(after.factors)
    tested.append({"receipt":receipts[0],"same_family_sign_projection":sorted(measured),"menu":ledger(after)})
    return {"twelve":twelve,"steps":steps,"original":original,"initial_menu":initial,"terminal_trials":tested,
            "pair_type_counts":counts,"pair_type_prices":rates,"outside_part_probability":str(Fraction(n-c,n))}


def guard_launch():
    state,triples,sixes,steps,twelve = launch(2)
    a,b,c,d = sixes
    x = require(state,(a[0],b[0]),steps,"make two ordinary fives")
    y = require(state,(a[1],c[0]),steps,"make an ordinary four")
    return state, [*triples,a[2:],b[1:],c[1:],d,x,y],steps,twelve


def guard_replay(pilot):
    base,ordinary,seed,twelve = guard_launch()
    check_factor(base,ordinary)
    chosen = {s:next(g for g in ordinary if len(g)==s) for s in (3,4,5,6)}
    partner = next(g for g in ordinary if len(g)==5 and g!=chosen[5])
    created = []
    for s in ((6,) if pilot else (3,4,5,6)):
        r = chosen[s][2:]
        others = [g for g in ordinary if g!=chosen[s]]
        if s==3:
            state, trace = base.copy(), []
            x = require(state,chosen[s][:2],trace,"ordinary triple double")
            created.append({"size":s,"creation":trace,"main":check_factor(state,others,free=r),
                            "released":check_factor(state,ordinary=(x,),total=0)})
            continue
        state, creation = update(base,chosen[s][:2],lambda x: {"ordinary":others,"guards":((r,x),)},[],"ordinary double")
        x = tuple(creation["receipt"]["issued"])
        outside = [g for g in others if g!=partner]+[partner[1:]]
        end = r[1:]
        guard_left = ((end,x),) if len(end)>1 else ()
        liberty = end if len(end)==1 else ()
        shifted, hit_r = update(state,(r[0],partner[0]),lambda f: {"ordinary":[*outside,f],"free":liberty,"guards":guard_left},
                                [] if guard_left else [(x,0)],"hit guard remainder")
        odd_pair = [(r,1)] if len(r)==2 else []
        released_tail = [] if odd_pair else [r]
        _, hit_x = update(state,(x[0],partner[0]),lambda f: {"ordinary":[*outside,*released_tail,x[1:],f]},
                          odd_pair,"hit guard six")
        detail = {"size":s,"creation":creation,"remainder_hit":hit_r,"six_hit":hit_x}
        if s==6 and not pilot:
            continued = [*outside,tuple(hit_r["receipt"]["issued"])]
            follow = []
            while len(end)>1:
                new_tail = end[1:]
                cross_partner = continued[-1]
                remain = [*continued[:-1],cross_partner[1:]]
                guard_left = ((new_tail,x),) if len(new_tail)>1 else ()
                liberty = () if guard_left else new_tail
                shifted, same = update(shifted,(end[0],cross_partner[0]),
                                       lambda f:{"ordinary":[*remain,f],"guards":guard_left,"free":liberty},
                                       [] if guard_left else [(x,0)],"shorten the same guard again")
                follow.append(same)
                continued = [*remain,tuple(same["receipt"]["issued"])]
                end = new_tail
            detail["successive_remainder_hits"] = follow
        if s==4:
            _, collision = update(state,r,lambda f: {"ordinary":others,"families":((x,f),)},[],"double on guarded pair")
            detail["exceptional_double"] = collision
        created.append(detail)

    state, receipts, guard_units = base.copy(), [], []
    for s in ((6,) if pilot else (3,4,5,6)):
        r = chosen[s][2:]
        x = require(state,chosen[s][:2],receipts,f"ordinary {s} double for recovery")
        if s==3:
            check_factor(state,ordinary=(x,),total=0)
            lone = r
        else:
            guard_units.append((r,x))
    surviving = [g for g in ordinary if g not in [chosen[s] for s in ((6,) if pilot else (3,4,5,6))]]
    free = () if pilot else lone
    ready = check_factor(state,surviving,free=free,guards=guard_units)
    ready["maximal_interchangeable"] = check_interchanges(state,ready)
    recovered = recover(len(ready["names"]),ready["word_count"])
    expected = (tuple(sum(len(g)==s for g in surviving) for s in (3,4,5,6)),
                tuple(sum(len(r)==s for r,x in guard_units) for s in (2,3,4)),len(free))
    assert recovered == expected
    result = {"seed":seed,"twelve":twelve,"guards":created,"multi_guard_recovery":
              {"steps":receipts,"certificate":ready,"recovered_counts":recovered,"menu":ledger(state)}}
    if not pilot:
        untracked, prefix = base.copy(), []
        first,second = [g for g in ordinary if len(g)==3][:2]
        for group in (first,second):
            x = require(untracked,group[:2],prefix,"make an independent free name")
            check_factor(untracked,ordinary=(x,),total=0)
        outside = [g for g in ordinary if g not in (first,second)]
        pair = first[-1],second[-1]
        check_factor(untracked,outside,free=pair)
        _, free_pair = update(untracked,pair,lambda f:{"ordinary":[*outside,f]},[],"two free names")
        result["two_free_names"] = {"prefix":prefix,"actual":free_pair}
    return result


def recover(size, count):
    powers = {}
    for prime in (2,3,5,7,23,29,31):
        exponent = 0
        while count%prime == 0:
            count //= prime
            exponent += 1
        powers[prime] = exponent
    assert count==1
    a4,a5,a6,g2,g4 = (powers[p] for p in (7,5,31,23,29))
    residual_three = powers[3]-a5
    residual_two = powers[2]+1-a4-a5-a6-3*g2-5*g4
    base_three = residual_three
    base_free = residual_two-base_three
    baseline = base_free+3*base_three+4*a4+5*a5+6*a6+8*g2+10*g4
    g3 = baseline-size
    a3,f = base_three-3*g3,base_free-g3
    assert min(a3,a4,a5,a6,g2,g3,g4,f)>=0
    return (a3,a4,a5,a6),(g2,g3,g4),f


def exact_recovery_panel(bound):
    checked = 0
    for vector in product(range(bound+1),repeat=8):
        a,b,f = vector[:4],vector[4:7],vector[-1]
        if not (a[0] or a[2] or b[1] or f):
            continue
        size = sum(s*n for s,n in zip((3,4,5,6,8,9,10,1),vector,strict=True))
        even,odd = parity_product([*(mixed(s) for s,n in zip((3,4,5,6),a,strict=True) for j in range(n)),
                                   *(guard(s) for s,n in zip((2,3,4),b,strict=True) for j in range(n)),
                                   *((1,1) for j in range(f))])
        assert even == odd and recover(size,even) == (a,b,f)
        checked += 1
    assert guard(3) == parity_product([mixed(3)]*3+[(1,1)])
    global_control = []
    for extra_left,extra_right in (([6],[3,3]),([3,3],[6])):
        # Prepared factors with the same aggregate word count and part sizes.
        left,right = [3,3]+extra_left,[5,5]+extra_right
        counts = [parity_product(mixed(s) for s in part)[0] for part in (left,right)]
        global_control.append({"part_sizes":[sum(left),sum(right)],"local_counts":counts,"whole_count":prod(counts)})
    assert global_control[0]["whole_count"] == global_control[1]["whole_count"]
    assert global_control[0]["local_counts"] != global_control[1]["local_counts"]
    return {"panel_profiles":checked,"ordinary_parity_counts":{s:mixed(s) for s in (3,4,5,6)},
            "guard_parity_counts":{s:guard(s) for s in (1,2,3,4)},
            "prepared_count_only_collision":{"sizes":[18,20],"parity_counts":parity_product([guard(3)]*2),
                                             "choices":["two size-three guards","six triples and two free names"]},
            "unbalanced_control":{"ordinary_six":mixed(6),"unconditioned_half":sum(mixed(6))//2},
            "prepared_global_count_control":global_control}


def family_arithmetic():
    examples = []
    for sizes in ((1,3,49,49),(2,2,32,66)):
        terms = parity_product([family(k) for k in sizes]+[mixed(3)]*2)
        plain = parity_product(family(k) for k in sizes)
        numerator = prod(15+16*k for k in sizes)
        predicted = 18*2**4*30**(sum(sizes)-4)*numerator
        assert terms == (predicted,predicted)
        # A sign list selects at most one position in each family.
        sign_counts = {j:sum(prod(v) for v in combinations(sizes,j)) for j in range(5)}
        examples.append({"sizes":sizes,"terminal_count":sum(sizes),"sign_counts_by_odd_locations":sign_counts,
                         "normalizing_product":numerator,"terminal_words_without_reserves":plain,
                         "words_with_two_mixed_triple_reserves":predicted})
    assert examples[0]["words_with_two_mixed_triple_reserves"] == examples[1]["words_with_two_mixed_triple_reserves"]
    assert examples[0]["terminal_words_without_reserves"] != examples[1]["terminal_words_without_reserves"]

    def quartic(x):
        return (((x+30)*x+272)*x+288)*x-5760

    lo,hi = Fraction(3),Fraction(4)
    for i in range(64):
        mid = (lo+hi)/2
        if quartic(mid)<0:
            lo = mid
        else:
            hi = mid
    x = (lo+hi)/24
    masses = [sum((x+1)*k/(x+k) for k in row["sizes"]) for row in examples]
    left,right = Fraction(1,4),Fraction(1,3)
    difference_lo = 2/((right+1)*(right+2)*(right+3))-2*17**2/((left+32)*(left+49)*(left+66))
    assert difference_lo>0 and masses[1]>masses[0]
    return {"batches":examples,"lambda_interval":[str(lo),str(hi)],
            "mass_midpoint":[float(m) for m in masses],"second_minus_first_midpoint":float(masses[1]-masses[0]),
            "reciprocal_difference_lower_bound":str(difference_lo)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    result = {"batches":family_arithmetic(),"terminal_replay":terminal_replay(args.pilot),
              "guard_replay":guard_replay(args.pilot),"recoveries":exact_recovery_panel(1 if args.pilot else 2)}
    result["resources"] = resources(start)
    result["registration_sha256"] = hashlib.sha256((Path(__file__).parents[1]/"preregistration.md").read_bytes()).hexdigest()
    print(json.dumps(result,separators=(",",":")))


if __name__ == "__main__":
    main()
