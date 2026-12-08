"""Referee R1: run the authors' generator (gen_cells.py) as a black box, with two observation hooks on the archived
growth module's draw, and test its refusal rule against the referee's own predicate.

This is the one place the referee loads the authors' code: gen_cells.main() and the archived growth module it imports
are run unchanged; the hooks only record each raw offer (inner) and what the arm's draw returned (outer).
For every raw offer t: refused = (inner t is not None and outer is None). The referee's predicate:
  closed: all three names < V;  span: some name in {0..46} minus {4} and some name in {48..93}.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/MISSING-CELLS-20261208-001/referee-R1/gen_trace.py --lower 94 --arm span --seed 1 --births 300 OUT.json
"""
from pathlib import Path
import json
import runpy
import sys

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / 'research/MISSING-CELLS-20261208-001/gen_cells.py'
GROWTH = ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'

args = sys.argv[1:]
out_path = Path(args[-1])
lower = int(args[args.index('--lower') + 1])
arm = args[args.index('--arm') + 1]

sys.path.insert(0, str(GROWTH))
import growth   # noqa: E402  (archived generator module, run unchanged)

inner_log, outer_log = [], []
true_draw = growth.Held.draw


def inner(self, weighting, b_old, rng):
    t = true_draw(self, weighting, b_old, rng)
    inner_log.append(t)
    return t


growth.Held.draw = inner
true_generate = growth.generate


def generate(*a, **k):
    arm_draw = growth.Held.draw          # gen_cells' refusing wrapper (or inner, on the open arm)

    def outer(self, weighting, b_old, rng):
        r = arm_draw(self, weighting, b_old, rng)
        outer_log.append(r)
        return r
    growth.Held.draw = outer
    try:
        return true_generate(*a, **k)
    finally:
        growth.Held.draw = arm_draw


growth.generate = generate
sys.argv = [str(GEN)] + args[:-1] + [str(out_path.with_suffix('.tape.json'))]
runpy.run_path(str(GEN), run_name='__main__')

A = set(range(47)) - {4}
B = set(range(48, 94))


def mine(t):
    if arm == 'closed':
        return max(t) < lower
    if arm == 'span':
        return any(v in A for v in t) and any(v in B for v in t)
    return False


assert len(inner_log) == len(outer_log)
refused = [t for t, r in zip(inner_log, outer_log) if t is not None and r is None]
offers = [t for t in inner_log if t is not None]
wrong_refusals = [t for t in refused if not mine(t)]
missed = [t for t, r in zip(inner_log, outer_log) if t is not None and r is not None and mine(t)]
tape = json.loads(out_path.with_suffix('.tape.json').read_text())
res = {'lower': lower, 'arm': arm, 'raw_offers': len(inner_log), 'non_repeat_offers': len(offers), 'refused': len(refused),
       'tape_refused_offers': tape['refused_offers'], 'refused_but_predicate_false': wrong_refusals[:20],
       'n_refused_but_predicate_false': len(wrong_refusals), 'predicate_true_not_refused': missed[:20],
       'n_predicate_true_not_refused': len(missed),
       'refused_with_upper_born_name': sum(max(t) >= lower for t in refused),
       'refused_wholly_original': sum(max(t) < lower for t in refused),
       'refused_examples': refused[:10]}
out_path.write_text(json.dumps(res, indent=1, default=list) + '\n')
print(json.dumps({k: v for k, v in res.items() if k != 'refused_examples'}, default=list))
