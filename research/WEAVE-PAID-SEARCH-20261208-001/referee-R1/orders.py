"""Referee R1: every legal order of a stage's upper knots, with any knot allowed to birth a name.

A stage (the continuation's knots, named as stored) is written in some order; a knot is legal next when either all of
its names are present (base or already born) and it is in the A454 menu (a close), or exactly one name is unborn and the
other two form a pair held once (a fresh birth; the unborn name takes the next number). The study's
grade_survivors.legal_orders fixes which knot births each name to the kept order's choice; this enumeration does not.
Returns orders as lists of knots renamed to birth numbering, with the renaming of the stage's new names.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_lib import Menu, pairs_of  # noqa: E402


def all_legal_orders(base, stage, n, window, limit=None):
    menu = Menu(base, n, window)
    stage = [tuple(sorted(k)) for k in stage]
    out = []

    def dfs(done, mapping, order):
        if limit is not None and len(out) >= limit:
            return
        if len(order) == len(stage):
            out.append((list(order), dict(mapping)))
            return
        offers = menu.offers(order)
        nxt = n + len(mapping)
        for i, k in enumerate(stage):
            if i in done:
                continue
            unborn = [v for v in k if v >= n and v not in mapping]
            if len(unborn) > 1:
                continue
            m = mapping
            if unborn:
                m = dict(mapping)
                m[unborn[0]] = nxt
            kk = tuple(sorted(m.get(v, v) for v in k))
            if kk in offers:
                dfs(done | {i}, m, order + [kk])
    dfs(frozenset(), {}, [])
    return out


def fixed_birth_orders(base, stage, n, window):
    """The study's rule (re-implemented): each new name is born only by the knot that births it in the stored order."""
    menu = Menu(base, n, window)
    stage = [tuple(sorted(k)) for k in stage]
    birth = {}
    for k in stage:
        z = k[2]
        if z >= n and z not in birth.values():
            birth[k] = z
    out = []

    def dfs(done, mapping, order):
        if len(order) == len(stage):
            out.append((list(order), dict(mapping)))
            return
        offers = menu.offers(order)
        for i, k in enumerate(stage):
            if i in done:
                continue
            z = birth.get(k)
            if any(v >= n and v != z and v not in mapping for v in k):
                continue
            m = dict(mapping)
            if z is not None:
                m[z] = n + len(mapping)
            kk = tuple(sorted(m.get(v, v) for v in k))
            if kk in offers:
                dfs(done | {i}, m, order + [kk])
    dfs(frozenset(), {}, [])
    return out
