# Which names' words bring a far set's wide facts into its small parts?

**Question.** The level-and-locality study found that a fixed set's hidden bits rest heavily on the oldest busy names as a group: deleting their knots keeps almost none of them ([level and locality](../LEVEL-LOCAL-20261210-001/decision.md), direction #1, picked by the coordinator). Its direction asks: once those names' word is known, how much does a far set still hide? Is the far set's hidden information information about the old busy names' word?

The set is S, names 100 to 115, on stages of 1,200 names grown by these growers at 9/10 and not selected for holding the kind (the late-kinds study's stored histories). Unheld, S's pairs see nothing on every history read so far: all of S's facts are hidden from its pairs.

## What the pilot showed, and why the drafted measure is dropped

The drafted measure held a ten-name reference set's word b and read what S hides from its pairs given b: log₂|C₂(b)| − log₂|R(b)| ([given.py](given.py), [pilot](pilot/)). On five histories (A_0, A_10, W_8000000, D_15000000, T_14000000):
- **Every joined ten-name set made S hide little.** The busy old names, the near names, busy young names and quiet old names all left 0.04 to 0.29 of S's unheld hidden bits (quiet old on the walk law 1.41). Three random sets of ten names left 0.32 to 1.72.
- **At ten names the joined sets fix about as much of S.** On A_0 the busy old, near, busy young and quiet old sets each fix 6.25 to 6.53 of S's 11.30 bits (the stand-in advisor's count). They differ only in what is left.
- **The measure mixes two opposite effects** (the stand-in advisor, checked on 506 stored words). With the pairs blind unheld, exactly, hidden(b) = H + i(b) − seen(b). Here i(b) is the bits b fixes in S and seen(b) the bits its pairs see given b. Holding a word can make facts S does not have (explaining away: one held name takes the hidden bits above H in every order). It can also turn S's facts into what pairs see. The mean counts both.
- **The drafted ten-name rule fails on its matched half.** "Hidden under 30% given the busy old names on 4 of 6, and the matched names not" cannot separate them.
- **"Little room to hide" is false as counting.** Sixteen words on 16 names can hide 12 bits from their pairs (the 15 nonzero linear forms of four bits and one bent form).
- **Orders adding names one at a time** ([given.py](given.py) curves) showed the busy old order lower at matched total bits on four of five histories. But its "near" order repeated the busy old names (a bug).

## The measure (the stand-in advisor's union form)

