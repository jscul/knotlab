# Independent weighting and grading check

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — two weighted estimates of passing up | **Status:** Successful | All 256 families and all 399 passage readings replayed |
| Local direction — first eligible readings under held-pair growth | Continue | Both estimators pass the registered compatibility screen |
| Broader exploration — comparison of growth laws | Known alternatives | This experiment measured one law with two sampling methods |
| Long-term goal — G18 Comparing growth laws | Capability gained | Independent evidence for the estimates and their precision |

All 256 lower families enrolled. The estimates per assigned family and per enrolled family therefore coincide in this sample. Under the registered baseline, each raw offer draws a held pair uniformly and an existing third distinction with probability (0.9). The following probabilities use the first eligible reading at each mark in the frozen order. U and U2 count the first and second passing-ups after R. [Frozen study](../../WEIGHTED-PASSING-20261205-001A/preregistration.md)

| Mark | Defensive estimate (SE) | Stratified estimate (SE) | Nominal 95% interval for defensive minus stratified |
| --- | ---: | ---: | ---: |
| M, first reading on original distinctions | 1.00864 (0.08761) | 1.00000 (0) | [−0.16308, 0.18036] |
| R, first higher reading | 0.07077 (0.03173) | 0.09026 (0.01955) | [−0.09253, 0.05355] |
| U, first passing-up | 0.00003388 (0.00002113) | 0.00131804 (0.00130310) | [−0.00383853, 0.00127020] |
| U2, second passing-up | (1.06629	imes 10^{-9}) ((7.47521	imes 10^{-10})) | (3.09591	imes 10^{-8}) ((3.01026	imes 10^{-8})) | [(−8.89110	imes 10^{-8}), (2.91253	imes 10^{-8})] |

The M estimate above one is the direct, unnormalized defensive sample mean. Its distribution-free simultaneous interval is [0.70842, 1]. The stratified M interval is [0.84989, 1]. All four nominal contrast intervals include zero and the marginal bars overlap at every level. The full estimates, nominal marginal intervals, simultaneous bounds and stopping masses are in the [independent replay](ledger_replay.json.gz). The [summary reconciliation](summary_reconciliation.json) binds the independently calculated point estimates, family standard errors, pointwise bounded intervals and native counts to the issued aggregate.

The effective contributing family counts at U were 2.54 and 1.02, and at U2 were 2.02 and 1.06. At those levels the registered distribution-free simultaneous upper endpoints are 1 and 1 for the defensive method, and 0.15143 and 0.15011 for the stratified method. The adjacent ratios use the covariance between the two level contributions in the same family. A dominant family can move both means together and reduce the ratio's nominal standard error. The level intervals remain wide.

| Ratio of means | Defensive (covariance-adjusted SE) | Stratified (covariance-adjusted SE) |
| --- | ---: | ---: |
| R given M | 0.0701644 (0.0308280) | 0.0902608 (0.0195479) |
| U given R | 0.000478694 (0.000347139) | 0.0146026 (0.0142549) |
| U2 given U | 0.0000314751 (0.0000257804) | 0.0000234887 (0.000000413836) |

The simultaneous denominator bounds reach zero for R and U, which leaves the corresponding conditional rates unresolved.

## Native and signed checks

The full replay independently reconstructed all 102,995 actual raw choices, including 32,416 acceptances, 62,031 refusals and 8,548 repeats. It checked each guide membership, native and proposal price, likelihood multiplier or split share, parent choice, clone mass and path clock. It also checked all 8,286 single lower omissions for necessity and both signs of each credited reading. The 196 U readings and 203 U2 readings retained all their fixed-original siblings, totaling 335,224 sign-specific matches across occurrences. U2 checks included the separate older holder reversals with the incoming holder kept fixed.

