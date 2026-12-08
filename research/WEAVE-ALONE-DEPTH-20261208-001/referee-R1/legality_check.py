"""Referee R1, claim 1: judge each archived upper birth with the referee's own A454 implementation (a454.py), on the
archived stage before it (illegal births stay on the stage, as in the author's reading), and also under two variants:
the loose reading of "two once-held pairs at x", and a stage of the lower plus only the births judged legal so far.
Data: data/sources.json (dumped once from same_payer_replay.sources())."""
from pathlib import Path
import json
from collections import Counter
from a454 import Stage, replay_check, replay_fast, is_offer, srt

HERE = Path(__file__).resolve().parent
src = json.loads((HERE / 'data/sources.json').read_text())
author = {r['originals']: r for r in json.loads((HERE.parent / 'legality.json').read_text())}
report = {}
for n, s in src.items():
    base = [srt(k) for k in s['base']]
    names = sorted({v for k in base for v in k})
    assert names == list(range(int(n))), (n, names[:5], len(names))
    bad, _ = replay_check(base)
    rows = []
    st = Stage(base)
    st_legal_only = Stage(base)
    for i, (p, z, fresh) in enumerate(s['tape'], 1):
        k = srt((*p, z))
        assert (z == st.names) == bool(fresh), (i, k, fresh, st.names)
        legal, kind, why = st.judge(k)
        legal_loose, _, _ = st.judge(k, loose=True)
        legal_alone = is_offer(st_legal_only, k)
        rows.append({'birth': i, 'knot': k, 'fresh': fresh, 'legal': legal, 'legal_loose': legal_loose,
                     'legal_on_legal_only_stage': legal_alone, 'why': why})
        st.add(k)
        if legal_alone:
            st_legal_only.add(k)
    over = {p: m for p, m in st.h.items() if m > 2}
    a = author[int(n)]
    agree = [r['legal'] for r in rows] == [b['legal'] for b in a['births']]
    report[n] = {'lower_knots': len(base), 'lower_is_A454_history': bad is None,
                 'legal': sum(r['legal'] for r in rows), 'legal_loose': sum(r['legal_loose'] for r in rows),
                 'legal_on_legal_only_stage': sum(r['legal_on_legal_only_stage'] for r in rows),
                 'births': len(rows), 'legal_births': [r['birth'] for r in rows if r['legal']],
                 'pairs_held_more_than_twice_on_final_stage': sorted(map(list, over)),
                 'agrees_with_author_birth_by_birth': agree, 'rows': rows}
    print(n, 'lower A454:', bad is None, 'legal', report[n]['legal'], 'of', len(rows), report[n]['legal_births'],
          'loose', report[n]['legal_loose'], 'legal-only stage', report[n]['legal_on_legal_only_stage'],
          'pairs held >2 at end', len(over), 'agree', agree)
    for r in rows:
        print('  ', r['birth'], r['knot'], 'fresh' if r['fresh'] else 'old', r['legal'], r['why'])
(HERE / 'results').mkdir(exist_ok=True)
(HERE / 'results/legality.json').write_text(json.dumps(report, indent=1, default=list) + '\n')
