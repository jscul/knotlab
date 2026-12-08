# Does the walk law keep more protected sets than law A? Contract

Epic `PROTECTED-SETS-20261208-001` (`SELF-LAYER-LAW-20261208-001#1`; goals G18, G17), 2026-12-08. Written after a pilot
on five histories (walk law at b = 1/2 seeds 0 and 1, law A at b = 1/2 seeds 0 and 1, walk law at 9/10 seed 1; largest
protected set 8–20 under the walk at 1/2, 3–4 under law A, 3 under the walk at 9/10) and before the rest was read. No
reader is used. The canonical K1–K3 test is unchanged.

## The question

The walk-law theorem attaches a pattern at a fresh pair and protects it: every knot touching it stays inside it and its
pair. Under law A a needed old third costs about 1/n (and a protected attempt wins its race with chance at most
3b/((1−b)n), the advisor's hand bound). Does the walk law keep more such protected sets at finite size?

## The count (`fringe.py`)

A *protected set* of a stage is a set C of names, not the largest part, that is a part of what remains when the two names
of one held pair are removed: every knot touching C has its other names in C or in that pair. Each distinct C counts
once, with its size and its old writes within (knots inside C and the pair, touching C, written with no new name). Read at
the birth of name 250 and of name 500.

## Histories

| Arm | Histories |
| --- | --- |
| Walk law, b = 1/2, s = 1/2 | the 16 of SELF-LAYER-LAW's run (seeds 0–15) |
| Walk law, b = 9/10, s = 1/2 | the 16 growing histories of that run |
| Law A, b = 1/2 | ONE-LAW-CHANCE's 16 (seeds 0–15) |
| Law A, b = 9/10 | ONE-LAW-CHANCE's stored seeds 17–34 that reach name 500 |
| Walk law, b = 1/2, s = 1/5 (the second choice of walk) | seeds 0–15 grown here (`grow_long.py`), 900 births |

Knots per name differ between the laws at matched names (the pilot: 322 against 405 knots at name 250 at b = 1/2); they are
reported beside every count.

## Predictions

| # | Prediction | Credence | Fails when |
| --- | --- | --- | --- |
| P1 | At b = 1/2 and name 500, sets of eight or more names with two or more old writes within: median at least 3 per walk history, and present in at most 4 of the 16 law-A histories (the advisor's) | 0.7 | either half fails |
| P2 | At b = 1/2 and name 500, the median largest protected set under the walk law (s = 1/2) is at least twice law A's | 0.85 | less |
| P3 | At b = 9/10 and name 500, the median largest protected set is at most 4 under both laws | 0.6 | above 4 under either |
| P4 | At b = 1/2 and name 500, the median largest protected set under s = 1/5 lies between law A's and s = 1/2's, inclusive | 0.6 | outside |

**Claim rule.** "The walk law keeps larger protected sets than law A" is stated about the model only if P2's direction
(walk median larger than law A's) holds under both s = 1/2 and s = 1/5; if it holds for one walk only, it is stated about
that choice of walk (the scaffold A477).

## Scaffolds

The walk and its stopping chance (A477; swapped 1/2 against 1/5), the chance b (swapped 1/2 against 9/10), the reading at
names 250 and 500, the definition of a protected set by one held pair (sets cut off by two names that share no knot are
not counted).
