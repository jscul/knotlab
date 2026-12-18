import json, sys
from collections import defaultdict, Counter
recs = [json.loads(l) for l in open(sys.argv[1])]
maxK = max(r['K'] for r in recs)
print('states', len(recs), 'by K', Counter(r['K'] for r in recs))
for K in sorted(set(r['K'] for r in recs)):
    rs = [r for r in recs if r['K'] == K]
    for reading in ('hank1', 'hank2'):
        g = defaultdict(list)
        for r in rs:
            g[r[reading]].append(r)
        multi = [v for v in g.values() if len(v) >= 2]
        sep = [v for v in multi if len({r['hash_table'] for r in v}) >= 2]
        msep = [v for v in multi if len({r['menu_sig'] for r in v}) >= 2]
        print(f'K={K} {reading}: groups {len(g)}, with >=2: {len(multi)} ({sum(len(v) for v in multi)} hist), table-separating {len(sep)}, menu-separating {len(msep)}')
        if reading == 'hank1' and sep:
            ex = min(sep, key=lambda v: sum(len(r['pairs_hist']) for r in v))
            print('   example', [r['pairs_hist'] for r in ex][:3], [r['nmiss'] for r in ex][:3])
        if reading == 'hank2' and sep:
            for v in sep[:3]:
                print('   hank2-separating', [r['pairs_hist'] for r in v], [r['nmiss'] for r in v])
# one-letter
after = [r for r in recs if r['K'] >= 2]
print('one-letter difference in', sum(r['one_letter'] for r in after), 'of', len(after), 'states after first birth')
print('complete menus', sum(r['complete'] for r in recs), 'of', len(recs))
print('lemA', sum(r['lemA'] for r in recs), 'lemB', sum(r['lemB'] for r in recs), 'A or B', sum(r['lemA'] or r['lemB'] for r in recs))
print('A or B but incomplete:', sum((r['lemA'] or r['lemB']) and not r['complete'] for r in recs))
print('c distribution', Counter(r['c'] for r in recs))
print('c>=2 incomplete:', sum(r['c'] >= 2 and not r['complete'] for r in recs))
c1 = [r for r in recs if r['c'] == 1]
print('c==1 states', len(c1), 'complete among them', sum(r['complete'] for r in c1), 'parity rule bad class pairs', sum(r['parity_rule_bad_classpairs'] for r in c1))
print('c==1 name pairs', sum(r['pairs'] for r in c1 if r['K']>1))
inc = [r for r in recs if not r['complete']]
for r in inc[:20]:
    print('  incomplete', r['pairs_hist'], 'illegal', r['illegal'], 'of', r['pairs'], 'c', r['c'], 'full', r['full'])
