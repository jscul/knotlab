"""Matched payer classes using physical incidence; factors serve only to identify ordinary older sixes."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys

from openings import RESEARCH
from insert import closed_arms, loss, offered, origin, parts, pay, where
from positive import rename
from law3 import birth, seed_part, six


RESERVE = set(range(27, 33))
X = set(range(93, 99))
STEMS = (((18, 51), (24, 81)), ((24, 75), (18, 81)))
SINGLES = ({25, 26}, {19, 20})
ATTACHED = (set(range(60, 63)) | set(range(64, 69)) | set(range(70, 81)),
            set(range(35, 39)) | set(range(41, 45)) | set(range(46, 57)))


def factor_birth(state, pair, fresh):
    owner, = [p for p in state if pair[0] in p.names]
    return [p for p in state if p is not owner] + list(birth(owner, *pair, fresh))


def first_classes(tape):
    for part in parts(tape):
        issuers = defaultdict(list)
        for v in sorted(part):
            issuers[origin(v)].append(v)
        for g, h in combinations_with_replacement(issuers.values(), 2):
            if g is h:
                if len(g) > 1:
                    yield (g[0], g[1]), comb(len(g), 2), len(part)
            else:
                yield (g[0], h[0]), len(g) * len(h), len(part)


def first_kind(side, original, pair):
    if len(where(original, pair[0])) == 2:
        return "detached"
    n = len(SINGLES[side].intersection(pair))
    if n:
        return "paid_both_singles" if n == 2 else "paid_one_single"
    n = len(ATTACHED[side].intersection(pair))
    if n == 1:
        return "one_participating_forces_opposition"
    group = "double" if origin(pair[0]) == origin(pair[1]) else "cross"
    return ("both_participating_" if n == 2 else "outside_") + group


def ordinary_older(factors, z):
    owner, = [p for p in factors if z in p.names]
    return [v for b in owner.blocks if len(b.vars) == 1 and b.words == {0, 1}
            for v in b.vars if isinstance(v, tuple) and len(v) == 6 and not X.intersection(v)]


def score(tape, factors, first, z):
    xp = where(tape, 93)
    if z not in xp:
        return "unavailable", False, False, False, 0
    pair = (93, z)
    m = len(xp)
    if not loss(tape, pay(tape, pair), 93):
        return "no_separation", False, False, False, m
    no_loss = set()
    candidates = defaultdict(list)
    for v in sorted(xp - X - {z}):
        candidates[origin(v)].append(v)
    for cohort in candidates.values():
        p = (cohort[0], z)
        if not loss(tape, pay(tape, p), z):
            no_loss.update(cohort)
    intact = not RESERVE.intersection((*first,z))
    fixed = intact and 27 in no_loss
    ordinary = any(z not in old and no_loss.intersection(old) for old in ordinary_older(factors, z))
    # Any substitute holds z fixed, is older than X and gives no separation anywhere.
    return "separation", fixed, ordinary, bool(no_loss), m


def field(values):
    return {key: str(x) for key, x in sorted(values.items())}


def test(limit):
    originals, fstates = [], []
    start, _ = closed_arms("01")
    for stem in STEMS:
        a = pay(pay(start, stem[0]), stem[1])
        originals.append(a)
        fs = [seed_part()]
        for i, old in enumerate(a, 1):
            fs = factor_birth(fs, (old.x, old.y), six(i))
        fstates.append(fs)
    detail, totals = [], [defaultdict(Counter), defaultdict(Counter)]
    for i, (left, multi, s) in enumerate(first_classes(originals[0])):
        if limit is not None and i >= limit:
            break
        right = tuple(rename(n) for n in left)
        work = []
        for j, p in enumerate((left, right)):
            new = pay(originals[j], p)
            fs = factor_birth(fstates[j], p, tuple(sorted(X)))
            assert {frozenset(f.names) for f in fs} == set(parts(new))
            kind = first_kind(j, originals[j], p)
            work.append((new, fs, kind))
            for key in ("all", kind):
                t = totals[j][key]
                t["first_pairs"] += multi
                t["first_draw"] += Fraction(2 * multi, 64 * (s-1))
                if loss(originals[j], new, p[0]):
                    t["first_separates"] += Fraction(2 * multi, 64 * (s-1))
        zz = defaultdict(list)
        for n in sorted(set.union(*(set(p) for p in parts(work[0][0]))) - X):
            zz[origin(n)].append(n)
        rows = []
        for cohort in zz.values():
            z = cohort[0]
            pair_row = []
            for j, p in enumerate((left, right)):
                t, fs, kind = work[j]
                q = z if j == 0 else rename(z)
                status, f, o, a, m = score(t, fs, p, q)
                pair_row.append((status, f, o, a, m))
                if not m:
                    continue
                mass = Fraction(2 * multi, 64 * (s-1)) * Fraction(12 * len(cohort), 68 * (m-1))
                for key in ("all", kind):
                    out = totals[j][key]
                    out["service"] += mass
                    if status == "separation":
                        out["use"] += mass
                        if f:
                            out["strict_fixed"] += mass
                        if o:
                            out["ordinary_older_control"] += mass
                        if a:
                            out["any_older_control"] += mass
            rows.append([z, len(cohort), *pair_row])
        detail.append({"left": left, "right": right, "multiplicity": multi, "serving": s,
                       "kinds": [w[2] for w in work], "partner_rows": rows})
    if limit is None:
        for ts in totals:
            assert ts["all"]["first_draw"] == 1 and ts["all"]["first_pairs"] == 1892
    return {"summary": [{k: field(v) for k, v in ts.items()} for ts in totals], "classes": detail}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--limit", type=int)
    print(json.dumps(test(p.parse_args().limit), separators=(",", ":")))
