# One-sided knots keep wiring the law forgets, and their growth never uses it

**Question.** Under the eight-name law, growth reads only the missing table, and the table forgets which knots the history
joined ([JUNCTION-ORDER](../JUNCTION-ORDER-20261217-001/decision.md)). Is there another rule of the same shape (one rule on
eight places, fixed by its set W of allowed counts of ones) whose table keeps that wiring, so that a law built on it could
read what its history made? The advisor picked this as the best chance of a flagship result for G1
([answer](advisor_flagship_answer.md)); John asked for it to run here.

**Method** ([design and predictions, frozen first](preregistration.md)). A rule W is a *knot rule* when it passes K1-K3
on its eight places: not everything is allowed, and every pair of neighbouring counts {k, k+1} meets W, so forgetting any
one place leaves the rest free. Because W only counts, the table of a state depends on each knot's number of living names
and on D, the set of vectors of on-link counts per knot over all settings of the spent names ([`bench/scan.py`](bench/scan.py)).
The test bed is every wiring the law itself makes through four payments (227 states with the bench's draws and their
prefixes). For each of the 510 rules the scan asked whether a legal pair exists and the table stays nonempty along each
history, and whether W gives different tables to wirings whose tables under the law's own rule W0 = {0, 1, 3, 5, 7, 8}
agree.

## Results (computed; refereed)

- **The engine is the law's.** With W0 the scan reproduces the law's tables and legal pairs in every state through three
  payments and the eight draws ([`bench/check_w0.py`](bench/check_w0.py)); the referee checked 242 tables and menus at word
  level across ten rules.
- **The advisor's predictions 1 to 5 held** ([`bench/preds.log`](bench/preds.log)): 88 knot rules, 85 with a legal pair at
  the seed, 48 whose table stays nonempty after one payment (exactly those whose missing counts include two that differ by
  two); D separates draws 3 and 4 as predicted (which draw contains (2,0,2,0) depends on the labels); {1}, {2} and {4}
  give the two draws different tables, while the odd rule, the even rule and W0 give them the same.
- **Through 24 names, no knot rule keeps anything W0 forgets** ([`bench/main_scan.jsonl`](bench/main_scan.jsonl),
  [`bench/scan_summary.log`](bench/scan_summary.log)), by the study's test (equal up to a renaming of knots) and by the
  referee's stronger tests (name for name, and under every renaming that fixes W0's table). Of the 422 rules that are not
  knots, 387 of the 412 that grow do separate.
- **From 28 names, six knot rules do (the referee's finding; a Block on this study's interim no-go).** Compared name for
  name, as the law reads tables, the parity rules with an exception at one end only, {0,1,3,5,7}, {1,3,5,7,8}, {0,2,4,6,7},
  {0,2,4,6,7,8}, {1,2,4,6,8} and {0,1,2,4,6,8}, give different tables to 10 groups of histories W0 merges. Example: A pays
  (1,2), (3,4), (5,6), (7,9), (8,15) and B pays (1,2), (3,4), (5,6), (7,15), (8,9); in A knot 4 joined knot 1 and knot 5
  joined knot 2, in B the other way round. The law's engine returns the same state for both; under {0,1,3,5,7} the tables
  differ at 648 of 12,348 count vectors. All six grow on every history through five payments, as W0 does.
- **It reaches legality at 32 names.** After two names of knot 1 are paid in both histories, under {0,2,4,6,7} and
  {1,2,4,6,8} the linked pair (knot 1, knot 4) is legal and the unlinked pair (knot 1, knot 5) is not, although exchanging
  knots 4 and 5 leaves W0's table unchanged. So the preregistration's condition for growing a rule is met.
