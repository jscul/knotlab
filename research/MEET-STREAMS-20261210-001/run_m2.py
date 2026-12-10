"""M2/M4: forbidden one-colour blocks on W x W windows, against the doubling pattern.
Usage: run_m2.py MODULE W I0 OUT.json [MARGIN]   (MODULE: bounce or bounce_unbalanced)
MARGIN m adds m sites before the seeds in both directions (sites -m..W-1), so the region behind the seeds is constrained too."""
import importlib, json, sys, time

def expected(W, i0, m=0):
    """The doubling pattern inside the window: H on row 0, D on the diagonal, V on columns i0*2^k, R from (a,a) down."""
    exp = {T: set() for T in 'HVDR'}
    for i in range(W): exp['H'].add((i + m, m)); exp['D'].add((i + m, i + m))
    a = i0
    while a < W:
        for j in range(W): exp['V'].add((a + m, j + m))
        for t in range(a + m + 1):
            if a + t < W: exp['R'].add((a + t + m, a - t + m))
        a *= 2
    return exp

if __name__ == '__main__':
    mod = importlib.import_module(sys.argv[1]); W = int(sys.argv[2]); i0 = int(sys.argv[3]); m = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    t0 = time.time(); M = mod.Medium(W + m)
    res = {'module': sys.argv[1], 'W': W, 'i0': i0, 'margin': m, 'names': len(M.names), 'knots': len(M.K), 'runs': {}}
    h, d, v = ('H', m, m), ('D', m, m), ('V', i0 + m, m)
    for lab, seeds in (('none', []), ('H', [h]), ('D', [d]), ('V', [v]), ('H+D', [h, d]), ('H+V', [h, v]), ('D+V', [d, v]),
                       ('H+D+V', [h, d, v])):
        ev = mod.events(M, seeds)
        got = {T: sorted((k[1], k[2]) for k, v in ev.items() if k[0] == T and v) for T in 'HVDR'}
        res['runs'][lab] = {T: len(got[T]) for T in 'HVDR'}
        if lab == 'H+D+V':
            exp = expected(W, i0, m)
            res['extra'] = {T: sorted(set(got[T]) - exp[T]) for T in 'HVDR'}
            res['missing'] = {T: sorted(exp[T] - set(got[T])) for T in 'HVDR'}
            res['exact'] = not any(res['extra'][T] or res['missing'][T] for T in 'HVDR')
            res['V_columns'] = sorted({i - m for i, j in got['V']})
    res['secs'] = round(time.time() - t0, 1)
    json.dump(res, open(sys.argv[4], 'w'), indent=1)
    print(json.dumps({k: res[k] for k in ('module', 'W', 'i0', 'margin', 'exact', 'V_columns', 'secs')}), json.dumps(res['runs']))
