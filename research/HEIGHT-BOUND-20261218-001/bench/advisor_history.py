"""HEIGHT-BOUND-20261218-001: the advisor's history under F or T with only 18 names with a partner (checked here).

The advisor (answer of 2026-12-18, section 3 (ii)) built by hand a legal history under "F or T" at cap three, also legal
under "T alone, F when T is empty", that ends with 5n - 10 closed names and N_p = 18.  This script builds it with
THREE-FLIP's engine (imported read-only), checks that every birth is legal under FT (and under TF: F only where T is
empty), and counts the names with a partner at the end.
usage: python -B advisor_history.py R      (R = the number of moving births)
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'THREE-FLIP-20261218-001', 'bench')))
sys.path.insert(0, HERE)
from engine3 import Engine  # noqa: E402
import hbmeas  # noqa: E402


def legal(e, x, y, log):
    f = e.F_ok(x, y)
    t = e.T_ok(x, y)
    tnon = e.T_nonempty()
    ok_ft = f or t
    ok_tf = t if tnon else f
    log.append((x, y, 'F' if f else ('T' if t else '-'), tnon))
    if not ok_ft or not ok_tf:
        raise RuntimeError(f'illegal birth {e.K}: {x},{y} F={f} T={t} T_nonempty={tnon}')


def one_holder_in(e, key, avoid=()):
    for n in sorted(e.cls[key].names):
        if len(e.holders[n]) == 1 and n not in avoid:
            return n
    return None


def main():
    r = int(sys.argv[1])
    e = Engine(3)
    log = []
    # birth 1: F on seed names 1, 2
    legal(e, 1, 2, log)
    e.birth(1, 2)
    m = 1
    i = 0
    while i < r or e.key(m) == e.key(2):
        km = e.key(m)
        classes = [k for k in e.cls if k != 0]
        if len(classes) != 3:
            raise RuntimeError(f'expected three classes, found {len(classes)}')
        y = None
        best = -1
        for other in classes:
            if other != km and (km ^ other) in e.cls:
                ones = sum(1 for nm in e.cls[other].names if len(e.holders[nm]) == 1)
                if ones > best:
                    best = ones
                    y = one_holder_in(e, other)
        legal(e, m, y, log)
        e.birth(m, y)
        m = y
        i += 1
    # birth r+2: T on name 2 and m (m outside class of 2)
    legal(e, 2, m, log)
    e.birth(2, m)
    # birth r+3: F on two one-holder names of the merged class X
    keys = [k for k in e.cls if k != 0]
    X = max(keys, key=lambda k: len(e.cls[k].names))
    u1 = one_holder_in(e, X)
    u2 = one_holder_in(e, X, avoid=(u1,))
    legal(e, u1, u2, log)
    e.birth(u1, u2)
    # birth r+4: T on u1 and a one-holder name w of X, witness class e
    w = one_holder_in(e, X, avoid=(u1, u2))
    legal(e, u1, w, log)
    e.birth(u1, w)
    # birth r+5: T on u2 and w
    legal(e, u2, w, log)
    e.birth(u2, w)
    n = e.K - 1
    cl, has, deg, info = hbmeas.partner_classes(e, 'FT', need_degree=True)
    Np = sum(len(c.names) for i, c in enumerate(cl) if has[i])
    cl2, has2, deg2, info2 = hbmeas.partner_classes(e, 'T', need_degree=False)
    NpT = sum(len(c.names) for i, c in enumerate(cl2) if has2[i])
    spent = sum(1 for nm, h in e.holders.items() if len(h) >= 3)
    pairs = sum(int(deg[i]) * len(c.names) for i, c in enumerate(cl)) // 2
    print(f'R={r} births={n} L={len(e.live)} (8+5n={8 + 5 * n}) spent={spent} closed={info["closed"]} (5n-10={5 * n - 10}) '
          f'N_p(FT)={Np} N_p(T)={NpT} allowed pairs(FT)={pairs} c={e.c()}')
    print('births: F', sum(1 for l in log if l[2] == 'F'), 'T', sum(1 for l in log if l[2] == 'T'),
          'F births at states with T empty', sum(1 for l in log if l[2] == 'F' and not l[3]))


if __name__ == '__main__':
    main()