- **Why** (the referee's exact check at one count vector, an intuition beyond it). The parity part of a rule forgets the
  wiring; only a knot whose count is pinned (no living names, or all of them off or on) can show it, through the rule's
  constant exceptions. W0 has both constants, and reversing every letter exchanges them, so the two wirings are covered one
  by each and their union forgets which occurred. A rule with one constant keeps it.
- **Within one block nothing is kept, as far as tested.** Among wirings with the same labelled blocks, the referee
  compared thousands of random pairs name for name and no knot rule separated one. On the law's wirings through 28 names
  ([`bench/mixed.py`](bench/mixed.py), [`bench/mixed5.jsonl`](bench/mixed5.jsonl)) and in a seeded sample at 32 names
  (31 of 40 sampled groups run before the time limit, [`bench/mixed6_summary.log`](bench/mixed6_summary.log)), no rule whose missing counts have both parities showed a difference in the
  invariants compared (missing-word counts and per-knot profiles); equal invariants do not prove equal tables. The advisor's theorem covers the 46 knot rules whose missing words share one parity at every size.
- **Linked against unlinked pairs (test iv).** Through 24 names, the legality differences seen come from block membership,
  which W0's table also keeps; at 32 names that reading fails, as above.

## Growing the one-sided rules (the frozen growth branch)

Design and predictions frozen first ([preregistration](preregistration.md), section "The growth branch"; the advisor's).
The law's engine with the rule as a parameter ([`bench/words_w.py`](bench/words_w.py)) reproduces words.py exactly under
W0, gives the referee's two histories one state under W0 and two under each one-sided rule, and agrees with the count-vector
engine on the number of missing words ([`bench/step0.log`](bench/step0.log)). Each rule grew from its own eight-name seed
under the law's draw, 16 tapes to 100 payments ([`bench/grow.py`](bench/grow.py), [`bench/grow/`](bench/grow),
[`bench/grow_summary.log`](bench/grow_summary.log)):

| Rule | Largest block's share of knots at 100 payments (mean, range) | Share of payments on linked knots | Names with no partner |
| --- | --- | --- | --- |
| W0 = {0,1,3,5,7,8} (the law) | 0.78 (0.42 to 0.95) | 0.128 | 0 |
| {0,1,3,5,7} and its complement {1,3,5,7,8} | 0.997 (0.99 to 1.00) | 0.102 | 1.8% |
| {0,2,4,6,7} and {0,2,4,6,7,8} | 0.960 (0.69 to 1.00) | 0.106 | 9.7% |
| Control: W0 with the menu ignored | completes 5 to 20 payments; the next payment empties the table | | |

- No menu emptied before 100 payments (prediction 4). Every spent knot was a cut knot in every state reached (prediction 2),
  but in substance this was tested on W0 alone: the one-sided rules made a spent knot in only 2 of their 32 tapes, and
  {0,2,4,6,7} in none.
  Complement partners grew identically, and so, unexpectedly, did {0,2,4,6,7} and {0,2,4,6,7,8} (prediction 1, more
  than predicted). Names with no partner are a larger share under the one-sided rules (prediction 5).
- Prediction 3 (a menu rule read off the block tree explains 90% of illegal pairs) was not run; it moves to the next study.
- **The stop test failed** (prediction 6): the one-sided rules beat W0 on the largest block in 16 of 16 tapes but on the
  share of linked payments in only 6 of 16, against the 13 of 16 needed in both. So the direction closes, scoped: no knot
  rule reads inside a block, and the one-sided rules read the block tree at spent knots.
- **What does change, and why it is worth little (the advisor's reading, checked against the tapes,
  [`bench/grow_checks.log`](bench/grow_checks.log)).** Every rule makes the same number of independent cycles, one per
  payment; under a one-sided rule they are joined in one block (99.7% of knots against the law's 78%). That is what a draw
  that reads nothing would make: at 100 payments every pair of names with a partner is legal in 14 of 16 tapes of
  {0,1,3,5,7} and 10 of 16 of {0,2,4,6,7}, against 39 to 64% of pairs under W0. The rules keep more than W0 only at spent
  knots, and their own growth almost never makes one (none at 100 payments in 30 of their 32 tapes). The law itself pays
  within one link more often: 17.4 payments in 100 within one knot (11 to 25) against 4.7 and 5.6, and 30% within one knot
  or between linked knots against 15 to 16%.

## Referees

- [First referee](referee-R1/report.md) (the scan): computed claims upheld; the interim no-go overturned (a Block, logged
  in `docs/CORRECTIONS.md`): six one-sided knot rules keep, name for name, wiring W0 merges from 28 names, reaching
  legality at 32. Folded in above.
- [Second referee](referee-R2/report.md) (the growth branch): upheld exactly, all 8,184 records reproduced with its own
  engine; the engine change is exact for every knot rule (each row comes from {00, 11} or {01, 10}), so the menu equals
  "the next table is nonempty" for all 48 knot rules that grow; the 48 fall into 33 classes that grow identically, and
  {0,2,4,6,7} matches {0,2,4,6,7,8} because the count 8 is never needed. A draw that ignores every table makes the same
  one block (0.997 over 200 tapes); the law's menu is what keeps blocks apart. Narrowings folded in: prediction 2 is
  vacuous for {0,2,4,6,7}, prediction 3 was not run, and on fresh tapes {0,2,4,6,7} beats W0 on the largest block in only
  5 of 8.

## What it means

The law's own rule forgets which knot joined which at some knots whose count is pinned (at a knot with all eight names
spent, exactly when two of its blocks hold an odd number of its places, by the advisor's reading of BEYOND-EIGHT's local
table; seven of the referee's eight random separations involve no spent knot, so this is one mechanism, not the only one),
because its two constant exceptions are exchanged by reversing every letter. Dropping one exception keeps that wiring, and growth
under a one-sided rule can read it: a linked pair of knots can be legal where the exchanged unlinked pair is not. But grown
from their own seed, these rules almost never make the spent knots where they keep more, and they end with nearly every
pair legal, so in their own growth they read less than the law does. What no knot rule keeps is the order inside one
block (the ring of JUNCTION-ORDER). As the advisor puts it: an obstruction, not a flagship; a law built on one counting
rule reads at most the tree of blocks its history makes (proved for the 46 knot rules whose missing words share one
parity, scanned for the rest).

## Scaffolds

- The test bed is the law's own wirings; a different rule would grow different histories (A685).
- Test (iii) compared tables up to a renaming chosen for each rule separately; it hid the one-sided rules' difference, which
  only a comparison name for name shows (A686).
- Legality is the law's menu generalised unchanged (two missing words differ exactly at the pair).
