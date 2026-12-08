# No ready depth-two join appeared under the A454 law alone

**Read against its own first names, the A454 law alone showed no ready depth-two join at 40 checkpoints on four readings
of three histories, and few depth-one closings.** Its closes almost never name two live depth-one outputs, and the four part
pairs that did were refused at the first, name-based separation check (one output born on the other), so the readiness
test's later steps never ran on an A454 stage (the referee ran them: the joined reading has no state on the base alone, so
the check hid nothing). This is a small-window zero, not a property of the law. The archived depth-two and depth-three joins
are not A454 histories: 7 of their 10 upper births (16 of 22 on 139 originals) are not A454 moves, including every closing.
Computed, under direction 1's frozen reader and READY-DEPTH-TWO's readiness test with A454's own menu. [Contract](preregistration.md)

## Legality of the archived births (computed)

`legality.py` judges each archived upper birth on the archived stage before it, with the A454 rule computed from the rows.

| Archive | Legal A454 moves | Illegal fresh births | Illegal closings |
|---|---|---|---|
| 47 originals, 10 births | 3 (births 3, 6, 7) | 1, 2, 5, 9: a fresh name on a pair already held twice | 4, 8, 10: old writes on a fresh preparation, not A454 closes |
| 139 originals, 22 births | 6 | 1, 2, 5, 9, 11, 12, 15, 19, 21 | 4, 8, 10, 14, 18, 20, 22 |

A454 lets a fresh name be born only on a pair held once, and closes a name only when it has exactly two once-held partners
and an odd count of three or more. The archived joins hold pairs a third time and close a fresh preparation with a far
output; neither is an A454 move. The advisor predicted 7 of 10 by hand, birth by birth. The referee sharpened it: the final
archived stages hold 4 and 9 pairs three times, and A454 never holds a pair more than twice, so no reordering of these
knots is an A454 history; and births 3 and 7 are legal only on pairs made by illegal births 1 and 5 (on a stage of only
legal births, 1 of 10 and 2 of 22 are legal).

## Depth-one closings under A454 alone (computed)

Stored weight-one A454 samples (one equal slot per legal knot, from one knot), read against their first W names to width
1,150 with direction 1's frozen reader:

| Sample, base | Births read | Closes | Credited closings | Depth | Closes on three newer names credited |
|---|---:|---:|---:|---:|---|
| seed 0, W = 100 | 1,339 | 289 | 3 | 1 | 0 of 224 |
| seed 1, W = 100 | 1,357 | 307 | 7 | 1 | 0 of 228 |
| seed 2, W = 100 | 1,343 | 293 | 13 | 1 | 1 of 212 |
| seed 0, W = 200 | 1,209 | 259 | 18 | 1 | 1 of 146 |

Under the A461 weighting at 9/10 the same reader credited 351 to 369 closings per history at W = 100 and 683 at W = 200,
read the same way (the first version compared with other widths; the referee's fix).

## Ready closes (computed)

At ten checkpoints per history the probe lists A454's current closes, the only old writes it can make, and tests every
close two of whose names are outputs of live credited closings.

| Sample, base | Checkpoints | Closes per checkpoint | Live parts | Closes with two live outputs | Part pairs tested | Ready |
|---|---:|---|---|---|---:|---:|
| seed 0, W = 100 | 10 | 45 to 198 | 1 to 3 | 0 | 0 | 0 |
| seed 1, W = 100 | 10 | 48 to 225 | 6 to 7 | 0 | 0 | 0 |
| seed 2, W = 100 | 10 | 41 to 231 | 10 to 13 | 0 | 0 | 0 |
| seed 0, W = 200 | 10 | 62 to 198 | 7 to 17 | 0 to 2 | 4 | 0 |

The four part-pair tests on a close were one pair seen at four checkpoints (outputs 227 and 320 on the close
(227, 320, 629)), refused because 320 was born on (220, 227). No actual close on three upper-born names named two live
outputs; two actual closes did, (101, 327, 372) and (45, 227, 320), each with a base name as third, which the test excludes.

**Per-write chance against the A461 weighting.** If a ready close were present, A454's equal slots would draw it with
chance about 1/M per draw, M about 0.9 times the width (about 1e-3 at a thousand names), against about 1e-6 for a ready
write under the A461 weighting at 9/10: a conditional comparison of weights, not an observed rate (the observed rate here
is zero). Presence differs the other way (0 of 4 readings here, 4 of 5 under A461), and the windows cannot rank the laws
by draws: a zero at 40 checkpoints, which are not independent, still allows ready closes present at a rate that would be
drawn about a quarter of a time per history (Σ 1/M is 3.4 to 3.5 at W = 100, 2.5 at W = 200), against 0.0005 to 0.0096
drawn under A461.

## What this does not show

- Four readings of three histories, widths to 1,150, bases of 100 and 200. No proof either way about A454. The advisor's
  eight-birth construction was then planted (PLANT-WEAVE-JOIN-20261208-001) and its last close is not ready.
- The four part pairs that reached the test stopped at the separation check, a name proxy, not a logical test.
- Depth one is rarer under A454 both because its closes rarely name base names (about a factor of 2 at W = 100) and
  because, class by class, its closes are credited far less often (about a factor of 4; for closes with two base names
  21 of 53 against 638 of 739 under A461), likely from its much sparser lower (the referee's matched comparison; the first
  version's claim that only the menu differs was wrong).
- The reader reads one-step forcing; its rare credits under A454 may partly be the reader (closes on three newer names are
  almost never credited). Parts are only its credited closings.
- No A454 history with a known depth-two join exists to serve as a positive control; the test's control is READY-DEPTH-TWO's.

## Predictions

| # | Outcome |
|---|---|
| Q1 | Holds: no ready close at any of the 40 checkpoints |
| Q2 | Holds: at most two closes per checkpoint carry two live outputs |
| Q3 | Holds: no actual close on three upper-born names was ready (none named two live outputs; two closes with a base-name third did) |

## Referee (R1, confirmed with fixes)

All computed claims reproduce under the referee's own A454 rule and solver (legality, census, all 40 checkpoints, the
zero). Its fixes are folded in above: the pair count, the actual closes with a base-name third, the matched comparison of
credit rates, the mis-sourced A461 counts, the conditional wording of the per-write comparison and the bound, and the
legality sharpening. [Report](referee-R1/report.md)

