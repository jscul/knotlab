# Ways along and ways across: design and frozen predictions

Epic `WAYS-ACROSS-20261203-001` (program topology; goals G1 Space from a law and G2 Dimension three), 3 December 2026.
The owner shared Hinton's puzzle: rods thrown in the air land about 114 times as often within one degree of horizontal
as within one degree of vertical, since in three dimensions there are more ways to lie nearly across an axis than
nearly along it. He asked whether the converse can be pursued: if space comes from knots, the number of independent
directions should show up as a count of ways. The coordinator's go-ahead asks for a count read from steps alone (A97),
measured on structures already built, tested under other readings, with plain scepticism. This file is the design,
frozen before the runs below except where marked as seen.

## The words

Three step words, kept apart (the advisor's point; glossary "Steps apart", "Parent step; holder step"):
- **witnessed steps** between members of a round's roster: one step when some knot meets both (the reach study's);
- **holder steps** between knots of the history: one step when they share a distinction;
- **steps apart** between distinctions: one step when a knot holds both (lesson 4.7).

For a member chosen as the **source**: **the count at exactly k steps** (the literature's sphere), the **near count**
N(e), the members within e steps of the source, and the **far count** F(e), the members at least D − e steps from it,
D being **the source's greatest steps**. "Along" and "across" are kept for Hinton's rods only. No new word is
introduced (the advisor was asked, `docs/ADVISOR_HIVEMIND.md`, this date).

## What is already known, and what this adds

- Hinton's ratio for rods in d directions is F/N ≈ (d − 1)/a^(d − 2) with a the angle in radians; at d = 3 it is
  cot(a/2), 114.6 at one degree. This is elementary geometry of the round sphere.
- The guide's own meaning of dimension is how a ball grows (lesson 4.6). The widening rosters are proved to be the
  ordered m-term sums of s = t − 1 with unit moves as witnessed steps, plus one extra member on each pure sum
  (`WIDENING-ROSTERS-20261125-001`); the count within r steps of an extra member is proved there
  (`proofs/WIDENING-ROSTERS-20261125-001A/.../proof.md`, "From an offshoot ...").
- So on the rosters, Hinton's count is arithmetic on a proved formula. What this study adds is the reading: which
  part of Hinton's count transfers to steps (its exponent) and which does not (its constant and its unit), whether it
  depends on the source, the step, the law and the weighting, and what the recorded towers give.

## Part A: the rosters

Starts: the four rows of the roster probe (census 19, 164, 172, 214, 1350, 2086, 2216, 2772, 3075 with m = 3; 177,
218, 3195, 3288 with m = 4; the denser rows 178, 179, 219, 1382, 2218, 2231, 2694, 3077 and 1964, 2236), and the five
mutually sharing knots of six places (m = 5). Laws: the ordinary count L0, retiring with no cap L9, the cap of four
with retiring L11, the cap of three with retiring L6, and the cap of three with waiting L1 (the control). Rounds 10,
20, 40, 66 (m = 3); 8, 14, 20, 26 (m = 4); 10, 20 (rows 3 and 4); 6, 9, 12 (m = 5). Engine: the reach study's
`kwr.Grown`, unchanged.

Sources: each extra member (the members with a single member within one step), each pure sum (the extra's one
neighbour), and the most balanced member (the graph centre of the part, ties to the least name).

Readings: witnessed steps in the part; holder steps in the whole history between the source knot and each member.

**Predictions (frozen).**
- **P1 (the round is the holder steps from the start; by argument from the engine, then checked).** Under L0, L9 and
  L11, every knot's holder steps from the set of start knots equal the round it was born, on every start read. The
  advisor's argument: a stall returns before any birth (`lr_core.py` 373–375), every member that is not short spends
  every usable distinction (394–397), and fresh distinctions go only to the round's births (418–427), so every holder
  step made after the start joins a knot of round r to one of round r + 1. This is a property of the growth, not a
  finding about space; it makes the round-t roster exactly the history's knots t holder steps from the start.
  **Control that can fail:** under L1 on census 177, P_0 waits and makes three offshoots in round 3 (WIDENING-ROSTERS'
  proof, the table of treatments), so some knot born in round t lies fewer than t holder steps from the start.
- **P2 (exact counts from an extra member; arithmetic on the proved formula).** With s = t − 1, for 1 ≤ e ≤ s + 1:
  N(e) = 1 + C(e + m − 2, m − 1), and F(e) = C(s + m − 1, m − 1) − C(s − e + m − 1, m − 1) + m − 1 (D = s + 2). Every
  extra member of every start of rows 1 and 2 and of the five-knot start, at every round read under L0, L9 and L11,
  matches exactly.
- **P3 (what transfers).** At a fixed share a = e/s the ratio F/N tends to (m − 1)/a^(m − 2) as s grows. Its
  exponent m − 2 is the roster's ball degree m − 1 less one, and the constant m − 1 is that exponent plus one (the
  cone formula: for a count c k^p at exactly k steps, F/N → (p + 1)/a^p), so the constant says nothing the exponent
  does not. **The constant does not transfer from the rods:** a step count has no radians, only shares of the
  source's greatest steps, and in those shares the round sphere gives (d − 1)(2/π)^(d − 2), 4/π ≈ 1.27 at d = 3,
  where the rosters give 2. At one ninetieth of the greatest steps (Hinton's one degree) the m = 3 roster gives about
  180 where rods give 114.6. Frozen: the exact ratio at every (s, e) read, and the limit form.
- **P4 (the source decides the asymmetry).** From a pure sum the counts are P2's less the source's own extra, with the
  same exponent. From the most balanced member the far count is the m corners' near counts, so F/N stays bounded and
  tends to m/C(2m − 2, m − 1) (1/2 at m = 3, 1/5 at m = 4): seen from inside, there are fewer ways far than near.
  Hinton's asymmetry is a reading from a corner (a chain's newest offshoot), not of the roster as a whole.
