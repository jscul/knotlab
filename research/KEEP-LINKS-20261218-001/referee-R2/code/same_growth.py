"""Why {0,2,4,6,7} and {0,2,4,6,7,8} grow identically, tested for every knot rule that grows.

Derived (report, section 3): in a knot rule's missing table no two words differ in one name (K2, kept by every payment).
So after a payment a row w (six fresh names with w ones) can be missing only when its candidate settings of the two spent
names are {00,11} (w+1 missing) or {01,10} (w and w+2 missing); every other row is entirely allowed.  Hence a payment
depends on W only through (i) the missing counts in 1..7 and (ii) the pairs m, m+2 of missing counts.  Rules that agree
on both, here differing only at 0 (when 2 is allowed) or at 8 (when 6 is allowed), give identical tables, name for name,
from the first payment on, and identical menus at the seed.  Test: every pair of the 48 growing knot rules, on random
histories (pairs drawn from the first rule's menu), tables compared name for name after each payment.
"""
import sys, os, json, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allowed_bdd import Engine, transfer
from grow_r2 import Growth

rules = []
for m in range(1, 511):
    W = frozenset(k for k in range(9) if m >> k & 1)
    miss = set(range(9)) - W
    if all(k in W or k + 1 in W for k in range(8)) and any(k in miss and k + 2 in miss for k in range(7)):
        rules.append(tuple(sorted(W)))
print('growing knot rules (missing counts include two that differ by two):', len(rules))


def key(W):
    miss = set(range(9)) - set(W)
    return (tuple(sorted(m for m in miss if 1 <= m <= 7)), tuple(sorted(m for m in range(7) if m in miss and m + 2 in miss)))


classes = {}
for W in rules:
    classes.setdefault(key(W), []).append(W)
multi = [v for v in classes.values() if len(v) > 1]
print('classes:', len(classes), '| classes with more than one rule:', json.dumps(multi))

# tapes: 3 random histories of 12 payments, drawn under the first rule of each tested pair
rng = random.Random(2026)
pairs = [(a, b) for a, b in itertools.combinations(rules, 2) if key(a) == key(b)]
# plus every pair of distinct classes among a sample, to show the key is not too coarse
others = [(a, b) for a, b in itertools.combinations(rules, 2) if key(a) != key(b)]
rng.shuffle(others)
res = {'same_key_pairs': 0, 'same_key_identical_after_payment_1': 0, 'same_key_seed_menus_equal': 0,
       'diff_key_pairs': 0, 'diff_key_tables_differ_somewhere': 0}
for (W1, W2), same in [(p, True) for p in pairs] + [(p, False) for p in others[:60]]:
    ok_all = True; seed_menu_eq = True; differ = False
    for t in range(3):
        g1 = Growth(W1); E2 = Engine(W2)
        A2 = E2.seed(list(range(1, 9)))
        l1 = g1.legal_knot_pairs()
        if t == 0:
            g2 = Growth(W2)
            seed_menu_eq &= (g2.legal_knot_pairs() == l1)
        for k in range(1, 13):
            part = g1.name_menu(l1)
            elig = [z for z in g1.names() if part[z]]
            if not elig:
                break
            x = rng.choice(elig); y = rng.choice(part[x])
            fresh = list(range(9 + 6 * (k - 1), 9 + 6 * k))
            A2 = E2.pay(A2, x, y, fresh); E2.clear()
            newA, fr, a, b = g1.pay(x, y)
            g1.commit(newA, fr, x, y, a, b)
            eq = transfer(E2, A2, g1.E) == g1.A
            ok_all &= eq
            differ |= not eq
            l1 = g1.legal_knot_pairs()
    if same:
        res['same_key_pairs'] += 1
        res['same_key_identical_after_payment_1'] += ok_all
        res['same_key_seed_menus_equal'] += seed_menu_eq
    else:
        res['diff_key_pairs'] += 1
        res['diff_key_tables_differ_somewhere'] += differ
print(json.dumps(res))
