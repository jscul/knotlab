"""Referee R1, claim 1: recheck credited closings of the census on the literal stages with this referee's own SAT code.

For each chosen closing (all with nominal_depth >= 2, plus a seeded sample of the others) on the stage made of the
prefix lower and every birth before the write:
  - the write is the tape's knot at that position and equals operands + free; free is upper-born;
  - the panel (axes) is full before the write; after it exactly the word and its complement are lost;
  - every proper projection of the word is allowed after (prime);
  - each listed cause is a lower knot whose omission alone returns the word;
  - N = every lower knot whose omission alone returns the word (not only listed ones), and a semantic side split:
    k is on side p when, in the stage before the write with k omitted, the measured originals no longer force p to the
    word's bit (same for q). A 2+2 split exists iff |Bp| >= 2, |Bq| >= 2, |Bp u Bq| >= 4.
Usage: r1_closings.py CASE [CASE ...]   (CASE as in runs/<CASE>.json.gz)
"""
import json
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from satstage import STUDY, Stage, lit, load, prefix_split, tape  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'results'


def check_closing(knots, first, W, growing, c):
    i = first + c['after_prefix'] - 1
    kw = tuple(sorted(knots[i]))
    rep = {'after_prefix': c['after_prefix'], 'depth': c['depth'], 'nominal_depth': c.get('nominal_depth'),
           'width': c['width'], 'causes': c['causes']}
    rep['knot_matches'] = kw == tuple(sorted(c['operands'] + [c['free']]))
    rep['free_upper_born'] = c['free'] >= W
    if growing:
        lower = list(knots[:first]) + [knots[j] for j in range(first, i) if max(knots[j]) < W]
        hard = [knots[j] for j in range(first, i) if max(knots[j]) >= W]
    else:
        lower = list(knots[:first])
        hard = list(knots[first:i])
    names = max(max(k) for k in knots[:i + 1]) + 1
    L = len(lower)
    st = Stage(hard, lower + [kw], names)
    axes = c['axes']
    bits = [int(x) for x in c['word']]
    word = [lit(v, b) for v, b in zip(axes, bits)]
    comp = [-x for x in word]
    w = len(word)
    f, s = axes[-1], bits[-1]
    rep['free_is_last_axis'] = f == c['free']
    before = {'off': (L,)}
    after = {'off': ()}

    def S(lits, **kw_):
        return st.sat(lits, **kw_)
    # table before: every word allowed; after: all but the word and its complement
    full_before = True
    exact_after = True
    for m in range(1 << w):
        ws = [lit(v, (m >> t) & 1) for t, v in enumerate(axes)]
        if not S(ws, **before):
            full_before = False
        a = S(ws, **after)
        lost_expected = ws == word or ws == comp
        if a == lost_expected:
            exact_after = False
    rep['panel_full_before'] = full_before
    rep['exactly_pair_lost_after'] = exact_after
    rep['prime_after'] = all(S(word[:t] + word[t + 1:], **after) for t in range(w))
    # listed causes: lower knots, each omitted alone returns the word
    rep['causes_are_lower'] = all(0 <= k < L for k in c['causes'])
    rep['each_cause_returns_word'] = all(S(word, off=(k,)) for k in c['causes'] if 0 <= k < L)
    # every separately necessary lower knot
    N = [k for k in range(L) if S(word, off=(k,))]
    rep['N'] = N
    rep['listed_causes_subset_of_N'] = set(c['causes']) <= set(N)
    # semantic sides in the stage before the write
    origs = word[:-1]
    p, q = c['operands']
    fp = [-lit(p, s)]   # p != s
    fq = [-lit(q, s)]
    rep['S_alive_before'] = S(origs, **before)
    rep['S_forces_p_before'] = not S(origs + fp, **before)
    rep['S_forces_q_before'] = not S(origs + fq, **before)
    Bp = [k for k in N if S(origs + fp, off=(k, L))]
    Bq = [k for k in N if S(origs + fq, off=(k, L))]
    rep['Bp'], rep['Bq'] = Bp, Bq
    rep['semantic_2plus2'] = len(Bp) >= 2 and len(Bq) >= 2 and len(set(Bp) | set(Bq)) >= 4
    rep['semantic_1plus1'] = len(Bp) >= 1 and len(Bq) >= 1 and len(set(Bp) | set(Bq)) >= 2
    rep['listed_cause_count_ok'] = len(c['causes']) >= 2 ** c['depth']
    st.delete()
    rep['ok'] = all(rep[k] for k in ('knot_matches', 'free_upper_born', 'free_is_last_axis', 'panel_full_before',
                                     'exactly_pair_lost_after', 'prime_after', 'causes_are_lower',
                                     'each_cause_returns_word', 'listed_causes_subset_of_N', 'S_alive_before',
                                     'S_forces_p_before', 'S_forces_q_before', 'listed_cause_count_ok',
                                     'semantic_1plus1'))
    return rep


def main():
    rng = random.Random(20261207)
    allres = {}
    for case in sys.argv[1:]:
        d = load(STUDY / 'runs' / f'{case}.json.gz')
        law, seed, W = d['law'], d['seed'], d['W']
        start, births = tape(law, seed)
        knots, first = prefix_split(start, births, W)
        assert first == d['lower_knots'], (first, d['lower_knots'])
        cl = d['closings']
        deep = [c for c in cl if c.get('nominal_depth', 1) >= 2]
        rest = [c for c in cl if c.get('nominal_depth', 1) < 2]
        import os
        pick = deep + (rest if os.environ.get('ALL') else rng.sample(rest, min(8, len(rest))))
        out = []
        t0 = time.time()
        for c in pick:
            r = check_closing(knots, first, W, d['reading'] == 'growing', c)
            out.append(r)
            if os.environ.get('ALL') and r['ok'] and not r['semantic_2plus2'] and r['nominal_depth'] < 2:
                continue
            print(case, r['after_prefix'], 'nom', r['nominal_depth'], 'd', r['depth'], 'w', r['width'], 'ok', r['ok'],
                  'causes', r['causes'], '|N|', len(r['N']), 'Bp', r['Bp'], 'Bq', r['Bq'], '2+2', r['semantic_2plus2'],
                  round(time.time() - t0, 1), flush=True)
        allres[case] = out
        bad = [r for r in out if not r['ok']]
        print('CASE', case, 'checked', len(out), 'not ok', len(bad), 'N sizes', dict(__import__('collections').Counter(len(r['N']) for r in out)),
              'semantic 2+2', sum(r['semantic_2plus2'] for r in out), flush=True)
    tag = os.environ.get('TAG') or '_'.join(sys.argv[1:])[:120]
    (OUT / f'r1_closings_{tag}.json').write_text(json.dumps(allres, indent=1) + '\n')


if __name__ == '__main__':
    main()
