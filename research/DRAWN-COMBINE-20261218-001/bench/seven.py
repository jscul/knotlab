"""DRAWN-COMBINE-20261218-001: the two further preparations (each a supplied preparation, a sample
tested by being possible under the law, A347), each followed by the across transfer of its four
issues in the order U, P, Q, R exactly as at S.

* "seven": the seed paid in four doubles (1,2), (3,4), (5,6), (7,8) (FOUR-RECEIVERS-20261216-001
  reorder.py, four_doubles_of_the_seed; read, not imported): one part of 24 with the even lists less
  1111, no exterior.  The advisor's suggestion before the freeze, in place of the 64-payment
  "eighth" schedule of that study's replay/four_variants.py.
* "odd": the opening's five payments (that study's collection.md, "After the opening"): the seed
  double (1, 2), then 3, 4, 5, 6 each paid with a name of it, issuing W, V, S, T: one part of 24 with
  all eight lists of odd total, so no restriction beyond the total (a stand-in for a preparation
  without the old restriction; the advisor's suggestion).

Every payment is replayed on the law's engine (bench/words.py) and checked legal three ways.
Nothing here writes a file.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import state as S  # noqa: E402

law = S.law


def odd_plan():
    plan = S.Plan()
    Y = plan.pay(1, 2, 'seed double')
    issues = [plan.pay(3 + i, Y[i], 'cross %s' % 'WVST'[i]) for i in range(4)]
    return plan, issues


def doubles_plan():
    plan = S.Plan()
    issues = [plan.pay(2 * i + 1, 2 * i + 2, 'seed double %d' % (i + 1)) for i in range(4)]
    return plan, issues


def build(planner):
    plan, receivers = planner()
    h, k = law.seed(), 1
    cut = S.execute(h, k, plan.steps, check_witness=True)
    assert cut['ok'], cut['refused']
    rec = dict(zip(S.ISSUES, receivers))
    tplan = S.Plan(next_birth=cut['k'])
    copies = {X: tplan.copy(rec[X], 'copy of %s:' % X) for X in S.ISSUES}
    tr = S.execute(cut['h'], cut['k'], tplan.steps)
    assert tr['ok'], tr['refused']
    return dict(h=tr['h'], k=tr['k'], copies=copies, receivers=rec, cut=cut, transfer=tr, cut_h=cut['h'])
