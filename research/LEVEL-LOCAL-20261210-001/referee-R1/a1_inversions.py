"""Referee: within one doubling, pairs of sets whose starting bits are out of age order: does gain follow bits or age?"""
import sys, json, glob
sys.argv = sys.argv[:1] + ['theirs', sys.argv[1]]
exec(open('research/LEVEL-LOCAL-20261210-001/referee-R1/a1_analyze.py').read().split('# 1. within-doubling')[0])
follow_bits = follow_age = tie = 0
for t in tags:
    for N1, N2 in dbl:
        c = cells(grid[t], N1, N2)
        ss = sorted(c)
        for i in range(len(ss)):
            for j in range(i + 1, len(ss)):
                o, y = ss[i], ss[j]                     # o older (smaller first name)
                if c[o][0] < c[y][0]:                   # older holds fewer bits: an inversion
                    if c[o][1] > c[y][1]: follow_bits += 1
                    elif c[o][1] < c[y][1]: follow_age += 1
                    else: tie += 1
print(arm, 'inverted pairs:', follow_bits + follow_age + tie, '| the set with fewer bits (older) gains more:', follow_bits, '| the younger set (more bits) gains more:', follow_age)
