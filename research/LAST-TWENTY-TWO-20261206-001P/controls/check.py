"""Independently check the fixed conditional-component and projection controls."""

from collections import defaultdict, deque
from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from pathlib import Path
from time import process_time

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
J = ROOT / "artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json"
DOUBLE = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/recursive/two_copies.json"
BRIDGE = ROOT / "research/GROWN-LOWER-SUPPLY-20261206-001Q/paid_check/bridge.json"
NATIVE = ROOT / ("artifacts/GROWN-LOWER-SUPPLY-20261206-001D/GROWN-LOWER-SUPPLY-20261206-001D-E001_older_words/"
                 "paid_native/stream-0-51-48006-113019.json.gz")


def load(path):
    stored = path.read_bytes()
    return json.loads(gzip.decompress(stored) if path.suffix == ".gz" else stored), sha256(stored).hexdigest()


def clauses(rows):
    return [[s*(v+1) for v in row] for row in rows for s in (1,-1)]


def pin(v, b):
    return (v+1) * (2*b-1)


def table(board, axes, fixed=()):
    basic = [pin(v,b) for v,b in fixed]
    return {"".join(map(str,word)) for word in product((0,1),repeat=len(axes))
            if board.solve(assumptions=basic+[pin(v,b) for v,b in zip(axes,word,strict=True)])}


def pieces(rows, left, right, r, required):
    """Keep knot vertices and all of their other incident names after fixing r."""
    adj = defaultdict(set)
    for i,row in enumerate(rows):
        for v in row:
            if v == r:
                continue
            a,b = (0,v),(1,i)
            adj[a].add(b)
            adj[b].add(a)
    labels, components = {}, []
    for stem in sorted(adj):
        if stem in labels:
            continue
        stack, body = [stem], []
        labels[stem] = len(components)
        while stack:
            u = stack.pop()
            body.append(u)
            for v in sorted(adj[u]):
                if v not in labels:
                    labels[v] = labels[stem]
                    stack.append(v)
        components.append(body)
    def route(a, b):
        todo, previous = deque(sorted(a)), {v: None for v in a}
        while todo:
            u = todo.popleft()
            if u in b:
                path = []
                while u is not None:
                    path.append(u[1] if u[0] == 0 else {"written_knot": rows[u[1]], "zero_based_row":u[1]})
                    u = previous[u]
                return list(reversed(path))
            for v in sorted(adj[u]):
                if v not in previous:
                    previous[v]=u
                    todo.append(v)
        return None
    def compare(a,b):
        la, lb = ({labels.get(v,v) for v in axis} for axis in (a,b))
        return {"disjoint_components":la.isdisjoint(lb),"witness_route":route(a,b)}
    measured = compare({(0,v) for v in left if v!=r},{(0,v) for v in right if v!=r})
    marks = compare({(1,i) for i in required[0]}, {(1,i) for i in required[1]})
    return {"private_measured_names":measured,"required_knot_vertices":marks,
            "component_sizes_names_knots": [[sum(v[0]==0 for v in row),sum(v[0]==1 for v in row)] for row in components]}


def comparison(rows, left, right, r, required):
    assert set(left)&set(right)=={r}
    a,b = (tuple(v for v in side if v != r) for side in (left,right))
    result = []
    with Cadical195(bootstrap_with=clauses(rows)) as board:
        for t in (0,1):
            local_a = table(board,a,((r,t),))
            local_b = table(board,b,((r,t),))
            flat = table(board,a+b,((r,t),))
            independent = {u+v for u in local_a for v in local_b}
            assert flat <= independent
            assert {w[:len(a)] for w in flat} == local_a and {w[len(a):] for w in flat} == local_b
            holes = sorted(independent-flat)
            result.append({"r":t,"left":len(local_a),"right":len(local_b),"product":len(independent),"joint":len(flat),
                           "product_equals_joint":not holes,"locally_full":[len(local_a)==1<<len(a),len(local_b)==1<<len(b)],
                           "missing_from_product_count":len(holes),"example_missing_from_product":holes[:8]})
    return {"r":r, "left_private":a,"right_private":b,"full_conditioned_incidence":pieces(rows,left,right,r,required),"slices":result}


