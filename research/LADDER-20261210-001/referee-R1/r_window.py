"""Referee R1: window closures ([0, W)^2, the window as a medium of its own) and the control on the endless medium.
 - rung 3: Z starts in the window; E streams with >= 4 Z children (the advisor's predictions);
 - control (window): E streams with >= 4 Z children;
 - control (endless, region with margin): Z starts at (2 + 4m, 1 + 3k) iff k < 4; per-E Z children; V streams; levels;
 - rung 2: V starts at 2 + 5m (window and endless); children per stream.
Usage: r_window.py"""
import json, sys
from collections import defaultdict
from rmed import MEDIA, Closure

def zchildren_by_E(C, W):
    per = defaultdict(int)
    for (i, j) in C.starts('Z'):
        if 0 <= i < W and 0 <= j < W:
            for a, b in C.firings_at('Z', i, j):
                s = C.stream_start('E', i, j); per[s[2]] += 1
    return per

def main():
    out = {'rung3_window': [], 'control_window': [], 'control_endless': [], 'rung2': []}
    for W in (30, 32, 64, 128, 256, 512, 1024):
        C = Closure(MEDIA['rung3'], 0, W, 0, W)
        per = zchildren_by_E(C, W)
        out['rung3_window'].append({'W': W, 'Z_starts': len(C.starts('Z')),
                                    'E_with_ge4_Z': sum(1 for v in per.values() if v >= 4),
                                    'V_starts': sorted(i for i, j in C.starts('V'))})
        C = Closure(MEDIA['control'], 0, W, 0, W)
        per = zchildren_by_E(C, W)
        out['control_window'].append({'W': W, 'Z_starts': len(C.starts('Z')),
                                      'E_with_ge4_Z': sum(1 for v in per.values() if v >= 4),
                                      'E_heights_with_ge4': sorted(h for h, v in per.items() if v >= 4),
                                      'max_Z_children_E_k_ge_4': max([v for h, v in per.items() if h >= 13] or [0])})
    for W in (64, 256, 1024):
        m = 8
        C = Closure(MEDIA['control'], -m, 2 * W + m, -m, W + m)
        Zst = set(C.starts('Z'))
        bad = []; checked = 0
        for mm in range(0, W):
            a = 2 + 4 * mm
            if a >= W: break
            for k in range(0, W):
                if 1 + 3 * k >= W: break
                checked += 1
                if ((a, 1 + 3 * k) in Zst) != (k < 4): bad.append((mm, k))
        win = lambda i, j: 0 <= i < W and 0 <= j < W
        other = [s for s in Zst if win(*s) and not ((s[0] - 2) % 4 == 0 and (s[1] - 1) % 3 == 0)]
        per = zchildren_by_E(C, W)
        # children of every stream in the window
        seeds = {tuple(s) for s in MEDIA['control']['seeds']}
        ch = defaultdict(set)
        for T in C.kinds:
            for (i, j) in C.starts(T):
                if not win(i, j) or (T, i, j) in seeds: continue
                for a_, b_ in C.firings_at(T, i, j):
                    ch[C.stream_start(a_, i, j)].add((T, i, j)); ch[C.stream_start(b_, i, j)].add((T, i, j))
        byk = defaultdict(list)
        for s, c in ch.items(): byk[s[0]].append(len(c))
        out['control_endless'].append({'W': W, 'checked': checked, 'failures': bad[:10], 'n_failures': len(bad),
                                       'other_Z_starts': other[:5],
                                       'Z_children_by_E_height': {h: per.get(h, 0) for h in (1, 4, 7, 10, 13, 16, 31, 61)},
                                       'children_by_parent_kind': {T: {'streams': len(v), 'max': max(v), 'sum': sum(v)} for T, v in byk.items()},
                                       'P_children': len(ch.get(('P', 2, 1), ()))})
    for W in (30, 128, 512):
        Cw = Closure(MEDIA['rung2'], 0, W, 0, W)
        Ce = Closure(MEDIA['rung2'], -8, W + 16, -8, W + 16)
        vs_w = sorted(i for i, j in Cw.starts('V'))
        vs_e = sorted(i for i, j in Ce.starts('V') if 0 <= i < W)
        hand = [2 + 5 * m for m in range(W) if 2 + 5 * m < W]
        out['rung2'].append({'W': W, 'V_window_eq_hand': vs_w == hand, 'V_endless_eq_hand': vs_e == hand,
                             'V_starts_j': sorted(set(j for i, j in Ce.starts('V') if 0 <= i < W)),
                             'R_starts': sorted(Ce.starts('R'))[:6]})
    return out

if __name__ == '__main__':
    r = main()
    json.dump(r, open('out/window.json', 'w'), indent=1)
    for k, v in r.items():
        for row in v: print(k, json.dumps(row)[:600])
