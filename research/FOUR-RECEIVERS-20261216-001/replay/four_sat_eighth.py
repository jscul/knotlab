"""Backward check, by a satisfiability solver on the system of rules, of the
sign lists of two schedules built by hand in this check: the eighth schedule
of four_variants.py (U, P, Q doubles of V; R from the S,T lineage) and the
two-holder schedule of four_kinds.py (Z read by the five-payment test).
Same method as four_sat.py."""
import json
import random
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402
from four_variants import eighth  # noqa: E402
from four_sat import Net, sample_missing, random_word_in_class  # noqa: E402


def two_holder_log():
    st = L.State()
    log = []

    def p(a, b):
        ok, f = st.pay(a, b, check=False)
        assert ok
        log.append((a, b))
        return f
    I1 = p(1, 2)
    for k in range(4):
        p(3 + k, I1[k])
    E = p(7, 8)
    Y = p(E[4], E[5])
    Z = p(Y[4], Y[5])
    z = sorted(Z)
    Ya = p(z[0], z[1]); Za = p(z[2], z[3]); Qa = p(Ya[0], Ya[1]); p(z[4], Ya[2]); p(Za[0], Qa[0])
    for a, b in ((E[0], E[1]), (E[2], E[3]), (Y[0], Y[1]), (Y[2], Y[3])):
        p(a, b)
    return log


def check(log, rng):
    st = L.State()
    for a, b in log:
        st.pay(a, b, check=False)
    bl = list(range(st.npay - 3, st.npay + 1))
    i = st.part_index_of_group(bl[0])
    gids, rows = st.part_relation(i)
    idx = [gids.index(b) for b in bl]
    fwd = sorted(set("".join("1" if r[k] == L.MODD else "0" for k in idx) for r in rows
                     if all(r[k] in (L.MEVEN, L.MODD) for k in idx)))
    net = Net(log)
    found = []
    for sl in [(u, p, q, r) for u in (0, 1) for p in (0, 1) for q in (0, 1) for r in (0, 1)]:
        ans = set()
        for rep in range(4):
            w = sample_missing(st, rng, skip_part=i)
            for g, s in zip(bl, sl):
                for nm, b in zip(st.groups[g], random_word_in_class(rng, 6, L.MODD if s else L.MEVEN)):
                    w[nm] = b
            ans.add(net.missing(w))
        assert len(ans) == 1
        if ans.pop():
            found.append("".join(map(str, sl)))
    return dict(forward=fwd, solver=found, equal=(fwd == found), part_size=len(st.part_names(i)),
                other_groups=[g for g in gids if g not in bl], payments=len(log))


def main():
    rng = random.Random(8)
    log = []
    res = eighth(record=log)
    two = check(two_holder_log(), rng)
    # rebuild the state for sampling exteriors
    st = L.State()
    for a, b in log:
        st.pay(a, b, check=False)
    bl = list(range(st.npay - 3, st.npay + 1))
    net = Net(log)
    ip = st.part_index_of_group(bl[0])
    found = []
    for sl in [(u, p, q, r) for u in (0, 1) for p in (0, 1) for q in (0, 1) for r in (0, 1)]:
        ans = set()
        for rep in range(4):
            w = sample_missing(st, rng, skip_part=ip)
            for g, s in zip(bl, sl):
                for nm, b in zip(st.groups[g], random_word_in_class(rng, 6, L.MODD if s else L.MEVEN)):
                    w[nm] = b
            ans.add(net.missing(w))
        assert len(ans) == 1
        if ans.pop():
            found.append("".join(map(str, sl)))
    out = dict(forward=["".join(map(str, s)) for s in res["receiver_parts"][0]["sign_lists"]],
               solver=found, part_size=res["receiver_parts"][0]["size"], payments=len(log))
    out["equal"] = out["forward"] == out["solver"]
    out = dict(eighth=out, two_holders=two)
    print(json.dumps(out))
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_sat_eighth.json", "w"), indent=1)


if __name__ == "__main__":
    main()
