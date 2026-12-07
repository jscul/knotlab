"""Shared receipt check (own SAT): see spot.py for what is tested."""
import json
from itertools import product
from time import perf_counter

import nae
from nae import Stage, stage, lits, common_original

base47, tape47, base139, tape139 = nae.lowers()
BASE = {47: base47, 139: base139}
SRC = {47: tape47, 139: tape139}


def check(label, n, tape, cb, axes, words, lower_cuts, birth_cuts, age, z, full_table=True):
    t0 = perf_counter()
    base = BASE[n]
    assert tape[age - 1][1] == z and not tape[age - 1][2], 'substitute not at its birth'
    assert age in birth_cuts, 'substitute birth not among the cuts'
    before, after = stage(base, tape[:cb - 1]), stage(base, tape[:cb])
    res = {'label': label, 'n': n, 'age': age, 'third': z, 'closing_birth': cb, 'width': len(axes)}
    with Stage(before) as b, Stage(after) as a:
        res['allowed_before'] = all(b.allowed(axes, w) for w in words)
        res['absent_after'] = all(not a.allowed(axes, w) for w in words)
        if full_table:
            allw = [''.join(p) for p in product('01', repeat=len(axes))]
            res['before_missing'] = [w for w in allw if not b.allowed(axes, w)]
            res['after_missing'] = sorted(w for w in allw if not a.allowed(axes, w))
            res['exact_pair_lost'] = res['before_missing'] == [] and res['after_missing'] == sorted(words)
    cuts = {}
    for i in lower_cuts:
        with Stage(stage(base, tape[:cb], drop_lower=i)) as e:
            cuts[f'lower_{i}'] = all(e.allowed(axes, w) for w in words)
    for j in birth_cuts:
        erased = stage(base, tape[:cb], drop_birth=j)
        with Stage(erased) as e:
            plain = all(e.allowed(axes, w) for w in words)
        common = all(common_original(n, before, lits(axes, w), erased, lits(axes, w)) is not None for w in words)
        cuts[f'birth_{j}'] = {'returns': plain, 'at_common_original': common}
    res['cuts'] = cuts
    sub = cuts[f'birth_{age}']
    res['substitute_omission_returns_both'] = sub['returns'] and sub['at_common_original']
    res['all_cuts_return'] = all(v if isinstance(v, bool) else (v['returns'] and v['at_common_original']) for v in cuts.values())
    res['r_named_old_writes_after_substitute'] = sum(1 for m in tape[age:cb] if not m[2])
    res['seconds'] = round(perf_counter() - t0, 2)
    return res


