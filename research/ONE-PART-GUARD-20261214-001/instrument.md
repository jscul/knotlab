# Design

The advisor's direction of 2026-12-14: the review's fan-out count at 16, 32 and 64 groups on the referee's engine, and
the largest number of mixed groups in one part in free histories by window; stop if a loss has under one successor on
average at 64, or if free growth never reaches the crossing size (about 50 groups, the review's estimate). No other
predictions were frozen.

**Free growth** (`code/groups.py`): 100 free histories per draw (uniform first name then partner; uniform legal pairs),
1,600 births; every 20 births, the largest number of untouched sixes (all six names unpaid, in one part) in any part.

**The guard** (`code/fanout_physical.py`): from birth 35's opening in the record's physical tape (OFFERED-RETURNS'
`sections.py`, built on CARRY-CAUSES and DELAYED-VISITS' replay machinery), the redeemed six is doubled into three sixes
with exactly one odd, and each further six comes from the record's seven-payment step (double a six's three pairs; force
the first output odd by two doubles, a cross of their first names and a cross of its fifth name with a name of that
cross's six; the other two outputs replace it). Which six is expanded next is a scaffold: oldest first ("breadth") or
newest first ("depth"). A first build with the record's ten-payment `prepare(split=True)` did not give a one-odd part
and was replaced before any count was used.

**The fan-out.** X_n crosses the first names of two terminal sixes. Then 10n births are drawn by uniform name then
uniform partner among the names of X_n's family (the parts holding its old part's names and every name born there). A
loss is a family birth after which two surviving names of its part no longer meet; it is a direct successor of X_n if,
with X_n alone withheld and every other birth kept, until a name X_n issued is first used, that meeting survives. Mean
direct successors per X_n over 100 or 300 samples.

Scaffolds: the hand-built guard (a sample in A347's sense: the record proves it reachable from birth 35), the expansion
order, the choice of X_n's two groups, the family-restricted draw, the 10n horizon, the window closing at the first use
of X_n's six, and the seeds.
