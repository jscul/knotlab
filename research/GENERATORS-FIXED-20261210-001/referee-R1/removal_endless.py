"""Removal classifier on the two-way endless chain (own code): for each implied triple u of chain + seed, is u implied
by chain + (all other implied triples, infinitely many) without the seed? Exact: pair-of-blocks states, an infinite
right tail handled by the set F of pair states with an infinite forward path in the periodic augmented chain, and a
left tail free (no extra knots left of block 0; the bare chain extends backward from any block state)."""
import json, itertools
import numpy as np
from chainlib import Chain, MIXED, ALLW

def nae_ok(vals):
    return not (vals[0] == vals[1] == vals[2])

class PairEngine:
    def __init__(self, ch):
        self.ch = ch
        self.nodes = [(a, c) for a in range(ch.nb) for c in range(ch.nb) if ch.M[a, c]]
        self.idx = {n: i for i, n in enumerate(self.nodes)}
        # successor candidates: (a,c)->(c,d)
        self.succ = {i: [self.idx[(n[1], d)] for d in range(ch.nb) if ch.M[n[1], d]] for i, n in enumerate(self.nodes)}

    def val(self, node_triplet_blocks, nm, base):
        pass

    def trans_ok(self, i_node, j_node, pos, extra):
        """transition at position pos from (B_pos,B_pos+1) to (B_pos+1,B_pos+2); extra: list of knots (abs names)
        with min block == pos; all names in blocks pos..pos+2."""
        a, c = self.nodes[i_node]; _, d = self.nodes[j_node]
        st = {pos: self.ch.blocks[a], pos + 1: self.ch.blocks[c], pos + 2: self.ch.blocks[d]}
        for k in extra:
            if not nae_ok([st[bl][lo] for bl, lo in k]): return False
        return True

    def forward_inf(self, extra_rel):
        """nodes with infinite forward path in the periodic graph where each transition carries extra_rel (relative
        knots, block offsets from pos)."""
        X = set(range(len(self.nodes)))
        while True:
            Y = {i for i in X if any(j in X and self.trans_ok(i, j, 0, [tuple((o, l) for o, l in k) for k in extra_rel]) for j in self.succ[i])}
            if Y == X: return X
            X = Y

    def feasible(self, fixed, extra_at, s, e, F):
        """fixed: dict (blk,loc)->val for blocks in [s, e+1]; extra_at(pos) -> knots with min block pos; nodes at
        position s free; node at position e must lie in F."""
        def node_ok(i, pos):
            a, c = self.nodes[i]
            for (bl, lo), v in fixed.items():
                if bl == pos and self.ch.blocks[a][lo] != v: return False
                if bl == pos + 1 and self.ch.blocks[c][lo] != v: return False
            return True
        cur = {i for i in range(len(self.nodes)) if node_ok(i, s)}
        for pos in range(s, e):
            ex = extra_at(pos)
            nxt = set()
            for i in cur:
                for j in self.succ[i]:
                    if j in nxt: continue
                    if node_ok(j, pos + 1) and self.trans_ok(i, j, pos, ex): nxt.add(j)
            cur = nxt
            if not cur: return False
        return bool(cur & F)

def run(name, ch, implied_rel, implied_list_window, seed, K_lo, K_hi):
    """implied_rel: relative pattern(s) of the periodic implied family, as list of knots with block offsets relative to
    pos (min offset 0), applied at every pos >= start_pos[...]. implied_list_window: explicit list of implied triples
    (abs) in the transient part (positions < steady). We test each implied u with block index <= K_hi."""
    eng = PairEngine(ch)
    F = eng.forward_inf(implied_rel)
    res = []
    for u in implied_list_window:
        mn = min(x[0] for x in u)
        if mn > K_hi: continue
        def extra_at(pos, u=u):
            ks = [k for k in implied_all(pos) if tuple(sorted(k)) != tuple(sorted(u))]
            return ks
        s = -1; e = mn + 6
        # u implied by the others iff no state with u one-colour
        mono_possible = any(eng.feasible(dict(zip(u, (v, v, v))), extra_at, s, e, F) for v in (0, 1))
        res.append({'u': [list(x) for x in u], 'held_by_others_without_seed': not mono_possible})
    return res

if __name__ == '__main__':
    out = {}
    # stream: implied copies (y_k, w_{k+1}, x_{k+2}) for k >= 0; local w0 x1 y2 z3
    stream = Chain(4, [], [(0,2,5),(0,5,6),(1,5,7),(2,4,7),(3,6,7)])
    def implied_all(pos):
        return [((pos, 2), (pos + 1, 0), (pos + 2, 1))] if pos >= 0 else []
    globals()['implied_all'] = implied_all
    rel = [((0, 2), (1, 0), (2, 1))]
    us = [((k, 2), (k + 1, 0), (k + 2, 1)) for k in range(0, 6)]
    out['stream'] = run('stream', stream, rel, us, None, 0, 5)
    # also: seed alone (with no copies) implies each copy? and copies with seed: sanity
    # line: implied: block triples t_i (i>=1), and (a_i,b_i,b_{i+1}), (a_i,c_i,a_{i+1}), (b_i,c_i,c_{i+1}) for i >= 0
    line = Chain(3, [], [(1,4,5),(2,3,5),(0,3,4)])
    def implied_line(pos):
        ks = []
        if pos >= 0:
            ks += [((pos,0),(pos,1),(pos+1,1)), ((pos,0),(pos,2),(pos+1,0)), ((pos,1),(pos,2),(pos+1,2)), ((pos+1,0),(pos+1,1),(pos+1,2))]
        return ks
    globals()['implied_all'] = implied_line
    rel = [((0,0),(0,1),(1,1)), ((0,0),(0,2),(1,0)), ((0,1),(0,2),(1,2)), ((1,0),(1,1),(1,2))]
    us = []
    for k in range(0, 5): us += implied_line(k)
    out['line'] = run('line', line, rel, us, None, 0, 4)
    # also the seed itself on the line: is t_0 implied by chain + all implied triples?
    eng = PairEngine(line); F = eng.forward_inf(rel)
    t0 = ((0,0),(0,1),(0,2))
    mono = any(eng.feasible(dict(zip(t0,(v,v,v))), implied_line, -1, 6, F) for v in (0,1))
    out['line_seed_held_by_implied_set'] = not mono
    eng = PairEngine(stream); F = eng.forward_inf([((0, 2), (1, 0), (2, 1))])
    t0 = ((0,0),(0,2),(0,3))
    def imp_s(pos): return [((pos, 2), (pos + 1, 0), (pos + 2, 1))] if pos >= 0 else []
    mono = any(eng.feasible(dict(zip(t0,(v,v,v))), imp_s, -1, 6, F) for v in (0,1))
    out['stream_seed_held_by_copies'] = not mono
    json.dump(out, open('removal_endless.json', 'w'), indent=1)
    for k, v in out.items():
        if isinstance(v, list):
            print(k, sum(r['held_by_others_without_seed'] for r in v), 'of', len(v), [ (r['u'], r['held_by_others_without_seed']) for r in v][:24])
        else: print(k, v)
