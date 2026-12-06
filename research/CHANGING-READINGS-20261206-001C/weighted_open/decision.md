# Weighted recheck of unresolved two-part joining offers

The fixed-tape estimate is **0.27185%–0.31244%**. The exact simultaneous 95% interval for this recheck is **0.23230%–0.51273%**, with a one-sided 95% upper bound of **0.47832%**. These bounds condition on the 256 saved ordinary tapes and their initial sample of alternative offers. The separate direct result is zero observed joins in 256 ordinary histories, with a one-sided 95% upper bound of **1.16339%** through 32 accepted births or 512 raw draws.

| Measure | Result |
| --- | --- |
| Original verified and possible conditional estimates | 0.23127% and 2.82849% |
| Original unresolved contribution | 2.59721 percentage points across 404 sampled slots and 389 distinct offer keys |
| Weighted recheck | 62 ruled out, one qualified, one unresolved in 64 independent selections with replacement |
| Distinct keys adjudicated | 54 ruled out, one qualified, one unresolved in 56 keys |
| Estimated qualifying fraction of the unresolved contribution | 1/64–2/64, or 1.5625%–3.1250% |
| Simultaneous 95% bounds for that fraction | 0.03955%–10.83705% |
| One-sided 95% upper bound for that fraction | 9.51217% |

The full-window point limits add 1/64 and 2/64 of the exact unresolved contribution to the exact verified contribution. Each selection counts once. A repeated key shares its grade across selections and retains every slot. The single uncompleted case reached its 200-second limit. It was the offer of third `30` on pair `(2,27)` after 30 accepted births on stratified lower 80. It contributes zero to the lower count and one to the upper count. All 256 tape histories reached 32 births. The two original risk clocks agree at each weighted slot. This recheck quantifies uncertainty from the second selection only. The original first-stage auxiliary interval and the independent ordinary-history uncertainty remain in their respective records.

The qualified key replaces the archived raw offer at the prefix after 25 accepted births on stratified lower 45. The replacement `(27,32,33)` draws pair `(27,33)` with third `32`. It removes exactly words `0011` and `1100` from the reading `(8,16,6,0)`. Removing either starting knot `(8,16,18)` or `(8,16,19)` separately restores both words while keeping the join and relying on the corresponding isolated part. Each proper projection remains complete. An independent CaDiCaL replay verified both isolated paid histories, the full signed return states, the two literal lower comparisons and the three paired true and private neutral comparisons on pair `(1,4)`. The archived raw offer there was `(0,4,9)` and was refused. The qualified static offer adds no actual hit to the 256 histories.

The six excluded timing cases and one positive control finished in 17.17 seconds. The slowest excluded timing case took 17.03 seconds. This fixed the 64 draws before the grading run. The four-worker run ended after 231 seconds with peak proportional resident memory under 186 MiB. Independent arithmetic replay reconciled all 56 runner rows, all 64 sampled slots, the rational point limits and the confidence bounds against beta quantiles.

The ordered choices and hashes are in [the freeze](frozen.json), per-case evidence is in [cases](cases/), conditional arithmetic is in [the result](result.json.gz), and the independently replayed qualified witness is in [the positive receipt](qualified_replay.json.gz). From the repository root the command `.venv/bin/python -B research/CHANGING-READINGS-20261206-001C/weighted_open/check_positive.py` recomputes and matches the qualified receipt. The earlier [registered estimator](../conditional_draw/estimator.md) gives the exposure identity for the ordinary chance of the first qualifying offer.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — unresolved offer weight | Successful | One qualified offer and a bounded uncompleted slot |
| Local direction — refining the fixed 256-tape estimate | Practically exhausted | The registered final recheck is complete |
| Broader exploration — native joining | Known alternatives | Earlier actual joins and shortest paid histories |
| Long-term goal — G18 Comparing growth laws | Capability gained | Resolves how much the unclassified weight can change this estimate |

**STOP** for this line at the registered 64 slots.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Carry the fixed-tape result into the study summary | 2/3 — useful | 3/3 — exact | Keep both intervals visible → stop at the final record | Selected · started |
| 2 | Intuition link — conditioning a first-hit sum | 1/3 — modest | 3/3 — exact | Read the unresolved-weight identity → stop at the explanation | Alternative · deferred |

The first route keeps the measured weighting and both levels of uncertainty available without another run. The second connects the correction to the law of total expectation for the resolved and unresolved contributions. Adding the verified contribution to unresolved weight times its conditional hit fraction is exact for every fixed ledger, and the replay checked both endpoint fractions on these data.

**Corrections:** None. The sensitivity refines the primary bracket quantitatively.

**Goals:** G18 Comparing growth laws.

**Assumptions:** The confidence bounds use the frozen selections as independent probability-proportional draws with replacement conditional on the original ledger.

**Scaffolds:** The 256 fixed starting layers, the 32-birth or 512-draw window, and the registered signed reading and paid matching criteria determine the scope of the estimate.
