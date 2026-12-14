"""Compare recursive orientation masks with successive physical payments."""

import argparse
from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("prepared_22_for_triple", HERE.parent/"scan.py")
S = module_from_spec(SPEC)
SPEC.loader.exec_module(S)
C = S.C


def truth(reading):
    """Use one bit for each assignment, with least names most significant."""
    order = tuple(sorted(reading.names))
    ranks = {n:i for i,n in enumerate(order)}
    width = len(order)
    d = reading.diagram

    @cache
    def fill(node,depth):
        if node < 2:
            return 0 if node == 0 else (1<<(1<<(width-depth)))-1
        name,low,high = d.nodes[node]
        i = ranks[name]
        bits = 1<<(width-i-1)
        result = fill(low,i+1)|(fill(high,i+1)<<bits)
        bits *= 2
        for _ in range(i-depth):
            result |= result << bits
            bits *= 2
        return result

    answer = fill(reading.missing,0)
    fill.cache_clear()
    assert answer.bit_count()==reading.count
    return order,answer


@cache
def low_tape(width,index):
    length = 1<<index
    mask = (1<<length)-1
    period = length*2
    for _ in range(width-index-1):
        mask |= mask<<period
        period *= 2
    return mask


def shift(table,mask,width):
    while mask:
        bit = mask&-mask
        index = bit.bit_length()-1
        lower = table & low_tape(width,index)
        table = (lower<<bit)|((table^lower)>>bit)
        mask ^= bit
    return table


def mask_pair(proxies,pair):
    return proxies[pair[0]]^proxies[pair[1]]


def extend_mask(proxies,rows):
    current = dict(proxies)
    masks = []
    for row in rows:
        masks.append(mask_pair(current,row.pair))
        for name in row.output:
            assert name not in current
            current[name] = current[row.pair[0]]
    return current,tuple(masks)


def safe_pair(row,rows,watch,profiles):
    quiet = [n for n in row.output if profiles[n]==0]
    if len(quiet)>=2:
        return tuple(quiet[:2]),"two unchanging names"
    own_watch = tuple(n for n in watch if n in row.output)
    if len(own_watch)==2:
        assert profiles[own_watch[0]]==profiles[own_watch[1]]
        return own_watch,"two watched names move together"
    assert row is rows[0] and len(rows)==3 and len(own_watch)==1
    assert all(set(later.pair)<=set(row.output) for later in rows[1:])
    for index,later in enumerate(rows[1:],2):
        a,b = later.pair
        if profiles[a]==profiles[b]:
            return (a,b),f"the inputs of payment {index} move together"
    raise AssertionError((row,rows,watch,profiles))


def symbolic(oriented_names,rows,watch):
    """Independently send one watch bit and one choice bit per reverse payment."""
    n = len(rows)
    profiles = dict.fromkeys(oriented_names,0)
    stored = []
    for name in watch:
        profiles[name] ^= 1<<n
    for i in range(n-1,-1,-1):
        row = rows[i]
        receipt = {x:profiles.pop(x) for x in row.output}
        parity = 0
        for x in receipt.values():
            parity ^= x
        x,y = row.pair
        assert x not in profiles and y not in profiles
        profiles[x], profiles[y] = parity^(1<<i), 1<<i
        stored.append((row,receipt))
    return profiles,list(reversed(stored))


def lifting_witness(old_mask,old_order,rows,watch,safe):
    available = old_mask
    bit = available & -available
    old_index = bit.bit_length()-1
    width = len(old_order)
    assignment = {x:(old_index>>(width-i-1))&1 for i,x in enumerate(old_order)}
    history = dict(assignment)
    for row,(opposite,_) in zip(rows,safe,strict=True):
        need = 1 ^ assignment[row.pair[0]] ^ assignment[row.pair[1]]
        for x in row.pair:
            del assignment[x]
        fresh = dict.fromkeys(row.output,0)
        fresh[opposite[0]] = 1
        adjust = next(x for x in row.output if x not in opposite)
        fresh[adjust] = need^1
        assignment.update(fresh)
        history.update(fresh)

    original_words = set()
    for branch in range(1<<(len(rows)+1)):
        current = dict(assignment)
        if branch>>len(rows):
            for x in watch:
                current[x] ^= 1
        for i in range(len(rows)-1,-1,-1):
            row = rows[i]
            bits = [current.pop(x) for x in row.output]
            assert 0 < sum(bits) < 6
            a,b = row.pair
            beta = history[b]^((branch>>i)&1)
            current[a] = 1^(sum(bits)%2)^beta
            current[b] = beta
        found = sum(current[name]<<(width-i-1) for i,name in enumerate(old_order))
        original_words.add(found)
    return old_index,original_words


