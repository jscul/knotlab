"""(a-hist) at five births (six knots) on a sample of three-birth subtrees (referee's own seed)."""
import sys, json, random, hashlib, time
from collections import defaultdict
from eng import history_system
from hist import children

def run(n_sub, seed):
    t0 = time.time()
    # the 81 three-birth states
    frontier = [[]]
    for d in range(3):
        nxt = []
        for p in frontier:
            s = history_system(p, 3)
            menu, ill, tot = s.menu()
            nxt.extend(children(s, p, menu))
        frontier = nxt
    assert len(frontier) == 81, len(frontier)
    subs = random.Random(seed).sample(range(81), n_sub)
    g1 = defaultdict(set); g2 = defaultdict(set)
    n = 0
    for i in subs:
        p3 = frontier[i]
        s3 = history_system(p3, 3)
        m3, _, _ = s3.menu()
        for p4 in children(s3, p3, m3):
            s4 = history_system(p4, 3)
            m4, _, _ = s4.menu()
            for p5 in children(s4, p4, m4):
                s5 = history_system(p5, 3)
                tk = hashlib.sha1(s5.table_key()[1]).hexdigest()
                g1[repr(s5.hank_key(1))].add((tk, tuple(map(tuple, p5))))
                g2[repr(s5.hank_key(2))].add((tk, tuple(map(tuple, p5))))
                n += 1
        print('subtree', i, 'done, histories so far', n, round(time.time() - t0, 1), flush=True)
    out = dict(subtrees=sorted(subs), seed=seed, histories=n)
    for name, g in (('reading1', g1), ('reading2', g2)):
        multi = [v for v in g.values() if len(v) >= 2]
        sep = [v for v in multi if len({t for t, _ in v}) >= 2]
        out[name] = dict(groups=len(g), multi=len(multi), hist_in_multi=sum(len(v) for v in multi), separating=len(sep))
    print(json.dumps(out))

if __name__ == '__main__':
    run(int(sys.argv[1]), int(sys.argv[2]))
