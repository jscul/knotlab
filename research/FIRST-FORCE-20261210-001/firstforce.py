"""What does the write that first forces a new relation do?

The relation study found that an old write first forces every new relation's parity on old names (a theorem of the growth
rule). A founding member S of a relation (a kind made at the relation's making birth) holds exactly the kind's 24 words
from then on; every word it lost before was one of the 8 losing words under its pin, and every write that removed one
removed a word exactly when that word forced the write's three names equal (the strengthening study's single-write
mechanism). So the write at the first forced birth is the last of the writes that removed S's losing words (the stand-in
advisor's point), and the question becomes: which writes remove a set's losing words, against writes that do not?

For every new relation at 650 births on the rate sample's holding histories (law A and the walk law), regrown with their
drawn pairs, and for each founding member S (at most 3 a relation, seeded):
- S's removers: every write that removed words of S up to its making birth (the strengthening study's trajectory), with the
  words each removed; how many removers, and how many words the last removed (the losing words left just before it);
- for each remover: which of S's names it holds (a pin name, a name of S's triple, or none), its bond distance from S just
  before it, whether it is a newborn's second knot off that newborn's parents (the resolvent route), and whether it holds
  both pin names (under an equal pin a knot on the pinned pair forces its third; under an unequal pin it cannot force);
- matched non-removers: the 2 old writes just before and the 2 just after the last remover (in birth order) that removed
  no word of S, read the same way at their own birth less one.
Run from the repository root (one law per process):
  .venv/bin/python -B research/FIRST-FORCE-20261210-001/firstforce.py LAW SEEDS OUT.json
"""
from pathlib import Path
import json
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/STRENGTHEN-20261209-001'))
import trajectory as TJ   # noqa: E402
RROUT = ROOT / 'research/RELATION-ROUTES-20261209-001/out'
PER_RELATION = 3


def grow(law, seed):
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        h = grow_walk.grow(seed, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        h = grow_chance.grow(seed, 650, 0.9)
    return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    out = []
    for sd in seeds:
        t0 = time.time()
        rr = json.loads((RROUT / f'rr_{law}_{sd}.json').read_text())[0]
        start, acc = grow(law, sd)
        assert len(acc) == 650
        seen = {v for k in start for v in k}
        born, nk = {}, {}
        for i, k in enumerate(acc, 1):
            for v in k:
                if v not in seen:
                    born[v] = i; seen.add(v)
        P = TJ.Prefixes(start, acc)
        rng = random.Random(sd)
        knots_upto = lambda i: start + acc[:i - 1]

        def describe(i, S, pin):
            """A write at birth i read against the set S (pin first): names held, bond distance before it, routes."""
            k = acc[i - 1]
            adj = {}
            for kk in knots_upto(i):
                for u in kk:
                    adj.setdefault(u, set()).update(w for w in kk if w != u)
            d = {v: 0 for v in S}
            q = list(S)
            while q:
                nq = []
                for u in q:
                    for w in adj.get(u, ()):
                        if w not in d:
                            d[w] = d[u] + 1; nq.append(w)
                q = nq
            res = False
            for n in k:
                if n in born and sum(1 for kk in knots_upto(i) if n in kk) == 1:
                    par = [v for v in acc[born[n] - 1] if v != n]
                    if not set(v for v in k if v != n) & set(par):
                        res = True
            triple = [v for v in S if v not in pin[:2]]
            return {'birth': i, 'knot': list(k), 'pin_names': sum(1 for v in k if v in pin[:2]),
                    'triple_names': sum(1 for v in k if v in triple), 'distance': min(d.get(v, 99) for v in k),
                    'resolvent_route': res, 'both_pin_names': all(v in k for v in pin[:2]),
                    'fresh': any(born.get(v) == i for v in k)}
        old_writes = [i for i in range(1, 651) if not any(born.get(v) == i for v in acc[i - 1])]
        rels = []
        for x in rr['relations_end']:
            if x['old'] or 'made_at' not in x:
                continue
            pin = x['relation'][:3]
            members = [e for e in rr['new_kinds'] if e['relation'] == x['relation'] and e['made_at'] == x['made_at']]
            if len(members) > PER_RELATION:
                members = rng.sample(members, PER_RELATION)
            for e in members:
                S = e['set']
                order = [v for v in pin[:2]] + [v for v in S if v not in pin[:2]]
                tr = TJ.trajectory(P, order, 0, x['made_at'])
                removers = [t['birth'] for t in tr]
                last = removers[-1] if removers else None
                ctl = []
                if last:
                    before = [i for i in old_writes if i < last and i not in removers][-2:]
                    after = [i for i in old_writes if i > last and i not in removers][:2]
                    ctl = [describe(i, order, pin) for i in before + after]
                rels.append({'relation': x['relation'], 'set': S, 'made_at': x['made_at'], 'first_forced': x['first_forced'],
                             'removers': [dict(describe(t['birth'], order, pin), lost=t['lost'], allowed_after=t['allowed']) for t in tr],
                             'last_lost': tr[-1]['lost'] if tr else None, 'matched_non_removers': ctl})
        out.append({'law': law, 'seed': sd, 'sets': rels, 'seconds': round(time.time() - t0, 1)})
        print(sd, len(rels), out[-1]['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
