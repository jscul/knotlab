"""Is a depth-two join ever ready at one write? Probe every write the law could make on two live outputs.

One pass along a tape, read against a base of its first W names (the one-history prefix reading, frozen lower). The
closing reader of direction 1 (frozen snapshot, through `growing.Growing`) runs along the births and supplies the parts:
every credited closing so far, with its output, its measured reading (the lost word without its last letter, which forces
the output to the opposite of that letter) and its lower causes. At each checkpoint, and before every actual old write
naming two outputs, the reader-free test below decides which writes are *ready*:

  1. live parts: a part's reading has an allowed state on the stage;
  2. for two parts P, Q with different outputs, disjoint lower causes and neither oriented reading inside the other, and
     a sign s: orient each reading to force its output to s, merge them (a clash on a name fails), and the joined reading
     J must have a state (it fails "joined impossible", split by whether the base's own knots already forbid it);
  3. a third g, upper-born, present, the triple (out_P, out_Q, g) not held and holding a held pair (a legal offer): the
     word (J, g = s) must be allowed before the write (else "output already held"); after the write it is lost;
  4. a prime sub-word T of J, with letters from both parts' readings, such that (T, g = s) is lost and every one-letter
     removal is allowed after;
  5. the panel T + g full before the write and losing exactly the word and its complement after;
  6. separately necessary lower knots: omitting one alone returns the word after the write; at least 2^(d-1) of each
     part's own causes and 2^d in all, d = 1 + the smaller part depth;
  7. the archived whole-stage gate admits the write.

A write passing all seven is ready; its raw-draw chance is the sum over its held pairs of (1/P)(9/10)(1/n). The reader is
also asked (`probe`) about every write passing step 3, and about every ready one. Nothing here changes a reader decision.
Run from the repository root under a memory cap, for example:
  prlimit --as=8589934592 -- .venv/bin/python -B research/READY-DEPTH-TWO-20261208-001/probe.py --law A --seed 2 --W 100
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001'
sys.path.insert(0, str(OLD / 'reader'))
sys.path.insert(0, str(OLD / 'histories'))
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
from growing import Growing  # noqa: E402
import growth  # noqa: E402

LOW, WRITE = 1_000_000, 2_000_000


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Oracle:
    """Allowed states of lower (each knot behind a selector) plus upper knots, with candidate writes behind selectors."""

    def __init__(self, lower):
        self.s = Cadical195()
        self.on = []
        for i, (a, b, c) in enumerate(lower):
            g = LOW + i
            self.s.add_clause([a + 1, b + 1, c + 1, -g])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
            self.on.append(g)
        self.writes = 0
        self.cache = {}

    def add_upper(self, knot):
        a, b, c = knot
        self.s.add_clause([a + 1, b + 1, c + 1])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.cache.clear()

    def write(self, knot):
        self.writes += 1
        w = WRITE + self.writes
        a, b, c = knot
        self.s.add_clause([a + 1, b + 1, c + 1, -w])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -w])
        return w

    def sat(self, lits, w=None, after=False, drop=None):
        key = (tuple(sorted(lits)), w, after, drop)
        if key not in self.cache:
            assume = [-g if g == drop else g for g in self.on]
            if w is not None:
                assume.append(w if after else -w)
            self.cache[key] = self.s.solve(assumptions=assume + list(lits))
        return self.cache[key]


def part_of(ev, first_late):
    """A credited closing as a part: output, its reading forcing the output, lower causes, depth."""
    axes, word = ev['axes'], ev['word']
    S = tuple((o, int(b)) for o, b in zip(axes[:-1], word[:-1]))
    return {'out': ev['free'], 'S': S, 'bit': 1 - int(word[-1]), 'causes': frozenset(ev['causes']),
            'depth': ev['depth'], 'birth': ev['birth'], 'operands': tuple(ev['operands'])}


def oriented(part, s):
    if part['bit'] == s:
        return part['S']
    return tuple((o, 1 - b) for o, b in part['S'])


class Probe:
    def __init__(self, lower, W, closings=None):
        """With `closings` (a census file's credited closings) the parts come from it; without, the reader runs live."""
        self.lower, self.W = list(lower), W
        self.reader = Growing(lower, W) if closings is None else None
        self.pending = sorted(closings, key=lambda e: e['after_prefix']) if closings is not None else None
        self.n = max(max(k) for k in lower) + 1
        self.oracle = Oracle(lower)
        self.base_only = Oracle(lower)
        self.upper = []
        self.parts = []
        self.held = set()
        self.parents = {}
        for k in lower:
            self._hold(k)
        self.stage = growth.Held(self.lower)
        self.stage_n = self.stage.n

    def _hold(self, k):
        a, b, c = k
        self.held |= {(a, b), (a, c), (b, c)}

    def advance(self, knot):
        out = None
        if self.reader is not None:
            out = self.reader.write(knot, max(knot) == self.reader.n)
        if max(knot) >= self.n:
            z = max(knot)
            self.parents[z] = tuple(v for v in knot if v != z)
        self.n = max(self.n, max(knot) + 1)
        self.stage.add(tuple(sorted(knot)))
        self.stage_n = self.stage.n
        self.oracle.add_upper(knot)
        self.upper.append(knot)
        self._hold(knot)
        if out is not None and out['credited']:
            ev = dict(out)
            ev['birth'] = len(self.upper)
            self.parts.append(part_of(ev, None))
        while self.pending and self.pending[0]['after_prefix'] <= len(self.upper):
            ev = dict(self.pending.pop(0))
            if ev['after_prefix'] == len(self.upper):
                assert sorted([ev['free'], *ev['operands']]) == sorted(knot), (ev, knot)
            ev['birth'] = ev['after_prefix']
            self.parts.append(part_of(ev, None))
        return out

    def neighbours(self, v):
        return {a if b == v else b for a, b in self.held if v in (a, b)}

    def legal(self, t):
        a, b, c = t
        return t not in self.knotset and any(p in self.held for p in ((a, b), (a, c), (b, c)))

    def _joined(self, P, Q, s):
        merged = dict(oriented(P, s))
        for o, b in oriented(Q, s):
            merged[o] = b
        return tuple(sorted(merged.items()))

    def separate(self, P, Q, tally):
        """Parts of separately grown history, as far as names show it (the advisor's cheap checks)."""
        if P['out'] == Q['out'] or P['causes'] & Q['causes']:
            tally['same_output_or_shared_cause'] += 1
            return False
        if P['out'] in Q['operands'] or Q['out'] in P['operands']:
            tally['output_is_operand_of_other_closing'] += 1
            return False
        if P['out'] in self.parents.get(Q['out'], ()) or Q['out'] in self.parents.get(P['out'], ()):
            tally['output_born_on_other_output'] += 1
            return False
        return True

    def pair_state(self, P, Q, s, tally):
        """Steps 1-2 for one sign: is the joined reading of the two parts possible, with its own panel full?"""
        if not self.separate(P, Q, tally):
            return None
        RP, RQ = dict(oriented(P, s)), dict(oriented(Q, s))
        if any(RQ.get(o, b) != b for o, b in RP.items()):
            tally['name_clash'] += 1
            return None
        if set(RP.items()) <= set(RQ.items()) or set(RQ.items()) <= set(RP.items()):
            tally['nested_readings'] += 1
            return None
        if P['out'] in RQ or Q['out'] in RP:
            tally['output_measured_by_other'] += 1
            return None
        J = self._joined(P, Q, s)
        letters = [lit(o, b) for o, b in J]
        if not self.oracle.sat(letters):
            tally['joined_impossible_on_base' if not self.base_only.sat(letters) else 'joined_impossible_via_upper'] += 1
            return None
        axes = [o for o, _ in J]
        if not all(self.oracle.sat([lit(v, (m >> i) & 1) for i, v in enumerate(axes)]) for m in range(1 << len(axes))):
            tally['joined_panel_not_full_before'] += 1
            return None
        return J

    def ready_test(self, P, Q, s, J, g, tally, deep=True):
        """Steps 3-7 for one joined reading J and third g. Returns (status, record)."""
        t = tuple(sorted((P['out'], Q['out'], g)))
        self.stage.add(t)
        refused = self.stage.bad_fan([t])
        self.stage.undo(self.stage_n)
        if refused:
            tally['gate_refuses_three_held_laws'] += 1
            return 'gate_refuses_three_held_laws', None
        letters = [lit(o, b) for o, b in J]
        word = letters + [lit(g, s)]
        if not self.oracle.sat(word):
            tally['output_already_held'] += 1
            return 'output_already_held', None
        w = self.oracle.write(t)
        assert not self.oracle.sat(word, w, True)
        # J itself must be the prime word (T = J): every one-letter removal is allowed after the write
        if not all(self.oracle.sat(word[:i] + word[i + 1:], w, True) for i in range(len(word))):
            T = list(word)
            for x in list(T[:-1]):
                trial = [y for y in T if y != x]
                if not self.oracle.sat(trial, w, True):
                    T = trial
            tally['joined_word_not_prime'] += 1
            return 'joined_word_not_prime', {'shrunk': T}
        if not deep:
            tally['reached_panel'] += 1
            return 'reached_panel', None
        axes = [abs(x) - 1 for x in word]
        target = tuple(x > 0 for x in word)
        comp = tuple(not x for x in target)
        for m in range(1 << len(axes)):
            bits = tuple(bool((m >> i) & 1) for i in range(len(axes)))
            lits = [lit(v, b) for v, b in zip(axes, bits)]
            if not self.oracle.sat(lits):
                tally['panel_not_full_before'] += 1
                return 'panel_not_full_before', None
            if self.oracle.sat(lits, w, True) == (bits in (target, comp)):
                tally['panel_loses_more_than_the_pair'] += 1
                return 'panel_loses_more_than_the_pair', None
        d = 1 + min(P['depth'], Q['depth'])
        need = 2 ** (d - 1)
        own = {}
        for side, (A, B) in (('P', (P, Q)), ('Q', (Q, P))):
            ok = set()
            for k in A['causes']:
                if not self.oracle.sat(word, w, True, drop=LOW + k):
                    continue
                # the crossing: with k dropped, its own output can take the other value while the other output holds
                crossing = word + [lit(A['out'], 1 - s), lit(B['out'], s)]
                if self.oracle.sat(crossing, w, True, drop=LOW + k):
                    ok.add(k)
            own[side] = ok
        if not (len(own['P']) >= need and len(own['Q']) >= need and len(own['P'] | own['Q']) >= 2 * need):
            tally['too_few_separately_necessary_causes'] += 1
            return 'too_few_separately_necessary_causes', {'cp': sorted(own['P']), 'cq': sorted(own['Q'])}
        stage = growth.Held(list(self.lower) + list(self.upper))
        stage.add(t)
        if not growth.ModelBank(304).check(stage.knots, stage.n, Counter())[0]:
            tally['gate_refuses_the_write'] += 1
            return 'gate_refuses_the_write', None
        necessary = sorted(k for k in range(len(self.lower)) if self.oracle.sat(word, w, True, drop=LOW + k))
        a, b = sorted((P['out'], Q['out']))
        tally['READY'] += 1
        return 'READY', {'write': t, 'sign': s, 'parts': (P['birth'], Q['birth']), 'outputs': (P['out'], Q['out']),
                         'third': g, 'depth': d, 'word': word, 'cp': sorted(own['P']), 'cq': sorted(own['Q']),
                         'necessary_lower_knots': necessary, 'outputs_held_together': (a, b) in self.held,
                         'shared_measured_originals': len({o for o, _ in P['S']} & {o for o, _ in Q['S']})}

    def checkpoint(self, deep=True):
        self.knotset = set(self.lower) | set(self.upper)
        self.oracle.cache.clear()
        t0 = perf_counter()
        tally, ready, near, offered = Counter(), {}, [], 0
        live = [p for p in self.parts if self.oracle.sat([lit(o, b) for o, b in p['S']])]
        tally['parts'] = len(self.parts)
        tally['live_parts'] = len(live)
        s = 0   # reversing every name preserves every answer (all knots are not-all-equal), so one sign suffices
        for P, Q in combinations(live, 2):
            tally['pairs'] += 1
            J = self.pair_state(P, Q, s, tally)
            if J is None:
                continue
            tally['compatible_pairs'] += 1
            thirds = set()
            if (min(P['out'], Q['out']), max(P['out'], Q['out'])) in self.held:
                thirds = set(range(self.W, self.n))
            thirds |= self.neighbours(P['out']) | self.neighbours(Q['out'])
            for g in sorted(thirds):
                if g < self.W or g in (P['out'], Q['out']):
                    continue
                t = tuple(sorted((P['out'], Q['out'], g)))
                if not self.legal(t):
                    continue
                offered += 1
                status, rec = self.ready_test(P, Q, s, J, g, tally, deep)
                self.oracle.cache = {k: v for k, v in self.oracle.cache.items() if k[1] is None}
                if status == 'READY':
                    ready.setdefault(t, []).append(rec)
                elif rec is not None and len(near) < 50:
                    near.append({'write': t, 'parts': (P['birth'], Q['birth']), 'status': status, **rec})
        hazard = 0.0
        for t in ready:
            a, b, c = t
            hazard += sum(p in self.held for p in ((a, b), (a, c), (b, c))) / len(self.held) * 0.9 / self.n
        return {'births': len(self.upper), 'names': self.n, 'held_pairs': len(self.held), 'legal_offers_tested': offered,
                'tally': dict(tally), 'ready_writes': len(ready), 'ready': [r for rs in ready.values() for r in rs],
                'near_misses': near, 'hazard_per_raw_draw': hazard, 'seconds': round(perf_counter() - t0, 1)}

    def actual(self, knot):
        """Before an actual old write on three upper-born names: is it a ready join (reader-free)?"""
        self.knotset = set(self.lower) | set(self.upper)
        live = [p for p in self.parts if p['out'] in knot and self.oracle.sat([lit(o, b) for o, b in p['S']])]
        if len({p['out'] for p in live}) < 2:
            return None
        tally, ready = Counter(), []
        for P, Q in combinations(live, 2):
            if P['out'] == Q['out']:
                continue
            g = next(v for v in knot if v not in (P['out'], Q['out']))
            J = self.pair_state(P, Q, 0, tally)
            if J is None:
                continue
            tally['compatible_pairs'] += 1
            status, rec = self.ready_test(P, Q, 0, J, g, tally)
            if status == 'READY':
                ready.append(rec)
        return {'write': list(knot), 'birth': len(self.upper) + 1, 'tally': dict(tally), 'ready': ready}


def run_case(law, seed, W, parts_path, index, count):
    """Checkpoint `index` of `count` on one tape: the actual writes in the stretch before it, then the checkpoint."""
    from prefix import reading, tape
    start, births = tape(law, seed)
    r = reading(start, births, W)
    census = json.loads(gzip.decompress(Path(parts_path).read_bytes()))
    assert (census['law'], census['seed'], census['W'], census['reading']) == (law, seed, W, 'frozen')
    upper = [k for _, k in r['upper']][:census['births_read']]
    marks = [round(len(upper) * (i + 1) / count) for i in range(count)]
    lo, hi = (marks[index - 1] if index else 0), marks[index]
    pr = Probe(r['lower'], W, census['closings'])
    t0 = perf_counter()
    for knot in upper[:lo]:
        pr.advance(knot)
    actuals = []
    for knot in upper[lo:hi]:
        if max(knot) < pr.n and min(knot) >= W:
            got = pr.actual(tuple(sorted(knot)))
            if got:
                actuals.append(got)
        pr.advance(knot)
    cp = pr.checkpoint()
    return {'law': law, 'seed': seed, 'W': W, 'checkpoint': index, 'of': count, 'stretch': [lo, hi],
            'checkpoint_result': cp, 'actual_writes': actuals, 'seconds': round(perf_counter() - t0, 1)}


def main():
    p = ArgumentParser()
    p.add_argument('--law', default='A')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--W', type=int, required=True)
    p.add_argument('--checkpoints', type=int, default=10)
    p.add_argument('--limit', type=int)
    p.add_argument('--no-actual', action='store_true')
    p.add_argument('--parts', help='census output (.json.gz) whose credited closings are the parts; default: run the reader live')
    a = p.parse_args()
    from prefix import reading, tape
    start, births = tape(a.law, a.seed)
    r = reading(start, births, a.W)
    upper = [k for _, k in r['upper']][:a.limit] if a.limit else [k for _, k in r['upper']]
    closings = None
    if a.parts:
        census = json.loads(gzip.decompress(Path(a.parts).read_bytes()))
        assert (census['law'], census['seed'], census['W'], census['reading']) == (a.law, a.seed, a.W, 'frozen')
        closings = census['closings']
        if a.limit is None:
            upper = upper[:census['births_read']]
    pr = Probe(r['lower'], a.W, closings)
    marks = {round(len(upper) * (i + 1) / a.checkpoints) for i in range(a.checkpoints)}
    checks, actuals = [], []
    t0 = perf_counter()
    for j, knot in enumerate(upper, 1):
        if not a.no_actual and max(knot) < pr.n and min(knot) >= a.W:
            got = pr.actual(tuple(sorted(knot)))
            if got:
                actuals.append(got)
        pr.advance(knot)
        if j in marks:
            checks.append(pr.checkpoint())
            c = checks[-1]
            print(j, c['names'], c['tally'].get('live_parts'), c['tally'].get('compatible_pairs', 0), c['legal_offers_tested'],
                  len(c['ready']), round(perf_counter() - t0, 1), flush=True)
    out = {'law': a.law, 'seed': a.seed, 'W': a.W, 'births': len(upper), 'checkpoints': checks, 'actual_writes': actuals,
           'seconds': round(perf_counter() - t0, 1)}
    path = HERE / 'probes' / f'{a.law}_s{a.seed}_W{a.W}{"_l" + str(a.limit) if a.limit else ""}.json.gz'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(out, default=list).encode(), mtime=0))
    print('done', path.name, out['seconds'])


if __name__ == '__main__':
    main()
