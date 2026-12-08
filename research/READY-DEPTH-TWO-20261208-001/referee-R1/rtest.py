"""Referee R1: my own readiness test for READY-DEPTH-TWO-20261208-001. Imports none of the author's modules.

Reads the stored tapes and parts files as data (through rlib, the earlier referee run's loader, which I read and reuse);
rebuilds a stage; decides every step of the stated test with its own SAT code (Minisat22, all knots hard for plain
checks; lower and upper knots behind selectors for drop checks) and a bank of models of the stage; and decides the
whole-stage gate with rlib.gate (exact: every held triple keeps its six mixed words, every other triple all eight).

Test (from the brief and preregistration, re-implemented):
  live part: its reading (axes[:-1], word[:-1]) has an allowed state; it forces `free` to 1 - word[-1].
  separate: different outputs; disjoint causes; neither output an operand of the other closing; neither output in the
    birth knot of the other output.
  joined reading J (both oriented to force their outputs to s = 0): no clash, not nested, J allowed, J's panel full.
  legal third g: W <= g < n, g not an output, (oP, oQ, g) not held, some pair of it held.
  (J, g = 0) allowed before; after the write lost and prime (every one-letter removal allowed after);
  panel J + g full before, after loses exactly the word and its complement;
  two of each part's own causes separately necessary (drop alone -> word allowed after) with the crossing (drop alone ->
    word + own output 1 + other output 0 allowed after), union >= 4;
  the whole-stage gate admits the write.
"""
from itertools import combinations
import sys
from pathlib import Path

import numpy as np
from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rlib import load_tape, base_reading, birth_parents, load_parts, gate  # noqa: E402,F401

LS, US, WS = 1_000_000, 2_000_000, 3_000_000


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def pairs_of(t):
    a, b, c = t
    return ((a, b), (a, c), (b, c))


class Stage:
    def __init__(self, lower, upper, bank=512, seed=1):
        self.lower = [tuple(sorted(k)) for k in lower]
        self.upper = [tuple(sorted(k)) for k in upper]
        self.knots = self.lower + self.upper
        self.knotset = set(self.knots)
        self.n = max(max(k) for k in self.knots) + 1
        self.held = {p for k in self.knots for p in pairs_of(k)}
        self.nbr = {}
        for a, b in self.held:
            self.nbr.setdefault(a, set()).add(b)
            self.nbr.setdefault(b, set()).add(a)
        self.parents = birth_parents(self.knots)
        self.plain = Minisat22()
        for a, b, c in self.knots:
            self.plain.add_clause([a + 1, b + 1, c + 1])
            self.plain.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.base = Minisat22()
        for a, b, c in self.lower:
            self.base.add_clause([a + 1, b + 1, c + 1])
            self.base.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.sel = None
        self.wcount = 0
        self.writes = {}
        self.cache = {}
        rng = np.random.default_rng(seed)
        rows = []
        for _ in range(bank):
            self.plain.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in range(self.n)])
            assert self.plain.solve()
            m = np.array([x > 0 for x in self.plain.get_model()[:self.n]], dtype=bool)
            rows.append(m)
            rows.append(~m)
        self.bank = np.array(rows)
        self.calls = 0

    # ------------------------------------------------------------ plain checks
    def _bank_has(self, lits, rows=None):
        B = self.bank if rows is None else rows
        axes = [abs(x) - 1 for x in lits]
        bits = np.array([x > 0 for x in lits], dtype=bool)
        return bool((B[:, axes] == bits).all(axis=1).any())

    def allowed(self, lits):
        key = ('b', tuple(sorted(lits)))
        if key not in self.cache:
            if self._bank_has(lits):
                self.cache[key] = True
            else:
                self.calls += 1
                self.cache[key] = self.plain.solve(assumptions=list(lits))
        return self.cache[key]

    def allowed_on_base(self, lits):
        return self.base.solve(assumptions=list(lits))

    def panel_full(self, axes):
        k = len(axes)
        sub = self.bank[:, axes].astype(np.int64)
        codes = set((sub * (1 << np.arange(k))).sum(axis=1).tolist())
        for m in range(1 << k):
            if m in codes:
                continue
            lits = [lit(v, (m >> i) & 1) for i, v in enumerate(axes)]
            if not self.allowed(lits):
                return False
        return True

    # ------------------------------------------------------------ writes
    def write_sel(self, t):
        if t not in self.writes:
            self.wcount += 1
            w = WS + self.wcount
            a, b, c = t
            self.plain.add_clause([a + 1, b + 1, c + 1, -w])
            self.plain.add_clause([-(a + 1), -(b + 1), -(c + 1), -w])
            self.writes[t] = w
        return self.writes[t]

    def allowed_after(self, lits, t):
        """Allowed on the stage with the write t added."""
        key = ('a', t, tuple(sorted(lits)))
        if key not in self.cache:
            a, b, c = t
            rows = self.bank[~((self.bank[:, a] == self.bank[:, b]) & (self.bank[:, b] == self.bank[:, c]))]
            if self._bank_has(lits, rows):
                self.cache[key] = True
            else:
                w = self.write_sel(t)
                self.calls += 1
                self.cache[key] = self.plain.solve(assumptions=[w] + list(lits))
        return self.cache[key]

    def _build_sel(self):
        s = Minisat22()
        self.sel_on = []
        for base, ks in ((LS, self.lower), (US, self.upper)):
            for i, (a, b, c) in enumerate(ks):
                g = base + i
                s.add_clause([a + 1, b + 1, c + 1, -g])
                s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
                self.sel_on.append(g)
        self.sel = s
        self.sel_writes = {}

    def allowed_drop(self, lits, t=None, drop_lower=(), drop_upper=()):
        """Allowed with the given lower/upper knots omitted (indices), with or without the write t."""
        if self.sel is None:
            self._build_sel()
        drop = {LS + i for i in drop_lower} | {US + i for i in drop_upper}
        assume = [g for g in self.sel_on if g not in drop]
        if t is not None:
            if t not in self.sel_writes:
                w = WS + 500_000 + len(self.sel_writes)
                a, b, c = t
                self.sel.add_clause([a + 1, b + 1, c + 1, -w])
                self.sel.add_clause([-(a + 1), -(b + 1), -(c + 1), -w])
                self.sel_writes[t] = w
            assume.append(self.sel_writes[t])
        self.calls += 1
        return self.sel.solve(assumptions=assume + list(lits))

    def legal(self, t):
        return t not in self.knotset and any(p in self.held for p in pairs_of(t))

    def delete(self):
        self.plain.delete()
        self.base.delete()
        if self.sel is not None:
            self.sel.delete()


