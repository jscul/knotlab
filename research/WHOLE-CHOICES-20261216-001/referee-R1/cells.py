"""The deterministic column statements on every partition of the names, with every
setting of zero locks on even cells, for every whole opening table on N names.

For a partition into cells and a sign list a (one bit per cell) the product is the set of
all words whose sum on each cell is a_C; a is viable when the whole product is missing.
Locks: a chosen set of even cells forced to sign zero; d = number of unlocked cells.
Claims checked, at every lock setting with at least one viable list:
  ones   every viable list has at least h ones;
  zeros  every viable product has least number of zeros at least h
         (number of cells whose sign differs from the parity of the cell size);
  unique d == h  =>  exactly one viable list, all ones on the unlocked cells;
  pair   d > h   =>  every viable list has a viable list differing on exactly two cells.
Usage: python cells.py N
"""
import sys, json, time, itertools
import numpy as np
import law
from futures import whole_openings


def set_partitions(n):
    # restricted growth strings
    a = [0] * n

    def rec(i, mx):
        if i == n:
            yield list(a)
            return
        for v in range(mx + 2):
            a[i] = v
            yield from rec(i + 1, max(mx, v))
    if n == 0:
        yield []
        return
    a[0] = 0
    yield from rec(1, 0)


def check_table(T, N, h, st):
    idx = np.arange(1 << N)
    words = idx[T]
    bits = [((words >> i) & 1) for i in range(N)]
    for rgs in set_partitions(N):
        c = max(rgs) + 1
        cells = [[i for i in range(N) if rgs[i] == j] for j in range(c)]
        keyw = np.zeros(len(words), dtype=np.int64)
        for j, cell in enumerate(cells):
            par = np.zeros(len(words), dtype=np.int64)
            for i in cell:
                par ^= bits[i]
            keyw |= par << j
        cnt = np.bincount(keyw, minlength=1 << c)
        full = 1 << (N - c)
        viable = np.nonzero(cnt == full)[0]
        st['partitions'] += 1
        sizes = [len(x) for x in cells]
        even = [j for j in range(c) if sizes[j] % 2 == 0]
        oddmask = sum(1 << j for j in range(c) if sizes[j] % 2)
        for r in range(len(even) + 1):
            for L in itertools.combinations(even, r):
                st['lock_settings'] += 1
                lock = sum(1 << j for j in L)
                V = [int(a) for a in viable if not (int(a) & lock)]
                if not V:
                    st['empty'] += 1
                    continue
                st['live'] += 1
                d = c - r
                Vs = set(V)
                for a in V:
                    if bin(a).count('1') < h:
                        st['fail_ones'] += 1
                    # zeros: cells whose sign differs from size parity
                    if bin(a ^ oddmask).count('1') < h:
                        st['fail_zeros'] += 1
                if d == h:
                    st['unique_tests'] += 1
                    allones = ((1 << c) - 1) ^ lock
                    if V != [allones]:
                        st['fail_unique'] += 1
                elif d > h:
                    free = [j for j in range(c) if not lock >> j & 1]
                    for a in V:
                        if not any((a ^ (1 << i) ^ (1 << j)) in Vs for i, j in itertools.combinations(free, 2)):
                            st['fail_pair'] += 1
                else:
                    st['fail_d_below_h'] += 1


def main(N):
    t0 = time.time()
    reps = whole_openings(N)
    out = dict(N=N, tables=len(reps), by=[])
    for r in reps:
        st = dict(partitions=0, lock_settings=0, empty=0, live=0, unique_tests=0, fail_ones=0, fail_zeros=0,
                  fail_unique=0, fail_pair=0, fail_d_below_h=0)
        t1 = time.time()
        check_table(r['T'], N, r['h'], st)
        st['origin'] = str(r['origin']); st['h'] = r['h']; st['seconds'] = round(time.time() - t1, 1)
        out['by'].append(st)
        print(json.dumps(st), flush=True)
    tot = {k: sum(s[k] for s in out['by']) for k in out['by'][0] if isinstance(out['by'][0][k], int) and k != 'h'}
    out['total'] = tot
    out['seconds'] = round(time.time() - t0, 1)
    print('TOTAL', json.dumps(tot), out['seconds'])
    json.dump(out, open(f'cells_N{N}.json', 'w'), indent=1)


if __name__ == '__main__':
    main(int(sys.argv[1]))