def append(rows, move):
    pair, third, fresh = move
    active = {v for k in rows for v in k}
    assert (third not in active) == fresh and any(set(pair) <= set(k) for k in rows)
    new = tuple(sorted((*pair,third)))
    assert len(set(new)) == 3 and new not in rows
    return rows + (new,)


def native_gate(rows):
    active = sorted({v for k in rows for v in k})
    written = set(rows)
    count = 0
    with Cadical195(bootstrap_with=clauses(rows)) as board:
        for a,b,c in combinations(active,3):
            asked = ((0,0,1),(0,1,0),(0,1,1))
            if (a,b,c) not in written:
                asked += ((0,0,0),)
            assert all(board.solve(assumptions=[pin(v,k) for v,k in zip((a,b,c),word,strict=True)]) for word in asked)
            count += 1
    return count


def upper(rows, offers, axes, holes):
    for move in offers[:-1]:
        rows = append(rows,move)
    final = append(rows,offers[-1])
    with Cadical195(bootstrap_with=clauses(rows)) as before, Cadical195(bootstrap_with=clauses(final)) as after:
        a,b = table(before,axes),table(after,axes)
    assert a-b == set(holes)
    return {"offers_with_held_payers_checked":len(offers),"before":len(a),"after":len(b),"lost":sorted(a-b)}


def two_copies():
    j, j_sha = load(J)
    ref, ref_sha = load(DOUBLE)
    saved, bridge_sha = load(BRIDGE)
    assert j_sha == "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
    assert ref_sha == saved["source_hashes"]["two_copy_real_receipt"]["sha256"] and saved["passes"]
    base = tuple(map(tuple,j["base"]))
    maps = dict(zip((v for v in range(27) if v != 11),range(27,53),strict=True)) | {11:11}
    right = tuple(tuple(sorted(maps[v] for v in row)) for row in base)
    doubled = base+right
    left_axes, right_axes = ref["axes"][:6], [11,*ref["axes"][6:-1]]
    cuts = ref["cuts"][:4],ref["cuts"][4:]
    offer = ((11,21),47,False)
    bridged = append(doubled,offer)
    assert bridged[-1] == tuple(saved["bridge"])
    result = {"J_sha256":j_sha,"doubled_receipt_sha256":ref_sha,"bridge_receipt_sha256":bridge_sha}
    for label,ending in (("supplied",doubled),("paid_bridge",bridged)):
        result[label] = comparison(ending,left_axes,right_axes,11,cuts)
        result[label]["full_intact_lower_gate_triples"] = native_gate(ending)
        result[label]["upper"] = upper(ending,ref["tape"],ref["axes"],ref["expected_signed_holes"])
        assert [x["joint"] for x in result[label]["slices"]] == [1024,1024]
    gates = []
    for c in ref["cuts"]:
        reduced = doubled[:c]+doubled[c+1:]
        donors = [i for i,row in enumerate(doubled) if i!=c and {11,21}<=set(row)]
        assert donors and saved["lower"][f"lower_{c}"]["payer"] == [11,21]
        terminal = append(reduced,offer)
        gates.append({"omitted_zero_based_row":c,"retained_bridge_payer_donors_in_old_numbering":donors,"triples_checked":native_gate(terminal)})
    for sign, row in enumerate(saved["strict_signed_lower_returns"]):
        for i, returned in enumerate(row["returns"]):
            st = int(returned["input_hex"],16)
            cut = returned["lower_index"]
            assert cut == ref["cuts"][i]
            broken = [j for j,k in enumerate(bridged) if len({st>>v&1 for v in k})==1]
            assert broken == [cut]
            h = (21,19,22,18,47,45,48,44)
            assert [st>>v&1 for v in h] == [int(i!=j)^sign for j in range(8)]
    local_opposite = []
    for side, local_axes, name in ((base,left_axes,21),(right,right_axes,47)):
        with Cadical195(bootstrap_with=clauses(side)) as board:
            local_opposite.append([len(table(board,[x for x in local_axes if x!=11],((11,s),(name,1-s)))) for s in (0,1)])
    assert local_opposite == [[32,32],[32,32]]
    result["opposite_bridge_hidden_available_on_local_words_by_sign"] = local_opposite
    result["paid_bridge_lower_cut_gates"] = gates
    result["paid_bridge_original_hidden_returns_checked"] = 16
    return result


