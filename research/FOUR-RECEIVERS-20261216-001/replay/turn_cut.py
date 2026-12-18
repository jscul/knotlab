"""The collected cut of the first history (payment 80), rebuilt from the
original eight with the first test's independent law module (four_law.py,
checked against literal tables in turn_check_small.py), and checked from the
seed by the system of rules (a CNF query, written independently of the first test's check).

Saves: the receiving part and its sign lists L, every other part with its
size and whether it is a complete menu, the eligible count, one missing word
of the rest of the population, and the CNF checks.
"""
import json
import random
import sys
import time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402
import four_law as FL  # noqa: E402
import turn_lib as T  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]
ISSUES = {"U": list(range(465, 471)), "P": list(range(471, 477)),
          "Q": list(range(477, 483)), "R": list(range(483, 489))}


def rep_letters(n, c):
    if c == FL.ZERO:
        return [0] * n
    if c == FL.ONE:
        return [1] * n
    if c == FL.MEVEN:
        return [1, 1] + [0] * (n - 2)
    return [1] + [0] * (n - 1)


def missing_word_of_part(st, i, row=None):
    """one missing word of part i (dict name -> bit) from a true cell"""
    import numpy as np
    p = st.parts[i]
    cells = np.argwhere(p.T)
    cell = cells[0] if row is None else row
    w = {}
    for k, g in enumerate(p.gids):
        names = sorted(st.groups[g])
        c = p.cls[k][int(cell[k])]
        for nm, bit in zip(names, rep_letters(len(names), c)):
            w[nm] = bit
    return w


def build_cut():
    st, rec, info = fh.build(1)
    return st, rec, info


def main():
    t0 = time.time()
    st, rec, info = build_cut()
    out = {}
    assert [info[k] for k in "UPQR"] == [ISSUES[k] for k in "UPQR"]
    out["payments"] = st.npay
    out["living"] = len(st.living())
    legal, deg, e = st.menu()
    out["eligible"] = e
    fam = None
    parts = []
    for i, p in enumerate(st.parts):
        names = st.part_names(i)
        complete = all(deg[x] == len(names) - 1 for x in names)
        parts.append(dict(size=len(names), groups=sorted((int(g), len(st.groups[g])) for g in p.gids),
                          complete_menu=complete, first=names[0]))
        if 465 in names:
            fam = i
    out["parts"] = sorted(parts, key=lambda d: (-d["size"], d["first"]))
    p = st.parts[fam]
    fam_names = st.part_names(fam)
    assert fam_names == list(range(465, 489)), fam_names
    order = [p.gids.index(g) for g in (77, 78, 79, 80)]
    import numpy as np
    lists = set()
    all_mixed = True
    for cell in np.argwhere(p.T):
        cl = [p.cls[k][int(cell[k])] for k in order]
        if any(c not in (FL.MEVEN, FL.MODD) for c in cl):
            all_mixed = False
        lists.add("".join("1" if c == FL.MODD else "0" for c in cl))
    out["receivers"] = dict(names=fam_names, all_mixed=all_mixed, lists=sorted(lists),
                            missing_words=st.missing_count(fam),
                            complete_menu=all(deg[x] == 23 for x in fam_names))
    # one missing word of the rest
    rest = {}
    for i in range(len(st.parts)):
        if i != fam:
            rest.update(missing_word_of_part(st, i))
    out["rest_word_size"] = len(rest)
    # CNF checks from the seed: every one of the 16 lists, mixed issues, at
    # canonical and random representatives; and one issue constant
    pairs = [tuple(r["pair"]) for r in rec]
    net = T.SatNet(pairs, q=6)
    rng = random.Random(20261216)
    chk = []
    bad = 0
    for lst in range(16):
        bits = [(lst >> (3 - i)) & 1 for i in range(4)]
        expect = "".join(map(str, bits)) in lists
        for trial in range(4):
            w = dict(rest)
            for lab, b in zip("UPQR", bits):
                while True:
                    x = [rng.randint(0, 1) for _ in range(6)]
                    if 0 < sum(x) < 6 and sum(x) % 2 == b:
                        break
                for nm, v in zip(ISSUES[lab], x):
                    w[nm] = v
            got = net.missing(w)
            bad += got != expect
            chk.append(("".join(map(str, bits)), trial, got, expect))
    # constant issue: allowed
    for lab in "UPQR":
        w = dict(rest)
        for l2, b in zip("UPQR", (0, 0, 0, 0)):
            x = [1, 1, 0, 0, 0, 0]
            for nm, v in zip(ISSUES[l2], x):
                w[nm] = v
        for nm in ISSUES[lab]:
            w[nm] = 0
        got = net.missing(w)
        bad += got
        chk.append(("const " + lab, 0, got, False))
    out["cnf_checks"] = dict(cases=len(chk), disagreements=bad)
    out["rest_word"] = {str(k): v for k, v in sorted(rest.items())}
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_cut.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("rest_word", "parts")}, indent=1))
    print([(d["size"], d["complete_menu"]) for d in out["parts"]])


if __name__ == "__main__":
    main()
