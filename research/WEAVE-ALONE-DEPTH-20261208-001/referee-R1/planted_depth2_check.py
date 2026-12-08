"""Referee R1, claim 4 (continued): on the two planted legal A454 tapes where the frozen reader credited depth two at the
last close (results/compare_reader_depth2.json, read as data), check with the referee's own code:
  (1) the credited depth-two word: allowed before, lost after, prime after, panel exact, each of its four causes returns
      the word when omitted alone;
  (2) READY-DEPTH-TWO's later steps (zero_check.deep) on the last close for every choice of free name g and every pair of
      parts with the other two names as outputs, parts taken (a) from the reader's records and (b) from the referee's own
      reader-free search (construct.find_part); with the name checks recorded but not applied."""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census_check import load_sample, frozen, lit
from zero_check import Oracle, deep, part, name_checks
from construct import find_part
from a454 import Stage, is_offer

recs = json.load(open(HERE / 'results/compare_reader_depth2.json'))
out = []
for r in recs:
    seed, W = r['seed'], r['W']
    lower = frozen(load_sample(seed), W, 11.5)[1]
    births = [tuple(b) for b in r['births']]
    st = Stage(lower)
    legal = []
    for k in births:
        legal.append(is_offer(st, k)); st.add(k)
    m, a, b = births[0][2], births[0][2] + 1, births[0][2] + 2
    x0, x1, x2, x3, x4, x5 = r['stretch']
    parents = {m: (x2, x3), a: (x1, m), b: (m, x4)}
    # (1) the depth-two credit itself
    e2 = [e for e in r['closings'] if e['depth'] == 2][0]
    O = Oracle(lower)
    for k in births[:7]:
        O.add(k)
    w = O.write(births[7])
    word = [lit(o, int(bb)) for o, bb in zip(e2['axes'], e2['word'])]
    ax, tgt = e2['axes'], tuple(int(bb) for bb in e2['word'])
    comp = tuple(1 - t for t in tgt)
    exact = True
    for mm in range(1 << len(ax)):
        bits = tuple((mm >> i) & 1 for i in range(len(ax)))
        ls = [lit(v, bb) for v, bb in zip(ax, bits)]
        if not O.sat(ls) or O.sat(ls, w, True) == (bits in (tgt, comp)):
            exact = False
            break
    credit = {'free': e2['free'], 'operands': e2['operands'], 'axes': ax, 'word': e2['word'], 'causes': e2['causes'],
              'allowed_before': O.sat(word), 'lost_after': not O.sat(word, w, True),
              'prime_after': all(O.sat(word[:i] + word[i + 1:], w, True) for i in range(len(word))),
              'panel_exact': exact, 'each_cause_returns_word': [O.sat(word, w, True, drop=k) for k in e2['causes']],
              'word_without_free_name_lost_after': not O.sat(word[:-1], w, True)}
    # (2) readiness on the last close
    reader_parts = [dict(part(e), src='reader') for e in r['closings'] if e['after_prefix'] <= 7]
    own = []
    for i, (p, q, f) in ((2, (x1, x2, m)), (3, (x3, x4, m)), (6, (x0, x1, a)), (7, (x4, x5, b))):
        P = find_part(lower, births[:i - 1], births[i - 1], p, q, f, W)
        if P:
            P = dict(P, birth=i, src='referee')
            own.append(P)
    tests = []
    for src, parts in (('reader', reader_parts), ('referee', own)):
        for g in (m, a, b):
            u, v = [x for x in (m, a, b) if x != g]
            for P in [p for p in parts if p['out'] == u]:
                for Q in [p for p in parts if p['out'] == v]:
                    O = Oracle(lower)
                    for k in births[:7]:
                        O.add(k)
                    status, info = deep(O, P, Q, g)
                    tests.append({'parts_from': src, 'g': g, 'outputs': (u, v), 'part_births': (P['birth'], Q['birth']),
                                  'name_refusals': name_checks(P, Q, parents), 'status': status,
                                  'cp': info.get('cp'), 'cq': info.get('cq')})
    rec = {'case': r['case'], 'stretch': r['stretch'], 'births': births, 'legal': legal, 'depth_two_credit': credit,
           'readiness_tests': tests}
    out.append(rec)
    print(json.dumps({k: v for k, v in rec.items() if k != 'readiness_tests'}, default=list))
    for t in tests:
        print('   ', t)
(HERE / 'results/planted_depth2_check.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
