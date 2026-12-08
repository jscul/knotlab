"""Referee spot-check of credited closings with own SAT code (imports nothing of the author's).

Draws a stratified sample of credited closings from census/*.json with seed 20261209 and, for each,
rebuilds the literal stage from the stored tape and checks:
  knot   the tape's write at that birth is an old write on {operands, free};
  names  the recorded width n equals 47 + fresh births so far; held_before matches the tape;
  shape  S = axes minus free are originals, |S| <= 13, free upper-born and outside S;
  table  panel S + free is full before the write and loses exactly the word and its complement after;
  proj   every proper projection of the word is allowed after;
  causes each listed lower knot, omitted alone (write present), returns the word; count >= 2^depth;
  sides  (semantic, informative) S forces both operands to the word's free bit before the write; for
         each cause, whether omitting it breaks the forcing of operand p, of q, or of neither.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/referee-R1/spotcheck.py
"""
from collections import defaultdict
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stage import Stage, load_base47, load_tape, L, STUDY  # noqa: E402

V = 47


def band(n):
    return 'le300' if n <= 300 else '300-600' if n <= 600 else '600-1200'


def draw(seed=20261209):
    rows = []
    for f in sorted((STUDY / 'census').glob('*.json')):
        if f.name == 'summary.json':
            continue
        for r in json.loads(f.read_text())['closings']:
            rows.append((f.stem, r))
    strata = defaultdict(list)
    for stem, r in rows:
        cls = 'd2' if r['depth'] >= 2 else ('re' if r['held_before'] else 'new')
        strata[(band(r['n']), cls)].append((stem, r))
    quota = {('300-600', 're'): 7, ('300-600', 'new'): 7, ('600-1200', 're'): 7, ('600-1200', 'new'): 7,
             ('le300', 're'): 4, ('le300', 'new'): 4, ('le300', 'd2'): 2}
    rng = random.Random(seed)
    pick = []
    for key in sorted(quota):
        pool = strata[key]
        pick += rng.sample(pool, min(quota[key], len(pool)))
    # make sure closings with both operands upper-born are represented in the late bands
    late0 = [(s, r) for s, r in rows if r['n'] > 300 and all(v >= V for v in r['operands'])]
    have = {(s, r['birth']) for s, r in pick}
    extra = [x for x in late0 if (x[0], x[1]['birth']) not in have]
    pick += rng.sample(extra, min(6, len(extra)))
    return pick


def check(base, stem, r, tapes):
    acc = tapes.setdefault(stem, load_tape(stem))
    i = r['birth']
    knot, fresh = acc[i - 1]
    p, q = r['operands']
    f = r['free']
    res = {'tape': stem, 'birth': i, 'n': r['n'], 'depth': r['depth'], 'held_before': r['held_before'],
           'operands': [p, q], 'free': f, 'width': r['width'], 'orig_operands': sum(v < V for v in (p, q))}
    res['knot'] = (not fresh) and knot == tuple(sorted((p, q, f)))
    res['names'] = V + sum(1 for _, fr in acc[:i] if fr) == r['n']
    held = set()
    for k in base + [k for k, _ in acc[:i - 1]]:
        a, b, c = k
        held |= {frozenset((a, b)), frozenset((a, c)), frozenset((b, c))}
    res['held_ok'] = (frozenset((p, q)) in held) == r['held_before']
    axes = r['axes']
    S = axes[:-1]
    word = r['word']
    s = int(word[-1])
    res['shape'] = all(v < V for v in S) and len(S) <= 13 and f >= V and axes[-1] == f and f not in S \
        and len(word) == len(axes) == r['width'] and sorted(S) == list(S)
    st = Stage(base, acc, i)
    full, lost = st.table(axes, word)
    comp = ''.join('1' if c == '0' else '0' for c in word)
    res['table'] = full and sorted(lost) == sorted([word, comp])
    res['full_before'] = full
    res['lost_after'] = lost if len(lost) <= 6 else f'{len(lost)} words'
    lits = [L(v, int(b)) for v, b in zip(axes, word)]
    res['proj'] = all(st.sat(lits[:j] + lits[j + 1:], after=True) for j in range(len(lits)))
    returns = {k: bool(st.sat(lits, after=True, drop=k)) for k in r['causes']}
    res['causes_return'] = all(returns.values())
    res['causes_count_ok'] = len(r['causes']) >= 2 ** r['depth']
    # semantic sides
    Sl = [L(v, int(b)) for v, b in zip(S, word[:-1])]
    res['S_forces_p'] = not st.sat(Sl + [L(p, 1 - s)], after=False)
    res['S_forces_q'] = not st.sat(Sl + [L(q, 1 - s)], after=False)
    side = {}
    for k in r['causes']:
        bp = bool(st.sat(Sl + [L(p, 1 - s)], after=False, drop=k))
        bq = bool(st.sat(Sl + [L(q, 1 - s)], after=False, drop=k))
        side[k] = 'p' if bp and not bq else 'q' if bq and not bp else 'both' if bp and bq else 'neither'
    res['cause_sides'] = side
    np_ = sum(1 for v in side.values() if v in ('p', 'both'))
    nq_ = sum(1 for v in side.values() if v in ('q', 'both'))
    need = 2 ** (r['depth'] - 1)
    res['sides_ok'] = np_ >= need and nq_ >= need
    st.close()
    res['pass'] = all(res[k] for k in ('knot', 'names', 'held_ok', 'shape', 'table', 'proj', 'causes_return',
                                       'causes_count_ok'))
    return res


def main():
    base = load_base47()
    tapes = {}
    out = []
    for stem, r in draw():
        res = check(base, stem, r, tapes)
        out.append(res)
        print(json.dumps({k: res[k] for k in ('tape', 'birth', 'n', 'depth', 'held_before', 'orig_operands',
                                              'width', 'pass', 'sides_ok')}), flush=True)
    summary = {'sampled': len(out), 'pass': sum(r['pass'] for r in out),
               'sides_ok': sum(r['sides_ok'] for r in out),
               'by_band': {b: sum(1 for r in out if band(r['n']) == b) for b in ('le300', '300-600', '600-1200')},
               'zero_original_operands': sum(1 for r in out if r['orig_operands'] == 0)}
    (HERE / 'spotcheck.json').write_text(json.dumps({'summary': summary, 'rows': out}, indent=1) + '\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
