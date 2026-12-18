"""The explanation by counting: the ordinary rule with links of
ISSUE-SIZE-20261216-001/design.md (the first test's independent reading,
replay/four_ordinary.py, imported), handed the actual roster and parts of
the law at three points, then asked to make the readings.

 (a) the state after the frozen transfer (one part of 88, no links), then
     U's output read and P's output read; U then Q; U then R;
 (b) the state after U's output is read odd (the law's parts), then P's
     output read, Q's, R's;
 (c) as (a) without links, and without splitting.
For every payment: the rule's legality and named price against the law's.
"""
import json
import sys
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_ordinary as FO  # noqa: E402
import turn_common as C  # noqa: E402
import turn_readings as TR  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def ordinary_from_law(st, **kw):
    """the law's parts (connected sets of legal pairs) and birth groups"""
    comps, factors, legal, deg, e = C.fl_family_parts(st)
    parts = []
    fam_names = set(x for c in comps for x in c)
    for i in range(len(st.parts)):
        names = set(st.part_names(i))
        if names & fam_names:
            continue
        parts.append(names)
    parts += [set(c) for c in comps]
    return FO.Ordinary(parts, st.groups, next_name=st.next_name, nextgid=st.npay + 1, **kw)


def read_pairs(six, nxt):
    x = sorted(six)
    return [(x[0], x[1]), (x[2], x[3]), (x[4], nxt), (x[5], nxt + 6)]


def run(st_law, sched, info, seq, **kw):
    ordn = ordinary_from_law(st_law, **kw)
    st, sc = TR.clone(st_law, sched)
    rows = []
    for lab in seq:
        prs = read_pairs(info[lab]["D"], sc.nxt)
        for k, (a, b) in enumerate(prs):
            pr_o = ordn.price(a, b)
            ok_o = pr_o > 0
            legal, deg, e = st.menu()
            pr_l = st.pair_price(a, b, (legal, deg, e))
            rows.append(dict(label="%s test %d" % (lab, k + 1), pair=[a, b], ordinary_legal=ok_o,
                             ordinary_price=str(pr_o), law_legal=pr_l > 0, law_price=str(pr_l)))
            if pr_l > 0:
                ok, fr = st.pay(a, b)
                sc.nxt += 6
                sc.pays.append((a, b, fr))
            if ok_o:
                ordn.pay(a, b)
            if not (pr_l > 0) or not ok_o:
                return rows
    return rows


def main():
    out = {}
    st0, rec, sched0, info = TR.state_after_transfer()
    for tag, kw in (("with links", {}), ("without links", dict(use_links=False)),
                    ("without splitting", dict(split=False))):
        res = {}
        for seq in (["U", "P"], ["U", "Q"], ["U", "R"]):
            res[" then ".join(seq)] = run(st0, sched0, info, seq, **kw)
        out["(a) from the parts after the transfer, " + tag] = res
    # (b) from the law's parts after U's output is read odd
    rows, stU, scU, verdict = TR.reading(st0, sched0, ["U"], info, "U")
    res = {}
    for lab in ("P", "Q", "R"):
        res[lab] = run(stU, scU, info, [lab])
    out["(b) from the law's parts after U's output read odd"] = res
    summ = {}
    for k, v in out.items():
        for kk, rows in v.items():
            first = next((r for r in rows if r["ordinary_legal"] != r["law_legal"] or r["ordinary_price"] != r["law_price"]), None)
            summ["%s | %s" % (k, kk)] = (None if first is None else
                                         dict(first_difference=first["label"], pair=first["pair"],
                                              ordinary=first["ordinary_price"], law=first["law_price"]))
    out["summary"] = summ
    json.dump(out, open(HERE + "/turn_ordinary.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
