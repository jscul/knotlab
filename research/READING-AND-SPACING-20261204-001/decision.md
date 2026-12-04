# Can growth bind on its own reading again, and how far away is what it needs?

At the closest saved continuation, **zero of 287,568 one-birth offers legally turned the new distinction into a reading**. In the separate spacing test, **three original knots indispensable to one freely grown binding each lay at bond distance three from the holder at all three of their places**. The two results concern different stages. [Frozen design](preregistration.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| One legal birth after the saved continuation | Obstructed at this stage | The two determining offers each destroy an older three-place word required by the gate |
| Intrinsic spacing in the three confirmed histories | Successful on the grown start | Three of five indispensable starting knots have all three members at bond distance three |
| Wider exploration of repeated binding | Unresolved | 124 legal offers resolve one older input word while ambiguity survives elsewhere |
| G1 Space from a law and G18 Comparing growth laws | Capability gained | Deletion dependence can cross immediate contact under free growth |

## What the one-birth census settled

The older inputs are the distinctions present before birth 200, numbered 0 through 91. Birth 200 first used the earlier reading held by 37 and introduced 92. In the continuation selected before the test, two states after birth 600 could still have identical older inputs and opposite values of 92. The proposer had 1,221 distinct held pairs. They supported 286,347 distinct unlaid offers on old names and 1,221 offers with one fresh name. Each has positive proposal support at either original weighting. These are counts of distinct offers. [Census and assignments](../../artifacts/READING-AND-SPACING-20261204-001A/READING-AND-SPACING-20261204-001A-E001_next_offer/census.json) · [Independent replay](../../artifacts/READING-AND-SPACING-20261204-001A/READING-AND-SPACING-20261204-001A-E001_next_offer/verification.json)

Nineteen pairs of complete states cover all but two of the old offers. For each covered offer there is a pair whose two states both satisfy the new knot and still disagree on 92 at the same earlier input. For a fresh offer each state extends by setting the fresh value opposite one member of the offered pair. Those certificates suffice to exclude all these offers for the joint question, including offers whose gate status was never needed.

| Offer that determines 92 before the gate | Older triple on which 011 and 100 disappear |
| --- | --- |
| (8, 53, 92) | (0, 61, 69) |
| (37, 84, 92) | (0, 17, 32) |

The two older names in either offer agree on every earlier input where both values of 92 had been possible. At such an input the new constraint leaves 92 opposite their shared value. It settles the ambiguity while preserving that input. **Other, already unambiguous inputs disappear.** The old triples displayed above go from eight allowed words to six. Those mixed words are required even on a written not-all-equal knot. Adding subsequent knots can only shrink the old projection, even if a new name is introduced. Therefore **these two particular offers are permanently refused in every legal continuation of this endpoint**. Whether another offer could later become determining is a separate question. No later use or birth-200 deletion control was triggered in this census. [Input-loss witnesses](../../artifacts/READING-AND-SPACING-20261204-001A/READING-AND-SPACING-20261204-001A-E001_next_offer/raw_support.json)

### What transferred from the earlier success

The prospective predictor asks what the birth does on just one known ambiguous older input. It predicts completion if the offered triple must be all equal on every extension with one output, and some extension with the opposite output can satisfy the offer. The rule calls 1,468 offers at the earlier calibration where one complementary pair of inputs was ambiguous. It contains all nine legal determining offers there. At the closest continuation it calls 3,850 offers. Both raw determining offers are among them. Of the 3,850, **124 pass the whole-stage check and zero determine the reading on the full older input pool**. For example, (1,24,175) settles the selected input and preserves two opposite outputs on another. The raw predictor also distinguishes the 27,032 offers that eliminate the reference input altogether. This comparison is the reason to retain the wider input test. [Prospective prediction and counterstates](prediction.json) · [Implementation](prediction.py)

## Which lower knots are beyond immediate contact

Distance is measured on the intact pre-use stage. It is the number of distinctions in the smallest knot containing holder and member, minus one. Thus two distinctions have distance two when a three-place knot contains them. On these stages every measured pair itself is free. For distance three the procedure checked every third distinction, then displayed a four-place knot. Every such witness allowed 14 of 16 full words and all eight words after any single erasure. For example, on (0,4,9,37), only 0101 and 1010 were missing. Without any of the four distinctions the restriction disappears. The measurement uses the actual holder inside the history; the previous deletion comparison uses a separate reference copy to read its value. [All measured projections](../../artifacts/READING-AND-SPACING-20261204-001B/READING-AND-SPACING-20261204-001B-E001_intrinsic_spacing/measurements.json) · [Separate verification](../../artifacts/READING-AND-SPACING-20261204-001B/READING-AND-SPACING-20261204-001B-E001_intrinsic_spacing/verification.json)

| Original history and use | Necessary starting knots | Knots whose three places are all beyond immediate contact |
| --- | ---: | ---: |
| Grown layer, birth 228, holder 37 | 5 | 3 |
| Plain layer, birth 86, holder 27 | 2 | 0 |
| Plain layer, birth 268, holder 33 | 1 | 0 |

The three are (2,9,21), (0,9,22), and (6,17,20). Deleting any one released the binding through the selected five-input reading. Across the fixed eight knots there were 24 place occurrences and 18 distinct holder/member pairs. Six distinct pairs had distance two and twelve had distance three. Both plain examples contain individual places at distance three. Each indispensable plain knot also contains at least one immediately contacting place.

After the primary counts, the same question was checked across every archived inclusion-minimal reading of the grown holder at that use. **216 of 217 need at least one starting knot whose members are all at distance three.** The other reading needs no starting knot individually. The original three distant knots alone account for 214 readings. Two further readings need (6,16,25); its one as-yet unmeasured place, 25, is at distance three from 37. The two minimal readings of the birth-86 plain example both give zero wholly distant knots. One reading was measured for the other plain start. The extra pair belongs to the sensitivity check and is excluded from the primary denominator of 18. This establishes dependence beyond immediate contact on this finite history. It supplies neither a growing sequence of distances nor a second repeated binding.

## Reproduction

Run from the repository root with the shared Python environment. The source families and their identifiers are printed by the commands. The prediction replay evaluates the full registered class of 3,850 offers.

```bash
a=experiments/READING-AND-SPACING-20261204-001A/READING-AND-SPACING-20261204-001A-E001_next_offer
b=experiments/READING-AND-SPACING-20261204-001B/READING-AND-SPACING-20261204-001B-E001_intrinsic_spacing
.venv/bin/python -B "$a/verify.py"
.venv/bin/python -B research/READING-AND-SPACING-20261204-001/prediction.py --gate-limit 3850
.venv/bin/python -B "$b/verify.py"
.venv/bin/python -B research/READING-AND-SPACING-20261204-001/independent/check.py --verify-all
```

Both results are finite computations with independently authored checks inside this research task. The argument that the two mixed-word refusals persist follows directly from adding constraints and the gate definition. No external replication is claimed.

**Next step:** Continue — selected: #1.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a legal first repair let a second birth complete the reading? | 3/3 | 3/3 | Exhaust the next supported offer after each of the 124 legal repairs → a controlled witness or every conditional branch classified | Selected · started |
| 2 | Does indispensable support reach bond distance four? | 3/3 | 2/3 | Examine owned controlled histories with a new holder, stopping on an exact distance-four example or exhaustion of the specified new population | Alternative · deferred |

**STOP** on the single-birth search and on the original 18 distances. Both finite questions are settled. **GO** on the additional two-birth discriminator. The 124 legal repairs give a distinct set of first choices to compare against a complete second offer menu. Their population was discovered at this checkpoint. The cost estimate is a few minutes, using the measured one-stage census. Record the successor under `TWO-FREE-BIRTHS-20261204-001` and stop at the registered conditional bound. Larger distances are scientifically important, and the current primary pairs are all exhausted at distance three.

**Corrections:** No earlier reported claim changed. The frozen one-word rule missed global determination on 124 legal offers here.

**Goals:** G18 gains a one-step obstruction. G1 and G18 gain a freely formed example of indispensable lower support beyond immediate contact.

**Assumptions:** Conditioning on one endpoint and a chosen earlier input determines the population. A distinct choice of reading was tested on the grown and first plain histories.

**Scaffolds:** The starting layer, measured input sets, and check just before use were supplied. The proposer had no target grouping. Direct-contact and four-place controls validate the spacing reading.

**Basket:** Further-reaching first meetings in the widening-roster study remain a separate spacing problem. The 124 local repairs give a direct comparison for the present repeated-binding question.

The subsequent [two-birth census](../TWO-FREE-BIRTHS-20261204-001/decision.md) exhausted all 35,714,838 ordered possibilities after these 124 first choices with zero legal determinations. [B342](../../docs/RESEARCH_GOALS.md) records the separate question about distance four on a new grown start.

## Final report as sent

2026-12-04 11:55 PST

**Both studies are complete. Free growth produced a binding that needs a lower knot beyond the holder’s immediate contacts.** That is a substantive result for the topology question. Whether growth can repeat this dependence one layer higher remains open.

| Scope | Verdict | Why |
| --- | --- | --- |
| One more birth in the closest saved history | Obstructed | **0 of 287,568** possible offers legally made the distinction introduced at birth 200 readable from the earlier inputs. [One-birth census](/home/jscul/p-vs-np-contact-first/research/READING-AND-SPACING-20261204-001/decision.md:12) |
| Two births, with the first settling one specified input | Obstructed | Across all 124 such legal first offers and every possible second offer, **0 of 35,714,838** ordered pairs completed the reading legally. [Two-birth census](/home/jscul/p-vs-np-contact-first/research/TWO-FREE-BIRTHS-20261204-001/decision.md) |
| Intrinsic spacing in the three verified bindings | Verified on the grown start | **Three of five** indispensable starting knots had all three members at bond distance three from the holder. Neither plain-start binding had a whole indispensable knot that far away. [Spacing measurements](/home/jscul/p-vs-np-contact-first/research/READING-AND-SPACING-20261204-001/decision.md:29) |

At birth 228, for example, deleting the starting knot `(2,9,21)` released the binding through distinction 37. No three-place knot joined 37 to any of those three distinctions. For each one, a four-place knot did. The fresh-pair control gave **0 releases in 33 deletions**. Across **216 of 217** minimal ways of reading that same holder, at least one wholly distance-three starting knot was necessary. The remaining reading had no individually indispensable starting knot. [Deletion controls](/home/jscul/p-vs-np-contact-first/research/REUSE-GROWN-20261203-001/decision.md) · [Reading comparison](/home/jscul/p-vs-np-contact-first/research/READING-AND-SPACING-20261204-001/decision.md:29)

The prediction from the earlier success included all nine legal completions there among its candidates. At the new stage it identified 124 legal offers that settled one input, yet each left another input ambiguous. Across the two censuses, only four distinct offers ever fixed the output on *every* surviving input. Each erased a combination the law requires on three older distinctions. Those four births are permanently ruled out along this branch. Other first offers and longer histories remain open. [Prediction test](/home/jscul/p-vs-np-contact-first/research/READING-AND-SPACING-20261204-001/decision.md:25) · [Why the four offers fail](/home/jscul/p-vs-np-contact-first/research/TWO-FREE-BIRTHS-20261204-001/decision.md:14)

**Next step:** Continue — selected: #1.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test how far indispensable support reaches on an independent grown start | 3/3 — Barrier | 2/3 — Testable | Fix one controlled binding → certify a whole knot at bond distance four or exhaust its indispensable knots | Selected · awaiting go-ahead |
| 2 | Test two births that each leave the same input ambiguous | 2/3 — Substantial | 2/3 — Testable | Find complementary exclusions → a legal joint resolution or exhaustion of the chosen offers | Alternative · deferred |

**STOP** on the tested endpoint. I recommend the independent-start spacing test because it tests whether the effect repeats on a different grown layer and whether indispensable support can reach farther.

**Corrections:** None.

**Goals:** G1 gains a verified link between dependence and intrinsic spacing. G18 gains a conditional obstruction to repeated binding.

**Assumptions:** The two-birth census covers the 124 first choices that settled the same specified input.

**Scaffolds:** The starts and input readings came from the archive. Growth chose the joins. Separate implementations replayed both studies. The planned advisor review was unavailable due to its usage limit.

**Basket:** [B342 records the independent-start test](/home/jscul/p-vs-np-contact-first/docs/RESEARCH_GOALS.md:2273).

