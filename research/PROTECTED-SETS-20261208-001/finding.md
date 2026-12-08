# The walk law keeps large protected sets that law A does not, under both walks tried

**At old-third chance 1/2 every walk-law history (stopping chance 1/2) and 6 of 16 under the longer walk (stopping chance
1/5) hold a protected set of eight or more names at name 500 (a set of names tied to the rest through the two names of
one held pair), against none of 16 law-A histories at 1/2 and none of 16 at 3/10, a law-A arm writing about as many knots
a name as the walk law (added after the registered arms were read).** Old writes sit inside the five largest sets of a
history in 65 of 160 rows under the short walk and 21 of 160 under the long walk, against 1 of 460 under law A. The
median protected set is one name under every arm; the difference is in the large sets, and it grows with size: against
the count density alone would give (the advisor's yardstick, below), the short walk's excess is none for one name, about
1.2 times for two or three, 1.9 for four to seven and about 8 for eight or more. The cause is not separated: besides the
walk's thirds being a few steps from the pair, the walk asks names in proportion to their partners and turns far fewer of
its old offers into writes. At 9/10 both laws keep only small sets, the walk more of them (113 against 60.5). Computed, no
reader; referee pending. [Contract](contract.md) · [Counts](analysis.json)

## What was counted

A *protected set* is a set C of names, not the largest part, cut off from the rest by the two names of one held pair:
every knot touching C has its other names in C or in that pair, the shape the walk-law theorem attaches at a fresh pair.
Each distinct C counts once, with its size and its old writes inside (`fringe.py`). Read at the births of names 250 and
500. Nested sets count separately.

## Results (computed)

At name 500 (medians over histories; the largest set's range in brackets):

| Arm | Histories | Knots a name | Protected sets | Sets of 2–3 | Largest | Histories with a set of 8+ | Largest-five rows with an old write inside |
|---|---:|---:|---:|---:|---|---:|---:|
| Walk, b = 1/2, s = 1/2 | 16 | 1.29 | 296.5 | 72.5 | 13 (8–34) | 16 | 65 / 160 |
| Walk, b = 1/2, s = 1/5 (seeds 0–14, 16; 15 stalled) | 16 | 1.41 | 265.5 | 52 | 6.5 (4–13) | 6 | 21 / 160 |
| Law A, b = 1/2 | 16 | 1.71 | 187 | 20.5 | 3 (3–6) | 0 | 0 / 160 |
| Law A, b = 3/10 (density control, added) | 16 | 1.33 | 268 | 54.5 | 6 (5–7) | 0 | 1 / 160 |
| Walk, b = 9/10, s = 1/2 | 16 | 2.46 | 113 | 9 | 3 (2–4) | 0 | 12 / 160 |
| Law A, b = 9/10 | 14 | 2.66 | 60.5 | 1 | 2 (1–3) | 0 | 0 / 140 |

The rows of the last column are the five largest sets of each history at names 250 and 500.

**A yardstick from density (the advisor's, by hand).** If every old write touching a set ends it, a stage with ρ old writes
a name has about n·q·r^(m−1)·(m−1)!/((q+1)⋯(q+m)) sets of m names, q = 1/(1+ρ), r = q²; at b = 0 (fresh births only) the
sets are exactly the fringe of a random recursive tree, n/(m(m+1)) of m names. At name 500, expected against seen:

| Sets of | 1 | 2–3 | 4–7 | 8+ |
|---|---|---|---|---|
| Law A 3/10 | 213 → 207.5 | 57 → 54.5 | 7.5 → 5.5 | 0.28 → 0 |
| Law A 1/2 | 183 → 167 | 29 → 20.5 | 1.3 → 0 | 0.01 → 0 |
| Walk s = 1/2 | 216 → 207 | 61 → 72.5 | 9.0 → 17.5 | 0.41 → 3.5 |
| Walk s = 1/5 | 205 → 204 | 48 → 52 | 4.9 → 8 | 0.11 → 0 |

Law A sits within a third of the yardstick; the short walk exceeds it more the larger the set (it fails at 9/10, where the
gate refuses most old offers).

| # | Prediction | Outcome |
|---|---|---|
| P1 | Median at least 3 large sets with two old writes per walk history at 1/2, and such sets in at most 4 law-A histories (the advisor's, 0.7) | Fails: median 1; law-A half holds (0 of 16) |
| P2 | Walk's median largest at least twice law A's at 1/2 (0.85) | Holds: 13 against 3 |
| P3 | At 9/10 both medians at most 4 (0.6) | Holds: 3 and 2 |
| P4 | The long walk between law A and the short walk (0.6) | Holds: 6.5 |

By the contract's rule the walk's larger sets hold under both walks against law A at 1/2, so at equal chance they are about
the walk law, not one walk; against the density control the large sets (eight or more names) separate under both walks too.

## What this does not show

- **Cause.** The density control is one post hoc arm; the walk also draws thirds in proportion to partners and turns about
  0.30 of its old offers into writes against 0.72–0.78 for law A. Which of these keeps the large sets is not separated
  (the advisor's design: law A at its own old writes a name, and an arm drawing the third by partners whatever the pair).
- **Joins.** A protected set is the shape the theorem needs, not a join; none was graded for one.
- **Persistence.** Sets were read at two names; some persist (seed 7's sets on (19,31), (19,38), (19,54) grow from 19,
  12 and 7 names at 250 to 34, 20 and 15 at 500), some do not; not counted.
- **Other cuts.** Sets cut off by two names sharing no knot, or by three names, are not counted.
