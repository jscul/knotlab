# Referee report R1: PLANT-WEAVE-JOIN-20261208-001

*Saved by the study's thread from the referee's final message (a background Claude Opus subagent at extra-high effort),
unchanged in substance. Its scripts, results and logs are in this folder. It wrote its own A454 rule from the register
entry and its own not-all-equal solver (Glucose4, key verdicts repeated in z3), imported nothing of the author's and ran
none of the author's scripts.*

## Verdict: confirmed with fixes

Every computed claim reproduces. On "paid" the result is stronger than stated: no pairing at the last close can be paid at
any of the 52 legal plantings, by hand and by computation. Fixes: "on none is the last close ready" is a test result on 2
of the 26 stretches; "the centre cannot hold a value" needs the condition that every name between the partners is fixed;
"the parts at x1 and x4 rarely" overstates; smaller points on scope and stored records (claim 5).

## Claim 1 — legality and counts: confirmed

All 32 bases replay as A454 histories, each with a single selvage cycle. 62 oriented stretches meet the counts (31
distinct; every stretch appears in both orders); the author tried 60 because of the cap of six per cut. 50 tried orders are
legal on 26 distinct stretches, 24 legal in both tried orders, on 17 cuts of 12 samples; the verdicts match the author's
row for row. The 10 illegal orders all fail at birth 3 on the common-neighbour guard at x3 (x1 and x4 already share a base
knot): 5 stretches, each illegal in both orders. The 2 untried orders (sample 10 at 200 names) are legal, so over all 62
orders 52 are legal and every one of the 26 legal stretches is legal in both orders. (The sister referee's "26 stretches
meet the counts" is the legal count; 31 meet the counts.)

## Claim 2 — the centre is fixed: confirmed, with a by-hand reason

On the four orders (sample 0 at 200 names, sample 13 at 100) each part's reading checks out; J has no clash; before the
last close J allows m only at s, and after it J has no state; J forces x0 = x1 = x4 = x5 = 1−s and a = b = s, while x2 and
x3 each take both values; the sibling fails for both signs in both solvers. By hand: (1) any credited part at x1 forces
x1 = 1−s (checked on all 39 parts credited at x1 or x4); (2) with x1 = x4 = 1−s, J allows m = 1−s exactly when it allows
x2 = x3 = s, and at both credited stretches J sets the third name y of the base knot (x2, x3, y) to s (y = 29 and 20), which
forbids it, so "J fixes the centre" holds where the joined reading forbids x2 = x3 = s, not at every stretch; (3) the
sibling failure holds at every stretch: before m = a = b = s forces x1 = x4 = 1−s with no two consecutive names of x1..x4
at s; after, m = 1−s with the same originals forbids two consecutive at 1−s; so x1..x4 alternate, giving x4 = s, a
contradiction. Computed on all 52 legal orders, both signs: no complete original allows m = a = b = s before and m = 1−s
after.

## Claim 3 — the reader's two depth-two credits: confirmed

Operands (m, b), free a, word 1111000, at sample 10 (200 names) and sample 15 (100 names). Four-to-three fails at its first
condition for both words in both solvers: the operands share the knot (x4, m, b) with x4 a base name, so (m, b) = (x4, x4)
is excluded at every complete original. Panel, causes, sibling and the cuts of births 2 and 7 pass (3 and 6 do not).
Generalised to all 52 legal orders: for both pairings with a partner free, (m, b) with a free and (a, m) with b free, the
first condition fails for both signs. With claim 2, no pairing at the last close can be paid on any legal planting.

## Claim 4 — the intuition: the relay is confirmed; "cannot hold one" needs a condition

Local model: a centre with k knots along a chain y0..yk of its link names, closed by (y0, c, yk); k = 3, 5, 7 against 2, 4, 6
(`results/relay_brute.json`). For odd k no assignment has c free with the partners equal, and every state the close removes
has c fixed by its own knots; for even k both fail: parity does the work. The sibling is impossible only when every name
between the partners is shared by the two copies (for every proper subset a pair of states exists locally). With a partner
free the local sibling always exists, and four-to-three fails exactly when y_{k−1}, the third name of the operands' shared
knot, is shared. The Heawood link works as an intuition.

## Claim 5 — overclaims

1. "Ready": A471's logical steps were reached on 4 orders (2 stretches); in 15 orders fewer than two outputs were live; 31
   stopped at the naming rules. Since a and b are both born on m, only (a, b) with m free could be ready, tested on 2 of the
   26 stretches. Fix: not paid at any planting; not ready on the 2 stretches where the intended pair was read; untested on 24.
2. "The centre relays a value and cannot hold one" and "the parity rule blocks the archived join's shape": the relay holds;
   "cannot hold one" holds only when every name between the partners is fixed; the archived closings are not A454 moves at
   all; what parity blocks is the A454 version with originals between the partners.
3. "The parts at x1 and x4 rarely": individually 39 of 100 (against 83 of 100 at x2 and x3); "both in 4" is right. The
   records show why: a close at x1 (x4) is credited 0 of 57 times where x0 (x5) has count one, 39 of 43 otherwise.
4. Scaffolds line: 2 stretches were tried in one order only, because of the cap.
5. "50 orders on 26 stretches legal" is out of 60 tried; it is 52 out of all 62.
6. "One fact, not two": both failures come from the knot (m, x4, b); four-to-three fails because x4 is an original; with a
   grown third the four pairs are possible locally.
7. Stale records: `plant.py`'s docstring and `grade` still cut births 6 and 7; the two plant files store those cuts and a
   `paid` computed from them; the corrected cuts are in `checks_after_review.json`. The verdict does not change.

## Not checked

The reader's own decisions (which closings it credits, its retention rule, the 14 and 34 counts, the mirrored orders); the
readiness probe's tallies; readiness of (a, b) on the other 24 stretches with parts the reader does not credit; the brute
force is local to the centre's own knots.
