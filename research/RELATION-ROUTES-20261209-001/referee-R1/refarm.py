"""Referee R1: the scaffold arm with my own readers. For arm histories (law A at 8/10 or 9/10, or the walk law at 9/10;
not selected), take the newborn study's kinds at 650 births, read each pin from words, read every pin exactly
(refrel), and compare relations, kinds and class sizes with the study's arm_<name>_<seed>.json; then the founder's
making birth, write and first change with my bisection (refforced.describe), and the parity's first forced birth.
Usage: refarm.py NAME SEEDS OUT.json   (NAME 0.8, 0.9 or w0.9; one law per process)
"""
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refrel as RR  # noqa: E402
import refforced as RF  # noqa: E402

STUDY = RR.ROOT / 'research/RELATION-ROUTES-20261209-001'
NBOUT = RR.ROOT / 'research/NEWBORN-FACTS-20261209-001/out'


def main():
    name, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    out = []
    for sd in seeds:
        arm = json.loads((NBOUT / f'arm_{name}_{sd}.json').read_text())[0]
        th = json.loads((STUDY / f'out/arm_{name}_{sd}.json').read_text())[0]
        law = 'walk' if name.startswith('w') else 'A'
        h, start, acc = RR.regrow(law, sd, float(name.lstrip('w')))
        assert h['stalled_after_births'] == arm['stalled_after_births']
        if h['stalled_after_births'] is not None:
            out.append({'seed': sd, 'stalled': True}); continue
        seen = {v for k in start for v in k}
        fresh, born = set(), {}
        for i, k in enumerate(acc, 1):
            for v in k:
                if v not in seen:
                    fresh.add(i); born[i] = v; seen.add(v)
        st = RR.Stage(start + acc)
        pins = {}
        for e in arm['kinds']:
            S = tuple(sorted(e['set']))
            pins[S] = RR.pin_of_words(S, st.words(S))
        rels = {}
        for pin in sorted(set(pins.values())):
            res = RR.read_pin(st, *pin, random.Random(sd))
            for t in res['triples']:
                if t['kinds']:
                    rels[pin + tuple(sorted(c[0] for c in t['classes']))] = t
        st.close()
        mem = {S for t in rels.values() for S in t['kinds']}
        tk = {tuple(x['relation']): x for x in th['relations']}
        P = RR.Prefix(start, acc)
        rows = []
        for key, t in rels.items():
            d = RF.describe(P, fresh, born, key[:3], t['classes'], [tuple(S) for S in t['kinds']], 650)
            x = tk.get(key, {})
            rows.append({'key': list(key), 'kinds': len(t['kinds']), 'sizes': sorted(len(c) for c in t['classes']),
                         'M': d['M'], 'M_write': d['M_write'], 'F': d['F'], 'F_write': d['F_write'], 'begun': d['begun_at_a_newborn'],
                         'agree': bool(x) and x['kinds'] == len(t['kinds']) and sorted(x['class_sizes']) == sorted(len(c) for c in t['classes'])
                         and x['made_at'] == d['M'] and x['made_by'] == d['M_write'] and x['begun_at_a_newborn'] == d['begun_at_a_newborn']})
        rec = {'seed': sd, 'kinds': len(arm['kinds']), 'relations_mine': len(rels), 'relations_theirs': len(tk),
               'keys_equal': set(rels) == set(tk), 'kind_not_in_relation': len(set(pins) - mem),
               'member_not_census': len(mem - set(pins)), 'rows': rows}
        out.append(rec)
        print(name, sd, 'kinds', rec['kinds'], 'relations', len(rels), len(tk), 'keys equal', rec['keys_equal'],
              'all rows agree', all(r['agree'] for r in rows), 'F writes', [r['F_write'] for r in rows].count('newborn'),
              'begun', sum(r['begun'] for r in rows), flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
