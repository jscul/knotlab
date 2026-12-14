"""Two named releases and bounded physical continuations on one daughter."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("reached_discovery_for_release", HERE/"discover.py")
D = module_from_spec(SPEC)
SPEC.loader.exec_module(D)
C, FRESH = D.C, D.FRESH


def writer(previous, base_names):
    rows = list(previous)

    def pay(pair):
        row = C.R.step(f"family {len(rows)+1}", pair, base_names + 6*len(rows))
        rows.append(row)
        return row.output

    return rows, pay


def wide_twenty(previous, base_names):
    # The earlier fourteen with its marked residual-to-six payment leaves
    # the one whole six from which the known two-terminal release starts.
    root = next(tuple(sorted(p.names)) for p in previous.children if len(p.names)==6)
    rows, pay = writer(previous.tail, base_names)
    b = pay(root[:2])
    c = pay((root[2], b[0]))
    q = pay((root[3], b[1]))
    k = pay(b[2:4])
    a, spare = b[4:]
    i = pay(c[:2])
    j = pay(c[2:4])
    f = pay(c[4:])
    pay((i[0],j[0]))
    pay((i[1],f[0]))
    bq = pay(q[:2])
    left = pay(q[2:4])
    right = pay(q[4:])
    private = pay(bq[:2])
    s = pay(bq[2:4])
    t = pay(private[:2])
    w = pay((bq[4],private[2]))
    pay((t[0],w[0]))
    pay((s[0],private[3]))
    pay((a,k[0]))
    return tuple(rows), {"old": (a,spare), "six":k, "left":left, "right":right, "watch":(left[0],right[0])}


def wide_twenty_four(base_names):
    rows, pay = writer((), base_names)
    q = pay((151,152))
    b = pay(q[:2])
    c = pay(q[2:4])
    f = pay(q[4:])
    private = pay(b[:2])
    left = pay(b[2:4])
    right = pay(b[4:])
    i = pay(private[:2])
    j = pay(private[2:4])
    n = pay((i[0],j[0]))
    pay((private[4],n[1]))
    pay((left[0],right[0]))
    return tuple(rows), {"groups":(left,right,c,f), "watch":(c[1],f[1])}


def make_twenty_two(pay, entrance):
    a = pay(entrance[:2])
    b = pay(entrance[2:4])
    spectator = pay(entrance[4:])
    advanced = pay(spectator[:2])
    pay((a[0],b[0]))
    return {"prepared_ten":(spectator[2:],advanced), "other_sixes":(a,b), "watch":(spectator[2],a[1])}


def wide_twenty_two(base_names):
    rows, pay = writer((),base_names)
    entrance = pay((151,152))
    recipe = make_twenty_two(pay,entrance)
    return tuple(rows), recipe


def wide_table(acting, recipe):
    d = C.DIAGRAM()
    root = acting.diagram.copy_to(acting.missing,d)
    if "groups" in recipe:
        groups = recipe["groups"]
        modes = [d.all(d.parity(g,int(i==j)) for j,g in enumerate(groups)) for i in range(len(groups))]
        expected = d.all((d.any(modes),*(d.weight(g,range(1,6)) for g in groups)))
    elif "prepared_ten" in recipe:
        old, advanced = recipe["prepared_ten"]
        left,right = recipe["other_sixes"]
        q_odd = d.parity(old+advanced,0)
        left_odd, right_odd = (d.parity(g,1) for g in (left,right))
        flags = (q_odd,left_odd,right_odd)
        modes = [d.all(z if i==j else d.negate(z) for j,z in enumerate(flags)) for i in range(3)]
        expected = d.all((d.any(modes),d.either(q_odd,d.weight(old,range(1,4))),
                          *(d.weight(g,range(1,6)) for g in (left,right,advanced))))
    else:
        k, left, right = (recipe[name] for name in ("six","left","right"))
        expected = d.all((d.parity(acting.names,0),
                          d.either(d.parity(recipe["old"],1),d.parity(k,0)),
                          d.negate(d.both(d.parity(left,1),d.parity(right,1))),
                          *(d.weight(g,range(1,6)) for g in (k,left,right))))
    assert root == expected


def named_path(root, rows):
    physical = root.children
    mass = Fraction(1)
    for row in rows:
        part = next(p for p in physical if set(row.pair) <= p.names)
        mass *= Fraction(2, sum(len(p.names) for p in physical)*(len(part.names)-1))
        children, _ = D.step_factors(part,row)
        physical = tuple(p for p in physical if p is not part)+children
    return mass


def confirm(base, book, rows, recipe):
    acting, children, causes, _ = D.full_comparison(book.entries[0],rows)
    assert causes
    wide_table(acting,recipe)
    full = base+rows
    actual = C.CHECK.raw_tape(full)
    assert actual[1] is None
    watch = tuple(sorted(recipe["watch"]))
    audit = C.CHECK.raw_comparison(actual,len(full),watch)
    assert audit["watch_before_after"] == ["written","refused"]
    checks = {}
    for cause, _, _ in causes:
        omit = "f" if cause==0 else rows[cause-1].role
        changed = C.CHECK.raw_tape(full,(omit,))
        assert changed[1] is None
        verdict = C.CHECK.raw_comparison(changed,len(full),watch)
        checks[cause] = verdict["watch_before_after"]
    assert ["written","written"] in checks.values()
    number = book.read(acting,rows[-1],children,rows,causes)
    return book.entries[number], {"width":len(acting.names), "watch":watch,
                                  "actual":audit["watch_before_after"], "omissions":checks,
                                  "named_path_probability":named_path(book.entries[0],rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE/"service-five.json")
    parser.add_argument("--focus", type=int, nargs="*", choices=(6,12))
    parser.add_argument("--fresh", type=int, default=0)
    parser.add_argument("--progress", action="store_true")
    options = parser.parse_args()
    inherited = json.loads(options.input.read_text())
    base, book = FRESH.reload_candidates(inherited)
    first_name = base[-1].output[-1]+1
    limit_before = len(book.entries)
    records, focal = {}, {}
    means = inherited.get("fixed_family_restarts", {}).copy()
    releases = tuple(confirm(base,book,*example) for example in
                     (wide_twenty(book.entries[18],first_name),wide_twenty_two(first_name),wide_twenty_four(first_name)))
    for item, validated in releases:
        records[item.number] = validated
        if options.fresh:
            trial = FRESH.FixedRank(item,options.fresh,item.paid.output[-1]+1)
            means[item.number] = trial.run()
            means[item.number]["first_return_witness"] = FRESH.raw_return(base,item,trial.first_hit)
        if options.progress:
            print(f"Verified the named {validated['width']}-name release.",file=sys.stderr,flush=True)
    for width in options.focus or ():
        item = releases[0][0]
        branch = min((p.names for p in item.children if len(p.names)==width),key=lambda p:tuple(sorted(p)))
        search = D.Search(book,5 if width==6 else 4,item.paid.output[-1]+1,rank_start=1,focus=branch)
        focal[width] = search.run(item,item.tail)
        if options.progress:
            print(f"Completed the {width}-name daughter continuation.",file=sys.stderr,flush=True)
    out = D.encode(base,book,limit_before,focal,records)
    out["fixed_family_restarts"] = means
    print(json.dumps(out,indent=2,default=str))


if __name__ == "__main__":
    main()