- **P5 (the step).** Holder steps in the history between a source and a member are twice the witnessed steps, except
  that two extra members are one less (`RULER-GROWN-20261128-001/README.md` 70–71), so the exponent is unchanged.
- **P6 (the law).** L9 and L11 give the same counts as L0 on rows 1 and 2. L6 keeps row 1 and splits row 2 into four
  or five parts whose counts are 2r + 1 (WIDENING-ROSTERS): in each such part, from a member with one member within a
  step, N(e) = F(e) = e + 1, so F/N = 1, the rods' value for two directions ((d − 1)/a^0 = 1).
- **P7 (the denser rows; by hand from the dense-roster description, not proved).** From an extra member, the count
  at exactly k steps grows as a multiple of k, so F/N ~ 2/a: the same exponent as row 1 (three unbounded entries).

## Part B: a second count

Closed rows from a source: P(k), the share of rows of k witnessed steps from the source that end at the source,
under two weightings, frozen: **the step-by-step weighting** (each step to one of the member's neighbours, each
equally; the literature's simple random walk) and **every row once** (each row of k steps from the source counted
once). Exponent: D_return = −2 × the slope of log P against log k for even k in [4, R²/4] (at least [4, 16]), with R
the source's steps to the nearest member with fewer neighbours than the most any member has (the rim; for the comb,
the spine's middle, R is taken as the tooth length's half, written in before the run). The ball exponent D_ball is the
slope of log B against log r for r in [2, R].
- **P8.** Under the step-by-step weighting from the most balanced member, D_return lies within 0.15 of the roster's
  ball degree (2 at m = 3 round 66; 3 at m = 4 round 41), as known theory predicts for patches of a lattice (Delmotte
  1999, recalled): on our rosters this second count adds nothing that Part A does not already give.
- **P9.** Under every row once, from a corner, the exponent differs from the balanced member's by more than 0.5: that
  weighting reads the rim, not the directions.
- **P10 (controls with literature values).** A chain of 801 (both 1); a comb with a spine of 101 and teeth of 100 from
  the spine's middle, R = 50 (ball 2, step-by-step return 3/2; Weiss and Havlin 1986); the literature's Sierpinski
  gasket at level 7, which has the size and greatest steps of the record's drawn three-copy nesting
  (`BASES-WITHIN-20261112-001`: 3,282 distinctions, 128 steps; ball log 3/log 2 ≈ 1.585, step-by-step return
  2 log 3/log 5 ≈ 1.365, Rammal and Toulouse 1983). Predicted: the comb's and the gasket's two counts differ by more
  than 0.1 on these windows, the chain's by less.

## Part C: the towers (the advisor's direction 3 of the stock-take)

