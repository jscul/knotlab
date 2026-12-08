"""Referee R1: the frozen reader's own depth-two credits in the missing cells, tested on their own readings with referee
code: full panel before, exactly word and complement lost after, each cause returning the word, each candidate parent
closing (an earlier credited row whose free name is an operand and whose causes lie inside the reading's causes)
returning the word, and four-to-three on the reader's operand pair. Reads JSON only. Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/MISSING-CELLS-20261208-001/referee-R1/reader_credits.py
"""
from pathlib import Path
import glob
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refcore import load_tape, table, word_lits, flip, omit, one_shot, four_to_three   # noqa: E402

M = Path('research/MISSING-CELLS-20261208-001')
out = []
for c in sorted(glob.glob(str(M / 'census/*.json'))):
    cen = json.loads(Path(c).read_text())
    rows = [r for r in cen['closings'] if r['depth'] >= 2]
    if not rows:
        continue
    V, base, upper, _ = load_tape(cen['tape'])
    for r in rows:
        b = r['birth']
        before, after = base + upper[:b - 1], base + upper[:b]
        axes, word = r['axes'], r['word']
        nb, lost = table(before, after, axes)
        wl = word_lits(axes, word)
        x, y = r['operands']
        z = r['free']
        par = []
        for q in cen['closings']:
            if q['free'] in (x, y) and q['birth'] < b and set(q['causes']) <= set(r['causes']):
                par.append({'birth': q['birth'], 'free': q['free'], 'returns': one_shot(omit(after, len(base) + q['birth'] - 1), wl)})
        ftt = [four_to_three(V, before, after, x, y, z, int(w[-1]))['passes'] for w in (word, flip(word))]
        held = [list(k) for k in before if x in k and y in k]
        rec = {'census': Path(c).name, 'birth': b, 'operands': [x, y], 'free': z, 'axes': axes, 'word': word,
               'causes': r['causes'], 'full_before': not nb, 'exact_after': sorted(lost) == sorted([word, flip(word)]),
               'causes_return': all(one_shot(omit(after, k), wl) for k in r['causes']), 'candidate_parents': par,
               'four_to_three': ftt, 'pair_held_with': held}
        out.append(rec)
        print(json.dumps({k: rec[k] for k in ('census', 'birth', 'operands', 'free', 'full_before', 'exact_after', 'causes_return',
                                             'candidate_parents', 'four_to_three', 'pair_held_with')}))
(M / 'referee-R1/reader_credits.json').write_text(json.dumps(out, indent=1) + '\n')
