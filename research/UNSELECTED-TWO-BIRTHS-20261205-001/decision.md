# The first birth kept the four-name reading open in all 100 histories

**Zero of 100 unselected two-birth histories formed and then used the specified four-name knot.** Each history began with all 16 readings of (3,22,28,24) available. All 100 first births left all 16 available. The sample therefore contains no first formation on which to measure the chance of immediate reuse. [Frozen question and seeds](preregistration.md) · [Sealed counts](../../artifacts/UNSELECTED-TWO-BIRTHS-20261205-001/UNSELECTED-TWO-BIRTHS-20261205-001-E001_two_draws/result.json) · [Independent reconciliation](independent/reconciliation.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Two unselected accepted births in each history | Completed all 100 histories | From the same physical stage through birth 23, the 100 seeds generated 649 raw proposals, 61 syntax redraws, 388 gate refusals and 200 accepted births. |
| Formation and use of the exact quartet | 0/100 first formations, 0/100 full occurrences | With zero first formations, zero histories reached the twelve second-birth readings, the two deletion tests or the fresh-pair comparison. |
| Reuse in another stage or after a different first reading | Open | The sampler targeted no reading. The observer monitored one particular quartet and one particular pair of missing words. |
| G18 Comparing growth laws | One conditional sample measured | A hand-selected legal history passed the control calibration. The specified transition was absent from this sample under the registered held-pair weighting. |

Of the 100 accepted first births, 74 used only existing distinctions and 26 added a fresh one. The second births divided into 58 and 42 respectively. The 0.9 existing-third weight governs raw proposals. Redraws and gate refusals also affect which births are accepted. The seed list, the proposal sequence, the paying pair and every gate receipt are preserved. [All histories](../../artifacts/UNSELECTED-TWO-BIRTHS-20261205-001/UNSELECTED-TWO-BIRTHS-20261205-001-E001_two_draws/draws.json.gz)

After the second birth, 99 histories still admitted all 16 words. The remaining one, seed 202612050363021, first added (9,26,27), then (3,22,28) on paying pair (3,22) from the starting knot (3,14,22). The second birth explicitly requires 3, 22 and 28 to be mixed. This rules out exactly 0000, 0001, 1110 and 1111 regardless of the fourth value. The resulting 12-word reading already restricts a proper three-name subset. It fails the four-name knot test. [Signed readings for both births](../../artifacts/UNSELECTED-TWO-BIRTHS-20261205-001/UNSELECTED-TWO-BIRTHS-20261205-001-E001_two_draws/readings.json.gz)

The chosen (5,22,28) then (3,24,30) sequence passed the same two cuts and paid comparisons as an excluded positive calibration. The recorded different sequence beginning with fresh 31 preserved all 16 old words. The referee independently reconstructed proposal order, all 200 accepted births, all 572 distinct stage-and-offer gate receipts, and every realized quartet value. The sample measures this fixed starting stage and weighting. [Calibration](../../artifacts/UNSELECTED-TWO-BIRTHS-20261205-001/UNSELECTED-TWO-BIRTHS-20261205-001-E001_two_draws/calibration.json.gz) · [Independent replay](independent/replay.py)

**Next step:** Research directions — No next action selected. STOP after two accepted births on each of the 100 registered seeds.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a birth using 30 settle 27 without containing it? | 3/3 | 3/3 | Use the 302 surviving inputs found in the ordered study and test its 200 eligible offers. Stop at the first verified indirect resolution or exhaustion. | Alternative · deferred |
| 2 | How much weight do first births forming the earlier quartet receive? | 2/3 | 3/3 | Account for the 2,472 eligible old-name offers and 112 fresh-third choices from the saved stage through 23. Stop at a checked exact first-birth probability. | Alternative · deferred |

The first question uses a measured dependence between the two grown names. [Surviving-input study](../SURVIVING-INPUT-25-20261205-001/decision.md)

The second would resolve the sampling denominator. For each triple sum the probabilities of its eligible paying pairs, apply the registered accept/refuse law and normalize by total accepted proposal weight. An old-name alias and a fresh-third choice have different weights. This is the usual conditional distribution of an accepted draw. [Aldridge, rejection sampling](https://mpaldridge.github.io/math5702/lectures/L14-rejection.html)

**Corrections:** None.

**Goals:** G18 gained a sampled measurement of the specified two-birth transition and identified first formation as the condition never reached.

**Assumptions:** A384 fixes the start, 100 seeds, two births, 0.9 raw existing-third weight and watched quartet.

**Scaffolds:** The 23-birth prefix and target reading were supplied. Neither of the following two births was selected for it. Both versions of the design advisor returned the usage limit. A separate referee calibrated and reproduced the observations.

From the repository root, run `.venv/bin/python -B experiments/UNSELECTED-TWO-BIRTHS-20261205-001/UNSELECTED-TWO-BIRTHS-20261205-001-E001_two_draws/run.py run` to reproduce the 100 histories.
