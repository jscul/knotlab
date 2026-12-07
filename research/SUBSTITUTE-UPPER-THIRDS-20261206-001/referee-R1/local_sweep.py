"""Claim 1: recompute every stored local-depth (at once) receipt with own SAT.
Elementary two-cause candidates, the two 145 earlier readings and the two 139/20 receipts: the
substitute's own write is the closing; the lost pair is allowed before and absent after, the whole
measured table is full before and loses exactly that pair, and every named lower knot (and, at
139/20, each parent mark at a common complete original) returns both words when omitted."""
import json
from itertools import product

import nae
from nae import Stage, stage, lits, common_original

S = nae.STUDY
base47, tape47, base139, tape139 = nae.lowers()
BASE = {47: base47, 139: base139}
SRC = {47: tape47, 139: tape139}


def local(n, tape, a, axes, words, lower, births=()):
    base = BASE[n]
    before, after = stage(base, tape[:a - 1]), stage(base, tape[:a])
    with Stage(before) as b, Stage(after) as s:
        allw = [''.join(p) for p in product('01', repeat=len(axes))]
        bm = [w for w in allw if not b.allowed(axes, w)]
        am = sorted(w for w in allw if not s.allowed(axes, w))
    ok = bm == [] and am == sorted(words)
    for i in lower:
        with Stage(stage(base, tape[:a], drop_lower=i)) as e:
            ok &= all(e.allowed(axes, w) for w in words)
    for j in births:
        er = stage(base, tape[:a], drop_birth=j)
        ok &= all(common_original(n, before, lits(axes, w), er, lits(axes, w)) is not None for w in words)
    return ok


rows = []
for n, a in [(47, 4), (47, 8), (139, 4), (139, 8), (139, 14), (139, 18)]:
    d = nae.read(S / f'closing/two-cause-{n}-{a}.json.gz')
    for r in d['rows'][1:]:
        if r['counts'].get('paid_two_lower', 0) == 0:
            continue
        src = SRC[n]
        tape = src[:a - 1] + ((src[a - 1][0], r['z'], False),) + src[a:]
        oks = [local(n, tape, a, tuple(c['axes']), tuple(c['words']), c['cuts']) for c in r['candidates']]
        rows.append({'key': [n, a, r['z']], 'candidates': len(oks), 'all_ok': all(oks), 'any_ok': any(oks)})
for a in (14, 18):
    e = nae.read(S / f'closing/elementary-139-{a}-145-earlier-reading.json.gz')
    tape = nae.tape_of(e['tape'])
    assert tape[a - 1][1] == 145
    ok = local(139, tape, a, tuple(e['axes']), tuple(e['words']), e['cuts'])
    rows.append({'key': [139, a, 145], 'candidates': 1, 'all_ok': ok, 'any_ok': ok})
for z in (141, 144):
    e = nae.read(S / f'closing/139-20-{z}.json.gz')
    p = e['actual']['winner']['proposal']
    tape = nae.tape_of(p['tape'])
    assert len(tape) == 20 and tape[19][1] == z
    iv = e['actual']['winner']['raw']['interventions']
    lower = [v[0] for v in iv.values() if v[0] is not None]
    births = [v[1] for v in iv.values() if v[1] is not None]
    ok = local(139, tape, 20, tuple(p['axes']), tuple(p['losses']), lower, births)
    rows.append({'key': [139, 20, z], 'candidates': 1, 'all_ok': ok, 'any_ok': ok, 'birth_cuts': births})
summary = {'substitutes': len(rows), 'all_candidates_ok': sum(r['all_ok'] for r in rows),
           'some_candidate_ok': sum(r['any_ok'] for r in rows), 'failures': [r for r in rows if not r['any_ok']]}
(nae.HERE / 'local_sweep.json').write_text(json.dumps({'summary': summary, 'rows': rows}, indent=1) + '\n')
print(json.dumps(summary))
