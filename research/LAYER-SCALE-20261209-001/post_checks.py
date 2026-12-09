"""Post-run checks (written after the run, on the advisor's close).

- The census's events split by whether all four pinned names are below 40 (the matched control pins only names below 40).
- Test B run without its cap on every event where the cap was reached (census and the no-kind control history 7,000,104).
- The control's events: whether a control pin lies inside a kind's five names.
- The set {150, 158, 187, 207, 217} on law-A seed 2: its words read directly from the stage just before name 218 is born to
  read 600, every 25 names, and the read at which it first holds exactly the kind's 24 words.
Run from the repository root:
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/post_checks.py OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import layer_census as L   # noqa: E402
import native as N   # noqa: E402


def uncapped_testB(knots, P1, P2, T, rng):
    V1 = L.Space(knots, [P1], rng); V2 = L.Space(knots, [P2], rng); V12 = L.Space(knots, [P1, P2], rng)
    cls = {}
    for nm in V12.names:
        cls.setdefault(V12.sig[nm], []).append(nm)
    ties = {}
    for ms in cls.values():
        for mm in ms[1:]:
            L.insert(V12.vec([ms[0], mm]), ties)
    pairs = [(u, v) for ms in cls.values() for u, v in combinations(ms, 2) if not V1.forced([u, v]) and not V2.forced([u, v])]
    for u, v in pairs:
        W = L.Space(knots, [(u, v, V12.value([u, v]))], rng)
        if W.empty:
            continue
        span = dict(W.basis)
        for vv in ties.values():
            L.insert(vv, span)
        if L.reduce(V12.vec(T), span) == 0:
            return {'pairs': len(pairs), 'explained_by': [u, v]}
    return {'pairs': len(pairs), 'explained_by': None}


def main():
    out = {}
    D = HERE / 'out'
    rows = {}
    for law in ('A', 'walk'):
        for f in D.glob(f'census_{law}_*.json'):
            for r in json.loads(f.read_text()):
                rows[(law, r['seed'])] = r
    split = {'all pinned names below 40': 0, 'some pinned name 40 or more': 0}
    for (law, sd), r in rows.items():
        if law != 'A':
            continue
        for e in r['events']:
            names = set(e['P1'][:2]) | set(e['P2'][:2])
            split['all pinned names below 40' if max(names) < 40 else 'some pinned name 40 or more'] += 1
    out['census_A_events_by_pin_names'] = split
    rate = {}
    for law in ('A', 'walk'):
        for f in (ROOT / 'research/KIND-RATE-20261209-001/out').glob(f'rate_{law}_*.json'):
            for r in json.loads(f.read_text())['rows']:
                rate[(law, r['seed'])] = r
    cut = []
    for (law, sd), r in rows.items():
        for e in r['events']:
            if not e['testA_kind'] and not e['testB_pair'] and (e['testB_pairs_available'] or 0) > e['testB_pairs_tried']:
                cut.append((law, sd, e))
    ctl = json.loads((D / 'control_matched_none_A.json').read_text())
    for x in ctl:
        for e in x['events']:
            if not e['testA_kind'] and not e['testB_pair'] and (e['testB_pairs_available'] or 0) > e['testB_pairs_tried']:
                cut.append(('A', x['seed'], e))
    out['testB_uncapped'] = []
    for law, sd, e in cut:
        v = rate[(law, sd)]['reads']['150']
        kn = L.regrow(law, sd, v['births'])
        S = e['sets'][0]
        P1, P2 = tuple(e['P1']), tuple(e['P2'])
        T = sorted(set(S) - ({P1[0], P1[1], P2[0], P2[1]} - set()) ) if False else None
        # the parity of the event's first set, from the census record
        rec = None
        for f in D.glob(f'census_{law}_*.json'):
            for r in json.loads(f.read_text()):
                if r['seed'] == sd:
                    rec = next((s for s in r['sets'] if s['set'] == S), None)
        if rec is None:
            rec = next(s for x in ctl if x['seed'] == sd for s in x['sets'] if s['set'] == S)
        res = uncapped_testB(kn, P1, P2, rec['parity'], random.Random(sd))
        out['testB_uncapped'].append({'law': law, 'seed': sd, 'P1': list(P1), 'P2': list(P2), 'set': S, **res})
        print('testB', law, sd, res, flush=True)
    out['control_pins_inside_a_kind'] = []
    for f in sorted(D.glob('control_matched_*.json')):
        for x in json.loads(f.read_text()):
            for e in x['events']:
                law = 'A' if f.stem.endswith('_A') else 'walk'
                kinds = rate[(law, x['seed'])]['reads']['150']['sets']
                names = set(e['P1'][:2]) | set(e['P2'][:2])
                inside = [k['set'] for k in kinds if names <= set(k['set'])]
                out['control_pins_inside_a_kind'].append({'control': f.stem, 'seed': x['seed'], 'pins': [e['P1'], e['P2']],
                                                          'kinds_holding_all_pin_names': inside})
    st, acc = N.history('A_s2'); kn_all = st + acc
    S = [150, 158, 187, 207, 217]
    seq = []
    for read in range(218, 601, 25):
        cut_i = next(i for i, k in enumerate(kn_all) if max(k) >= read)
        rd = L.Reader(kn_all[:cut_i])
        w = rd.words(tuple(S))
        seq.append({'read': read, 'allowed': len(w), 'kind': rd.is_kind(S)})
    out['set_150_on_A_s2'] = seq
    print(seq, flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
