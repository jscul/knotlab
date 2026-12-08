"""Referee R1, claim 4: brute force of the intuition "the centre of an A454 close relays a value and cannot hold one;
a partner can, and then the two operands share a knot".

Local model of an A454 close (the centre's knots form a path in its link: accretion.py's audit asserts this): centre c,
k knots (c, y_i, y_{i+1}) for i = 0..k-1, partners u = y_0 and v = y_k, between names y_1..y_{k-1} (k - 1 of them).
A454 needs k odd (count odd >= 3): k = 3, 5, 7 give two, four and six names between. The close writes (u, c, v).
Even k (one, three, five between) is the contrast A454 does not allow.

T1  relay: whenever c can take both values with the y's fixed, u != v, so the close removes no state there;
T2  every state the close removes (c = u = v) has c fixed by its own knots (the other value of c is excluded);
T3  centre free (sibling of a word lost at the close with free name c): a state before with c = u = v = s and a state
    after (close written) with c = 1 - s, the between names shared by the two states (originals); u, v, c per state.
    Done for every subset of between names shared (the rest per state, as grown names would be).
T5  partner free (free name u, operands c and v): sibling (before u = c = v = s; after u = 1 - s) and the first
    condition of four-to-three (u pinned to s, all four value pairs of (c, v) before, between names shared), for every
    subset of between names shared.
Writes results/relay_brute.json."""
from itertools import product, combinations
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def ok_path(c, ys):
    """c's knots (c, y_i, y_{i+1}) all not-all-equal."""
    return all(not (c == ys[i] == ys[i + 1]) for i in range(len(ys) - 1))


def ok_after(c, ys):
    return ok_path(c, ys) and not (c == ys[0] == ys[-1])


def subsets(n):
    for r in range(n + 1):
        for S in combinations(range(1, n + 1), r):
            yield frozenset(S)


def run(k):
    n_between = k - 1
    L = k + 1  # y_0..y_k
    rec = {'k_knots': k, 'between': n_between, 'A454_legal_count': k % 2 == 1 and k >= 3}
    # T1 / T2
    t1_viol, t2_viol, removed = 0, 0, 0
    for ys in product((0, 1), repeat=L):
        free = ok_path(0, ys) and ok_path(1, ys)
        if free and ys[0] == ys[-1]:
            t1_viol += 1
        for c in (0, 1):
            if ok_path(c, ys) and not ok_after(c, ys):
                removed += 1
                if ok_path(1 - c, ys):
                    t2_viol += 1
    rec['T1_free_centre_with_equal_partners'] = t1_viol
    rec['T2_removed_states'] = removed
    rec['T2_removed_with_centre_not_fixed'] = t2_viol
    # T3 / T5 by shared subset
    t3, t5s, t5f = {}, {}, {}
    for S in subsets(n_between):
        lab = 'shared ' + (','.join(f'y{i}' for i in sorted(S)) or 'none')
        found3 = found5s = False
        f43 = None
        for s in (0, 1):
            # T3: before c = u = v = s; after c = 1 - s
            for yb in product((0, 1), repeat=L):
                if not (yb[0] == yb[-1] == s and ok_path(s, yb)):
                    continue
                for ya in product((0, 1), repeat=L):
                    if any(ya[i] != yb[i] for i in S):
                        continue
                    if ok_after(1 - s, ya):
                        found3 = True
                        break
                if found3:
                    break
            # T5 sibling: before u = c = v = s; after u = 1 - s (c, v, unshared between free)
            for yb in product((0, 1), repeat=L):
                if not (yb[0] == yb[-1] == s and ok_path(s, yb)):
                    continue
                for c2 in (0, 1):
                    for ya in product((0, 1), repeat=L):
                        if ya[0] != 1 - s or any(ya[i] != yb[i] for i in S):
                            continue
                        if ok_after(c2, ya):
                            found5s = True
                            break
                    if found5s:
                        break
                if found5s:
                    break
            # T5 four-to-three, first condition: shared between values fixed once; for each (c, v) pair a state with
            # u = s (before: path knots only)
            for shared in product((0, 1), repeat=len(S)):
                fix = dict(zip(sorted(S), shared))
                good = True
                for cv in product((0, 1), repeat=2):
                    c, v = cv
                    hit = any(ok_path(c, ys) for ys in product((0, 1), repeat=L)
                              if ys[0] == s and ys[-1] == v and all(ys[i] == fix[i] for i in fix))
                    if not hit:
                        good = False
                        break
                if good:
                    f43 = f43 or []
                    f43.append({'sign': s, 'shared': fix})
                    break
        t3[lab] = found3
        t5s[lab] = found5s
        t5f[lab] = bool(f43)
    rec['T3_centre_sibling_possible'] = t3
    rec['T5_partner_sibling_possible'] = t5s
    rec['T5_partner_four_pairs_possible'] = t5f
    return rec


def main():
    out = [run(k) for k in (2, 3, 4, 5, 6, 7)]
    for r in out:
        print(json.dumps({k: v for k, v in r.items()}, default=list))
    (HERE / 'results/relay_brute.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
