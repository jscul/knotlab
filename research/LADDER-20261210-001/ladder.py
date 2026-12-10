"""The ladder's designs, read by the pure closure (gridclose.py; exact by MEET-STREAMS' theorem when the medium has a
consistent sign) and checked by SAT on a window (MEET-STREAMS medium.py). Usage: ladder.py DESIGN W_CLOSURE W_SAT"""
import json, sys
sys.path.insert(0, '../MEET-STREAMS-20261210-001')
from gridclose import close, starts
from medium import Medium, forbidden

DESIGNS = {
    # rung 1: one stream
    'stream': dict(dirs={'H': (1, 0), 'V': (0, 1)}, meets=(), double=(), seeds=[('V', 2, 0)]),
    # rung 2: a source of streams: V and R zigzag between H (j = 0) and G (j = h = 5)
    'gun': dict(dirs={'H': (1, 0), 'G': (1, 0), 'V': (0, 1), 'R': (1, -1)}, meets=(('G1', 'V', 'G', 'R'), ('G2', 'R', 'H', 'V')),
                double=('H', 'G'), seeds=[('H', 0, 0), ('G', 0, 5), ('V', 2, 0)]),
    # rung 3 (the advisor's construction): the doubling counter (H, D, V, R) and a gun (walls P, Q; carriers E, L)
    # whose E streams each meet the counter's V streams and start Z streams (read by no meeting)
    'source_of_sources': dict(dirs={'H': (1, 0), 'V': (0, 1), 'D': (1, 1), 'R': (1, -1), 'P': (0, 1), 'Q': (0, 1), 'E': (1, 0), 'L': (-1, 1), 'Z': (-1, 1)},
                              meets=(('G1', 'V', 'D', 'R'), ('G2', 'R', 'H', 'V'), ('G3', 'E', 'Q', 'L'), ('G4', 'L', 'P', 'E'), ('G5', 'V', 'E', 'Z')),
                              double=('H', 'E'), seeds=[('H', 0, 0), ('D', 0, 0), ('V', 1, 0), ('P', 2, 1), ('Q', 5, 1), ('E', 2, 1)]),
    # control: the counter replaced by a gun (V streams at 2 + 4m)
    'control_gun_not_counter': dict(dirs={'H': (1, 0), 'G': (1, 0), 'V': (0, 1), 'R': (1, -1), 'P': (0, 1), 'Q': (0, 1), 'E': (1, 0), 'L': (-1, 1), 'Z': (-1, 1)},
                              meets=(('G1', 'V', 'G', 'R'), ('G2', 'R', 'H', 'V'), ('G3', 'E', 'Q', 'L'), ('G4', 'L', 'P', 'E'), ('G5', 'V', 'E', 'Z')),
                              double=('H', 'G', 'E'), seeds=[('H', 0, 0), ('G', 0, 4), ('V', 2, 0), ('P', 2, 1), ('Q', 5, 1), ('E', 2, 1)]),
}

def read(name, Wc, Ws):
    d = DESIGNS[name]
    F = close(d['dirs'], d['meets'], d['seeds'], Wc); s = starts(F, d['dirs'])
    M = Medium(Ws, dirs=d['dirs'], double=d['double'], meets=d['meets'])
    keys = [k for k in M.blocks if isinstance(k[0], str) and len(k) == 3 and k[0] in d['dirs']]
    S = forbidden(M, d['seeds'], keys)
    Fs = close(d['dirs'], d['meets'], d['seeds'], Ws)
    Fsk = {(T, i, j) for T, blk in Fs.items() for (i, j) in blk}
    return {'design': name, 'balanced': M.balanced(), 'starts_by_kind_closure': {T: v[:40] for T, v in s.items()},
            'n_starts_closure': {T: len(v) for T, v in s.items()}, 'sat_equals_closure_window': S == Fsk, 'W_closure': Wc, 'W_sat': Ws}

if __name__ == '__main__':
    r = read(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    print(json.dumps({k: v for k, v in r.items() if k != 'starts_by_kind_closure'}), json.dumps(r['starts_by_kind_closure'].get('V', [])[:20]))