# ---------------------------------------------------------------- parts

def make_part(ev):
    axes, word = ev['axes'], ev['word']
    assert axes[-1] == ev['free']
    return {'out': ev['free'], 'S': tuple((o, int(b)) for o, b in zip(axes[:-1], word[:-1])),
            'bit': 1 - int(word[-1]), 'causes': frozenset(ev['causes']), 'operands': tuple(ev['operands']),
            'birth': ev['after_prefix'], 'depth': ev['depth']}


def oriented(P, s=0):
    return P['S'] if P['bit'] == s else tuple((o, 1 - b) for o, b in P['S'])


def separate_reason(st, P, Q):
    if P['out'] == Q['out'] or P['causes'] & Q['causes']:
        return 'same_output_or_shared_cause'
    if P['out'] in Q['operands'] or Q['out'] in P['operands']:
        return 'output_is_operand_of_other_closing'
    if P['out'] in st.parents.get(Q['out'], ()) or Q['out'] in st.parents.get(P['out'], ()):
        return 'output_born_on_other_output'
    return None


def joined(st, P, Q, s=0, check_separate=True):
    """Pair-level steps in the author's order of reporting. Returns (reason or None, J)."""
    if check_separate:
        r = separate_reason(st, P, Q)
        if r:
            return r, None
    RP, RQ = dict(oriented(P, s)), dict(oriented(Q, s))
    if any(o in RQ and RQ[o] != b for o, b in RP.items()):
        return 'name_clash', None
    if set(RP.items()) <= set(RQ.items()) or set(RQ.items()) <= set(RP.items()):
        return 'nested_readings', None
    if P['out'] in RQ or Q['out'] in RP:
        return 'output_measured_by_other', None
    J = tuple(sorted({**RP, **RQ}.items()))
    lits = [lit(o, b) for o, b in J]
    if not st.allowed(lits):
        return ('joined_impossible_on_base' if not st.allowed_on_base(lits) else 'joined_impossible_via_upper'), None
    if not st.panel_full([o for o, _ in J]):
        return 'joined_panel_not_full_before', None
    return None, J


