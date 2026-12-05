# A holder settled on surviving inputs in five cases

**None of the remaining 1,674 offers both settled the holder on a surviving starting input and needed the earlier four-name relation in the two registered deletions.** Five offers did settle an open holder on the same input. The closest, (5,27,30), did so for 188 distinct starting inputs across the two observed readings. Both deletions restored the lost words, and both also restored them through words the earlier relation allowed. [Frozen question](preregistration.md) · [Sealed search](../../artifacts/SURVIVING-INPUT-25-20261205-001/SURVIVING-INPUT-25-20261205-001-E001_fixed_input/result.json) · [Independent referee](independent/decision.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Both registered requirements | Exhausted | Of the 1,674 alternatives at birth 25, 368 were legal and 1,306 were refused. Twelve readings per legal offer produced 18 new four-name knots. |
| Dependence on the earlier quartet | No suffix case passed both deletions | Twelve new knots reopened in both cuts. For each of those twelve the lower-knot deletion still admitted a restored word after the old quartet was reimposed. No suffix case reached the paid comparison. |
| A holder changing on a surviving input | Verified in five cases | Ranks 1,232, 1,234, 1,244, 2,143 and 2,154 had two prior holder values on identical starting inputs and retained values, then only one. Four reopened in only one cut. Rank 1,244 reopened in both. |
| G18 Comparing growth laws | A finite boundary identified | Together with the preceding 834 offers, this covers all 2,508 old-name offers and all 580 lawful ones from this parent. The sole fully controlled use of the old quartet was at rank 834, where all 28 inputs supporting a lost word were erased. |

## How the closest birth worked

On (3,22,28) equal to 000, exactly 388 complete starting inputs were available before (5,27,30). Holder 27 was open on 94 of them. On all 94, distinctions 5 and 30 were already 1. The new knot required mixed values, so it fixed 27 to 0. On each such input the earlier and later complete states can agree on all 30 other distinctions. Of the other 294 inputs, 153 already required 27=0 and survived, and 141 required 27=1 and lost every continuation. Complementing all the values gives the same three counts on 111. Across these two readings, growth therefore settled 27 on **188 surviving inputs** and erased **282**. [Literal states and complete counts](explanation/nearest.md) · [Independent input enumeration](independent/nearest_inputs.json)

The old quartet (3,22,28,24) and the new (3,22,28,27) even have identical 14-word tables. To see why the new restriction can nevertheless survive reimposing the old one after a deletion, take the restored new word 0001. When birth 24 is removed, the old quartet can read its allowed word 0000 with (5,30) equal to (0,1). When lower knot (3,14,22) is removed, that same old word permits (5,30) equal to (1,0). The new ternary knot can admit holder 27=1 in either case. Each cut also admits restorations on the formerly forbidden word 0001. These are exact alternatives in the cut, and the reverse signs give 1110. [Complete cut partitions](explanation/nearest.json)

Before the new birth, each earlier knot mentioned at most one of the four grown distinctions. Once the 27 starting values are fixed, the available signs for those four distinctions can thus be combined independently. All 23,736 states across 8,608 realized starting inputs satisfy that description. This explains why a single new birth that settles a free holder on a surviving input from this parent must itself contain the holder. The elementary product of the separate allowed sets is the connection to the literature's factorization of local constraints. [Proof and finite check](explanation/argument.md) · [Kschischang, Frey and Loeliger](https://www.isiweb.ee.ethz.ch/papers/arch/aloe-2001-1.pdf)

The closest birth creates a different starting point for testing indirect dependence. On **302** complete starting inputs, 27 and 30 each still admit both values after (5,27,30), but one of their four combinations is gone. Before that birth all four were possible. These inputs are disjoint from the 188 direct resolutions above. [Joint readings](explanation/partner_reading.json)

**Next step:** Research directions — No next action selected. STOP at the registered exhaustion of this parent and its 12 readings.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a birth using 30 settle 27 without containing it? | 3/3 | 3/3 | At the stage ending in (5,27,30), test the 200 eligible old-name offers containing 30 and omitting 27 on the 302 inputs. Require that removing the joining knot releases 27 on the same surviving input. Stop at a verified case or exhaustion. | Alternative · deferred |
| 2 | How much weight do first births forming the earlier quartet receive? | 2/3 | 3/3 | At the saved stage through 23, account for all 2,472 eligible old-name offers and the 112 fresh-third choices under the registered weighting. Stop at an independently checked exact first-birth probability. | Alternative · deferred |

I would pursue the first question. It tests a distinction absent from the later birth, and the 302 inputs demonstrate the joint restriction it requires. Register the independent fresh-pair comparison before scoring a new birth. The second question calibrates the [separate sample of 100 histories](../UNSELECTED-TWO-BIRTHS-20261205-001/decision.md) and addresses why it never reached the conditional reuse test.

**Corrections:** None. The earlier controlled rank-834 result stands.

**Goals:** G18 distinguishes resolution on a surviving starting input from dependence on one particular earlier relation.

**Assumptions:** A383 fixes equality of all original values and the retained triple between actual completions. Each intervention has its own restored states.

**Scaffolds:** One independently grown layer, a fixed upper history, 12 watched readings and the inherited private comparison. Neither program-advisor version was available. The independent referee checked the equivalence of the two- and three-copy tests for the scored condition, all 1,306 refusal proofs and all 4,416 tables.

To reproduce the primary, run `.venv/bin/python -B experiments/SURVIVING-INPUT-25-20261205-001/SURVIVING-INPUT-25-20261205-001-E001_fixed_input/run.py` at the repository root. The [referee record](independent/decision.md) gives the separate replay commands.
