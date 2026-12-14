# What deepens inside one part? Results

Exact counts on the stated histories under the [frozen observables](instrument.md). Code: [`code/deep.py`](code/deep.py),
[`code/side.py`](code/side.py), [`code/summary.py`](code/summary.py); the law is the validated implementation of
[the previous study](../KEPT-CHANGES-20261214-001/results.md#checks-of-the-instrument). Raw: [results/](results/).

**Deviation.** Seed 304 stopped at birth 282 at the instrument's size limit (22 variables per block): a joint condition
of 68 names at birth 250. Rerun with the limit at 26 it completed; that condition was gone by birth 500. The pooled
counts use the completed rerun.

## Joint conditions under uniform name then uniform partner

Ten histories of 10,000 births from the seed (seeds 301 to 310).

| Births | Joint conditions per history | Mean width | Median | Largest | Parts holding the widest |
| ---: | ---: | ---: | ---: | ---: | --- |
| 2,000 | 28.5 | 10.04 | 10 | 30 | 18 to 34 names |
| 5,000 | 66.7 | 10.53 | 10 | 32 | 22 to 38 names |
| 10,000 | 137.9 | 10.60 | 10 | 42 | 26 to 50 names |

At 10,000 births 81% of the 1,379 joint conditions bind 8, 9 or 10 names; the next commonest width is 14 (113), and
the widest is 42. The number grows about linearly, near 1.4 per 100 births; the widths do not grow. The largest part,
which holds most names, holds no joint condition at 58 of the 80 checkpoints, and only conditions of 8 to 10 names
when it does. Joint conditions live in parts of a few dozen names.

**Are the wide conditions really joint?** The implementation's search for product splits is exhaustive only up to 8
variables. On seeds 301 and 302 at 10,000 births, every joint condition of more than 8 variables (six in each) was
tested against every split of its variables ([`code/factor_check.py`](code/factor_check.py)): none is a product.

**What the counts mean** (after the advisor's close check, verified here). The commonest conditions, of 8 to 10
names, are one relation made by one birth: two names of a mixed group of 4 to 6 paid together leave the rest of the
group and the new six bound by "if the new six is odd, the rest is mixed". Width counts every name of a group, though
the condition reads a group only through its parity. The number of joint conditions per part is constant (0.066 at
2,000 births, 0.062 at 5,000, 0.064 at 10,000), so "accumulating" means only that parts multiply. The share of conditions
wider than 10 names rose from 14.4% at 2,000 to 19.5% at 5,000 and 19.4% at 10,000, and the widths have a long tail:
the widest grows slowly with the number of births while the mean stays near 10.5.

## Kinds of separated parts

Between 5 and 12 coarse kinds per history over about 2,150 separated parts; the five commonest make up 99.7% or more in
every history. New kinds still appear after birth 5,000 in eight of the ten histories, fewer than before it in nine.

## Under uniform legal pairs

Two histories of 10,000 births (seeds 401, 402): no joint condition at 2,000 or 5,000 births, 2.5 per history at
10,000 (widths 8 to 10, in the largest part), and one or two coarse kinds of separated parts.

## Side look: how the kept kinds relate across lineages

On the replay that withholds each kept loss with its users, at 240 family births (the 35 loss: the end of the 83-birth
tape), the replay part that still holds names of both labels:

| Kept loss | Replay part | Blocks holding names of both labels | That block |
| --- | ---: | ---: | --- |
| Seed 103, birth 213 | 1,364 names | 1 | 24 names, 12 variables |
| Seed 105, birth 33 | 814 names | 0 | the labels meet only through the total parity |
| Seed 106, birth 135 | 306 names | 1 | 38 names, 13 variables |
| Seed 110, birth 89 | 172 names | 1 | 32 names, 11 variables |
| Birth 35, 83-birth tape | 60 names | 1 | 54 names, 21 variables |

**Narrowed by the referee:** after forgetting the replay-only names in those blocks, only the loss at birth 35 still
binds the two labels' common names; for seeds 103, 106 and 110 every combination of the two labels' words is then
allowed. As first read: in four of the five, the world without the loss and its builders binds the two separated lineages by one joint
condition of 24 to 54 names, wider than 98% of the joint conditions present in fact at 10,000 births. In the fifth, the replay differs
from the fact only by one parity shared between the two sides.

## Are the kept kinds waiting for one name?

The advisor read the two-label replay blocks as the whole lineage of the set-apart side plus one name of the other
label, and predicted that paying that one name would heal the loss. On the replays at 240 family births the block holds
exactly one common name of the other label in two cases (name 581 for seed 103, name 480 for seed 106) and two in the
third (names 213 and 218 for seed 110, an opposite pair in fact). None of these names is paid anywhere in its
1,500-birth tape, so the tapes cannot test the prediction ([waiting.json](results/waiting.json)). A hand-built
continuation (a scaffold) appends one birth paying that name with a partner from its part, five partners each
([pay_b.json](results/pay_b.json)):

| Kept loss | Name paid | Direct kept set after the added birth |
| --- | --- | --- |
| Seed 103, birth 213 | 581 | empty (healed) with four of five partners; 146,068 of 146,120 pairs left with the fifth |
| Seed 106, birth 135 | 480 | 6,912 of 6,948 pairs left with every partner; but every one of these five partners was issued by a withheld birth, so the added birth never reached the replay (referee) |
| Seed 110, birth 89 | 213 with 218 (its only possible birth) | grows from 5,808 to 6,000 |

**Corrected by the referee.** An added birth whose partner was issued by a withheld birth is itself withheld, so it
does not reach the replay. Counting only payments that reach it: seed 103 heals with all four; seed 106 heals with every
one of the 94 partners legal on both tapes; seed 110, whose only possible birth pays both binding names, stays kept. So
two of the three were waiting for one name and one stays kept. The fourth (seed 105,
birth 33, bound only by the total parity) stayed kept until the replay reached the size limit at birth 734.

## Referee (R1): confirmed with fixes

An independent referee ([report](referee-R1/report.md)) regrew all twelve histories and reproduced the counts (285 of
4,354 parts at 2,000 births, 1,379 of 21,567 at 10,000; mean widths 10.04, 10.51, 10.60). Its fixes, taken in above:
three blocks above eight variables at the 5,000 and 7,000 checkpoints were products of two joint conditions (all 80 at
10,000 are prime; the 5,000 count is 668, not 667); the waiting test and the side look are corrected as marked; P3 failed
as frozen. It adds that width alone cannot show depth (one legal history grew a condition from 10 to 14 to 18 names while
its variables fell from five to four to three), and that a mixed even six written as a group plus one name equal to its
parity passes this study's syntactic "joint" test while being plain.

## The predictions

| Prediction | Outcome |
| --- | --- |
| P1 mean width within 15% from 2,000 to 10,000; largest at most doubles | Held: 10.04 to 10.60; 30 to 42 |
| P2 at least three times as many joint conditions at 10,000 as at 2,000 | Held: 4.8 times |
| P3 fewer than 20 kinds, five commonest at least 95%, fewer new kinds after 5,000 | Failed as frozen (it asked for every history): seed 308 had 7 new kinds after 5,000 against 5 before; held in the other nine |
| P4 largest part without a joint condition at 80% of checkpoints | Failed: 72.5% |
| P5 fewer joint conditions per birth under uniform legal pairs | Held: none at the 2,000 and 5,000 checkpoints (the referee found some at 500) |
