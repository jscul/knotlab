# Under law A, how fully a set's word fixes the old names it fixes most is close to a function of the set's own bits whatever the order, and the set cannot hold half its bits without their knots; how much of its facts their word explains along the way belongs to the order

The given-busy-names study's direction #1, picked by the coordinator, asked whether a set's hidden information keeps growing inside the word of the same few names once the set's word fixes them. The coordinator's condition was to read any rate in the law's order and in re-readings of the same final 1,200-name stage, and say which it belongs to.

**The set and histories.** The set S is names 100 to 115. It was read on 18 fresh stored histories of the late-kinds study (law A 12, the walk law 6), grown by these growers at 9/10 and not selected for holding the kind.

**The orders.** The law's own, and three re-readings of the same final stage: two by random peeling and one by the pair rule. The re-readings use the order-free study's frozen code, copied unchanged. The pair rule deadlocked on A_7000012, W_8000017 and W_8000019.

**The measures.**
- **F4 and F4′.** F4 is the four names S's word fixes most on the final stage, among the candidates sampled; F4′ is the next four.
- **i(F4)** is the bits F4's word fixes in S, at most log₂ of F4's words (3.3 to 4 bits).
- **E₄(F4)** is the bits of S's facts beyond four-name parts that F4's word explains, in the union form.
- **Matched S-bits.** Each order is read at the shortest prefix where S holds half (t = ½) and three quarters (t = ¾) of its final bits.

Computed and exact. Refereed: confirmed with fixes, every recomputed number exact; the referee's narrowing of the headline is applied. [Instrument](instrument.md) · [Analysis](analysis.json) · [Reader](fixrate.py) · [Referee](referee-R1/report.md)

## The name sizes: the order decides when S's bits arrive

Medians under law A:

| Names | 150 | 300 | 600 | 1,200 |
|---|---:|---:|---:|---:|
| Law's order: S's bits | 0.55 | 2.34 | 3.58 | 4.39 |
| Law's order: i(F4) | 3.05 | 3.65 | 3.81 | 3.81 |
| Re-readings: S's bits | 0 | 0 | 0 | 4.22 |
| Re-readings: i(F4) | not read | not read | 1.00 (where R is full) | 3.86 |

- **In re-readings, S's bits arrive at the last name size.** At 600 names S hides at most 0.1 bit in 32 of 35 re-readings, as the order-free study found. That study has reclassed this as the order's clock.
- **F4 can be fixed before S hides anything.** Where R is still full at 600 names, S's word fixes 0 to 2.10 bits of F4 (median 1.00; at least 0.3 in 26 of 28).
- **The law's order fixes F4 early.** At 150 names S's word already fixes 3.05 bits of F4 while S holds 0.55 bit. The law's gains shrink at every doubling strictly on 9 of 12 law-A histories.
- **The walk law** gives 0.30, 1.48, 2.56 and 3.40 bits in the law's order; its re-readings give 0 until 1,200 names.

## How fully S fixes F4 is close to a function of S's bits

| Law A (medians) | i(F4) at ½ | H₄ at ½ | E₄(F4) at ½ | i(F4) at ¾ | E₄(F4) at ¾ |
|---|---:|---:|---:|---:|---:|
| Law's order | 3.68 | 2.21 | 1.72 | 3.80 | 2.61 |
| Re-readings | 3.67 | 2.28 | 1.56 | 3.82 | 2.58 |

- **At half its bits.** The law's i(F4) minus the re-readings' median is −0.18 to +0.09 bit on all 12 law-A histories.
  - At ½, i(F4) sits 0.03 to 0.49 bit below its cap, so agreement there says little on its own.
  - The law's order reaches ½ at 17% to 33% of the stage's knots, the peelings at 80% to 94% and the pair rule at 57% to 83%. Across orders within a history, i(F4) does not follow that share (Spearman −0.03).
- **At lower bits** (the referee, after the freeze, at ⅛ and ¼ of the final bits, with room under the cap): the law's i(F4) minus the re-readings' median is +0.14 (−0.27 to +0.33) and +0.08 (−0.17 to +0.27). The law's order is higher on 10 and 9 of 12. So i(F4) is close to a function of S's bits in every order read, with a small tilt toward the law's order at low bits.
- **S cannot hold half its bits without F4's knots** (after the freeze; [deletion_check.py](deletion_check.py)).
  - Under law A, with every knot holding an F4 name deleted, S keeps 0.04 to 1.66 of its 3.6 to 5.9 final bits; under the walk law, 0 to 0.42. That is below half on all 18 histories.
  - A control of four names matched on knot count, from outside the names read exactly, keeps more on all 12 law-A histories. On several it deletes fewer knots.
  - So no order reaches half of S's bits before F4's knots are in.
- **No identity forces the agreement.** Where R is full, re-readings have i(F4) from 0 to 2.10, so i is not a function of S's bits there.

## How much of S's facts F4's word explains belongs to the order

