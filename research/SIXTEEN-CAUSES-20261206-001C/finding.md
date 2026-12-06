# Knots per distinction did not improve prediction robustly

The matched check on the two unthinned 39→51 histories favors the number of names over knots per name. A prediction of zero change beats both. Across all seven unique archived frames with signed matches, knots per name and names have nearly equal errors, and the mean of the other histories beats both. The ranking changes when the early positive history or the thinned endpoints are omitted. These are comparisons within the three archived histories. [Frozen design](preregistration.md) · [Complete scoring receipt](../../artifacts/SIXTEEN-CAUSES-20261206-001C/SIXTEEN-CAUSES-20261206-001C-E001_density/result.json)

## What the archive measures

The inventory contains 715 retained chronological prefixes and two thinned rosters. Every roster has distinct written physical knots, so counting literal rows gives the same ratio. Seven unique frames have a nonzero signed denominator. Seventeen exhaustive frames have zero signed matches and therefore an undefined blocked fraction. Two rows transport the original 39-name observations to their actual 36-name predecessors. Thirteen additional rows carry the selected 24-birth paid comparison alone. The other 678 have no population fraction in the archive. Capped searches and individual paid adjudications retain their original limits and separate authority in the inventory. [Inventory, roster hashes and attempt limits](../../artifacts/SIXTEEN-CAUSES-20261206-001C/SIXTEEN-CAUSES-20261206-001C-E001_density/inventory.json.gz)

| Growth history | Original names | Different written knots | Knots per name | Older impossible word / signed matches |
| --- | ---: | ---: | ---: | ---: |
| 1, native | 34 | 78 | 2.294 | 12/12 exact |
| 0, native | 39 | 120 | 3.077 | 827/827 sampled |
| 2, native | 39 | 101 | 2.590 | 3,127,874/3,127,874 exact |
| 0, native | 51 | 152 | 2.980 | 3,921/3,936 sampled |
| 2, native | 51 | 122 | 2.392 | 1,079/1,079 sampled |
| 2, thinned | 80 | 165 | 2.063 | 4,199/4,995 sampled |
| 0, thinned | 81 | 170 | 2.099 | 4,255/4,325 sampled |

Histories 0, 1 and 2 are the fixed seeds `5078700923687054580`, `10215739220932528004` and `8199010456300486550`. A match is blocked when its retained original names already lack any word, even though the nominated signed assignment extends. The sampled denominators count signed draws under equal physical-spelling weighting on each fixed lower. Their exact 95% intervals and the joint Bonferroni sensitivity remain in the receipt. [Original sampling record](../GROWN-LOWER-SUPPLY-20261206-001D/size_and_steps.md)

## Prediction on held-out histories

| Comparison | Names MSE | Knots per name MSE | Baseline MSE |
| --- | ---: | ---: | ---: |
| Matched native 39→51 changes | 0.000014524 | 0.000037686 | 0.000007262 |
| Nearest other history, all seven frames | 0.004558540 | 0.004556926 | 0.003153091 |
| Nearest, omit the two thinned endpoints | 0.000004841 | 0.000002421 | 0.000003026 |
| Nearest, omit the 34-name frame | 0.006837810 | 0.006881468 | 0.005003596 |
| Nearest, omit both | 0.000007262 | 0.000010893 | 0.000005446 |

Each history has equal weight in its held-out mean squared error. The matched baseline predicts zero change. Each nearest comparison uses the mean of the other histories as its baseline. The matched fold trained on history 0 predicts a decline of 0.381 percentage points on history 2 from the name count and 0.780 points from the ratio, whose change is about twice as large on history 2. History 2's measured change is zero. Training on history 2 gives zero change under either predictor. Unrestricted slopes preserve the point ranking. Including the two transported 36s at half weight alongside their respective 39s preserves the mixed directions across the nearest comparisons. [Per-fold predictions, neighbors and losses](../../artifacts/SIXTEEN-CAUSES-20261206-001C/SIXTEEN-CAUSES-20261206-001C-E001_density/result.json)

The conservative 95% bounds from fixed-lower sampling for the difference in mean squared error, ratio minus names, are −0.0000709 to 0.0001324 for the matched contrast and −0.0023753 to 0.0023727 for the full nearest comparison. Both include zero. The two thinned observations account for over 99.9% of either predictor's full nearest error. They have similar ratios and their blocked fractions differ by 14.32 percentage points. The joint sample sensitivity for that fixed-lower difference is 12.44 to 16.15 points. A fit on these histories cannot supply uncertainty for a new growth history. [Sampling and fit bounds](../../artifacts/SIXTEEN-CAUSES-20261206-001C/SIXTEEN-CAUSES-20261206-001C-E001_density/result.json)

## What the exact comparisons establish

- **Early signed availability.** At the three first-attained 34-name prefixes there are 55, 57 and 78 written knots. Only the 78-knot roster has a signed match. One increasing ratio threshold separates the single positive from all seventeen exact negatives in the 28–34 frame. The positive ratio is `39/17` and the largest negative ratio is `31/14`. It is one observed positive history, and its twelve matches all have older impossible words. This is an availability result. [Earlier exact size census](../GROWN-LOWER-SUPPLY-20261206-001B/size_curve.md)
- **An independent last knot.** The 36→39 addition changes the size and the ratio on both histories. The same pre-existing physical match populations transport with exactly the same blocked statuses. Incidence outside those matches can therefore change the global count without changing their outcome. [Exact factor comparison](../../proofs/GROWN-LOWER-SUPPLY-20261206-001T/GROWN-LOWER-SUPPLY-20261206-001T-P001_isolated_original/proof.md)
- **A required last knot.** On the other side of that distinction, the selected paid tape closes at 47 names on retained birth 140. At birth 139 the same 47 names support all 2,048 words for this tape. The new written original knot makes the difference for that exact replay. Ages 140–151 add evidence for this spelling and no population fraction. The 51-name calibration at age 152 has its separately sampled population fraction. [Independent trace](../GROWN-LOWER-SUPPLY-20261206-001D/trace_referee.md)
- **Thinning.** History 0 changes from 311 to 170 knots on 81 names. History 2 changes from 292 knots on 81 names to 165 on 80. The complete native rosters immediately before thinning have no comparable blocked-fraction observations. The differences between the sampled 51-name and thinned stages include both intervening growth and thinning. [Growth archive](../GROWN-LOWER-SUPPLY-20261206-001B/growth_finding.md) · [Bound before/after records](../../artifacts/SIXTEEN-CAUSES-20261206-001C/SIXTEEN-CAUSES-20261206-001C-E001_density/result.json)

The ratio is the literature's constraint-to-variable ratio. Here three times the ratio is exactly the mean count of written knots involving an appearing distinction. That count is a reasonable intuition for how many restrictions might meet a measured name. The observed transport and same-size contrasts show why which knots are retained matters. A threshold for randomly generated constraints would require a separate result under a declared weighting.

The archive-only program ran in under a second on one CPU. Independent checks reproduced every cumulative count, both thinned subsequences, and the two primary point fits using exact rational arithmetic. [Reproducer](../../experiments/SIXTEEN-CAUSES-20261206-001C/SIXTEEN-CAUSES-20261206-001C-E001_density/job.py)
