"""HEIGHT-BOUND-20261218-001: the martingale of Lemma H along blind and flip-menu tapes (the advisor's cheap test).

Z_n = S_n / prod_{j<n} (1 + theta R_j/(j+1)) has mean exactly 1 for every n.  On the blind tapes p_n(v) = |A(v)|/L
(A(v) the available names first held by v); on the flip-menu tapes (F alone) p_n(v) = partnered names first held by v
over N_p, where by Theorem 6.3 a name lacks a partner exactly when it is its knot's only own name.  Both are computed
at every birth with running sums, so R_n and Z_n are exact along the tape.  If the mean of Z_n over the tapes drifted
far from 1, p_n would have been misread.
usage: python -B zcheck.py TAPE.json.gz blind|F OUT.json
"""
import sys, gzip, json, math


def main():
    tape, kind, out = sys.argv[1], sys.argv[2], sys.argv[3]
    d = json.load(gzip.open(tape, 'rt'))
    cap = d['cap']
    rx, ry = d['rec']['x'], d['rec']['y']
    thetas = (2.0, math.e)
    holders = {n: 1 for n in range(1, 9)}
    origin = {n: 0 for n in range(1, 9)}
    own = [8]                     # own names per knot
    dep = [0]
    L = 8
    # running sums per theta: S = sum_v theta^h(v); W = sum over partnered (or all, blind) available names of theta^h(origin)
    S = {t: 1.0 for t in thetas}
    W = {t: 8.0 for t in thetas}
    logZ = {t: 0.0 for t in thetas}
    out_rows = []
    sizes = {100 * 2 ** j for j in range(12)}
    Np_check = {}
    single = 0                    # knots with exactly one own name (F: that name lacks a partner)
    for k in range(1, len(rx) + 1):
        n = k - 1                 # births so far; knots 0..n
        Np = L if kind == 'blind' else L - single
        for t in thetas:
            R = (n + 1) * (W[t] / Np) / S[t]
            logZ[t] -= math.log(1 + t * R / (n + 1))
        if kind == 'F' and k - 1 in (400, 1600, 6400):
            Np_check[k - 1] = Np
        x, y = rx[k - 1], ry[k - 1]
        ox = origin[x]
        h = dep[ox] + 1
        # update the sums for the names taken
        for v in (x, y):
            o = origin[v]
            hv = holders[v]
            if kind == 'F':
                # remove v's contribution if it was partnered
                if hv == 1:
                    was_single = own[o] == 1
                    if not was_single:
                        for t in thetas:
                            W[t] -= t ** dep[o]
                    own[o] -= 1
                    if was_single:
                        single -= 1
                    elif own[o] == 1:
                        single += 1
                        for t in thetas:
                            W[t] -= t ** dep[o]   # the remaining single own name loses its partner
                else:
                    for t in thetas:
                        W[t] -= t ** dep[o]
            else:
                for t in thetas:
                    W[t] -= t ** dep[o]
                if hv == 1:
                    own[o] -= 1
            holders[v] = hv + 1
            if holders[v] < cap:
                for t in thetas:
                    W[t] += t ** dep[o]       # still available (a taken pair under F: partnered)
            else:
                L -= 1
        dep.append(h)
        own.append(6)
        holders.update({f: 1 for f in range(9 + 6 * (k - 1), 9 + 6 * k)})
        origin.update({f: k for f in range(9 + 6 * (k - 1), 9 + 6 * k)})
        L += 6
        for t in thetas:
            S[t] += t ** h
            W[t] += 6 * t ** h
            logZ[t] += math.log(S[t]) - math.log(S[t] - t ** h)
        if k in sizes:
            out_rows.append(dict(n=k, Z2=math.exp(logZ[2.0]), Ze=math.exp(logZ[math.e]), hmax=max(dep)))
    json.dump(dict(tape=tape.split('/')[-1], kind=kind, rows=out_rows, Np_check=Np_check), open(out, 'w'))


if __name__ == '__main__':
    main()