The whole-stage physical sample covered family indices 0 and 1 in both arms. Its 69 exact endpoint gates and 548 equal-word checks before old-name writes certify the 775 accepted prefixes. It also covered all 933 refusals citing the three-written-knot obstruction and 14 other refusals by exact whole-stage checks. Full chronological signed and paid replays of the first U2 in each method pass all 11 histories. In the defensive method, family 4 at birth 20 retains 2,375 fixed-original siblings per sign with the missing words 0100 and 1011. In the stratified method, family 0 at birth 23 retains 328 per sign with 0101 and 1010. [Physical checks](first_four_controls.json) · [Paid controls](first_paid_positives.json)

The independent finite fixture gives exactly (1611/2500) under native drawing, defensive weighting and stratified splitting. It includes a successful unjudged alternative payer and ordinary preparation after refusals. Discarding the complement gives (3529/10000). A separate clone calculation preserves ready mass (1/2) and recovers (17/96) and (17/192) at the next two levels. [Finite check](fixture.json) · [Replay](fixture.py)

## Novelty

All credited readings are equivalent to the preceding reading after renaming and independent sign changes. The grading rule also tests for a new binding of separately grown parts. In the frozen primary grades, 386 occurrences are established repetitions, 13 remain unresolved and zero are demonstrated new. The point identification interval records the share of weighted successful occurrences established new or still unresolved.

| Mark and method | Frozen new / repeat / unresolved | Frozen novelty fraction range | Supplementary new / repeat / unresolved |
| --- | ---: | ---: | ---: |
| U, defensive | 0 / 52 / 0 | [0%, 0%] | 0 / 52 / 0 |
| U2, defensive | 0 / 31 / 1 | [0%, 0.03033%] | 0 / 32 / 0 |
| U, stratified | 0 / 142 / 2 | [0%, 98.75456%] | 0 / 144 / 0 |
| U2, stratified | 0 / 161 / 10 | [0%, 50.99149%] | 0 / 171 / 0 |

The supplementary proof results settle all 13 initially unresolved occurrences as repetitions in the registered domain. The independent join matches each decision to its original weighted path, first-hit event, both exact ancestral histories, paid prefix and original mass. The supplementary sampled novelty fraction range is [0%, 0%] in each arm at both levels. Family-level uncertainty keeps the population conditional novelty unresolved because the lower confidence bounds on the passage rates reach zero. [Independent grade aggregation](novelty_replay.json)

## Replay

From the repository root, run the following commands against the sealed raw families, issued aggregate and supplementary proofs. The final family replay took 28.16 seconds. The fixed physical-control and paid-control samples took 274.78 and 93.11 seconds. The archived receipt includes timing fields.

```bash
audit=research/WEIGHTED-PASSING-20261205-001/independent
.venv/bin/python -B "$audit/ledger.py" 0f709a270c4041c04c4294622c688d5f18342c05 \
  --design b764e6898a --code 302855e22f --science --sample-paid-positives-per-phase-per-arm 0 \
  --stage-controls first_four_controls.json --stage-controls first_paid_positives.json --write check_ledger.json.gz
.venv/bin/python -B "$audit/ledger.py" de9952aa1e --summary-only check_ledger.json.gz --write check_summary.json
.venv/bin/python -B "$audit/grades.py" de9952aa1e --ledger check_ledger.json.gz --supplement-revision 1ede92fe51 \
  --supplement-path research/WEIGHTED-PASSING-20261205-001/method/supplement/production.json.gz --write check_grades.json
```

**Next step:** Research directions — No next action selected

**STOP.** The fixed cohort and its assigned checks are complete. The low effective numbers at U and U2 leave a quantitative precision question for any later registered study.

**Corrections:** None.

**Goals:** G18 Comparing growth laws. Two computational estimates of the same registered growth weighting are reproducible.

**Assumptions:** The seed assignment and the proposal law define the finite measurement. A347 governs the classification of the observed readings.

**Scaffolds:** The guided offers, first-hit choice, fixed clocks and grading limits define the measured event and its observed uncertainty.