- **P11 (seen before the freeze: diameters 3 and 4).** In the product A ⊗ B of `TIE-EVERY-20261203-001/rules.py` a
  distinction is a pair of one group, and a row of steps is a row in A and a row in B along one sequence of groups.
  If for every two groups there is a sequence of L + 1 groups along which every two distinctions of A with those
  groups are joined by a row of exactly L steps, and the same sequence serves B, then every two distinctions of
  A ⊗ B are at most L steps apart. Checked by enumeration (`towers.py`): P6 at L = 3 and S2 at L = 4 have such
  sequences, so every power of P6 has steps apart at most 3 at every height, and every product of P6s and S2s at most
  4 (the common sequences of P6 and S2 at L = 4 to be checked). Seen: 3 for P6^h at h = 1 to 4 and 4 for S2, the
  written substitution, the paper's form and rule B (243 distinctions, 2,304 knots).
- **P12 (what pays for it).** Each distinction of P6^h is held by 2^h knots. In a history of the growth every
  distinction has at most two holders (`lr_core.py` 329), so a tower read as a history could not do this: its greatest
  steps apart must grow at least as the logarithm of its distinctions. So the towers have no number of directions
  under steps apart: their step balls fill the whole stage within 3 or 4 steps at every height.

## Scaffolds and readings, each tested under another choice

| Choice | Other choice tested | Expected to be replaced by the model? |
| --- | --- | --- |
| The source (an extra member) | a pure sum; the most balanced member (P4) | no: a reading |
| Witnessed steps | holder steps in the history (P5) | no: two readings of one growth |
| The ordinary count | L9, L11, L6, L1 (P1, P6) | the law is the model |
| The starts (samples) | every census start of the four rows and the five-knot start | samples, not scaffolds |
| The step-by-step weighting | every row once (P9) | a named weighting |
| Far count as "within e of the greatest" | the widest window of e + 1 distances (reported) | no: a reading |

## Prior work in the program

`python3 -B scripts/track.py objects "number of directions count of ways along across" --until 2026-12-03 --exclude WAYS-ACROSS-20261203-001`

`python3 -B scripts/track.py objects "dimension ball growth steps apart roster" --until 2026-12-03 --exclude WAYS-ACROSS-20261203-001`

`python3 -B scripts/track.py objects "return walk spectral dimension closed rows" --until 2026-12-03 --exclude WAYS-ACROSS-20261203-001`

`python3 -B scripts/track.py objects "steps apart towers diameter product stage" --until 2026-12-03 --exclude WAYS-ACROSS-20261203-001`

`python3 -B scripts/track.py objects "simplex lattice roster witnessed steps sum of terms" --until 2026-12-03 --exclude WAYS-ACROSS-20261203-001`

- `TRAVEL-READ-20261112-001`, `FAR-BOUND-20261112-001`, `SHIFT-COUNT-20261112-001`: unrelated objects (shifts of
  travelling bases read along and across a shift); the words match, the object does not.
- `COUNT-BALLS-20261118-001`: a relative: ball growth of the disagreement count on split bases and the weave, reading
  a number of orders; not on rosters, no far count.
- `RULER-20261111-001`: a relative: ball growth (dimension two) on the endless weave from bond distance.
- `KNOTS-WITHIN-REACH-20261125-001`: the same object's ball count on the rosters (the square and cube counts), read
  here from a corner as far against near.
- `LOOP-LOCK-20261112-001`, `WEAVE-LAWS-20261117-001`, `DISTANCE-DIM-20261117-001`: unrelated or relatives: spectral
  readings of transfer matrices on weaves, not returns of a walk on a step graph.
- `TIE-EVERY-20261203-001`, `TIED-COPIES-20261203-001`, `ONE-RULE-20261130-001`: the towers read here; none measured
  steps apart.
- `WIDENING-ROSTERS-20261125-001`, `ROW-ARRANGE-20261118-001`, `RING-PAIR-20261119-001`: the proved rosters (the same
  object); the row arrangements and cluster rounds (relatives).
- Also: `RULER-GROWN-20261128-001` (holder against witnessed steps on the rosters, P5), `BASES-WITHIN-20261112-001`
  (the drawn three-copy nesting, P10).

## Disclosed before the freeze

The thread saw: the tower diameters of P11 and the failures of the stronger "every sequence" condition (24 of 216 at
P6, L = 3); the holder-steps lemma on census 19 (round 30) and 177 (round 16) under L0; that every extra member's
profile equals the model on census 19, 177 and the five-knot start at one round each; a first run of Part B with a
window rule that failed on the comb and the tree (R of 1 and 0), which is why the comb's window is written in above.
The advisor's answer of this date shaped P1, P3, P4, P8 and P12.
