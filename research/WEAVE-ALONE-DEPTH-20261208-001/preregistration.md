# Does the A454 law alone make depth-two joins ready? Pre-registration

Epic `WEAVE-ALONE-DEPTH-20261208-001` (`ONE-HISTORY-DEPTH-20261207-001#2`; `READY-DEPTH-TWO-20261208-001#1`; goals G18,
G17), 2026-12-08. Written after the legality check and the reader's census were read, while the probe ran and before any probe result was
read (the referee notes the file was last saved 14 seconds after the last probe file, so the order cannot be checked from
the files). The canonical K1–K3 test is unchanged.

## The question

The archived depth-two and depth-three joins were built with an A461 upper on stopped A454 lowers, and the free A461 upper
offers depth-two joins at about one in a million per draw. Does the A454 law alone, with nothing prescribed and no upper
law, ever offer one? Its only old writes are its closes, local by construction, each with equal weight among the offers.

## What is already read (before freezing)

- **Legality** (`legality.py`, computed): on the 47-original archive 3 of the 10 upper births are A454 moves (births 3, 6,
  7, all fresh); births 1, 2, 5, 9 are fresh names on pairs already held twice, and the three closings 4, 8, 10 are old
  writes that are not A454 closes. On the 139-original archive 6 of 22. The advisor predicted 7 of 10 illegal by hand.
- **Census** (`parts/`, direction 1's frozen reader, frozen lower, stored weight-one A454 samples read to width 1,150):
  seeds 0, 1, 2 at a base of 100 names credit 3, 7 and 13 closings among 289, 307 and 293 closes; seed 0 at 200 credits 18
  among 259. All at depth one. Closes on three upper-born names: 0 or 1 credited of 146 to 228 (145 in the first version, a typo the referee caught).

## The probe (weave.py)

READY-DEPTH-TWO's frozen seven-step test (`research/READY-DEPTH-TWO-20261208-001/probe.py`), with the legal offers
replaced by A454's current closes (from replaying the rule, `accretion.Growth`) and the gate replaced by the menu itself
(the A454 rule keeps every written triple's six words and every other triple's eight). Chance per draw of a ready close is
one over the number of offers (singly held pairs plus closes). Ten checkpoints per history, equally spaced; before every
actual close on three upper-born names, the same test on that close.

## Predictions

| # | Prediction | Fails when |
| --- | --- | --- |
| Q1 | No ready close at any of the 40 checkpoints | any |
| Q2 | At most two closes per checkpoint carry two live outputs | any checkpoint with three or more |
| Q3 | No actual close is ready | any |

## Deviations

The advisor was not consulted before this run: the design reuses the frozen and reviewed READY-DEPTH-TWO test with
A454's own menu, the advisor's close review of that study proposed this design, and it is consulted at the close. The
positive control of the test is READY-DEPTH-TWO's (the archived depth-two joins are ready under it); no A454 history
contains a known depth-two join to serve as a control here, since the archived ones are not A454 moves.

## Scaffolds

The base reading (A466), with W = 100 swapped for 200 once; the reader's parts (A464); the readiness test (A471); the
stored A454 samples as the start (one knot, weight one).
