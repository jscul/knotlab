"""K-ranks (= witness ranks when every rule has >= 3 living names) for a pairing {a,b}|{c,d} of four rules, as a
function of crossing multiplicities (ac, ad, bc, bd) and internal ones (ab, cd).  0=a,1=b,2=c,3=d."""
import itertools, json, collections
from gmodel import K_rank
tab = {}
for mac, mad, mbc, mbd, mab, mcd in itertools.product(range(3), repeat=6):
    mult = {}
    for key, m in [((0, 2), mac), ((0, 3), mad), ((1, 2), mbc), ((1, 3), mbd), ((0, 1), mab), ((2, 3), mcd)]:
        if m:
            mult[key] = m
    tab[(mac, mad, mbc, mbd, mab, mcd)] = K_rank(4, mult, {0, 1})
json.dump({','.join(map(str, k)): v for k, v in tab.items()}, open('gpatterns.json', 'w'))
# does the internal multiplicity matter?
dep = collections.defaultdict(set)
for k, v in tab.items():
    dep[k[:4]].add((k[4], k[5], v))
print('crossing (ac,ad,bc,bd) -> rank with no internal links | ranks over all internal choices')
for cr in sorted(dep, key=lambda c: (sum(1 for x in c if x), sum(c))):
    base = tab[cr + (0, 0)]
    allr = sorted({v for _, _, v in dep[cr]})
    print(cr, base, allr)
