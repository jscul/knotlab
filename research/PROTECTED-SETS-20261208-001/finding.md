# At old-third chance 1/2 the walk law keeps large protected sets that law A does not

**At old-third chance 1/2 and about 1.3 knots a name, every walk-law history (stopping chance 1/2) holds a protected set
of eight or more names at name 500 (one part cut off from the rest through the two names of one held pair), against none
of 16 law-A histories at 1/2 and none of 16 at 3/10, a law-A arm writing about as many knots a name (added after the
registered arms were read).** The longer walk (stopping chance 1/5) separates from law A at 1/2 clearly (6 of 16 against
0) but from the density control only in the tail of parts, a comparison chosen after reading (6 against 0, one-sided
p = 0.009), not on the median largest set (6.5 against 6) and not on unions of parts (9 against 4, p ≈ 0.07). The scope
matters: law A at old-third chance 0.1 (1.09 knots a name) keeps sets of eight or more names on 32 of 32 histories (the
referee). The median protected set is one name under every arm; the difference is in the tail and grows with size. Its
cause is not separated: the walk's thirds lie a few steps from the pair, but the walk also asks names in proportion to
their partners and writes fewer old knots per draw. Computed, no reader; refereed, confirmed with fixes
([report](referee-R1/report.md)). [Contract](contract.md) · [Counts](analysis.json)

## What was counted

A *protected set* here is one part of what remains when the two names of one held pair are removed, except the largest
part: every knot touching it has its other names in it or in that pair, the shape the walk-law theorem attaches at a fresh
pair. Each part is cut off by exactly one held pair, the birth pair of its oldest name (the referee: sets cut off by two
names sharing no knot do not occur, since every knot brings at most one new name on a held pair). Each part counts once,
with its size and its old writes inside (`fringe.py`). Read at the births of names 250 and 500. Nested parts count
separately (seed 7's three largest parts on name 19 at name 500, of 34, 20 and 15 names, are one nested chain).

## Results (computed)

At name 500 (medians over histories, means in brackets for sets of eight or more; the largest set's range):

| Arm | Histories | Knots a name | Protected sets | Sets of 2–3 | Sets of 8+ (mean) | Largest | Histories with an 8+ set (parts; unions) |
|---|---:|---:|---:|---:|---:|---|---|
| Walk, b = 1/2, s = 1/2 | 16 | 1.29 | 296.5 | 72.5 | 3.5 (3.44) | 13 (8–34) | 16; 16 |
| Walk, b = 1/2, s = 1/5 (seeds 0–14, 16; 15 stalled) | 16 | 1.41 | 265.5 | 52 | 0 (0.62) | 6.5 (4–13) | 6; 9 |
| Law A, b = 1/2 | 16 | 1.71 | 187 | 20.5 | 0 (0) | 3 (3–6) | 0; 0 |
| Law A, b = 3/10 (density control, added) | 16 | 1.33 | 268 | 54.5 | 0 (0) | 6 (5–7) | 0; 4 |
| Walk, b = 9/10, s = 1/2 | 16 | 2.46 | 113 | 9 | 0 | 3 (2–4) | 0; — |
| Law A, b = 9/10 | 14 | 2.66 | 60.5 | 1 | 0 | 2 (1–3) | 0; — |

*Unions* read, for each held pair, all its parts but the largest together (the referee's reading; the theorem also
protects such unions). **Old writes inside, at matched size:** sets of four to seven names holding an old write at name
500: 51 of 296 (walk), 6 of 125 (long walk), 0 of 102 (law A at 3/10), 0 of 10 (law A at 1/2); among the five largest sets
of each history at both reads, 65 and 21 of 160 rows under the walks, against 0 of 160 under law A at 1/2 and 1 of 160
under the control.

**A yardstick from density (the advisor's, for law A's uniform third; by hand, checked by the referee).** If every old
write touching a set ends it, a stage with ρ old writes a name has about n·q·r^(m−1)·(m−1)!/((q+1)⋯(q+m)) sets of m
names, q = 1/(1+ρ), r = q²; at b = 0 (fresh births only) the sets are the fringe subtrees of a random recursive tree (the
literature's term), n/(m(m+1)) of m names, which the referee's own b = 0 sampler matches within 2%. At name 500 (expected
→ mean seen):

| Sets of | 1 | 2–3 | 4–7 | 8+ |
|---|---|---|---|---|
| Law A 3/10 | 214 → 205 | 57 → 53 | 7.6 → 6.4 | 0.29 → 0 |
| Law A 1/2 | 184 → 165 | 29 → 22 | 1.4 → 0.6 | 0.01 → 0 |
| Walk s = 1/2 | 218 → 207 | 61 → 72 | 9.2 → 18.5 | 0.42 → 3.44 |
| Walk s = 1/5 | 207 → 206 | 48 → 53 | 4.9 → 7.8 | 0.11 → 0.62 |

Law A sits within a third of the yardstick for sets of one to three names and falls below it in the tail; the walks exceed
it more the larger the set (by a factor of 4 to 8 at eight or more names under the short walk, since the walk's third
lands by partners rather than uniformly). It fails at 9/10, where the gate refuses most old offers.

| # | Prediction | Outcome |
|---|---|---|
| P1 | Median at least 3 large sets with two old writes per walk history at 1/2, and such sets in at most 4 law-A histories (the advisor's, 0.7) | Fails: median 1; law-A half holds (0 of 16) |
| P2 | Walk's median largest at least twice law A's at 1/2 (0.85) | Holds: 13 against 3 |
| P3 | At 9/10 both medians at most 4 (0.6) | Holds: 3 and 2 |
| P4 | The long walk between law A and the short walk (0.6) | Holds: 6.5 |

By the contract's rule (walk medians above law A's at equal b under both walks) the larger sets at b = 1/2 are about the
walk-law class, not one walk.

## What this does not show

- **Cause.** The density control is one post hoc arm. The walk turns about 0.30 of its raw old draws into writes at name
  500 (the long walk 0.42) against 0.71 and 0.78 for law A at 1/2 and 3/10 (the gate admits 0.49 and 0.57 of the walks'
  offers that reach it, against 0.69 and 0.88), and each walk old write adds fewer held pairs. Which difference keeps the
  large sets is not separated.
- **Scope.** At low old-third chance law A keeps large sets too (b = 0.1: 32 of 32 histories); the contrast is at b = 1/2
  and about 1.3 knots a name.
- **Joins.** A protected set is the shape the theorem needs, not a join; none was graded for one.
- **Persistence.** Sets were read at two names only.
- **Deviation.** The long walk's seed 15 stalled and seed 16 replaced it, not stated in the contract.
