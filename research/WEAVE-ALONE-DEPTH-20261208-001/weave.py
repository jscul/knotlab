"""The A454 law alone, read against its own first W names: parts census and the ready-close probe.

Histories are the stored weight-one A454 samples (research/ROUGH-WEAVE-20261206-001A/samples/seed_XX.json.gz: every knot
in order from (0,1,2), one equal slot per legal written knot). `census_case` runs the one-history census (direction 1's
frozen reader, frozen lower) on a sample to a given width. `probe_case` runs the ready-write test of
READY-DEPTH-TWO-20261208-001 (`probe.Probe`) with A454's own menu in place of the A461 offers and gate: the only old
writes the law can make are its closes, so a ready write must be a current A454 close, and its chance per draw is one
over the number of offers (fresh pairs plus closes).
"""
from pathlib import Path
import gzip
import json
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'
sys.path.insert(0, str(ROOT / 'research/ROUGH-WEAVE-20261206-001A'))
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001'))
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories'))
sys.path.insert(0, str(ROOT / 'research/READY-DEPTH-TWO-20261208-001'))
from accretion import Growth  # noqa: E402
from prefix import reading  # noqa: E402


def weave_tape(seed):
    data = json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))
    knots = [tuple(k) for k in data['knots']]
    assert knots[0] == (0, 1, 2)
    return [knots[0]], knots[1:]


def census_case(seed, W, width):
    import census as C
    C.tape = lambda law, s: weave_tape(s)
    out = C.census('R', seed, W, 'frozen', ratio_stop=width / W)
    out['law'] = 'R'
    return out


class _NoGate:
    """Under A454 the menu is the gate: its rule keeps every written triple's six words and every other triple's eight,
    so a write it offers needs no further check. Stands in for the A461 gate's stage and whole-stage check."""
    n = 0

    def add(self, t):
        pass

    def undo(self, n):
        pass

    def bad_fan(self, ts):
        return False

    def check(self, knots, n, counts):
        return True, None


def probe_case(seed, W, parts_path, index, count):
    import probe as probe_module
    from probe import Probe, lit
    probe_module.growth.ModelBank = lambda seed_: _NoGate()
    from itertools import combinations
    from collections import Counter
    start, births = weave_tape(seed)
    r = reading(start, births, W)
    census = json.loads(gzip.decompress(Path(parts_path).read_bytes()))
    upper = [k for _, k in r['upper']][:census['births_read']]
    marks = [round(len(upper) * (i + 1) / count) for i in range(count)]
    lo, hi = (marks[index - 1] if index else 0), marks[index]
    pr = Probe(r['lower'], W, census['closings'])
    pr.stage = _NoGate()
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
    g = Growth.replay(list(r['lower']) + list(upper[:hi]))
    closes = list(g.close.cards)
    offers = len(g.fresh) + len(closes)
    pr.knotset = set(r['lower']) | set(pr.upper)
    tally, ready = Counter(), []
    live = {p['out']: [] for p in pr.parts}
    for p in pr.parts:
        if pr.oracle.sat([lit(o, b) for o, b in p['S']]):
            live[p['out']].append(p)
    tally['parts'] = len(pr.parts)
    tally['live_parts'] = sum(len(v) for v in live.values())
    tally['closes'] = len(closes)
    for t in closes:
        for gname in t:
            if gname < W:
                continue
            a, b = [x for x in t if x != gname]
            for P in live.get(a, []):
                for Q in live.get(b, []):
                    tally['close_part_pairs'] += 1
                    J = pr.pair_state(P, Q, 0, tally)
                    if J is None:
                        continue
                    tally['compatible_pairs'] += 1
                    status, rec = pr.ready_test(P, Q, 0, J, gname, tally)
                    if status == 'READY':
                        ready.append(rec)
    names_on_closes = sum(1 for t in closes if sum(bool(live.get(x)) for x in t) >= 2)
    distinct = {tuple(r_['write']) for r_ in ready}
    return {'law': 'R', 'seed': seed, 'W': W, 'checkpoint': index, 'of': count, 'stretch': [lo, hi],
            'births': hi, 'names': pr.n, 'offers': offers, 'closes': len(closes),
            'closes_with_two_live_outputs': names_on_closes, 'tally': dict(tally), 'ready': ready,
            'ready_writes': len(distinct), 'chance_per_draw': len(distinct) / offers if offers else 0.0,
            'actual_writes': actuals, 'seconds': round(perf_counter() - t0, 1)}