def thirds(st, P, Q, W):
    a, b = P['out'], Q['out']
    cand = set(st.nbr.get(a, ())) | set(st.nbr.get(b, ()))
    if (min(a, b), max(a, b)) in st.held:
        cand |= set(range(W, st.n))
    out = []
    for g in sorted(cand):
        if g < W or g in (a, b):
            continue
        t = tuple(sorted((a, b, g)))
        if st.legal(t):
            out.append(g)
    return out


def ready_test(st, P, Q, J, g, s=0, run_gate=True, all_steps=False):
    """Steps 3-7 for one write. Returns (verdict dict). With all_steps, keeps evaluating after a failure (no gate)."""
    t = tuple(sorted((P['out'], Q['out'], g)))
    word = [lit(o, b) for o, b in J] + [lit(g, s)]
    res = {'write': t, 'word': word}
    res['allowed_before'] = st.allowed(word)
    res['lost_after'] = not st.allowed_after(word, t)
    fail = None
    if not res['allowed_before']:
        fail = 'output_already_held'
    elif not res['lost_after']:
        fail = 'not_lost_after'
    if fail and not all_steps:
        res['fail'] = fail
        return res
    removals = [st.allowed_after(word[:i] + word[i + 1:], t) for i in range(len(word))]
    res['prime'] = all(removals)
    if not res['prime']:
        # a shrunk prime sub-word, greedily
        T = list(word)
        for x in list(T[:-1]):
            trial = [y for y in T if y != x]
            if not st.allowed_after(trial, t):
                T = trial
        res['shrunk'] = T
        fail = fail or 'joined_word_not_prime'
        if not all_steps:
            res['fail'] = fail
            return res
    axes = [abs(x) - 1 for x in word]
    target = tuple(x > 0 for x in word)
    comp = tuple(not x for x in target)
    full, exact = True, True
    for m in range(1 << len(axes)):
        bits = tuple(bool((m >> i) & 1) for i in range(len(axes)))
        lits = [lit(v, b) for v, b in zip(axes, bits)]
        if not st.allowed(lits):
            full = False
        lost = not st.allowed_after(lits, t)
        if lost != (bits in (target, comp)):
            exact = False
    res['panel_full_before'], res['panel_exact_after'] = full, exact
    if not full:
        fail = fail or 'panel_not_full_before'
    elif not exact:
        fail = fail or 'panel_loses_more_than_the_pair'
    if fail and not all_steps:
        res['fail'] = fail
        return res
    own = {}
    for side, A, B in (('P', P, Q), ('Q', Q, P)):
        ok = []
        for k in sorted(A['causes']):
            if not st.allowed_drop(word, t, drop_lower=(k,)):
                continue
            if st.allowed_drop(word + [lit(A['out'], 1 - s), lit(B['out'], s)], t, drop_lower=(k,)):
                ok.append(k)
        own[side] = ok
    res['cp'], res['cq'] = own['P'], own['Q']
    d = 1 + min(P['depth'], Q['depth'])
    need = 2 ** (d - 1)
    res['causes_ok'] = len(own['P']) >= need and len(own['Q']) >= need and len(set(own['P']) | set(own['Q'])) >= 2 * need
    if not res['causes_ok']:
        fail = fail or 'too_few_separately_necessary_causes'
        if not all_steps:
            res['fail'] = fail
            return res
    if run_gate and not fail:
        ok, info = gate(st.knots + [t], seed=7)
        res['gate'] = ok
        res['gate_info'] = {k: info[k] for k in ('n', 'uncovered_by_bank', 'sat_calls', 'lost', 'seconds_total')}
        if not ok:
            fail = 'gate_refuses_the_write'
    res['fail'] = fail
    res['ready'] = fail is None
    return res


def stage_at(law, seed, W, births):
    start, tape_births, _ = load_tape(law, seed)
    lower, upper, first = base_reading(start, tape_births, W)
    return lower, upper[:births], upper


def live_parts(st, closings, births):
    parts = [make_part(e) for e in closings if e['after_prefix'] <= births]
    return parts, [p for p in parts if st.allowed([lit(o, b) for o, b in p['S']])]
