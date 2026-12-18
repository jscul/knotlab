# Design and predictions, frozen before any run (2026-12-18T02:31:30Z)

Source: direction 1 of the advisor's answer at the close of KEEP-LINKS-20261218-001 ([answer](advisor_source_answer.md);
Opus 5.5 at max effort standing in for Fable 5.2, as John asked), started on the coordinator's go-ahead under John's standing
rules. Nothing below has been run.

## The question

Under the eight-name law a pair of living names is legal exactly when paying it leaves a nonempty missing table (the law's
own assertion in words.py). BEYOND-EIGHT's first section describes the table by local tables on the block-and-rule tree,
which depend only on each knot's living names and the parity of its links in each of its blocks; so legality is a function
of that labelled tree. The question is whether it has the closed form the advisor predicted.

## Rules compared, for every candidate pair (a pair of knots with living names; one representative name each)

1. **The law**: words.py (`pay` nonempty).
2. **The local-table solver**: BEYOND-EIGHT's local tables on the state after the payment, solved exactly on the tree.
3. **The advisor's rule**: after the payment, no knot with exactly one living name lies in a single block; every knot with
   no living names lies in at least three blocks, or in exactly two that each hold an even number of its places; and no two
   knots with no living names form a block of two between them while each has exactly one other block.
4. **A generalisation of mine**: as 3, with the last clause replaced by "no block all of whose incidences are forced", where
   a knot with no living names in exactly two even blocks forces its two incidence bits to one.

## States

Every state of the law's histories through five payments (one per choice of issuing rules, all prefixes), every candidate
pair at each; and every state along 16 law runs to 100 payments (the KEEP-LINKS growth tapes, seeds 1 to 16, regrown),
every candidate pair at each.

## Predictions

P1. Rules 1 and 2 agree on every pair (BEYOND-EIGHT's first section; any mismatch is a bug or a Block on it).
P2. Rule 3 agrees with rule 1 on every pair through five payments (advisor's odds about 0.5 that the rule is exact).
P3. Rule 4 agrees with rule 1 wherever rule 3 does, and on every pair along the 16 runs (my guess, 0.6).
P4. Where rule 3 fails, the first mismatch names a missing datum: a forced chain longer than two, or a block whose forced
    incidences decide it.

## Stop

Exact on every pair: write the proof of the closed form (rule 3 or 4) from BEYOND-EIGHT's local tables. First mismatch of
the best closed form: name the missing datum and stop. Step balls at 2,000 payments (the advisor's second step) only after
the menu question is settled, timed first.

## Deviation recorded before the main runs (2026-12-18T02:54:05Z)

A pilot on one run timed out: every candidate pair at every state of a 100-payment run is too many. Along the 16 runs, each
state's candidate pairs are cut to a seeded sample of 40 (seed 1000 + run seed); the five-payment census keeps every pair.
The pairs not sampled are not run, not counted as agreements.

## After the stop: a refined rule, frozen before its run (2026-12-18T03:08:30Z)

The stop fired: the advisor's rule and my generalisation both fail on 118 of 118,839 pairs (every failure on the 16 runs;
none in the five-payment census), always calling an illegal pair legal. The missing datum, named from the first failures
(bench/diagnose.py): **forced bits from knots with three places**. A knot's local table has a forced incidence bit exactly
when it has at most three places (living names plus blocks): two living names in one block force that bit to one; one living
name in two blocks (one odd, one even) forces the even block's bit to one; no living names in three blocks, two of them odd,
force the even block's bit to one; no living names in two even blocks force both to one. Blocks then pass the forcing on: a
block whose incidences are all forced but one forces the last to the parity the block needs. This part is exploratory (named
after seeing the failures):

R5. **Propagation rule**: a pair is legal exactly when, after it, no knot's local table is empty and unit propagation of the
    forced bits through blocks and knots reaches no contradiction. Prediction (mine, 0.7): exact on every pair of the census
    and the 16 runs. If exact, the law's menu is "no knot too small, and no contradiction among the forced bits": a linear-time
    reading of the labelled block tree.