def support_phase(initial,rows,phase):
    old_order,mask = truth(initial)
    width = len(old_order)
    root = dict(zip(old_order,(1<<i for i in reversed(range(width))),strict=True))
    current = initial
    retained = mask
    support_counts = []
    physical_support = []
    lifting = {}
    negative = 0
    old_masks = ()
    for step in range(len(rows)+1):
        # Recompute the physical menu independently by comparing diagram suffixes.
        physical = C.READER.meeting_pairs(current.diagram,current.missing,current.names)
        memo = {}
        weaker_memo = {}
        proxies,masks = extend_mask(root,rows[:step])
        assert masks == old_masks
        weaker = None
        if step == len(rows) and step:
            weaker = mask
            for vote in old_masks[:-1]:
                weaker &= shift(weaker,vote,width)
        total = 0
        conjectured = set()
        for pair in combinations(sorted(current.names),2):
            pair_mask = mask_pair(proxies,pair)
            if pair_mask not in memo:
                memo[pair_mask] = bool(retained & shift(retained,pair_mask,width))
            if memo[pair_mask]:
                conjectured.add(pair)
            proof_profiles, stored = symbolic(current.names, rows[:step],pair)
            assert set(proof_profiles)==set(old_order)
            columns = tuple(sum(v for x,v in root.items() if proof_profiles[x]&(1<<i))
                            for i in range(step+1))
            assert columns == old_masks+(pair_mask,)
            safe = [safe_pair(row,rows[:step],pair,profile) for row,profile in stored]
            key = safe[0][1] if safe else "no receipt"
            if step==len(rows):
                total += 1
                if pair in physical and key not in lifting:
                    common = retained & shift(retained,pair_mask,width)
                    base, branch_words = lifting_witness(common,old_order,rows,pair,safe)
                    assert all((mask>>x)&1 for x in branch_words)
                    span = {0}
                    for move in old_masks+(pair_mask,):
                        span |= {value^move for value in span}
                    assert branch_words == {base^value for value in span}
                    lifting[key] = {"watch":pair,"opposite_pairs":[list(p) for p,_ in safe],
                                    "old_span_size":len(span),
                                    "first_receipt_profiles":list(stored[0][1].items()) if stored else []}
                if weaker is not None and not memo[pair_mask]:
                    if pair_mask not in weaker_memo:
                        weaker_memo[pair_mask] = bool(weaker & shift(weaker,pair_mask,width))
                    negative += weaker_memo[pair_mask]
        assert conjectured == physical, (phase,step, "missed", sorted(physical-conjectured)[:4],
                                                "extra",sorted(conjectured-physical)[:4])
        support_counts.append({"paid":step, "active_names":len(current.names),
                               "pairs_tested":len(current.names)*(len(current.names)-1)//2,
                               "offered_pairs":len(physical),"distinct_old_masks":len(memo)})
        physical_support.append(physical)
        if step==len(rows):
            assert total==support_counts[-1]["pairs_tested"]
            break
        row = rows[step]
        paid_mask = mask_pair(proxies,row.pair)
        retained &= shift(retained,paid_mask,width)
        old_masks += (paid_mask,)
        assert tuple(sorted(row.pair)) in physical and retained
        current = current.advance(row)
        assert current is not None
    return physical_support[-1],{"moves_and_watches":support_counts,"lift_certificates":lifting,
                                  "false_offers_without_last_orientation":negative}


