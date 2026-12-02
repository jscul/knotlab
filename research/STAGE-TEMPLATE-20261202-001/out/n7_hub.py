# N7's hub cover: for every subset of the six one-place laws, is the stage admitted, and is every other triple on the
# hub's blocks refused?  (The advisor's argument, checked exhaustively.)
import sys, json, itertools
sys.path.insert(0, '/home/jscul/p-vs-np-contact-first/research/STAGE-TEMPLATE-20261202-001'); sys.argv = ['x']
import template as TP
R = [tuple(t) for t in TP.CC.PATTERNS['N7']]
base, pool, cover, blocks, n, idx = TP.setup(R, 2, 0, 'own', False)
star = [t for t in pool if t in cover]
other = [t for t in pool if t not in cover]
out = {'one-place laws': len(star), 'other triples': len(other), 'subsets': 0, 'subsets admitted': 0,
       'other triple admitted with some subset': 0, 'gate calls': 0}
bad = set()
for k in range(len(star) + 1):
    for S in itertools.combinations(star, k):
        out['subsets'] += 1
        ok = TP.gate(base + list(S)); out['gate calls'] += 1
        out['subsets admitted'] += ok
        for t in other:
            out['gate calls'] += 1
            if TP.gate(base + list(S) + [t]):
                bad.add(t)
out['other triple admitted with some subset'] = len(bad)
print(json.dumps(out))
json.dump(out, open('/home/jscul/p-vs-np-contact-first/research/STAGE-TEMPLATE-20261202-001/out/n7_hub.json', 'w'), indent=1)
