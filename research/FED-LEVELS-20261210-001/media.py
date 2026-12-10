"""Variants of the fed-back pair, read by proxy levels (threshold r: L1 every stream, L(k+1) streams with >= r children
in Lk, on the window). A family on which levels never end shows proxy depth growing with the window."""
import sys, time
from fastclose import proxy_levels
import courseclose as cc

def counters(kind='double'):
    dirs = {'H': (1, 0), 'V': (0, 1), 'W': (0, 1), 'K': (1, 0)}
    if kind == 'double':
        dirs.update({'D1': (1, 1), 'R1': (1, -1), 'D2': (1, 1), 'R2': (-1, 1)})
        meets = (('V', 'D1', 'R1'), ('R1', 'H', 'V'), ('K', 'D2', 'R2'), ('R2', 'W', 'K'))
        seeds = [('H', 0, 0), ('D1', 0, 0), ('V', 1, 0), ('W', 0, 0), ('D2', 0, 0), ('K', 0, 1)]
    elif kind == 'triple':
        dirs.update({'D1': (1, 2), 'R1': (1, -1), 'D2': (2, 1), 'R2': (-1, 1)})
        meets = (('V', 'D1', 'R1'), ('R1', 'H', 'V'), ('K', 'D2', 'R2'), ('R2', 'W', 'K'))
        seeds = [('H', 0, 0), ('D1', 0, 0), ('V', 1, 0), ('W', 0, 0), ('D2', 0, 0), ('K', 0, 1)]
    elif kind == 'gun':      # V at 2 + 4m and K at 2 + 4m: two guns
        dirs.update({'G1': (1, 0), 'R1': (1, -1), 'G2': (0, 1), 'R2': (-1, 1)})
        meets = (('V', 'G1', 'R1'), ('R1', 'H', 'V'), ('K', 'G2', 'R2'), ('R2', 'W', 'K'))
        seeds = [('H', 0, 0), ('G1', 0, 4), ('V', 2, 0), ('W', 0, 0), ('G2', 4, 0), ('K', 0, 2)]
    return dirs, meets, seeds

def fed(dA=(1, 1), dB=(1, 3), kind='double', seedsAB=(('A', 1, 0),), one_counter=False):
    dirs, meets, seeds = counters(kind)
    dirs = dict(dirs, A=dA, B=dB)
    meets = meets + (('A', 'V', 'B'), ('B', 'V' if one_counter else 'K', 'A'))
    return dirs, meets, seeds + list(seedsAB)

VARIANTS = {
    'base': fed(),
    'advisor_dB_2_1': fed(dB=(2, 1)),
    'edge_dB_1_2': fed(dB=(1, 2)),
    'guns_for_counters': fed(kind='gun'),
    'tripling_counters': fed(kind='triple'),
    'dA_1_2_dB_1_5': fed(dA=(1, 2), dB=(1, 5)),
    'seed_B_instead': fed(seedsAB=(('B', 3, 1),)),
    'seed_A_far': fed(seedsAB=(('A', 7, 2),)),
    'one_counter_only': fed(one_counter=True),
    'pair_2_5': fed(dB=(1, 5)),
    'tripling_pair_3_5': fed(kind='triple', dB=(1, 5)),
    'no_feedback': None,
}
def nofeed():
    dirs, meets, seeds = counters('double'); dirs = dict(dirs, A=(1, 1), B=(1, 3))
    return dirs, meets + (('A', 'V', 'B'),), seeds + [('A', 1, 0)]
VARIANTS['no_feedback'] = nofeed()

if __name__ == '__main__':
    names = sys.argv[1].split(',') if len(sys.argv) > 1 else list(VARIANTS)
    Ns = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [256, 1024, 4096]
    for nm in names:
        dirs, meets, seeds = VARIANTS[nm]
        row = []
        for N in Ns:
            t = time.time(); fs = cc.close(dirs, meets, seeds, 0, N); ch = cc.children(fs, dirs, meets, seeds)
            ab = {s: c for s, c in ch.items() if s[0] in 'AB'}
            row.append((N, len(proxy_levels(ch, 2)), len(proxy_levels(ch, 3)), len(proxy_levels(ch, 4)), len(fs['A']), len(fs['B']),
                        max((len(c) for c in ab.values()), default=0), round(time.time() - t, 1)))
        print(nm, ' '.join(f'N{a}: depth r2 {b} r3 {c} r4 {c4} | A {d} B {e} | most kids {f} | {h}s' for a, b, c, c4, d, e, f, h in row), flush=True)
