# Does a set's hidden information grow as it fixes the same few old names?

**Question.** The given-busy-names study found that one outside name a set's word nearly fixes explains about half of the set's facts beyond four-name parts, and that how much a name explains follows how fully the set fixes it ([given the busy names](../GIVEN-BUSY-20261210-001/decision.md), direction #1, picked by the coordinator). This study asks whether, as the stage grows, the set's hidden information keeps growing inside the word of the same few names once those names are fixed.

The coordinator's condition: the order-free study found that in random re-readings of the same final 1,200-name stage, nearly all of names 100 to 115's hidden bits appear at the last doubling. So any rate is read in the law's order and in re-readings of the same final stage, and the report says which it belongs to.

The set S is names 100 to 115, the law's names, read on stored histories of the late-kinds study grown by these growers at 9/10 and not selected for holding the kind.

## The pilot, and why the drafted rule is dropped

The pilot is A_7000004 (law A), two re-readings ([fixrate.py](fixrate.py), first version; [pilot](pilot/)). F4 is the four names S's word fixes most at 1,200 names: 9, 61, 91 and 68.

| Law's order, names | 150 | 300 | 600 | 1,200 |
|---|---:|---:|---:|---:|
| S's bits (H₂) | 0.43 | 3.77 | 4.44 | 4.96 |
| H₄ | 0.43 | 3.28 | 3.71 | 4.24 |
| E₄(F4) | 0.34 | 3.14 | 3.57 | 4.04 |
| i(F4) | 2.71 | 3.87 | 3.93 | 3.95 |

- **The drafted rule failed on its face.** It asked that each doubling's gain in H₄ over its gain in i stay within ×1.5. S's word fixes 3.87 of F4's 4 bits already at 300 names, while H₄ keeps growing. The rule fails by the cap i ≤ 4, not by anything about S. It also rejects the simplest exact case of the direction (the stand-in advisor's erasure toy, below).
- **The share F4 explains is flat from 300 names on.** E₄(F4)/H₄ is 0.78, 0.96, 0.96 and 0.95. The rising share of "the four fixed most at each read" (0.61 to 0.95) came from how those four were picked.
- **H₂ is S's bits.** H₂ = 16 − log₂|R| at every read. Every pair of S takes all four pairs of values, so H₂ is exact and never falls along an order.
- **Re-readings.** At 150, 300 and 600 names, H₂ is 0 or 0.02. One re-reading at 600 names has i(F4) = 1.38 with H₂ = 0.02, so F4 can be fixed before S hides anything. The first reader left i unread where R is full; this one reads it at 600 names.

## Measures (the stand-in advisor's design)

- **H_k** = log₂|C_k(R)| − log₂|R| for k = 2 to 8: S's facts beyond k-name parts.
- **E_m(B)** = log₂|C_m(R)| − log₂|∪_b C_m(R(b))| for m = 2 to 4. This is the union form of the given-busy-names study.
- **ρ₄** = H₄ − E₄(F4): the part of S's facts beyond four-name parts that F4's word does not explain.
- **F4 and F4′.**
  - F4 is the four names with the largest exact i on the whole 1,200-name stage.
  - F4′, the names ranked 5 to 8, is the control.
  - Candidates are every name's share of S's sampled words under which it is forced: up to 64 words, one per flip pair, seeded. The top 12 by that share, and every name tied with the 12th, are read exactly.
- **Orders.** The law's order, two re-readings of the 1,200-name stage by random peeling, and one by the pair rule. The re-readings use the order-free study's frozen re-order code, copied unchanged ([reorder.py](reorder.py), [REORDER_SOURCE.md](REORDER_SOURCE.md)).
- **Reads in each order:**
  - The name grid: prefixes with at most 150, 300, 600 and 1,200 names. The grid reproduces the order-free comparison, and its gains per doubling are the order's.
  - Matched S-bits: the shortest prefix, in knots, whose S's bits reach t times the final stage's, for t = ½ (primary) and ¾. It is found by bisection, and it is exact because S's bits never fall along an order.
  - At each read: S's bits, H₂ to H₈, i and E₂ to E₄ for F4 and for F4′, and ρ₄.
- **Primary, per order.**
  - i(F4) at t = ½.
  - γ = [E₄(F4) at the final stage − E₄(F4) at ½] / [H₄ final − H₄ at ½]. It is read only when the denominator is at least 0.3 bit. γ is the share of the late gain in S's facts beyond four-name parts that F4's word explains.
- **Reported, not scored.** At the final stage, the share of pairs of words of R differing in one name of S whose sets of allowed F4 words are disjoint. The advisor's prediction is ≤ 10% (credence 0.5); above 30% the erasure picture fails here.

## Rule

- **"Yes" in an order:** i(F4) at ½ ≥ 3.0 and γ ≥ 0.8. S's facts then keep growing inside the word of the same names once those names are fixed.
- **For re-readings,** the medians over the three re-readings of i(F4) at ½ and of γ are used.
- **Law A, 12 histories:**
  - **the stage's:** "yes" in the law's order and in the re-readings' medians on at least 8;
  - **the order's:** "yes" in the law's order on at least 8, but in the re-readings on at most 4;
  - **no:** "yes" in the law's order on at most 4;
  - **mixed:** anything else.
