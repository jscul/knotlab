"""Claim 2: the second closing of the same two parents on the 47-original source.

Own SAT checks on literal stages. The lower (54 knots) is read from the 139 archive's 'exterior'
and the ten moves from the 47 archive's first paid parent; neither the author's loader nor any
author module is imported. Run from the repository root under a memory cap:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/referee-R1/repeat_check.py
"""
import json
from itertools import product
from time import perf_counter

import nae
from nae import Stage, stage, lits, common_original, faithful

t0 = perf_counter()
base, tape10, _, _ = nae.lowers()
V = 47
assert len(base) == 54 and {v for k in base for v in k} == set(range(V))
receipt = nae.read(nae.STUDY / 'repeat/fresh_g54.json.gz')
tape = tape10 + (((49, 53), 54, True), ((49, 52), 54, False))
assert nae.tape_of(receipt['tape']) == tape, 'tape differs from the author receipt'
axes = (3, 4, 7, 13, 19, 21, 54)
words = ('0010111', '1101000')
assert tuple(receipt['axes']) == axes and tuple(receipt['losses']) == words
out = {'tape': tape, 'axes': axes, 'words': words}

before = stage(base, tape[:11])
after = stage(base, tape)
with Stage(before) as b, Stage(after) as a:
    out['allowed_before'] = [b.allowed(axes, w) for w in words]
    out['allowed_after'] = [a.allowed(axes, w) for w in words]
    all_words = [''.join(p) for p in product('01', repeat=7)]
    miss_before = [w for w in all_words if not b.allowed(axes, w)]
    miss_after = [w for w in all_words if not a.allowed(axes, w)]
out['missing_before'] = miss_before
out['missing_after'] = miss_after
# proper projections: forgetting any one axis leaves the remaining table full
proper_full = True
for i in range(7):
    if any(w[:i] + str(1 - int(w[i])) + w[i + 1:] in miss_after for w in miss_after):
        proper_full = False
out['every_proper_projection_full_after'] = proper_full

# omissions of the named lower knots and parent-mark births
cuts = {}
for label, kw in [('lower_5', {'drop_lower': 5}), ('lower_2', {'drop_lower': 2}),
                  ('lower_15', {'drop_lower': 15}), ('lower_14', {'drop_lower': 14}),
                  ('birth_4', {'drop_birth': 4}), ('birth_8', {'drop_birth': 8}),
                  # extra, not claimed: the first join, the fresh preparations
                  ('birth_9', {'drop_birth': 9}), ('birth_10', {'drop_birth': 10}), ('birth_11', {'drop_birth': 11}),
                  ('birth_3', {'drop_birth': 3}), ('birth_7', {'drop_birth': 7})]:
    erased = stage(base, tape, **kw)
    row = {}
    with Stage(erased) as e:
        row['returns'] = [e.allowed(axes, w) for w in words]
    # common complete original with the preclosing realization of the same word
    row['returns_at_common_original'] = [common_original(V, before, lits(axes, w), erased, lits(axes, w)) is not None
                                         for w in words]
    cuts[label] = row
out['cuts'] = cuts

# every lower knot whose single omission returns both words (to see the full cause set)
returning = []
for i in range(len(base)):
    with Stage(stage(base, tape, drop_lower=i)) as e:
        if all(e.allowed(axes, w) for w in words):
            returning.append(i)
out['all_single_lower_omissions_returning_both'] = returning
ret_births = []
for j in range(1, 13):
    with Stage(stage(base, tape, drop_birth=j)) as e:
        if all(e.allowed(axes, w) for w in words):
            ret_births.append(j)
out['all_single_birth_omissions_returning_both'] = ret_births

# sibling: the output (54) flipped is allowed after at a common original with the lost word before
sib = []
for w in words:
    s = w[:-1] + str(1 - int(w[-1]))
    sib.append(common_original(V, before, lits(axes, w), after, lits(axes, s)) is not None)
out['sibling_after_at_common_original'] = sib

# four-to-three on the two parent outputs (49,52) with third 54 at its sign, original 4 at its bit
ftt = []
for w in words:
    sign = int(w[-1])
    pins = [(4 + 1) * (1 if w[axes.index(4)] == '1' else -1), (54 + 1) * (1 if sign else -1)]
    pairs = ['00', '01', '10', '11']
    # find one complete original U at which 'before' allows all four output pairs
    import itertools
    from pysat.solvers import Solver
    n_b = 55
    cl = []
    for c, pw in enumerate(pairs):
        shift = c * (n_b - V)

        def mp(v, shift=shift):
            return v if v < V else v + shift
        cl += nae.clauses([tuple(mp(v) for v in k) for k in before])
        for l in pins + lits((49, 52), pw):
            v = abs(l) - 1
            cl.append([(mp(v) + 1) * (1 if l > 0 else -1)])
    with Solver(name='g4', bootstrap_with=cl) as s:
        U = s.get_model()[:V] if s.solve() else None
    if U is None:
        ftt.append({'common_original_for_four_before': False})
        continue
    with Stage(before) as b, Stage(after) as a:
        pre = {pw: b.sat(pins + lits((49, 52), pw) + U) for pw in pairs}
        post = {pw: a.sat(pins + lits((49, 52), pw) + U) for pw in pairs}
    ftt.append({'pre': pre, 'post': post,
                'three_of_four_after': all(pre.values()) and {p for p, x in post.items() if x} == set(pairs) - {str(sign) * 2}})
out['four_to_three'] = ftt

# legality of each birth and whole-stage faithfulness at every prefix
legal = []
names = set(range(V))
written = set(base)
for i, ((p, q), z, fresh) in enumerate(tape, 1):
    held = any({p, q} <= set(k) for k in written)
    k = tuple(sorted((p, q, z)))
    ok = held and len(set(k)) == 3 and k not in written and ((z == max(names) + 1) if fresh else (z in names))
    legal.append(ok)
    names.add(z)
    written.add(k)
out['each_birth_legal_offer'] = legal
faith = []
for t in range(0, 13):
    st = stage(base, tape[:t])
    n = max(max(k) for k in st) + 1
    ok, info = faithful(st, n, seed=t)
    faith.append({'prefix': t, 'names': n, 'faithful': ok, 'info': info})
out['faithful_prefixes'] = faith
out['seconds'] = round(perf_counter() - t0, 2)
(nae.HERE / 'repeat_check.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
print(json.dumps({k: v for k, v in out.items() if k not in ('faithful_prefixes',)}, default=str)[:4000])
print([(f['prefix'], f['faithful']) for f in faith])
