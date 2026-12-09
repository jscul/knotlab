"""Referee R1: refforced.describe on every new relation at 650 births and every relation at the 150-name read, for all
histories in my full refcmp outputs. Usage: refforced_all.py LAW CMP1.json[,CMP2.json...] OUT.json [SEEDS]"""
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refrel as RR  # noqa: E402
import refforced as RF  # noqa: E402

STUDY = RR.ROOT / 'research/RELATION-ROUTES-20261209-001'


def main():
    law, cmps, outp = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
    only = {int(x) for x in sys.argv[4].split(',')} if len(sys.argv) > 4 else None
    mine = [r for f in cmps for r in json.loads(Path(f).read_text())]
    out = []
    for rec in mine:
        sd = rec['seed']
        if only and sd not in only:
            continue
        t0 = time.time()
        h, start, acc = RR.regrow(law, sd)
        seen = {v for k in start for v in k}
        fresh, born = set(), {}
        for i, k in enumerate(acc, 1):
            for v in k:
                if v not in seen:
                    fresh.add(i); born[i] = v; seen.add(v)
        P = RR.Prefix(start, acc)
        theirs = json.loads((STUDY / f'out/rr_{law}_{sd}.json').read_text())[0]
        tE = {tuple(x['relation']): x for x in theirs['relations_end']}
        t150 = {tuple(x['relation']): x for x in theirs['relations_150']}
        b150 = theirs['b150']
        rows = []
        jobs = [('end', r) for r in rec['relations_end'] if not r['old']] + [('150', r) for r in rec['relations_150']]
        for read, r in jobs:
            key = tuple(r['key'])
            d = RF.describe(P, fresh, born, key[:3], r['classes'], [tuple(S) for S in r['kinds']], 650 if read == 'end' else b150)
            th = (tE if read == 'end' else t150).get(key, {})
            d.update(read=read, key=list(key), b150=b150,
                     theirs={k: th.get(k) for k in ('first_forced', 'made_at', 'first_change', 'made_by', 'forced_by', 'begun_at_a_newborn')})
            d['agree'] = (d['F'] == th.get('first_forced') and d['M'] == th.get('made_at')
                          and d['founder_first_change'] == th.get('first_change') and d['begun_at_a_newborn'] == th.get('begun_at_a_newborn')
                          and d['M_write'] == th.get('made_by'))
            rows.append(d)
        for s in P.cache.values():
            s.delete()
        out.append({'seed': sd, 'rows': rows, 'seconds': round(time.time() - t0, 1)})
        print(sd, len(rows), 'agree', sum(d['agree'] for d in rows), 'F newborn', sum(d['F_write'] == 'newborn' for d in rows),
              'F<M', sum(d['F'] < d['M'] for d in rows), out[-1]['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
