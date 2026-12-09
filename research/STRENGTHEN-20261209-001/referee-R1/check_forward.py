"""Referee R1: compare my Part 2 reads (out/fwd_*.json) with the study's (../out/forward_*.json) and test the refusal
mechanism derived in the report: with pins P1 = (a, b, s1), P2 = (a, c, s2) not both "equal", let Q be the equality
inside {a, b, c} that together with the knot K = (a, b, c) forces both pins (a = b for (eq, neq); a = c for (neq, eq);
b = c for (neq, neq)). On the stage plus K, Q holds exactly when both pins hold, so every name y outside {a, b, c} whose
relation to a is forced under both pins is forced under Q alone, and the three-name set (Q's pair, y) loses a word
unless it is a written knot whose own word is the one lost. Prediction: the lost words found by the whole-stage scan are
exactly those on (Q's pair, y) for such y that were not already forced under Q alone.

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/check_forward.py
"""
from collections import Counter
from pathlib import Path
import json

R = Path(__file__).resolve().parent / 'out'
O = Path(__file__).resolve().parents[1] / 'out'


def main():
    res = {}
    for law in ('A', 'walk'):
        mine = [r for r in json.loads((R / f'fwd_{law}.json').read_text())]
        theirs = {(r['seed'], tuple(s['set'])): s for f in sorted(O.glob(f'forward_{law}_*.json'))
                  for r in json.loads(f.read_text()) for s in r['sets']}
        c = Counter(); notes = []
        triples = {}
        for r in mine:
            c['base_scan_clean'] += (r['base_scan_lost'] == [] or r['base_scan_lost'] is None)
            c['base_scan_run'] += r['base_scan_lost'] is not None
            for e in r['sets']:
                t = theirs[(r['seed'], tuple(e['set']))]
                c['sets'] += 1
                c['form_at_150'] += e['form_at_150']
                c['state_150_equal'] += e['state_150'] == t['state_150']
                c['five_parts_end_equal'] += e['five_parts_at_end'] == t['five_parts_at_end']
                sg = (e['P1'][2], e['P2'][2])
                if 'K' not in e:
                    c['pins_disjoint'] += 1
                    continue
                K = tuple(e['K'])
                c['K_gate_refuses'] += not e['K_check']['gate_admits']
                c['K_scan_refuses'] += bool(e['K_check']['scan_lost_patterns'])
                c['K_written'] += e['K_written_by_650']
                c['K_agrees_with_study'] += (t['pin_triple']['admitted_at_150'] == e['K_check']['gate_admits']
                                             and t['pin_triple']['written_by_650'] == e['K_written_by_650'])
                kinds_after = [p for p, s in e['after_K_five_parts'].items() if s['allowed'] == 24 and s['implied_knot'] and s['conditions'] == 2]
                c[f'signs {sg}: sets'] += 1
                c[f'signs {sg}: K would make a five-name kind'] += bool(kinds_after)
                a = [v for v in e['P1'][:2] if v in e['P2'][:2]][0]
                b = [v for v in e['P1'][:2] if v != a][0]
                cc = [v for v in e['P2'][:2] if v != a][0]
                both = {int(k): v for k, v in e['ties_both'].items()}
                lost = [(tuple(x[0]), x[1]) for x in e['K_check']['scan_lost_patterns']]
                if sg == (0, 0):
                    key = (r['seed'], K)
                    if key not in triples:
                        triples[key] = 'eqeq'
                        notes.append({'seed': r['seed'], 'K': K, 'signs': sg, 'lost': lost[:12], 'n_lost': len(lost),
                                      'ties_both': sorted(both)[:20]})
                    continue
                if sg == (0, 1):
                    Q = (a, b); underQ = {int(k) for k in e['ties_P1']}
                elif sg == (1, 0):
                    Q = (a, cc); underQ = {int(k) for k in e['ties_P2']}
                else:
                    Q = (b, cc); underQ = None
                ys = {y for y in both if y not in (a, b, cc)}
                pred = {tuple(sorted((Q[0], Q[1], y))) for y in ys if underQ is None or y not in underQ}
                got = {t_ for t_, p in lost}
                key = (r['seed'], K)
                if key in triples:
                    continue
                triples[key] = sg
                c['distinct K (kind-making signs)'] += 1
                onQ = {t_ for t_ in got if Q[0] in t_ and Q[1] in t_}
                c['predicted lost words nonempty'] += bool(pred)
                c['predicted lost words all found by the scan'] += pred <= got
                c['lost words on (Q pair, y) are exactly the predicted'] += onQ == pred
                c['lost words only on (Q pair, y)'] += got == pred
                notes.append({'seed': r['seed'], 'K': K, 'signs': sg, 'n_lost': len(got), 'n_pred': len(pred),
                              'pred_minus_got': sorted(pred - got), 'onQ_minus_pred': sorted(onQ - pred)})
                # does some y forced under both pins take Q's own value (then K is refused at every later stage that
                # keeps both pins possible together, since no knot can excuse that word)?
                rel_q1 = {a: 0, b: e['P1'][2], cc: e['P2'][2]}
                same_as_Q = [y for y in ys if (both[y] ^ rel_q1[Q[0]]) == 0]
                c['distinct K with a name forced equal to Q under both pins'] += bool(same_as_Q)
                c['distinct K with a forced name outside the six'] += any(y not in e['set'] for y in ys)
            # controls
            for e in r['sets']:
                t = theirs[(r['seed'], tuple(e['set']))]
                if e.get('control'):
                    tc = t['control']
                    c['controls'] += 1
                    c['control_state_150_equal'] += (e['control']['state_150'] == tc['state_150'])
                    c['control_five_parts_end_equal'] += (e['control']['five_parts_at_end'] == tc['five_parts_at_end'])
                    c['control_part_24_or_fewer'] += min(e['control']['five_parts_at_end'].values()) <= 24
                    c['control_changed'] += e['control']['state_end']['allowed'] < e['control']['state_150']['allowed']
                    c['paired: set changed'] += bool(t['trajectory'])
        res[law] = {'counts': dict(sorted(c.items())), 'notes': notes, 'distinct_K': len(triples)}
    (R / 'check_forward.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps(res, indent=1, default=str)[:12000])


if __name__ == '__main__':
    main()
