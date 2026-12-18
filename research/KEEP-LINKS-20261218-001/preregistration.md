# Design and predictions, frozen before any run (2026-12-18T00:10:49Z)

Source: the advisor's answer to John's flagship question ([answer](advisor_flagship_answer.md), section 2; Opus 5.5 at
max effort standing in for Fable 5.2, as John asked). John chose to run it in this thread (2026-12-18). Nothing has been
run.

## Rules and definitions

- **A rule** is a set W of allowed counts of ones on eight places, W not empty and not all of 0..8 (510 rules). It is a
  **knot rule** when it passes K1-K3 on its eight places: W is not everything, and every pair {k, k+1} (k = 0..7) meets W, so
  forgetting one place leaves the rest free. The law's own rule is W0 = {0, 1, 3, 5, 7, 8}.
- **A state** under W: the rule multigraph a history makes (one knot per payment and the seed, one link per spent name),
  each knot with its living names. A living word is allowed exactly when some setting of the spent names puts every knot's
  count of ones in W; the missing table is the rest. Since W only counts, the table depends on each knot's number of living
  names and on D, the set of vectors of on-link counts per knot over all settings of the spent names (advisor's reduction).
- **Legal pair** (the law's menu, generalised unchanged): two living names x, y are a legal pair when two missing words
  differ exactly at x and y. **Chance** of a named pair: (1/a + 1/b)/n, with a and b the numbers of legal partners of x and
  y and n the number of names with a partner (the law's `step` in words.py). Paying a legal pair adds a knot with rule W on the two
  spent names and six fresh names.
- **Multigraphs**: the histories the law makes from the seed through four payments (24 names), one per choice of issuing
  rules (203 histories with the seed), and the bench's eight free draws at 20 names. These are the law's own wirings,
  used as a test bed for every W; whether a history is legal under W is checked as (ii).
- **Different tables for different wirings** (iii): two histories with the same number of living names per knot whose
  tables under W are not equal under any renaming that maps the names of one knot to the names of one knot (a scaffold:
  renamings across knots are not tried; a difference in the number of missing words decides every renaming).

## Predictions (the advisor's, unchanged)

1. There are 88 knot rules. Of these, 85 have a legal pair at the seed.
2. After one payment the table is nonempty exactly when the missing counts include two that differ by two. That holds for
   48 of the 88.
3. The law's rule W0, computed from D, gives the same tables as words.py in the seven 20-name block-of-four states.
4. D differs between draws 3 and 4: draw 4, relabelled (links 01 01 02 02 13 23), always has d0 + d3 = d1 + d2; draw 3
   (01 01 02 03 12 23) contains (1,0,0,1); only draw 4 contains (2,0,2,0).
5. The non-knot rules {1}, {2} and {4} separate the two draws; rule {1} sees each linked pair of knots (draw 3 has five,
   draw 4 four). The odd rule, the even rule and W0 do not separate them.
6. A guess: no knot rule that passes (ii) separates them ("growth selects parity, and parity forgets wiring").

## Stop rule

If no knot rule keeps (ii) through three payments together with (iii), park the direction for symmetric knots and write the
no-go. If one has (ii) to (iv), grow it. Report knot rules separately from the rest.

## The growth branch, frozen before any growth run (2026-12-18T01:28:52Z)

The referee found six one-sided knot rules that keep wiring W0 forgets, reaching legality at 32 names, which meets this
preregistration's condition "if one has (ii) to (iv), grow it". Design and predictions are the advisor's
([answer](advisor_grow_answer.md), section B; Opus 5.5 at max effort standing in), adopted unchanged:

- **Rules.** {0,1,3,5,7}, {0,2,4,6,7} and {0,2,4,6,7,8} (complement partners grow identically), with W0 and a control on the
  same random tapes. Control: W0 with every pair of living names legal (the law's tables, the draw blind to them).
- **Engine.** The law's words.py with the rule as a parameter: the seed's missing counts are those outside W; a payment
  keeps a row when the count is in W; the assertion that the first and last rows are empty is dropped.
- **Seed and draw.** One knot of eight living names under the rule; the named chance (1/a + 1/b)/n, that is, a name drawn
  uniformly among those with a legal partner, then a partner uniformly among its legal partners.
- **Run.** 16 tapes per rule (seeds 1 to 16) to 100 payments, or the largest size that keeps the whole run under an hour,
  timed on one history first.
- **Measured per payment.** Legal knot pairs, n, the pair drawn, payer distance in the rule multigraph (0 same knot, 1
  linked), blocks, cut knots, spent knots (all eight names spent) and their block counts, names with no partner.
- **Stop.** Go on to larger sizes and step balls only if some one-sided rule beats W0 on at least 13 of 16 matched tapes in
  both the largest block's share of knots and the share of payments on linked pairs; otherwise close the direction, scoped:
  no knot rule reads inside a block, and the one-sided rules read the block tree at spent knots.

Predictions (the advisor's odds in brackets):
1. The engines agree, no assertion fires, and complement partners give identical menus (0.95).
2. Every spent knot is a cut knot in every state reached (0.8 for {0,2,4,6,7}; proved by hand for the others).
3. The minimum-block rule (a spent knot must keep at least two blocks under {0,1,3,5,7}, three under {0,2,4,6,7,8} and
   {0,2,4,6,7}, three or two even ones under W0) plus one extra condition explain at least 90% of illegal pairs (0.6).
4. No menu empties before 100 payments (0.8).
5. Names with no partner are a larger share under {0,1,3,5,7} and {0,2,4,6,7,8} than under W0 (0.6).
6. No one-sided rule passes the stop test (0.85).
