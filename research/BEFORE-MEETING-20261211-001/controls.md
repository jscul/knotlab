# Would keeping the unused inputs resolve the tie?

**No.** In the five-knot start at the return at 4, growth can legally use 87 with 85 to finish 157, then 125 with 123 to finish 159. Neither step takes away the meeting of **125 with 87**. Now 157 and 159 have never been used. Their proposed product also passes, with the same partner 77. The original rule refuses their meeting. Requiring both inputs to be unused would discard the legal answer. Even advancing just one of them suffices.

## What was checked

The [control](controls.py) takes the two series of advances identified in the [argument](proof/proof.md). It uses their roles to **generate challenges**. For each trial it runs the earlier reader afresh on all physical knots, including the two hypothetical knots. Both ways of reading earlier choices give the same marked pairs, first return and requirements as before. The comparison has just one arrow from the proposed V to the trial result. The old reader returns that result with the true H. The counts here concern this family. The [exhaustive check](replay/replay.md) counts all trials at 4 and 8 separately.

| Return | First input choices | Second input choices | Pass and return the same H | Also pass the indirect test | Offered by the law |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 | 20 | 2 | 40 | 38 | 1 |
| 8 | 56 | 4 | 224 | 220 | 1 |
| 16 | 80 | 8 | 640 | 632 | 1 |

Each row holds separately in **both** starts. At 16 the test covers this family only. Across the six cases this checks 1,808 different proposals with the original readers. All pass the [three-generation test](../WRITTEN-CHOICES-20261211-001/uses.md) on the **prospective** pair of H and the result. The separate [indirect test](../WRITTEN-CHOICES-20261211-001/proof/proof.md) excludes just the first V advance in each series. H made that advance directly, so there are only two uses from H to the proposed result. Neither test of the prospective pair asserts that the pair has already been written. The two tests were proved equivalent on actual legal claims.

Initially just the true pair has both inputs unused within this family. For each case we advance one input first, then in a separate test the other, then in a third test both. On all 18 changed stages the untouched rule still offers the original pair alone within the enlarged family. The unique pair of unused ends within that family passes the comparison and fails eligibility. For these delayed stages we check the two competing proposals, without recounting all passing trials. Each extra knot and the actual meeting and finish are checked on their immediate prefixes. The advance using the finished product is offered in every case.

## One more letter shows the limit

Use 129 as the proposed product's name in each copy. On 1, 5, 21, 65, 125, 129 the proposals with 87 and 85 both lose just 011110 and 100001. With the same 125 they agree on every word the [whole comparison](../WHOLE-CHOICE-20261211-001/relations.md) asks about. Now observe 87 as well.

| Names in order | Word | 125 with 87 | 125 with 85 |
| --- | --- | --- | --- |
| 1, 5, 21, 65, 125, 87, 129 | 0000110 | Impossible | Possible |
| Same | 1111001 | Impossible | Possible |

The two opposite words are checked on the physical knots. When 125 and 87 are both opposite 1, their product must be opposite 1 too. If 85 takes the place of 87, the value assigned to 87 no longer suffices. The same distinction holds at 8 and 16 and in the other start. This observation can tell us which pair **was put into a trial**. Both copies were made by the observer. Before the meeting, neither has a result for growth to inspect.

On just the four names 1, 125, 87 and 129, the actual trial loses 0110 and 1001. The trial with 85 allows all 16 words. The checker enumerates these four-letter readings at both signs in all six cases and checks K1–K3 on the constrained relation. These are finite comparisons. No assertion about sources at infinity enters.

## Reproduction

From the repository root run the [checker](controls.py) with a 384 MiB address-space cap. The first command took 0.15 s. Allowing for 16 times as many trials and roughly 16 times the work per trial at 16 put the six checks on the scale of a minute. The complete control took 6.83 s, about 25 MiB resident. [Saved names, words and orders](controls.json)

```sh
PYTHONPATH=tools prlimit --as=402653184 .venv/bin/python -B research/BEFORE-MEETING-20261211-001/controls.py --pilot
PYTHONPATH=tools prlimit --as=402653184 .venv/bin/python -B research/BEFORE-MEETING-20261211-001/controls.py
```
