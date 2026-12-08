# No ready depth-two join appeared under the A454 law alone

**Read against its own first names, the A454 law alone showed no ready depth-two join at 40 checkpoints on four readings
of three histories, and few depth-one closings.** Its closes almost never name two live depth-one outputs, and the four part
pairs that did were refused at the first, name-based separation check (one output born on the other), so the readiness
test's later steps never ran on an A454 stage. This is a small-window zero, not a property of the law: the advisor gives a
legal eight-birth A454 continuation whose last close should be ready (by hand, untested). The archived depth-two and depth-three joins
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
output; neither is an A454 move. The advisor predicted 7 of 10 by hand, birth by birth.

## Depth-one closings under A454 alone (computed)

Stored weight-one A454 samples (one equal slot per legal knot, from one knot), read against their first W names to width
1,150 with direction 1's frozen reader:

| Sample, base | Births read | Closes | Credited closings | Depth | Closes on three newer names credited |
|---|---:|---:|---:|---:|---|
| seed 0, W = 100 | 1,339 | 289 | 3 | 1 | 0 of 224 |
| seed 1, W = 100 | 1,357 | 307 | 7 | 1 | 0 of 228 |
| seed 2, W = 100 | 1,343 | 293 | 13 | 1 | 1 of 212 |
| seed 0, W = 200 | 1,209 | 259 | 18 | 1 | 1 of 146 |

Under the A461 weighting at 9/10 the same reader credited 105 to 436 closings per history at comparable widths.

## Ready closes (computed)

At ten checkpoints per history the probe lists A454's current closes, the only old writes it can make, and tests every
close two of whose names are outputs of live credited closings.

| Sample, base | Checkpoints | Closes per checkpoint | Live parts | Closes with two live outputs | Part pairs tested | Ready |
|---|---:|---|---|---|---:|---:|
| seed 0, W = 100 | 10 | 45 to 198 | 1 to 3 | 0 | 0 | 0 |
| seed 1, W = 100 | 10 | 48 to 225 | 6 to 7 | 0 | 0 | 0 |
| seed 2, W = 100 | 10 | 41 to 231 | 10 to 13 | 0 | 0 | 0 |
| seed 0, W = 200 | 10 | 62 to 198 | 7 to 17 | 0 to 2 | 4 | 0 |

All four part pairs on a close were refused because one output was born on the other (not separate parts). No actual
close in the windows touched two live outputs.

**Per-write chance against the A461 weighting.** A454 gives every offer equal weight, so one ready close would be drawn
with chance about 1/M per draw, M about 0.9 times the width (about 1e-3 at a thousand names), against about 1e-6 for a
ready write under the A461 weighting at 9/10: per write, a thousandfold more. Presence differs the other way (0 of 4
readings here, 4 of 5 under A461), but the windows cannot rank the laws by draws: a zero at 40 checkpoints still allows
about 0.075 ready closes present on average, about 0.25 drawn per history (the advisor's estimate, by hand), against 0.0005
to 0.0096 drawn under A461.

## What this does not show

- Four readings of three histories, widths to 1,150, bases of 100 and 200. No proof that A454 can never offer a ready close,
  and a by-hand construction suggests it can (the advisor's eight births: a fresh centre between two selvage originals, two
  closes bringing their neighbours beside it, two fresh names on it, a close at each neighbour making the two parts, and
  the close at the centre joining them).
- The four part pairs that reached the test stopped at the separation check, a name proxy, not a logical test.
- Depth one is rare per close; on closes with three newer names the reader's rate (2 of 810) is close to its rate under
  A461 (9 of 1,049 at W = 47), so the difference is in the menu: A454 closes rarely name originals.
- The reader reads one-step forcing; its rare credits under A454 may partly be the reader (closes on three newer names are
  almost never credited). Parts are only its credited closings.
- No A454 history with a known depth-two join exists to serve as a positive control; the test's control is READY-DEPTH-TWO's.

## Predictions

| # | Outcome |
|---|---|
| Q1 | Holds: no ready close at any of the 40 checkpoints |
| Q2 | Holds: at most two closes per checkpoint carry two live outputs |
| Q3 | Holds: no actual close was ready (none touched two live outputs) |
