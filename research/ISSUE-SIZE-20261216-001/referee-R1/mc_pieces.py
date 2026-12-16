"""Sampled (seeded) mechanism check for 'on two originals even still exposes odd almost
surely' (four.md: whole odd six against mixed even six; while both remain possible there
are at least two historical pieces, mergers are finitely many). Draw from the whole odd six
(the even start's issue), watch the mixed even six. Track pieces of the six first-issue
names (union of the payers' pieces at each payment). Tables kept per independent block, no
folding, labels kept. Stops at refusal, at nmax payments, or when a block exceeds gmax groups.
usage: mc_pieces.py runs nmax gmax seed"""
import sys, random, time
import numpy as np
import wt

runs, nmax, gmax, seed = map(int, sys.argv[1:5])
q = 6
rng = random.Random(seed)


def split(labels, sizes, TH, TJ):
    LH, dH, eH = wt.menu(TH, sizes)
    LJ, dJ, eJ = wt.menu(TJ, sizes)
    blocks = wt.join(wt.components(LH, sizes), wt.components(LJ, sizes), len(sizes))
    assert wt.is_product(TH, blocks) and wt.is_product(TJ, blocks)
    return [([labels[a] for a in bl], [sizes[a] for a in bl], wt.proj(TH, bl), wt.proj(TJ, bl)) for bl in blocks]


out = {'refused': [], 'grown': [], 'nmax': []}
viol = 0
t0 = time.time()
for r in range(runs):
    # labels: ('o', k) for each original name (singleton groups so pieces stay distinct)
    TH = wt.from_words(6, {w for w in range(64) if bin(w).count('1') % 2 == 1})
    TJ = wt.from_words(6, {w for w in range(64) if bin(w).count('1') in (2, 4)})
    piece = {('o', k): k for k in range(6)}     # label -> piece id (union-find on ids)
    parent = list(range(6))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    blocks = split([('o', k) for k in range(6)], [1] * 6, TH, TJ)
    t = 0
    status = None
    while t < nmax:
        menus = [wt.menu(b[2], b[1]) for b in blocks]
        e = sum(mm[2] for mm in menus)
        if any(len(b[1]) > gmax for b in blocks):
            status = 'grown'; break
        cands, wts = [], []
        for bi, (b, (L, d, eb)) in enumerate(zip(blocks, menus)):
            labels, sizes = b[0], b[1]
            for a in range(len(sizes)):
                for c in range(a, len(sizes)):
                    if L[a, c]:
                        cnt = sizes[a] * (sizes[a] - 1) // 2 if a == c else sizes[a] * sizes[c]
                        cands.append((bi, a, c)); wts.append(cnt * (1 / d[a] + 1 / d[c]))
        bi, a, c = rng.choices(cands, wts)[0]
        t += 1
        labels, sizes, bh, bj = blocks[bi]
        if not wt.legal(bj, sizes, a, c):
            status = 'refused'; break
        pa, pc = find(piece[labels[a]]), find(piece[labels[c]])
        if pa != pc:
            parent[pa] = pc
        nh, ns, drop = wt.pay(bh, sizes, a, c, q)
        nj, _, _ = wt.pay(bj, sizes, a, c, q)
        newlab = ('i', t)
        piece[newlab] = pc
        nl = [x for k, x in enumerate(labels) if k not in drop] + [newlab]
        blocks = blocks[:bi] + blocks[bi + 1:] + split(nl, ns, nh, nj)
    npieces = len({find(k) for k in range(6)})
    if status != 'refused' and npieces < 2:
        viol += 1
    out[status or 'nmax'].append((t, npieces))
print(f'runs={runs} nmax={nmax} gmax={gmax} seed={seed} ({time.time()-t0:.1f}s)')
for k, v in out.items():
    print(f'  {k}: {len(v)} runs; pieces at stop: {sorted(set(p for _, p in v))}; payments: min {min([x for x,_ in v], default=None)} max {max([x for x,_ in v], default=None)}')
print('  runs with the rival still possible but fewer than two pieces (would contradict the proof):', viol)
