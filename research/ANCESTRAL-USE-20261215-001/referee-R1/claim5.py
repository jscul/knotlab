"""Claim 5 (finite parts): at the eight-name seed six marked names admit an entire parity
class at one setting of the rest and seven or eight never do; the original rule has two
complete opposite sections one fresh letter apart; the two named six-ancestor histories of
occurrence.md are legal, use exactly the six ancestors, and have the stated prices."""
import sys, json
from itertools import product, combinations
from fractions import Fraction as Q
from math import prod
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
from converse_check import cond1, sections, cond2, C0, C1
import rfact

words8 = list(product((0, 1), repeat=8))
H = frozenset(w for w in words8 if sum(w) in (2, 4, 6))
out = {}
out['seed_complete_class'] = {m: any(cond1(H, 8, M) for M in combinations(range(8), m)) for m in range(2, 9)}
rule = frozenset(w for w in words8 if sum(w) % 2 == 1 or len(set(w)) == 1)  # odd or constant on all eight
B = sections(rule, 6)
out['rule_sections_mixed_y'] = all(B[y] == (C0 if sum(y) % 2 == 1 else C1) for y in B if len(set(y)) > 1)
out['rule_cond2'] = cond2(B, 6)
out['rule_constant_sections'] = {str(y): sorted(B[y]) for y in B if len(set(y)) == 1}

hist = {}
for name, tape in (('six', [(1, 2), (9, 3), (15, 4), (21, 5), (27, 6)]),
                   ('replaced', [(1, 2), (9, 3), (4, 5), (21, 6), (15, 27)])):
    anc = {i: {i} for i in range(1, 9)}
    st = rfact.seed()
    prices = []
    nxt = 9
    for k, (a, b) in enumerate(tape):
        if k == len(tape) - 1:
            alive_before_final = [x for x in range(1, 7) if x in anc]
        m = rfact.menu(st)
        prices.append(rfact.price(st, a, b, m))
        st = rfact.pay(st, a, b)
        assert not st.empty
        u = anc.pop(a) | anc.pop(b)
        last_union = u
        for x in range(nxt, nxt + 6):
            anc[x] = u
        nxt += 6
    hist[name] = dict(prices=[str(p) for p in prices], product=str(prod(prices)),
                      final_ancestors=sorted(last_union),
                      originals_alive_just_before_final=alive_before_final)
out['histories'] = hist
print(json.dumps(out, indent=1))