- **At matched bits, the law's order explains more.** At ½ the share E₄(F4)/H₄ is higher in the law's order than in both peelings on 12 of 12 law-A histories (medians: law 0.84, pair rule 0.82, peelings 0.72). Against the re-readings' median it is higher by +0.35, +0.24, +0.12 and +0.02 at ⅛, ¼, ½ and ¾ (12, 12, 12 and 11 of 12).
- **It follows the knots in the prefix.** Across orders within a history, the order holding fewer knots explains more on 62 of 69 pairs (Spearman −0.83). The share is a property of the part of the stage the prefix holds.
- **At the final stage** F4's word explains 0.71 to 0.97 of H₄ (at least 0.8 on 10 of 12). Part stays unexplained: ρ₄/H₄ is 0.02 to 0.34, and at most 0.15 at ½, ¾ and the end on only 5 of 12 (P4 missed).
- **γ is largely fixed by the final stage.** γ is the share of the late gain that F4's word explains. Since E ≤ H, it is at least (e_f − a)/(1 − a), where e_f is the final share and a = H₄(½)/H₄(final). That floor is at least 0.8 in every order on 6 of 12 law-A histories. The re-readings' larger γ (0.76 to 1.21) mirrors their smaller share at ½.

## Not these four names in particular

- **F4′ does as well.** F4′ (ranks 5 to 8) explains at least 0.8 of H₄ at the final stage on 10 of 12 law-A histories, and more than F4 on 5. Run through the frozen rule, F4′ gives "yes" in both orders on 12 of 12 law-A histories and 4 of 6 walk-law ones (the referee). The rule's two law-A failures and the walk law's "mixed" are choices among near-ties: the i of ranks 4 and 5 differ by 0.0005 to 0.014 bit.
- **Other old names do nearly as well.** Four old names drawn with equal weight from names 0 to 99 explain 0.70 to 0.79 on the referee's three histories, against 0.23 to 0.36 for the four old names S fixes least. The share tracks i. The accurate wording is "old names S's word nearly fixes", and there are many: 12 to 17 were read exactly per history.
- **The names.** F4 spans names 0 to 99 under law A. F4′ spans 1 to 188 and holds names born after S on A_7000018 (120) and A_7000019 (188). Under the walk law F4′ holds young names on two histories.

## The erasure check

The stand-in advisor's toy is a name knotted with k pairs of S, each pair reading it or saying nothing. The check: among pairs of S's words that differ in one name, counted with equal weight, the share whose allowed F4 words are disjoint is 3% to 13% (median 6.4%). The prediction was at most 10%, with failure above 30%. At the close the advisor noted that the toy predicts exactly 0 for disjoint pairs, so the observed share is not the toy's; it proposed a union of product sets instead.

## The frozen predictions (the stand-in advisor's, by hand)

| # | Prediction | Result | Held |
|---|---|---|---|
| P0 | H₂ ≤ 0.1 at 600 names in ≥ 2/3 of re-readings | 32 of 35 (not independent of the order-free study's reads) | yes |
| P1 | R full at 600 names: i(F4) ≥ 0.3 in ≥ 2/3 | 26 of 28 | yes |
| P2 | Law: i(F4) ≥ 3.0 at ½ on ≥ 9 of 12 | 12 | yes |
| P3 | Law: γ ≥ 0.8 on ≥ 9 | 10 | yes |
| P4 | Law: ρ₄/H₄ ≤ 0.15 at ½, ¾ and final on ≥ 8 | 5 | **no** |
| P5 | Re-readings' i(F4) at ½ ≥ law's − 0.3 on ≥ 8 | 12 | yes |
| P6 | Re-readings' γ ≥ 0.8 on ≥ 8 | 11 | yes |
| P7 | E₄(F4′)/H₄ ≥ 0.8 at the final stage on ≥ 8 | 10 | yes |

**Rule, as frozen:** law A, the stage's (both orders "yes" on 10 of 12); the walk law, mixed.

**The rule's limits** (the referee and the stand-in advisor):
- The rule could return only "the stage's" or "mixed". i(F4) at ½ was never below 3.27, and the γ clause is met by the final stage alone on 6 of 12.
- It reads the one quantity that is close to the stage's (i) and misses the one that is the order's (the share explained).

**So, the direction's question.** Yes for how fully S fixes the names: under law A, how fully S's word fixes the old names it fixes most is close to a function of S's own bits in every order read, and S cannot hold half its bits without their knots. That relation is the stage's. How much of S's facts those names' word explains on the way, and when S's bits arrive, are the order's.

**Nonclaims.**
- One set per history.
- Matched S-bits compares different parts of one stage.
- The reads at ⅛ and ¼, the deletion, the floor on γ and the drawn old names were made after the freeze.
- F4′ is "ranks 5 to 8 among the sampled candidates": on A_7000005 the exact ranks 7 and 8 were missed.

**Scaffolds:**
- **Inherited:** the growers; 1,200 names; S; support bits with equal weight on words; the union form with four names as the main width.
- **F4's selection.** Tested by F4′ and by drawn old names: the result is about old names S nearly fixes, not about F4.
- **Matched S-bits at ½ and ¾.** Tested at ⅛ and ¼: i(F4) stays close across orders, and the share stays the order's.
- **The re-order laws:** peeling (RETEST 25) and the pair rule.
- **The thresholds.**