- **The walk law, 6 histories,** is read beside law A under the same rules at 4 and 2 of 6, not pooled.

What the comparison means: matched S-bits compares the law's early stages with the re-readings' final stage less a few of its knots. Both are parts of the one stage, but different parts.

## Predictions (the stand-in advisor's, by hand; law A, 12 histories)

| # | Prediction | Credence |
|---|---|---:|
| P0 | H₂ ≤ 0.1 at the 600-name prefix in ≥ 2/3 of re-readings (repeats the order-free study) | 0.85 |
| P1 | Where R is full at the 600-name prefix, i(F4) ≥ 0.3 in ≥ 2/3 of those re-readings | 0.6 |
| P2 | Law's order: i(F4) ≥ 3.0 at t = ½ on ≥ 9 of 12 | 0.65 |
| P3 | Law's order: γ ≥ 0.8 on ≥ 9 of 12 | 0.65 |
| P4 | Law's order: ρ₄/H₄ ≤ 0.15 at t = ½, ¾ and the final stage on ≥ 8 of 12 | 0.55 |
| P5 | Re-readings' median i(F4) at ½ ≥ the law's minus 0.3, on ≥ 8 of 12 | 0.55 |
| P6 | Re-readings' median γ ≥ 0.8 on ≥ 8 of 12 | 0.5 |
| P7 | E₄(F4′)/H₄ ≥ 0.8 at the final stage on ≥ 8 of 12 | 0.5 |

The advisor's credences for the outcome: the stage's 0.4, the order's 0.15, mixed 0.25, no 0.2.

**Stop rule.**
- **The stage's:** continue with the width split (the given-busy-names study's #2) and the erasure tests.
- **The order's:** record "the law fixes the old names before S's facts arrive" in the order's class, and stop.
- **No:** stop. The given-busy-names reading then holds at the final stage only.
- **Mixed:** stop with the table, naming the histories on each side.
- **If P7 holds,** the result is worded as "the names S's word fixes", not "these four names".

## An intuition, not evidence (the advisor's erasure toy, by hand)

Take a name x knotted with k disjoint pairs of S and nothing else.
- Under each value of x, each pair loses one word, so x explains every fact of S down to pairs.
- Each pair either reads x (its two names equal) or says nothing.
- So i = log₂(2 − (2/3)^k) approaches its cap geometrically, while H₂ = −log₂(2(3/4)^k − 2^−k) grows by about log₂(4/3) a pair.

The steady rate is then per knotted pair, not bits of H per bit of i, and the drafted ratio rule would reject this exact case. In the literature's terms (from memory) this is information through k erasure channels, and at scale the split of a solution set into clusters labelled by frozen names.

## Histories

18 fresh stored histories, none read by the given-busy-names study or the pilots, each taken first in the late-kinds list for its rule:
- law A: A_7000005, A_7000006, A_7000008, A_7000009, A_7000010, A_7000012, A_7000017, A_7000018, A_7000019, A_7000020, A_7000021, A_7000022;
- walk law: W_8000011, W_8000012, W_8000013, W_8000014, W_8000017, W_8000019.

One process per history, capped at 8 GB, 8 at a time.

**Timing.** The full read of the pilot A_7000004 (v2, [pilot](pilot/)) takes 414 s with three re-readings. 18 histories on 8 processes should take about 25 minutes; if the run would exceed about an hour, t = ¾ is cut first and the cut recorded as a deviation.

**Seen before the freeze (A_7000004, the pilot, not in the test set).** F4 = 9, 61, 91, 68; F4′ = 0, 40, 1, 16. At t = ½ the law's order has i(F4) 3.73, H₄ 2.30 and E₄(F4) 2.16; the three re-readings have i(F4) 3.64 to 3.83, H₄ 2.29 to 2.49 and E₄(F4) 1.88 to 2.02, at 78% to 88% of the stage's knots (the law's at 17%). γ is 0.97 in the law's order. Flip pairs with disjoint F4 words: 594 of 6,178 (9.6%). The thresholds and predictions were written before this read.

## Scaffolds

- **Inherited:** the growers at 9/10; 1,200 names; S as names 100 to 115; support bits with equal weight on words; the union form with four names as the main width.
- **New:**
  - F4's selection (exact single-name i among the sampled top 12 and the names tied with the 12th), with F4′ as its control.
  - Matched S-bits at ½ and ¾ as the comparison point.
  - The re-order laws: two random peelings (RETEST 25) and one pair rule.
  - The thresholds 3.0 bits, 0.8, 0.15 and 8 of 12, calibrated on one pilot that sits above the median at 300 names.
- **Tested under another choice before any claim:** the law's order against three re-readings of the same final stage.

Frozen before the run; [frozen.sha256](frozen.sha256) lists this file, fixrate.py, analyze_fr.py, run.sh and the three copied re-order files.
