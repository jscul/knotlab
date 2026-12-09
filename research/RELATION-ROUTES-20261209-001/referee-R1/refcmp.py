"""Referee R1: recompute the relations at the 150-name read and at 650 births on given histories with refrel.py, and compare
with the study's out/rr_<law>_<seed>.json. Run from the repository root (one law per process):
  prlimit --as=8589934592 .venv/bin/python -B research/RELATION-ROUTES-20261209-001/referee-R1/refcmp.py LAW SEEDS OUT.json
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refrel as RR  # noqa: E402

ROOT = RR.ROOT
STUDY = ROOT / 'research/RELATION-ROUTES-20261209-001'
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'
NBOUT = ROOT / 'research/NEWBORN-FACTS-20261209-001/out'


def census(st, pins, rng):
    rels, info = {}, {}
    for pin in sorted(pins):
        res = RR.read_pin(st, *pin, rng)
        if res is None:
            info[pin] = None
            continue
        info[pin] = {'dimU': res['dimU'], 'certified': res['certified'], 'forced': len(res['forced']),
                     'classes': len(res['classes']), 'forced_triples': len(res['triples']),
                     'forced_triples_without_kind': sum(1 for r in res['triples'] if not r['kinds'])}
        for r in res['triples']:
            if r['kinds']:
                key = pin + tuple(sorted(c[0] for c in r['classes']))
                rels[key] = {'pin': pin, 'classes': r['classes'], 'kinds': r['kinds']}
        info[pin]['all_triples'] = [[c[0] for c in r['classes']] for r in res['triples']]
    return rels, info


def holds(r, S, pin):
    if tuple(r['pin']) != tuple(pin):
        return False
    rest = [v for v in S if v not in pin[:2]]
    if len(rest) != 3:
        return False
    cl = [set(c) for c in r['classes']]
    from itertools import permutations
    return any(all(x in c for x, c in zip(p, cl)) for p in permutations(rest))


def rank(vecs):
    B = RR.XBasis()
    return sum(B.add(v) for v in vecs)


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    out = []
    for sd in seeds:
        t0 = time.time()
        rng = random.Random(1000 + sd)
        h, start, acc = RR.regrow(law, sd)
        assert len(acc) == 650
        nb = json.loads((NBOUT / f'nb_{law}_{sd}.json').read_text())[0]
        theirs = json.loads((STUDY / f'out/rr_{law}_{sd}.json').read_text())[0]
        seen = {v for k in start for v in k}
        fresh, born = [], {}
        for i, k in enumerate(acc, 1):
            nv = [v for v in k if v not in seen]
            assert len(nv) <= 1
            if nv:
                fresh.append(i); born[i] = nv[0]; seen.add(nv[0])
        chk = Counter()
        chk['fresh indices equal'] = fresh == nb['fresh_indices']
        b150 = rows[sd]['reads']['150']['births']
        chk['b150 equal'] = b150 == nb['b150'] == theirs['b150']
        names150 = len({v for k in start + acc[:b150] for v in k})
        chk['150 names at b150'] = names150 == 150
        k150 = rows[sd]['reads']['150']['sets']
        st150 = RR.Stage(start + acc[:b150])
        pins150 = set()
        pin_of_150 = {}
        for x in k150:
            S = tuple(sorted(x['set']))
            p = RR.pin_of_words(S, st150.words(S))
            stored = (min(x['pair']), max(x['pair']), 0 if x['class'].startswith('eq') else 1)
            chk['150 pin from words equals stored'] += (p == stored)
            chk['150 kinds'] += 1
            pins150.add(p); pin_of_150[S] = p
        rel150, info150 = census(st150, pins150, rng)
        st150.close()
        ended = {tuple(sorted(S)) for S in nb['kinds_150_not_at_end']}
        stE = RR.Stage(start + acc)
        pinned_end = {}
        for S, p in pin_of_150.items():
            if S not in ended:
                pinned_end[S] = p
        for e in nb['new_kinds']:
            S = tuple(sorted(e['set']))
            p = RR.pin_of_words(S, stE.words(S))
            chk['new kind with no pin from words'] += p is None
            pinned_end[S] = p
        # also confirm the lasting 150 kinds are kinds at 650 and the ended ones are not
        for S in pin_of_150:
            p = RR.pin_of_words(S, stE.words(S))
            if S in ended:
                chk['ended 150 kind still a kind at 650'] += p is not None
            else:
                chk['lasting 150 kind not a kind at 650'] += p is None
        relE, infoE = census(stE, set(pinned_end.values()) | pins150, rng)
        stE.close()
        # consistency with the census
        m150 = {S for r in rel150.values() for S in r['kinds']}
        mE = {S for r in relE.values() for S in r['kinds']}
        chk['150 census kind not in a relation'] = sum(S not in m150 for S in pin_of_150)
        chk['150 relation member not a census kind'] = len(m150 - set(pin_of_150))
        chk['650 census kind not in a relation'] = sum(S not in mE for S in pinned_end)
        chk['650 relation member not a census kind'] = len(mE - set(pinned_end))
        # compare with theirs
        t150 = {tuple(x['relation']): x for x in theirs['relations_150']}
        tE = {tuple(x['relation']): x for x in theirs['relations_end']}
        chk['150 relations mine/theirs'] = f'{len(rel150)}/{len(t150)}'
        chk['650 relations mine/theirs'] = f'{len(relE)}/{len(tE)}'
        chk['150 keys equal'] = set(rel150) == set(t150)
        chk['650 keys equal'] = set(relE) == set(tE)
        chk['150 kinds/sizes differ'] = sum(1 for k in set(rel150) & set(t150)
                                            if len(rel150[k]['kinds']) != t150[k]['kinds']
                                            or sorted(len(c) for c in rel150[k]['classes']) != sorted(t150[k]['class_sizes']))
        chk['650 kinds/sizes differ'] = sum(1 for k in set(relE) & set(tE)
                                            if len(relE[k]['kinds']) != tE[k]['kinds']
                                            or sorted(len(c) for c in relE[k]['classes']) != sorted(tE[k]['class_sizes']))
        # old / new by my rule
        old = {k: any(holds(r, S, pin_of_150[S]) for S in pin_of_150) for k, r in relE.items()}
        chk['old flags differ'] = sum(1 for k in set(relE) & set(tE) if old[k] != tE[k]['old'])
        # ranks per pin (class-indicator vectors, as the study), and with every forced triple of the pin
        by_pin = {}
        for k, r in relE.items():
            by_pin.setdefault(k[:3], []).append(k)
        rk = rko = 0
        rk_all = 0
        for p, ks in by_pin.items():
            ids = {}
            for k in ks:
                for c in relE[k]['classes']:
                    ids.setdefault(c[0], len(ids))
            for t in infoE[p]['all_triples']:
                for c0 in t:
                    ids.setdefault(c0, len(ids))
            vec = {k: sum(1 << ids[c[0]] for c in relE[k]['classes']) for k in ks}
            rk += rank(list(vec.values())); rko += rank([vec[k] for k in ks if old[k]])
            # relations implied by the pin's forced triples without a kind and the other relations
            allv = [sum(1 << ids[c0] for c0 in t) for t in infoE[p]['all_triples']]
            rk_all += rank(allv)
        chk['rank mine/theirs'] = f"{rk}/{theirs['ranks_end']['rank']}"
        chk['rank old mine/theirs'] = f"{rko}/{theirs['ranks_end']['rank_old']}"
        pins_hist = Counter(len(ks) for ks in by_pin.values())
        # fates of the 150 relations
        fates = {}
        hits = {}
        for k, r in rel150.items():
            hits[k] = sorted({k2 for k2, r2 in relE.items() for S in r['kinds'] if holds(r2, S, k[:3])})
        maps = Counter(h for hs in hits.values() for h in hs)
        for k, hs in hits.items():
            fates[k] = 'no kind at 650' if not hs else ('split' if len(hs) > 1 else ('merged' if maps[hs[0]] > 1 else 'continues'))
        chk['fates differ'] = sum(1 for k in set(fates) & set(t150) if fates[k] != t150[k]['fate'])
        rec = {'law': law, 'seed': sd, 'b150': b150, 'checks': dict(chk),
               'fates': dict(Counter(fates.values())),
               'relations_150': [{'key': list(k), 'classes': r['classes'], 'kinds': [list(S) for S in r['kinds']]} for k, r in rel150.items()],
               'relations_end': [{'key': list(k), 'classes': r['classes'], 'kinds': [list(S) for S in r['kinds']], 'old': old[k]}
                                 for k, r in relE.items()],
               'pins_150': {str(p): {kk: v for kk, v in (i or {}).items() if kk != 'all_triples'} for p, i in info150.items()},
               'pins_end': {str(p): {kk: v for kk, v in (i or {}).items() if kk != 'all_triples'} for p, i in infoE.items()},
               'relations_per_pin_end': dict(sorted(pins_hist.items())),
               'rank_all_forced_triples_end': rk_all,
               'forced_triples_end': sum(len(i['all_triples']) for i in infoE.values() if i),
               'seconds': round(time.time() - t0, 1)}
        out.append(rec)
        print(sd, json.dumps(rec['checks']), rec['fates'], rec['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
