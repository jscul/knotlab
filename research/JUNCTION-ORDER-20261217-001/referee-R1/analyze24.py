import json, collections
rows = [json.loads(l) for l in open('survey24.jsonl')]
c4 = collections.Counter(); c5 = collections.Counter()
ex4 = {}
for d in rows:
    for B in d['blocks']:
        m = len(B['rules'])
        if m == 4:
            W = [g['witness'] for g in B['groupings']]
            nn = [g['ring_non_neighbours'][0] for g in B['groupings']]
            assert len(B['rings']) == 1 and not B['k4']
            assert all(g['missing'] == 2 and g['allowed'] == 3 for g in B['groupings'])
            wr = W[nn.index(True)]
            others = [w for w, t in zip(W, nn) if not t]
            verdict = 'highest' if wr > max(others) else ('lowest' if wr < min(others) else 'middle/tie')
            key = (tuple(sorted(B['links'].items())), verdict, tuple(W), tuple(nn))
            c4[(verdict)] += 1
            ex4.setdefault((verdict, tuple(sorted(B['links'].items()))), []).append((d['pairs'], W, nn))
        elif m == 5:
            c5[len(B['rings'])] += 1
print('blocks of four at 24 names (per history):', dict(c4))
for k, v in ex4.items():
    print(k, len(v), v[0])
print('blocks of five: number of Hamiltonian rings -> histories', dict(c5))
