"""Referee R2, point 5: the study's fast reader (`words_fast`, job_weigh.py) against my brute-force reader (every one of
the 2^16 words by its own SAT call, on the whole stage, no pruning), on sets whose fast-reader values are stored:
- Part 4's W0 16-name sets (total and split), and their 'no_top10' arm (the ten names with most knots outside W
  deleted), at 150 names;
- the big: law-order reads of names 100-115 at 150 and 1,200 names;
- the partners arms at 1,200 names (partners.py's 'partners', partners2.py's 'joining' and 'off_set').
My depth-first reader (r2lib.words_dfs) is run beside both.
Run from the repository root:  .venv/bin/python -B .../referee-R2/p5_fast.py OUT.json
"""
from collections import Counter
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402
sys.path.insert(0, str(R.ROOT / 'scripts'))
from longrun import load_results  # noqa: E402

HERE = R.ROOT / 'research/ORDER-FREE-20261210-001'


def top_outside(K, W, count=10):
    deg = Counter(v for k in K for v in k)
    return [v for v in sorted(deg, key=lambda v: (-deg[v], v)) if v not in W][:count]


def compare(label, K, W, stored, split_stored=None):
    t = time.time()
    Rb = R.words_brute(K, W)
    tb = time.time() - t
    t = time.time()
    Rd = R.words_dfs(K, W)
    td = time.time() - t
    from math import log2
    rec = {'label': label, 'stored': stored, 'brute': len(W) - log2(len(Rb)), 'dfs': len(W) - log2(len(Rd)),
           'dfs_equals_brute': bool(len(Rb) == len(Rd) and (Rb == Rd).all()), 'brute_s': round(tb, 1),
           'dfs_s': round(td, 1), 'words': int(len(Rb))}
    rec['diff_stored_brute'] = abs(rec['stored'] - rec['brute'])
    if split_stored:
        mine = R.split_terms(Rb, len(W))
        rec['split_max_diff'] = max(abs(mine[k] - split_stored[k]) for k in mine)
    print(label, round(stored, 6), round(rec['brute'], 6), rec['dfs_equals_brute'], rec['brute_s'], flush=True)
    return rec


def main():
    out = []
    wt = load_results(str(HERE / 'runs/weigh'))
    for name in ('A_7000006', 'A_7000017'):
        K = R.prefix_names(R.load(name), 150)
        for s in wt[f'wt:{name}']['result']['W0']['sets']:
            W = s['W']
            split = {k: s[k] for k in ('total', 'seen_by_pairs', 'three', 'four', 'five', 'wider')}
            out.append(compare(f'{name} W0 set {W[:3]}..', K, W, s['total'], split))
            if 'no_top10' in s:
                out.append(compare(f'{name} W0 set {W[:3]}.. no_top10', R.without_names(K, top_outside(K, W)), W,
                                   s['no_top10']))
    rr = load_results(str(HERE / 'runs/reread'))
    name = 'A_7000002'
    big = rr[f'big:{name}']['result']['law']['sets']['law_100_115']['bits']
    KK = R.load(name)
    for n in ('150', '1200'):
        out.append(compare(f'{name} big law 100-115 at {n}', R.prefix_names(KK, int(n)), list(range(100, 116)), big[n]))
    p1 = json.loads((HERE / 'out/partners_A0.json').read_text())['A_16']
    p2 = json.loads((HERE / 'out/partners2_0.json').read_text())['A_16']
    K = R.prefix_names(R.load('A_16'), 1200)
    W = list(range(100, 116))
    Ws = set(W)
    share = Counter()
    for k in K:
        if set(k) & Ws:
            for v in k:
                if v not in Ws:
                    share[v] += 1
    deg = Counter(v for k in K for v in k)
    Ps = sorted(share, key=lambda v: (-share[v], -deg[v], v))[:10]
    assert len(K) - len(R.without_names(K, Ps)) == p1['partners']['deleted']
    out.append(compare('A_16 partners arm', R.without_names(K, Ps), W, p1['partners']['bits']))
    Ps = set(Ps)
    joining = {k for k in K if set(k) & Ws and set(k) & Ps}
    off = {k for k in K if set(k) & Ps and not set(k) & Ws}
    out.append(compare('A_16 joining arm', [k for k in K if k not in joining], W, p2['joining']))
    out.append(compare('A_16 off_set arm', [k for k in K if k not in off], W, p2['off_set']))
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