def conditioned_cut(actual,omitted):
    """The omitted exterior couples to the acting names only by their total parity."""
    assert actual.names <= omitted.names
    outside = omitted.names-actual.names
    d = C.DIAGRAM()
    old = omitted.diagram.copy_to(omitted.missing,d)
    for bit in (0,1):
        same = d.both(old,d.parity(actual.names,bit))
        assert same
        here = C.Reading(omitted.names,d,same)
        product_state = C.joined((here.projected(actual.names),here.projected(outside)))
        assert product_state.missing == d.copy_to(same,product_state.diagram)
    return omitted.projected(actual.names)


def initialize():
    ledger = json.loads((HERE.parent/"discovery.json").read_text())
    base,book = C.seed()
    preparation = S.record_rows(ledger["candidates"][124])[:-1]
    parts,missing,_ = S.prefix(book.entries[0],preparation)
    actual = next(p for p in parts if len(p.names)==22)
    return base,preparation,actual,conditioned_cut(actual,missing),ledger


def fixtures(actual,ledger):
    first_by_table = {}
    for record in ledger["discovery"]["first_payments"]:
        first_by_table.setdefault(record["prepayment_missing_count_at_26"],record["first"])
    assert len(first_by_table)==4
    for index,first in enumerate(first_by_table.values(),1):
        a = C.R.step("family 6",first["paid"],first["issued"][0])
        assert len(C.split(actual.advance(a)))==1
        old = sorted(actual.names-set(a.pair))
        f = a.output
        cases = (
            ("two later doubles in the first six", f[:2], (f[2],f[3])),
            ("double in the second six", f[:2], (255,256)),
            ("cross the second six back into the first", f[:2], (255,f[2])),
            ("first six crossed in the second service", (f[0],old[0]), (f[1],f[2])),
        )
        for label,second,third in cases:
            b = C.R.step("family 7",second,255)
            c = C.R.step("family 8",third,261)
            yield f"table {index}, {label}",(a,b,c)
    for index,kind in enumerate((134,139,142,146),1):
        saved = ledger["candidates"][kind]["correspondence"][-2:]
        a,b = tuple(C.R.step(f"family {6+i}",row["paid"],row["issued"][0]) for i,row in enumerate(saved))
        interim = actual.advance(a).advance(b)
        group = min(C.split(interim),key=lambda p:len(p.names))
        assert len(C.split(interim))>1
        c = C.R.step("family 8",sorted(group.names)[:2],261)
        yield f"table {index}, service in a separated part",(a,b,c)


def physical_checks(base,prep,rows,actual,omitted):
    full = base+prep+rows
    alternate = C.CHECK.raw_tape(full,("f",))
    plain = C.CHECK.raw_tape(full)
    assert plain[1] is None and alternate[1] is None
    differing = tuple(sorted(omitted-actual))
    present = tuple(sorted(actual & omitted))
    tests = []
    if differing:
        tests.append(differing[0])
    if present:
        tests.append(present[0])
    result = []
    for watch in tests:
        observed = [C.CHECK.MissingQuery(cuts[-1]).offered(watch) for cuts,_ in (plain,alternate)]
        assert observed == [watch in actual,watch in omitted]
        result.append({"watch":watch,"actual":observed[0],"withheld_35":observed[1]})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    args = parser.parse_args()
    base,prep,actual,omitted,ledger = initialize()
    records = {}
    raw_scopes = set()
    for label,tape in fixtures(actual,ledger):
        a,x = support_phase(actual,tape,"actual")
        b,y = support_phase(omitted,tape,"withheld 35")
        record = {"retained_payments":[C.serial(row) for row in tape],"actual":x,"withheld_35":y}
        if not records or (a!=b and "different" not in raw_scopes):
            raw_scopes.add("different" if a!=b else "same")
            record["raw_full_seed_controls"] = physical_checks(base,prep,tape,a,b)
        records[label] = record
        if args.pilot:
            break
    print(json.dumps({"original_names":sorted(actual.names),"actual_missing_words":actual.count,
                      "omitted_projected_missing_words":omitted.count,"tapes":records},indent=2))


if __name__ == "__main__":
    main()
