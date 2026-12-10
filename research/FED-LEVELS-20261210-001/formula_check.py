"""The advisor's child formulas (by hand), checked on the exact closure of [0, N)^2.
one_counter_only: A (1, 1), B (1, 3), (A, V -> B), (B, V -> A): every A course c starts B course c + 2^(m+1) at
  (2^m, 2^m - c) for every m with 2^m > 1 - c, every B course b starts A course b - 2^(m+1) at (2^m, 3*2^m - b) for every
  m with 2^m > b - 3 (b > 3, or b = 3 and m >= 1), both inside the window and on the stream's tail; A courses are the
  odd c <= 1 and B courses the odd b >= 3.
advisor_dB_2_1: A (1, 1), B (2, 1) over both counters: A course c starts B course 2c - 2^n at (2^n, 2^n - c) for
  every n with 2^n >= c, 2^(n-2) > c - 1 and on the tail; B course b = i - 2j starts A course b + 2^m at (b + 2^(m+1), 2^m)
  for every m with b + 2^(m+1) >= 0, 2^(m-1) > 1 - b and on the tail.
edge_dB_1_2: A (1, 1), B (1, 2): every child link A c -> B 2^n + c with 2^n > |c| keeps the 2-adic valuation, every
  link B b -> A (b - 2^m)/2 with 2^m > |b| lowers it by one; reported over all links in the window.
Usage: formula_check.py NAME N"""
import json, sys, time
import courseclose as cc
from media import VARIANTS

def v2(x):
    if x == 0: return 99
    k = 0
    while x % 2 == 0: x //= 2; k += 1
    return k

def on_tail(fs, dirs, T, i, j):
    return cc.made(fs, dirs, T, i, j)

name, N = sys.argv[1], int(sys.argv[2]); t = time.time()
dirs, meets, seeds = VARIANTS[name]
fs = cc.close(dirs, meets, seeds, 0, N); ch = cc.children(fs, dirs, meets, seeds)
found = missing = 0; bad = []
def expect(parent, kid, p):
    global found, missing
    T, gam = kid
    if fs[T].get(gam) == p and kid in ch.get(parent, ()): found += 1
    else: missing += 1; bad.append((parent, kid, p))
res = dict(name=name, N=N)
if name == 'one_counter_only':
    res['A_courses_odd_le_1'] = all(c % 2 == 1 and c <= 1 for c in fs['A'])
    res['B_courses_odd_ge_3'] = all(b % 2 == 1 and b >= 3 for b in fs['B'])
    for c, (ia, ja) in fs['A'].items():
        m = 0
        while 2 ** m < N:
            p = (2 ** m, 2 ** m - c)
            if 2 ** m > 1 - c and 0 <= p[1] < N and on_tail(fs, dirs, 'A', *p): expect(('A', c), ('B', c + 2 ** (m + 1)), p)
            m += 1
    for b, (ib, jb) in fs['B'].items():
        m = 0
        while 2 ** m < N:
            p = (2 ** m, 3 * 2 ** m - b)
            if 2 ** m > b - 3 and (b > 3 or m >= 1) and 0 <= p[1] < N and on_tail(fs, dirs, 'B', *p):
                expect(('B', b), ('A', b - 2 ** (m + 1)), p)
            m += 1
elif name == 'advisor_dB_2_1':
    for c, (ia, ja) in fs['A'].items():
        n = 0
        while 2 ** n < N:
            p = (2 ** n, 2 ** n - c)
            if 2 ** n >= c and 2 ** n > 4 * (c - 1) and 0 <= p[1] < N and on_tail(fs, dirs, 'A', *p):
                expect(('A', c), ('B', 2 * c - 2 ** n), p)
            n += 1
    for b, (ib, jb) in fs['B'].items():
        m = 0
        while 2 ** m < N:
            p = (b + 2 ** (m + 1), 2 ** m)
            if 0 <= p[0] < N and 2 ** m > 2 * (1 - b) and on_tail(fs, dirs, 'B', *p):
                expect(('B', b), ('A', b + 2 ** m), p)
            m += 1
elif name == 'edge_dB_1_2':
    keep = drop = other = from0 = 0
    for (T, x), kids in ch.items():
        if T not in 'AB': continue
        for (U, y) in kids:
            if T == 'A' and U == 'B' and x == 0: from0 += 1; continue      # course 0: valuation infinite
            if T == 'A' and U == 'B':
                n = (y - x).bit_length() - 1
                if y - x == 2 ** n and 2 ** n > abs(x): keep += v2(y) == v2(x); other += v2(y) != v2(x)
            if T == 'B' and U == 'A':
                d = x - 2 * y
                if d > 0 and d & (d - 1) == 0 and d > abs(x): drop += v2(y) == v2(x) - 1; other += v2(y) != v2(x) - 1
    res.update(A_to_B_keeps=keep, B_to_A_lowers_by_one=drop, exceptions=other, links_from_A_course_0=from0,
               course_0_A_first_block=fs['A'].get(0))
res.update(found=found, missing=missing, first_missing=bad[:4], A_streams=len(fs['A']), B_streams=len(fs['B']), secs=round(time.time() - t, 1))
print(json.dumps(res))
