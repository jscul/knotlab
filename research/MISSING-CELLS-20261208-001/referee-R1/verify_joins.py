"""Referee R1: check each of the 30 joins in cells.json with the referee's own SAT code on literal stages rebuilt from
the tapes, plus the validity of each part (its own closing at its own birth). Reads JSON only.
Per join (operands x, y; free z; axes; word; causes; parents):
  full before; exactly word and complement lost after; each of the four causes is a lower knot and its omission alone
  returns the word; the causes split two per side (each part's own two causes); each parent closing's omission alone
  returns the word; four-to-three on both words; the pair (x, y) held before the write.
Per part (the credited closing at the parent birth p): its write is upper[p-1] and its free name is the operand; its
panel is full before p; exactly its word and complement are lost after p; each of its causes returns its word;
its values agree with the join's word (after alignment).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/MISSING-CELLS-20261208-001/referee-R1/verify_joins.py
"""
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refcore import ROOT, load_tape, table, word_lits, flip, omit, one_shot, four_to_three   # noqa: E402

M = ROOT / 'research/MISSING-CELLS-20261208-001'


def part_check(base, upper, closing):
    p = closing['birth']
    before, after = base + upper[:p - 1], base + upper[:p]
    axes, word = closing['axes'], closing['word']
    none_before, lost = table(before, after, axes)
    wl = word_lits(axes, word)
    return {'birth': p, 'write_matches': sorted(upper[p - 1]) == sorted(closing['operands'] + [closing['free']]),
            'full_before': not none_before, 'exact_after': sorted(lost) == sorted([word, flip(word)]),
            'causes_lower': all(k < len(base) for k in closing['causes']),
            'causes_return': all(one_shot(omit(after, k), wl) for k in closing['causes']),
            'n_causes': len(closing['causes'])}


def main():
    cells = json.loads((M / 'cells.json').read_text())
    out = []
    t0 = time.time()
    for cell, v in cells.items():
        for pd in v['paid']:
            tape_path = f"research/MISSING-CELLS-20261208-001/tapes/{pd['tape']}.json"
            V, base, upper, _ = load_tape(tape_path)
            cen = json.loads((M / 'census' / (pd['tape'] + '.json')).read_text())
            c = pd['best']
            b = pd['birth']
            x, y = c['operands']
            z = c['free']
            axes, word, causes = c['axes'], c['word'], c['causes']
            assert sorted(upper[b - 1]) == sorted([x, y, z]) and axes[-1] == z
            before, after = base + upper[:b - 1], base + upper[:b]
            none_before, lost = table(before, after, axes)
            wl = word_lits(axes, word)
            cause_ret = {k: one_shot(omit(after, k), wl) for k in causes}
            par_ret = {p: one_shot(omit(after, len(base) + p - 1), wl) for p in c['parents']}
            ftt = [four_to_three(V, before, after, x, y, z, int(w[-1])) for w in (word, flip(word))]
            parts = []
            side_causes = []
            vals = dict(zip(axes[:-1], (int(ch) for ch in word[:-1])))
            for op, p in zip((x, y), c['parents']):
                cl = [r for r in cen['closings'] if r['birth'] == p]
                assert len(cl) == 1
                cl = cl[0]
                chk = part_check(base, upper, cl)
                chk['free_is_operand'] = cl['free'] == op
                f = 1 - int(cl['word'][-1])
                pv = {o: int(ch) for o, ch in zip(cl['axes'][:-1], cl['word'][:-1])}
                if f != int(word[-1]):
                    pv = {o: 1 - t for o, t in pv.items()}
                chk['values_agree'] = all(vals.get(o) == t for o, t in pv.items())
                parts.append(chk)
                side_causes.append(sorted(cl['causes']))
            held = [list(k) for k in before if x in k and y in k]
            rec = {'tape': pd['tape'], 'birth': b, 'write': list(upper[b - 1]), 'operands': [x, y], 'free': z,
                   'axes': axes, 'word': word, 'causes': causes, 'cause_knots': [list(after[k]) for k in causes],
                   'parents': c['parents'], 'full_before': not none_before, 'lost_after': lost,
                   'exact_after': sorted(lost) == sorted([word, flip(word)]),
                   'causes_lower': all(k < len(base) for k in causes), 'cause_returns': cause_ret,
                   'two_per_side': all(len(s) == 2 for s in side_causes) and sorted(side_causes[0] + side_causes[1]) == sorted(causes)
                   and not set(side_causes[0]) & set(side_causes[1]),
                   'parent_returns': par_ret, 'four_to_three': [t['passes'] for t in ftt],
                   'ftt_after': [t.get('after') for t in ftt], 'parts': parts, 'pair_held_before': held}
            rec['passes_six'] = (rec['full_before'] and rec['exact_after'] and rec['causes_lower'] and all(cause_ret.values())
                                 and all(par_ret.values()) and all(rec['four_to_three']))
            rec['parts_valid'] = all(p['write_matches'] and p['free_is_operand'] and p['full_before'] and p['exact_after']
                                     and p['causes_lower'] and p['causes_return'] and p['values_agree'] for p in parts)
            out.append(rec)
            print(pd['tape'], b, rec['passes_six'], rec['parts_valid'], rec['two_per_side'], len(held), round(time.time() - t0, 1), flush=True)
    (Path(__file__).resolve().parent / 'verify_joins.json').write_text(json.dumps(out, indent=1) + '\n')
    print('joins', len(out), 'pass six', sum(r['passes_six'] for r in out), 'parts valid', sum(r['parts_valid'] for r in out),
          'two per side', sum(r['two_per_side'] for r in out))


if __name__ == '__main__':
    main()
