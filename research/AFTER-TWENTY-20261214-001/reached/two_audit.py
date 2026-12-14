"""Literal missing-word and rational checks of the refined two-service bills."""

import argparse
from fractions import Fraction
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from math import ceil, comb
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ESTIMATE = HERE.parent/"estimate"
OLD = HERE.parents[1]/"OFFERED-RETURNS-20261214-001"
SPEC = spec_from_file_location("actual_size_packing", OLD/"sizes/sizes.py")
PACK = module_from_spec(SPEC)
SPEC.loader.exec_module(PACK)
sys.path.insert(0,str(HERE.parents[1]/"SMALL-RETURNS-20261213-001/sources"))
from signatures import missing, project, restrict

ISSUE = 1<<20
NEXT = 1<<21


@cache
def bits(n):
    full = (1<<(1<<n))-1
    high = tuple(full-full//((1<<(1<<i))+1) for i in range(n))
    return full,high


def flip(word,index,width):
    _,high = bits(width)
    shift = 1<<index
    return ((word&~high[index])<<shift) | ((word&high[index])>>shift)


def offered(table,names,x,y):
    width = len(names)
    return bool(table & flip(flip(table,names.index(x),width),names.index(y),width))


def birth(table,names,pair,start):
    width = len(names)
    a,b = sorted(names.index(x) for x in pair)
    modes = []
    for x,y in product((0,1),repeat=2):
        modes.append(restrict(restrict(table,b,y,width),a,x,width-1))
    even,odd = modes[0]&modes[3], modes[1]&modes[2]
    assert even or odd
    block_bits = 1<<(width-2)
    rows = [0 if fresh in (0,63) else (even if fresh.bit_count()%2 else odd) for fresh in range(64)]
    if block_bits < 8:
        table_after = sum(row<<(i*block_bits) for i,row in enumerate(rows))
    else:
        packet = b"".join(row.to_bytes(block_bits//8,"little") for row in rows)
        table_after = int.from_bytes(packet,"little")
    return table_after, tuple(x for x in names if x not in pair)+tuple(range(start,start+6))


def projection(table,names,kept):
    return project(table,{i for i,x in enumerate(names) if x not in kept},len(names))


def shape_groups(shape):
    result = []
    scope = 0
    site = 0

    def visit(node,has_parent):
        nonlocal scope,site
        _,kind,r,children = node
        group_tag = 1<<site if r==6 and kind==0 and len(children)+has_parent==1 else 0
        if r:
            result.append((tuple(range(scope,scope+r)),group_tag))
        scope += r
        site += 1
        for child in children:
            visit(child,True)

    visit(shape,False)
    return result


def group_orbits(groups):
    for i,(g,f) in enumerate(groups):
        if len(g)>1:
            yield g[:2],comb(len(g),2),f
        for h,t in groups[i+1:]:
            yield (g[0],h[0]),len(g)*len(h),f|t


def after_groups(groups,pair,start,new_flag):
    result = [(tuple(range(start,start+6)),new_flag)]
    for names,tag in groups:
        left = tuple(n for n in names if n not in pair)
        if left:
            result.append((left,tag if left==names else 0))
    return result


def literal_parts(table,names,groups):
    offers = {}
    n = len(names)
    placement = {x:i for i,x in enumerate(names)}
    flips = {g[0]:flip(table,placement[g[0]],n) for g,f in groups}
    for (x,y),_,_ in group_orbits(groups):
        offers[x,y] = bool(table & flip(flips[x],placement[y],n))
    remaining = set(range(len(groups)))
    parts = {}
    while remaining:
        first = min(remaining)
        x = groups[first][0][0]
        found = {first}|{i for i in remaining-{first} if offers[x,groups[i][0][0]]}
        for i,j in combinations(sorted(found),2):
            assert offers[groups[i][0][0],groups[j][0][0]]
        for i in found:
            for j in remaining-found:
                a,b = sorted((i,j))
                assert not offers[groups[a][0][0],groups[b][0][0]]
        for i in found:
            g,_ = groups[i]
            if len(g)>1:
                assert offers[g[:2]]
        key = frozenset(x for i in found for x in groups[i][0])
        parts[key] = sum(groups[i][1] for i in found)
        remaining.difference_update(found)
    return parts


def decoded(parts):
    decoded_parts = {}
    for size,tags,groups in parts:
        names = frozenset(x for start,length,_ in groups for x in range(start,start+length))
        assert len(names)==size and tags==sum(flag for _,_,flag in groups)
        decoded_parts[names] = tags
    return decoded_parts


def helper_fiber(table,names,inspected):
    rows = {}
    locations = [names.index(n) for n in sorted(inspected)]
    assert len(locations)==6
    for word in range(64):
        end = table
        width = len(names)
        for i,place in reversed(list(enumerate(locations))):
            end = restrict(end, place, (word>>i)&1, width)
            width -= 1
        if word in (0,63):
            assert end==0
        else:
            key = word.bit_count()%2
            assert rows.setdefault(key,end)==end
    assert any(rows.values())


def read_prices(raw):
    cost = {}
    for line in raw.decode().splitlines():
        key,amount = line.split()
        cost[key] = int(amount)
    return cost


def audit_prices():
    prices = {"T":12000,"rho":987}
    for size in range(2,29,2):
        prices[f"U{size}"] = 1000+11*size
        prices[f"V{size}"] = 1000+7*size
        prices[f"F{size}"] = prices[f"U{size}"]-19
        prices[f"R{size}"] = prices[f"V{size}"]-13
    return "".join(f"{key} {value}\n" for key,value in prices.items()).encode()


def effective(size,protected,helpers,price):
    if protected and size <= 8:
        return 0
    normal = price[f"{'V' if protected else 'U'}{size}"]
    if helpers:
        return min(normal,price.get(f"{'R' if protected else 'F'}{size}",normal))
    return normal


def limit(parts, mark, initial, price):
    protected = [len(names) for names,tag in parts.items() if mark & tag]
    assert len(protected)<=1
    c = protected[0] if protected else 0
    if c == 6:
        return 0
    bill = 0
    for names,tag in parts.items():
        w = bool(tag&mark)
        n = len(names)
        value = effective(n,w,tag&~mark,price)
        if initial and not w and c>8:
            value = ceil(value*(1-Fraction(4*c-34,(c-1)*(n+c))))
        bill += value
    return ceil(Fraction(bill*1000,price["rho"])) if initial else bill


def crosses_old(parts, mark, new):
    return sum(len(names)>6*(bool(tag&mark)+bool(tag&new)) for names,tag in parts.items()) >= 2


def conditional_bill(owned,entries,mark,fresh,price):
    size = len(owned[0])
    here = bool(owned[1]&mark)
    if here and size <= 8:
        return 0
    total,due = 0,0
    for pair,weights,hit,parts,restored in entries:
        if hit&mark:
            continue
        total += weights
        charge = limit(parts,mark,False,price)
        if (restored if fresh else crosses_old(parts,mark,NEXT)):
            assert size <= 20
            charge += min(price["T"],limit(parts,NEXT,True,price))
        due += weights*charge
    assert total==comb(size-(6 if here else 0),2)
    return ceil(Fraction(due,comb(size,2) if here else (size+8)*(size-1)//2))


def audit_case(shape,paid,native,price):
    n = shape[0]
    roster = tuple(range(n))
    old = missing(shape,roster)
    first_groups = after_groups(shape_groups(shape),paid,20,ISSUE)
    updated,names = birth(old,roster,paid,20)
    before = literal_parts(updated,names,first_groups)
    assert before == decoded(native["first"]), (shape,paid,before,native["first"])
    quiet = bool(native["transparent"])
    if quiet:
        new_part = next(part for part,marks in before.items() if marks&ISSUE)
        old_names = new_part.intersection(roster)
        assert projection(old,roster,old_names)==projection(updated,names,old_names)
    helpers = []
    for group,flag in first_groups:
        if flag:
            helper_fiber(updated,names,group)
            helpers.append(group)
    seconds,restorations,unavailable,ceilings = 0,0,0,0
    second_helper = False
    for spec,expected in zip(native["first"],native["pieces"],strict=True):
        owned,owned_mark = next(iter(decoded([spec]).items()))
        held = [(g,t) for g,t in first_groups if set(g)<=owned]
        existing = tuple(sorted(owned))
        actual_before = projection(updated,names,existing)
        entries = []
        for (pair,multiplicity,touched), native_row in zip(group_orbits(held),expected["seconds"],strict=True):
            assert list(pair)+[multiplicity,touched] == native_row[:4]
            old_parts = after_groups(held,pair,26,NEXT)
            actual_after,remaining = birth(actual_before,existing,pair,26)
            parts = literal_parts(actual_after,remaining,old_parts)
            assert parts==decoded(native_row[5]), (shape,paid,pair,parts,native_row)
            lost_candidates = [(x,y) for a,b in combinations(parts,2) for x in a for y in b if x<n and y<n]
            restored = False
            unavailable_input = not set(pair)<=set(roster)
            assert unavailable_input == bool(touched&ISSUE)
            if unavailable_input:
                unavailable += multiplicity
            elif lost_candidates:
                omitted,names_omit = birth(old,roster,pair,26)
                restored = any(offered(old,roster,x,y) and offered(omitted,names_omit,x,y) for x,y in lost_candidates)
            assert restored==bool(native_row[4]), (shape,paid,pair,lost_candidates)
            if restored:
                restorations += multiplicity
            if not second_helper:
                for group,tag in old_parts:
                    if tag and not(tag&NEXT):
                        helper_fiber(actual_after,remaining,group)
                        second_helper = True
                        break
            entries.append((pair,multiplicity,touched,parts,restored))
            seconds += 1
        assert sum(x[1] for x in entries)==comb(len(owned),2)
        assert expected["estimates"], (shape, paid, owned)
        for mark,fresh,cost in expected["estimates"]:
            independent = conditional_bill((owned,owned_mark),entries,mark,bool(fresh),price)
            assert cost==independent, (shape,paid,owned,mark,cost,independent)
            ceilings += 1
    return {"first_paid":paid,"first_parts":sorted(map(len,before)),"transparent_checked":quiet,
            "first_intact_sixes":len(helpers),"second_intact_six_checked":second_helper,
            "second_paid_representatives":seconds,"second_named_restorations":restorations,
            "second_named_unavailable_on_first_omission":unavailable,"rational_bills":ceilings}


def choose_shapes(n,executable,first_only):
    shapes = tuple(PACK.all_shapes(n))
    supported = [i for i,s in enumerate(shapes) if sum(bool(f) for _,f in shape_groups(s)) >= (1 if n==12 else 2)]
    candidates = []
    for serial in (supported[0],supported[-1]):
        groups = shape_groups(shapes[serial])
        protect = next(flag for _,flag in groups if flag)
        exterior = [pair for pair,_,mark in group_orbits(groups) if not(mark&protect)]
        candidates.append((serial,exterior[0]))
        marked = [pair for pair,_,mark in group_orbits(groups) if mark&protect]
        candidates.append((serial,marked[-1]))
    if first_only:
        return shapes,candidates[:1]
    payload = bytearray()
    for shape in shapes:
        PACK.append_shape(shape,payload)
    for mode in ("find","quiet"):
        found = native(executable,n,mode,payload).split()
        if found:
            index,a,b = map(int,found)
            candidates.append((index,(a,b)))
    return shapes,list(dict.fromkeys(candidates))


def native(executable,width,mode,payload):
    checked = subprocess.run([str(executable),str(width),str(mode)],input=payload,capture_output=True)
    if checked.returncode:
        raise RuntimeError(checked.stderr.decode())
    return checked.stdout


def build(directory):
    source = (ESTIMATE/"two.cpp").read_bytes()
    entry = '#include "../compatible/next.cpp"'
    local = (ESTIMATE.parent/"compatible/next.cpp").resolve()
    compiled = source.decode().replace(entry,f'#include "{local}"\n#define main upstream_main',1)
    assert compiled != source.decode()
    (directory/"two_under_audit.inc").write_text(compiled)
    target = directory/"audit"
    subprocess.run(["g++","-O3","-std=c++20","-Wno-subobject-linkage","-Wno-return-type",
                    "-I",str(directory),str(HERE/"two_audit.cpp"),"-o",str(target)],check=True)
    return target,sha256(source).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width",type=int,nargs="+",default=(12,14),choices=(12,14))
    parser.add_argument("--pilot",action="store_true")
    vector = parser.add_mutually_exclusive_group()
    vector.add_argument("--prices",type=Path,default=ESTIMATE/"prices.txt")
    vector.add_argument("--synthetic-prices",action="store_true")
    options = parser.parse_args()
    price_blob = audit_prices() if options.synthetic_prices else options.prices.read_bytes()
    price = read_prices(price_blob)
    result = {}
    with TemporaryDirectory(prefix="two-audit-",dir=HERE) as workspace:
        directory = Path(workspace)
        executable,source_digest = build(directory)
        captured = directory/"prices"
        captured.write_bytes(price_blob)
        for n in options.width:
            shapes,cases = choose_shapes(n,executable,options.pilot)
            outgoing = bytearray()
            for serial,(a,b) in cases:
                outgoing.extend((a+1,b+1))
                PACK.append_shape(shapes[serial],outgoing)
            rows = [json.loads(line) for line in native(executable,n,captured,outgoing).splitlines()]
            results = []
            for (serial,pair),case_native in zip(cases,rows,strict=True):
                audited = audit_case(shapes[serial],pair,case_native,price)
                audited["description_index"] = serial
                results.append(audited)
            result[n] = results
    print(json.dumps({"estimate_source_sha256":source_digest,"price_sha256":sha256(price_blob).hexdigest(),
                      "literal_cases":result},indent=2))


if __name__ == "__main__":
    main()
