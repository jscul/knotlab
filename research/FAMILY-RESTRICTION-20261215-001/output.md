# No negative output at an odd entrance through four payments

**Verdict.** The planned operation fails a stronger preliminary check. At a fixed odd entrance **every** internally scheduled path through four payments leaves all 62 mixed six-letter words possible among the missing words on the latest issue. This includes paths spending all original names. The two alternatives cannot implement copying versus forced absence of odd words. There is no such operation here to transfer or price. [Proof by backward fillings](operation.md) · [Fixed comparison](test.md)

## What was counted

A named path specifies actual unordered pairs of living names. A comparison orders two such paths. They have the same named pairs except at one payment before the last. There they share one payer but use different partners. Both final pairs are literally the same two names. Prefixes must preserve at least one missing word at each of two original entrances. At a fixed original exterior only one of these entrance parities is available. We do the check separately for both. An issue's response retains *all* its mixed words permitted at that entrance, with its internal companions free and no change of the original exterior.

| Number of payments including output | Named paths before testing | Named paths legal at both entrances | Ordered named comparisons before testing | Legal comparisons | Legal comparisons replacing all six on both sides |
|---:|---:|---:|---:|---:|---:|
| 1 | 15 | 15 | 0 | 0 | 0 |
| 2 | 675 | 675 | 4320 | 4320 | 0 |
| 3 | 61425 | 61425 | 1179360 | 1179360 | 0 |
| 4 | 9398025 | 8680905 | 360884160 | 323667360 | 542160 |

At four payments the final two columns contain 1112 and 23 classes respectively under consistent renaming by birth and use. Of the 23, eight change the birth origin of the partner. Four classes, 64800 ordered named comparisons, give unequal readings. **All** of those compare copying with permitting the positive answer at either entrance. None force the negative. Requiring full turnover alone is a strong limit. Six of eight payer slots must then spend the original names. Neither alternative partner can be original, because it would still be alive on the other history.

**An informative failure.** Number the old names 1–6. Pay (1,2) and (3,4), issuing 7–12 and 13–18. Change only the third payment between (7,13) and (7,8). Finish with (5,6) on both histories. The first version copies the old answer. The second gives the positive response even at the even entrance. The [direct calculation](output.json) verifies all permitted weights. This is the opposite direction from the registered suppression requirement. It suggests a different use, which would need its own check. A refusal alone has not created anything. No particular setting, input letter or steering decision is supplied as a consequence of a failed meeting.

## Coverage and checks

At each step all living names from one birth are interchangeable. The [primary calculation](output.py) chooses every unordered pair of origins with live slots, weighting each history by the product of the numbers of slot choices. To generate a comparison from the first path, designate the common payer, then choose a replacement partner already living at the change and still unspent at the end of that path. These are exactly the names available for the change while keeping all other payments fixed. There are two choices for which name is common in a same-origin pair, with equal mathematical result. At distinct origins try both orderings. Checking a second history by its origin sequence is justified by a consistent assignment of slots in order of first use. The changed partners remain identified across the comparison. No independent relabelling of subsequent pairs is allowed. The [independent census](census/README.md) instead constructs a common continuation after specifying the three names of the change.

Reading final weights is exact because all permutations of the latest six preserve the relation. At odd entrance the full list is 1–5 on every path. At even entrance the only nonempty lists are 2,4 and 1–5. The ordinary and moved transfers of the earlier study reproduce the two response types. A false prediction of forced even support on the proposed alternate path is contradicted, for instance, by weight one at odd entrance. The counts here are not draw probabilities. A prescribed operation with a paid common receiver was the gate for running the extra continuation.

The pilot through length three ran in 0.02 seconds using 14,904 KiB. At most ten choices of birth groups per final extension gave a linear estimate below 0.3 seconds with margin for a more expensive projection. The complete run with raw and legal comparison counts took 0.08 seconds and 29,708 KiB capped at 512 MiB. [Receipt comparison](check_b.py) · [Referee](review/output.md).

~~~sh
r=research/FAMILY-RESTRICTION-20261215-001
prlimit --as=536870912 -- python3 -B "$r/output.py" | cmp - "$r/output.json"
python3 -B "$r/check_b.py"
~~~
