"""Referee R1: tally my full re-reads (runs/full_*.json) and first-forced reads (runs/forced_all_*.json) and compare with the
study's analysis.json. Run from the repository root: .venv/bin/python -B research/RELATION-ROUTES-20261209-001/referee-R1/tally.py"""
from collections import Counter
from pathlib import Path
import json

R = Path(__file__).resolve().parent
STUDY = R.parent


def families(keys, with_rel):
    par = {k: k for k in keys}

    def find(k):
        while par[k] != k:
            par[k] = par[par[k]]; k = par[k]
        return k
    by = {}
    for k in keys:
        for i in (0, 1):
            by.setdefault(((k[i], k[2]) if with_rel else (k[i],)) + tuple(k[3:]), []).append(k)
    for ks in by.values():
        for k in ks[1:]:
            par[find(k)] = find(ks[0])
    return len({find(k) for k in keys})


def main():
    res = {}
    for law, files in (('A', sorted(R.glob('runs/full_A_*.json'))), ('walk', [R / 'runs/full_walk.json'])):
        rows = [r for f in files if f.exists() for r in json.loads(f.read_text())]
        c = Counter()
        bad = []
        for r in rows:
            ch = r['checks']
            ok = all(v for k, v in ch.items() if isinstance(v, bool)) and all(
                v == 0 for k, v in ch.items() if not isinstance(v, bool) and isinstance(v, int)
                and ('differ' in k or ' not ' in k or 'no pin' in k or 'still a kind' in k))
            ok = ok and ch['150 relations mine/theirs'].split('/')[0] == ch['150 relations mine/theirs'].split('/')[1]
            ok = ok and ch['650 relations mine/theirs'].split('/')[0] == ch['650 relations mine/theirs'].split('/')[1]
            ok = ok and ch['rank mine/theirs'].split('/')[0] == ch['rank mine/theirs'].split('/')[1]
            ok = ok and ch['rank old mine/theirs'].split('/')[0] == ch['rank old mine/theirs'].split('/')[1]
            if not ok:
                bad.append((r['seed'], ch))
            c['histories'] += 1
            c['relations_150'] += len(r['relations_150'])
            c['relations_end'] += len(r['relations_end'])
            c['relations_end_old'] += sum(x['old'] for x in r['relations_end'])
            c['kinds_in_relations_150'] += sum(len(x['kinds']) for x in r['relations_150'])
            c['kinds_in_relations_end'] += sum(len(x['kinds']) for x in r['relations_end'])
            c['rank'] += int(ch['rank mine/theirs'].split('/')[0])
            c['rank_old'] += int(ch['rank old mine/theirs'].split('/')[0])
            for k, v in r['fates'].items():
                c['fate ' + k] += v
            for k, v in r['relations_per_pin_end'].items():
                c[f'pins holding {min(int(k), 4)}{"+" if int(k) >= 4 else ""} relations'] += v
                if int(k) >= 4:
                    c['relations under pins holding 4+'] += int(k) * v
            c['forced triples under the 650 pins (with or without a kind)'] += r['forced_triples_end']
            c['rank of all forced triples'] += r['rank_all_forced_triples_end']
            keys = [tuple(x['key']) for x in r['relations_end']]
            c['pin families with the relation'] += families(keys, True)
            c['pin families without the relation'] += families(keys, False)
            c['pins read at 650'] += len(r['pins_end'])
            c['pins at 650 holding no relation'] += sum(1 for p, i in r['pins_end'].items()
                                                        if i and not any(tuple(x['key'][:3]) == eval(p) for x in r['relations_end']))
            c['certified annihilator tests (SAT, unsatisfiable)'] += sum(i['certified'] for i in list(r['pins_end'].values()) + list(r['pins_150'].values()) if i)
        # relations under pins with 4+ relations: rank there
        res[law] = {'counts': dict(c), 'histories_with_any_disagreement': bad}
        fr = [d for f in sorted(R.glob(f'runs/forced_all_{law}_*.json')) for h in json.loads(f.read_text()) for d in h['rows']]
        if fr:
            new = [d for d in fr if d['read'] == 'end']
            r150 = [d for d in fr if d['read'] == '150']
            g = Counter()
            for name, ds in (('new', new), ('150', r150)):
                g[f'{name}: relations'] = len(ds)
                g[f'{name}: all fields agree with the study'] = sum(d['agree'] for d in ds)
                g[f'{name}: F confirmed (forced at F, not at F-1)'] = sum(d['F_confirmed'] for d in ds)
                g[f'{name}: F at a fresh birth'] = sum(d['F_write'] == 'newborn' for d in ds)
                g[f'{name}: F at a fresh birth, newborn in pin'] = sum(d.get('F_newborn_place') == 'pin' for d in ds)
                g[f'{name}: made at a fresh birth'] = sum(d['M_write'] == 'newborn' for d in ds)
                g[f'{name}: F == M'] = sum(d['F'] == d['M'] for d in ds)
                g[f'{name}: F < M'] = sum(d['F'] < d['M'] for d in ds)
                g[f'{name}: F > M'] = sum(d['F'] > d['M'] for d in ds)
                g[f'{name}: F <= b150'] = sum(d['F'] <= d['b150'] for d in ds)
                g[f'{name}: founder begun at a newborn'] = sum(d['begun_at_a_newborn'] for d in ds)
                g[f'{name}: some founder begun at a newborn'] = sum(d['begun_at_a_newborn_any_founder'] for d in ds)
                g[f'{name}: founders at the making birth'] = sum(d['founders_at_M'] for d in ds)
            res[law]['first_forced'] = dict(g)
            res[law]['first_forced_disagreements'] = [(d['key'], {k: d[k] for k in ('F', 'M', 'founder_first_change', 'begun_at_a_newborn', 'M_write')}, d['theirs'])
                                                      for d in fr if not d['agree']]
    an = json.loads((STUDY / 'analysis.json').read_text())
    for law in res:
        a = an[law]
        res[law]['study'] = {k: a[k] for k in ('relations_150', 'relations_end', 'relations_end_old', 'relations_end_new', 'relations_150_fates',
                                               'rank_end', 'pin_families_end', 'pin_families_end_ignoring_the_relation',
                                               'new_relations_parity_forced_by', 'new_relations_parity_forced_before_its_first_kind',
                                               'new_relations_parity_forced_by_150', 'new_relations_begun_at_a_newborn',
                                               'relations_150_begun_at_a_newborn', 'new_relations_made_by', 'relations_150_made_by')}
    (R / 'runs/tally.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