def native():
    doc, sha = load(NATIVE)
    assert sha == "8f931cb2fbff02d01422ce4ceaddd02f7af985c27ad2dfdebc7a8e847ab18215"
    read = doc["results"][0]
    winner = read["top"]["winner"]
    proposal, paid = winner["proposal"], winner["paid"]
    offers = proposal["tape"]
    base = tuple(map(tuple,paid["literal"]["intact"]["stage"][:-len(offers)]))
    receipt = doc["source_receipt"]
    source, source_hash = load(ROOT/receipt["path"])
    assert source_hash == receipt["sha256"]
    indices = receipt["physical_name_for_original_index"]
    physical = tuple(tuple(indices[v] for v in row) for row in base)
    assert physical == tuple(map(tuple,source["all_retained_raw_knots"][:len(base)])) and len(base)==152
    raw_shapes = tuple(tuple(indices[v] for v in p["axes"] if v < doc["n"]) for p in proposal["parents"])
    cuts = tuple(p["cuts"] for p in proposal["parents"])
    r = indices[read["shared_public_original_and_value"][0]]
    result = comparison(physical,*raw_shapes,r,cuts)
    assert [row["joint"] for row in result["slices"]] == [512,512]
    assert not result["full_conditioned_incidence"]["private_measured_names"]["disjoint_components"]
    result.update({"receipt_sha256":sha,"original_growth_sha256":source_hash,"native_lower_gate_triples":native_gate(physical),
                   "upper":upper(base,offers,proposal["axes"],proposal["losses"])})
    return result


def elementary():
    forms = ("acx","adx","bcx","bdx","ady","bdz")
    pay = ("ax","cx","bx","ad","bd")
    values = dict(zip("abcdxyz",range(7),strict=True))
    code = lambda word: tuple(sorted(values[name] for name in word))
    base = (code(forms[0]),)
    gates = [native_gate(base)]
    for law,payer in zip(forms[1:],pay,strict=True):
        a = next(v for v in code(law) if v not in code(payer))
        base = append(base,(code(payer),a,a not in {v for row in base for v in row}))
        gates.append(native_gate(base))
    a,b = code("ac"),code("abd")
    assert all(not set(row)<=set(a+b) for row in base)
    picked = (base[0],base[4],base[5])
    selection = comparison(picked,a,b,values["a"],((0,),(1,2)))
    actual = comparison(base,a,b,values["a"],((0,),(4,5)))
    assert all(row["joint"]==row["product"]==8 for row in selection["slices"])
    assert all(row["joint"]==6 and row["product"]==8 and all(row["locally_full"]) for row in actual["slices"])
    return {"names":values,"written":forms,"payers_after_founder":pay,"whole_prefix_ternary_checks":gates,
            "selected_supports_only":selection,"full_native_roster":actual,"wholly_measured_written_knots":0}


def main():
    started = process_time()
    result = {"supplied_and_bridge":two_copies(),"native_51":native(),"false_positive_selected_supports":elementary()}
    result["cpu_seconds"]=round(process_time()-started,3)
    (HERE/"checks.json").write_text(json.dumps(result,indent=2)+"\n")
    for k in ("native_51","false_positive_selected_supports"):
        print(k,(result[k].get("full_native_roster") or result[k])["slices"])
    print("CPU seconds",result["cpu_seconds"])


if __name__ == "__main__":
    main()
