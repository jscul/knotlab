"""MEMORY-LIFETIME-20261218-001, step 1: every class of the next draw from each branch state.

Run from the repository root:
    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
        research/MEMORY-LIFETIME-20261218-001/bench/step1.py
Writes bench/out/step1.json.

Branch 1 pays (490, 514) at S, branch 2 pays (490, 538) (DRAWN-CHOICE-20261218-001).  From each
branch state, every legal next draw, one per pair of transposition classes of one part (every pair
of names from the same two classes gives the same table up to renaming), the exterior included.
For each class: its pairs, its chance under the frozen weighting, the parts just after, whether
every descendant part is a pure parity part, the lineage lists, which of the four outputs of the
transfer are intact and admit an odd word (the four-payment reader's verdict on an intact six, by
the refereed reading), and whether the table just after is a renaming of a table just after some
one draw of the other branch (exact test: the parts paired, each pair by a class bijection
carrying type vectors onto type vectors).
"""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as C  # noqa: E402

law = C.law
T0 = time.time()
OUT = HERE / 'out' / 'step1.json'
BRANCH = {'1': (490, 514), '2': (490, 538)}


def tick(m):
    print('%7.1f s  %s' % (time.time() - T0, m), flush=True)


_parts = {}


def part(f):
    if f not in _parts:
        _parts[f] = C.Part(f)
    return _parts[f]


def labeller(s):
    lab = {}
    for (X, kind), g in s['groups'].items():
        for x in g:
            lab[x] = '%s.%s' % (X, kind)
    return lab


def out_verdicts(w, outputs):
    """For each output of the transfer: 'spent' if a name of it was paid, else whether it admits
    an odd word."""
    res = {}
    for X, six in outputs.items():
        try:
            i = w.factor_of(six[0])
        except KeyError:
            res[X] = 'spent'
            continue
        names = set(w.menus()[i][0])
        if not set(six) <= names:
            res[X] = 'spent'
            continue
        pv = C.S.parity_projection(w.factors[i], [six])
        res[X] = 'odd' if (1,) in pv else 'even'
    return res


def describe(w, outputs):
    desc = set(z for z, X in w.lineage.items() if X in C.ISS)
    ps = [part(f) for f in w.factors]
    dparts = [p for p in ps if p.names & desc]
    return dict(parts=sorted((p.n for p in dparts), reverse=True),
                pure=[C.pure_parity(p) for p in sorted(dparts, key=lambda p: -p.n)],
                settled=all(C.pure_parity(p) is not None for p in dparts),
                lists=C.lineage_lists(w), outputs=out_verdicts(w, outputs),
                key=C.state_key(ps)), ps


def next_classes(w, lab, desc, exterior_once=True):
    """Every legal next draw, one representative per pair of classes."""
    E = w.eligible()
    rows = []
    seen_ext = {}
    for fi, f in enumerate(w.factors):
        P = part(f)
        adj, deg, e, _ = w.menus()[fi]
        is_desc = bool(P.names & desc)
        for a in range(len(P.cls)):
            for b in range(a, len(P.cls)):
                ga, gb = P.cls[a], P.cls[b]
                if a == b and len(ga) < 2:
                    continue
                x, y = (ga[0], ga[1]) if a == b else (ga[0], gb[0])
                if not (adj[x] >> y & 1):
                    continue
                npairs = comb(len(ga), 2) if a == b else len(ga) * len(gb)
                ch = npairs * (F(1, deg[x]) + F(1, deg[y])) / E
                if not is_desc:
                    key = (P.key, len(ga), len(gb), a == b, C._h(sorted(P.sizes)), a, b)
                    rows.append(dict(factor=fi, pair=(x, y), pairs=npairs, chance=ch, desc=False,
                                     groups=['ext%d.%d' % (len(ga), a), 'ext%d.%d' % (len(gb), b)]))
                    continue
                rows.append(dict(factor=fi, pair=(x, y), pairs=npairs, chance=ch, desc=True,
                                 groups=[lab.get(x, '?'), lab.get(y, '?')]))
    return rows


def main():
    w0, s = C.world_S()
    lab = labeller(s)
    outputs = s['outputs']
    res = dict(S=dict(eligible=w0.eligible(), lists=C.lineage_lists(w0)))
    B, O = {}, {}
    for b, (x, y) in BRANCH.items():
        wb = w0.pay(x, y)
        for z in range(C.first_name(w0.k), C.first_name(w0.k) + 6):
            lab[z] = 'Z1'
        desc = set(z for z in wb.lineage if wb.lineage[z] in C.ISS)
        d, ps = describe(wb, outputs)
        d['eligible'] = wb.eligible()
        d['chance_of_the_choice'] = str(w0.chance(x, y))
        B[b] = dict(world=wb, desc=desc, d=d, parts=ps)
        tick('branch %s: parts %s lists %s outputs %s' % (b, d['parts'], d['lists'], d['outputs']))
        rows = next_classes(wb, lab, desc)
        tot = sum((r['chance'] for r in rows), F(0))
        assert tot == 1, ('chances do not sum to one', tot)
        for r in rows:
            o = wb.pay(*r['pair'])
            od, ops = describe(o, outputs)
            r['after'] = od
            r['_parts'] = ops
        O[b] = rows
        tick('branch %s: %d classes (%d among descendants)' % (b, len(rows), sum(r['desc'] for r in rows)))
    # erasing: a renaming of some one-draw outcome of the other branch
    for b, ob in (('1', '2'), ('2', '1')):
        bykey = {}
        for j, r in enumerate(O[ob]):
            bykey.setdefault(r['after']['key'], []).append(j)
        for r in O[b]:
            hits = []
            for j in bykey.get(r['after']['key'], []):
                if C.renamings(r['_parts'], O[ob][j]['_parts']):
                    hits.append(j)
            r['erasing_partners'] = [O[ob][j]['groups'] for j in hits]
            r['erasing'] = bool(hits)
    tick('erasing tests done')
    for b in BRANCH:
        rows = O[b]
        res['branch ' + b] = dict(
            pair=list(BRANCH[b]), **{k: v for k, v in B[b]['d'].items()},
            classes=[dict(groups=r['groups'], pair=list(r['pair']), desc=r['desc'], pairs=r['pairs'],
                          chance=str(r['chance']), erasing=r['erasing'], erasing_partners=r['erasing_partners'],
                          **{('after_' + k): v for k, v in r['after'].items() if k != 'key'},
                          after_key=r['after']['key'][:12]) for r in rows])
    res['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          diagram_nodes=len(law.nodes))
    OUT.write_text(json.dumps(res, indent=1, default=str))
    tick('written')


if __name__ == '__main__':
    main()