R is S's words on the stage. C_m(R) is the words on S agreeing with every m-name part of R. H_m = log₂|C_m(R)| − log₂|R| is the bits of S's facts beyond m-name parts (H₂ is the emergent-rate reader's hidden_from_pairs). For a set B of names outside S, R(b) is S's words with B's word held at b. What B's word explains beyond m-name parts is

  E_m(B) = log₂|C_m(R)| − log₂|∪_b C_m(R(b))|,

the bits of S's own refused words that m-name parts see once B's word is known.
- R ⊆ ∪_b C_m(R(b)) ⊆ C_m(R), so 0 ≤ E_m ≤ H_m.
- It counts only words outside R, so explaining away cannot raise it.
- It never falls as names are added to B.
- Every word of B is read, with no sample.

The share is E_m / H_m. The bits B's word fixes in S (support information) are i(B) = log₂|R| + log₂|R_B| − log₂ Σ_b |R(b)|. Holding one name fixes at most one bit of S, so one name cannot force much. E₂ is blind at one name when the pairs stay blind, so E₄ is the main read, with E₂, E₃ and E₅ beside it.

## Reads ([explain.py](explain.py))

**Scan (single names).** For each history, these names:
- the 40 names one step from S (sharing a knot with a name of S) with most knots;
- 40 more drawn with equal weight from the other one-step names;
- 20 drawn with equal weight from the names farther away;
- the busiest name born before S, if not already listed.

The draws are seeded by the history's seed. For each name: its birth (its number), its knots, its knots holding one and two names of S, i, E₂ to E₅, and S's mean seen-by-pairs given its word. Beside them, the deletion D_m = H_m(R) − H_m(R without the name's knots). That deletion is the rival test: if S's facts run through the name's knots, deleting them removes the facts; if S's word only reads the name, they stay.

**Orders.** Names are added one at a time while B has at most 128 words:
- **busy old:** born before S, most knots first;
- **quiet old:** born before S, fewest knots first;
- **busy young:** born after S, most knots first;
- **near young:** one step from S, born after S, most knots first;
- **random:** equal weight outside S, seeded.

i and E₂ to E₅ are recorded at each point. The orders are compared at matched i of 0.5, 1 and 2 bits, linear between points, at the first crossing.

**Histories.** 16 fresh histories, none of the five pilots, each taken first in the late-kinds study's list for its rule:
- law A: A_15, A_16, A_2, A_6, A_7000000, A_7000002, A_7000003, A_7000004;
- walk law: W_8000003, W_8000004, W_8000005, W_8000007;
- arm D: D_15000001, D_15000003;
- tree start: T_14000001, T_14000002.

At 1,200 names, one process per history, each capped at 8 GB.

**Timing.** The closure reader was replaced by an exact one about five times faster on large word sets (checked equal to the emergent-rate reader's sizes on A_0). With it the full read of W_8000000, the slowest pilot, takes 905 s: 250 s for the scan, 49 to 315 s an order. With 16 histories on 8 processes the run should take about half an hour. If a history would take over an hour, its orders are cut to the first five points and the cut is recorded as a deviation.

**Seen before the freeze (W_8000000, a pilot, not in the test set).** H₂ = H₃ = 3.33, H₄ = 2.91, H₅ = 1.66 bits. The busy old order's E₄ runs 1.64 (one name: name 0, a share of 0.56), then 1.95, 2.46 and on to 2.89 at eleven names. Quiet old runs 0.12 to 1.49 (7 points), busy young 0.49 to 2.44, near young 0.49 to 2.66 and random 0 to 0.86. The predictions were written by hand before this read.

## Predictions (the stand-in advisor's, with credences, by hand before any exact E was read)

| # | Prediction | Credence |
|---|---|---:|
| 1 | With one name held, seen is 0 for at least 85% of scanned names, and every name with seen > 0 holds a knot with two names of S | 0.7 |
| 2 | The busiest old name's E₄ share is in 0.25–0.85 on ≥ 12 of 16 histories and ≥ 0.30 on ≥ 11 | 0.65 |
| 3 | Scanned names with ≤ 10 knots have E₄ share ≤ 0.20 for ≥ 75% of them (pooled) | 0.6 |
| 4 | Spearman of E₄ with i over the scanned names ≥ 0.5 on ≥ 11 of 16 | 0.7 |
| 5 | Partial Spearman of E₄ with knots, given i, ≥ 0.3 on ≥ 10 of 16 | 0.5 |
| 6 | At one and two names, E₂ share < 0.05 for every order on ≥ 13 of 16 | 0.75 |
| 7 | At each order's last point, busy old's E₂ share ≥ 0.6 and random's < 0.15 (medians over histories) | 0.6 / 0.7 |
| 8 | At matched i = 1 bit, busy old's E₄ share exceeds near young's by ≥ 0.15 on ≥ 9 of 16 | 0.5 |

A history whose H₄ is 0 has no E₄ share and is left out of the E₄ counts, with the count reported.

## Stop rule

- **Continue:** prediction 5 holds and the busiest old name's E₄ share is at least 0.3 on at least 11 of 16. The old busy names would then bring a far set's wide facts into four-name parts beyond what S's word fixes in them.
- **Stop:** the partial Spearman of E₄ with knots given i, and of E₄ with age (older first) given i, are both below 0.15 on at least 10 of 16. The busiest name would then matter only as the name S's word fixes most.
- **Otherwise:** report it as mixed.

Reported beside the rule and not scored:
- the busiest old name's D₄ share against its E₄ share;
- Spearman of E₄ with D₄;
- the medians by how names were chosen.

## Scaffolds

- **Inherited:** the growers at 9/10; 1,200 names; S as names 100 to 115; support bits with equal weight on words; parts up to five names.
- **New:**
  - Holding a word of B as the operation, with no weighting over states.
  - The union of closures as "what B's word explains", with four names as the main width.
  - i (support information) as the matching count. It is not monotone in B in general, so matching takes the first crossing.
  - The scanned names (40 top, 40 equal, 20 farther); the orders; the cap of 128 words.
- **Tested under another choice before any claim:** the ten-name hold (the pilot) against single names and orders.

**Nonclaims.** One set S per history; 1,200 names; correlations over the scanned names under their stated mix (top by knots, then equal weight), not over all names.

Frozen before the run; [frozen.sha256](frozen.sha256) lists this file, explain.py, analyze_gb.py and run.sh.
