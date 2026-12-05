# Free growth passed a marked exclusion through two generations

**Birth 114 is a verified two-generation use on a second independently grown lower layer.** Birth 99 had made a reading on (0,1,45,10). We marked it before the new growth. On the second fresh continuation, birth 104 introduced distinction 60 on the pair (17,19). Its first subsequent use, at 114, freely drew the pair (17,60) and the existing third distinction 58. The resulting knot (17,58,60) excluded 0000 and 1111 on (60,1,45,10). All 24 complete original inputs per sign survived. On every losing full state, reversing 60 alone sufficed. Birth 104 was the sole previous knot containing 60. [Full chronological witness](witness.json) · [Replay](witness.py)

## What the deletions tell us

| Change to the winning history | Original inputs allowing each final word again | Reimposing only the reading at 99 | Reimposing only the original reading |
| --- | ---: | --- | --- |
| Keep the history intact | 0 | Excluded | Excluded |
| Omit 99, or use its matched fresh pair | 32 | All excluded | All 32 still possible |
| Omit 18 alone or 22 alone | 0 | Excluded | Excluded |
| Omit 18 and 22 together | 16 | All excluded | All excluded |
| Remove the starting knot (1,11,21) | 6 | All excluded | All excluded |
| Remove birth 13, which introduced distinction 28 | 2 | All excluded | All excluded |

The original reading on (0,1,6,10) had excluded 0101 and 1010. At 99, the intermediate reading excluded 0111 and 1000. For final word 0000 the returning intermediate word was 1000. Its original reading was 1000 in the immediate omission and 1010 in each restoring older omission. Global complementation gives the other sign. The six original inputs restored by the lower deletion and the two restored by the introducing deletion were exactly those restored at 99. For the immediate and joint omissions, 32 of the earlier 34 and 16 of the earlier 17 remained. Birth 102 had already eliminated the remaining complete original inputs in those omissions, before 60 was born. Every surviving member of each earlier returning set supported the final word. For each sign, the intact 24 and the four returning sets were all pairwise disjoint. [Signed inputs, source and birth 114](calibration/winner.json)

There is a simple constraint on when a further use can happen. Adding knots leaves a subset of the earlier allowed states when read on the earlier names. Once a deletion stops restoring a word, no later birth can bring back that word under the same deletion. This is an instance of monotonicity in classical logic. Here it explains why the inputs lost at 102 could never contribute at 114. It gives a necessary test; the actual birth and controls supply the evidence for transfer. [Stanford Encyclopedia of Philosophy, section 1](https://plato.stanford.edu/archives/Spr2012/entries/logic-nonmonotonic/)

The intact history and all nine distinct comparison histories retained every actual future payer and passed the check at every retained birth through 114. The recorded comparison has eleven named roles because two use the same intact reference. The starting-knot omission inherits its earlier payment on (13,21) at birth 15. At 99 its separate local fresh-pair comparison used the original third, 11, with two private distinctions in place of the drawn pair. The two private distinctions admit an extension of every real state allowed by the literal omission. [Source and paid histories](source/group-6-b99.json.gz) · [Independent replay](independent/decision.md)

## How a free offer did it

Before 114, when distinctions 1,45,10 all read zero, earlier knots forced 17 and 58 to zero. Distinction 60 could still take either value. The new knot forbade three equal values, forcing 60 to one. Reversing the three fixed values gives the exclusion of 1111. Every allowed state losing its old value of 60 could flip only that distinction, since 17 and 19 were already opposite in its only prior knot (17,19,60). The 24 supporting originals per sign all survived with the original 27 names and the entire rest of the grown state fixed. [Witness and conditional states](witness.json)

The growth history exposes an additional distinction between dependence on a birth and dependence on its reading. Growth introduced 58 at 100 and used it at 107 in (7,21,58). After the search stopped, we removed just 107. All seven subsequent actual payers still passed. Both final words returned on exactly their original 24 inputs per sign. Reimposing only the two exclusions that 107 had made on (58,1,45,10) removed all of them. When we removed 99 instead, reimposing the same reading at 107 left 23 of its 32 returning originals per sign. In each older restoring omission it left zero. This last comparison shows precisely where a single linear explanation of the winning history falls short. The separate private-pair test in the registered experiment is at 99. [Post-outcome deletion and returning sets](witness.json)

We also checked each of the 30 starting knots individually on the final allowed states. Seven deletions restored both words. For exactly one of those seven, the preregistered (1,11,21), adding either earlier reading alone eliminated every restoration. The matched payment history is verified for that designated knot. The other six are comparisons of the allowed states. [All 30 signed deletions](scoring/lower_at_114.md)

## What the sample covers

The source was an independently grown 30-knot lower layer whose intermediate reading at birth 99 was already known. The earlier enumerated witness used a different lower layer with 32 knots. All post-99 offers in this experiment came from the registered proposer with its 9/10 existing-name preference. The new holder, its partners and its birth were selected by growth. All four slots of the marked reading were scored at every direct use of a previously born eligible holder. The signed controls, available payer and full stage were fixed ahead of the new draws. [Registration](preregistration.md)

| Fresh continuation | Accepted births reached | Target readings using a holder born after 99 | Exact complementary losses | Met both generations and all controls |
| --- | ---: | ---: | ---: | ---: |
| First | 96 | 244 | 5 | 0 |
| Second | 15 | 12 | 2 | 1 |

There were 482 offers over the two reached streams. All seven exact losses on post-99 holders preserved the original inputs. Birth 107 passed the immediate test alone. On the first stream the introducing-birth comparison could no longer pay at 105. The remaining six streams and the rest of the second stream were unopened under the first-witness rule. The 360 additional target readings using holders already present at enrollment yielded six exact losses, including one immediate-only use. The result establishes conditional finite existence under unsteered later growth; the frequency across independently enrolled lower layers remains open. [Summary of the reached sample](../../artifacts/FREE-TWO-GENERATION-20261205-001/FREE-TWO-GENERATION-20261205-001-E001_free/summary.json)

Reproduce from the workspace root with `.venv/bin/python -B research/FREE-TWO-GENERATION-20261205-001/witness.py` for the source, 114 physical prefixes, input sets and birth-107 comparison. The primary scorer and independent implementation replay the two reached streams. Historical calibration recovered the offered positive and the immediate-only, older-only and neither outcomes on prior prefixes. Both advisor models reached their usage limit before the freeze; independent source, chronology and endpoint checks were performed. [Calibration](calibration/assessment.md) · [Independent record](independent/decision.md)

## Final report as sent

2026-12-05 15:29 PST

**Yes. On a second independently grown lower layer, a freely drawn knot needed both a reading made by growth and the earlier knots that sustained it.** We marked the reading at birth 99 before distinctions 58 and 60 existed. Birth 104 introduced 60. Its first later use came at **birth 114**, when growth drew `(17,58,60)` on the pair `(17,60)`. The first continuation ran 96 births. The second reached the witness on its 15th birth, and the search stopped. [Full history](https://github.com/jscul/knotlab/blob/main/research/FREE-TWO-GENERATION-20261205-001/witness.json) · [Independent replay](https://github.com/jscul/knotlab/blob/main/research/FREE-TWO-GENERATION-20261205-001/independent/decision.md)

Just before 114, whenever distinctions 1, 45 and 10 were all zero, earlier knots forced 17 and 58 to zero. **60 could still be zero or one.** The new knot forbade three equal values, so 60 had to be one. Reversing all the values explains the other loss. This removed exactly `0000` and `1111` on `(60,1,45,10)`. All **24 original inputs per word** survived, and in every affected state 60 could flip alone. [Checked mechanism](https://github.com/jscul/knotlab/blob/main/research/FREE-TWO-GENERATION-20261205-001/calibration/winner.md)

| Scope | Verdict | What the deletion showed |
| --- | --- | --- |
| Reading made at 99 | Needed | Removing 99 restored each word on 32 original inputs. The matched fresh-pair control agreed. |
| Older births 18 and 22 | Jointly needed | Removing either alone restored zero. Removing both restored 16 inputs per word. |
| Starting knot `(1,11,21)` | Individually needed | Removing it restored six inputs per word. |
| Birth 13, which introduced distinction 28 | Individually needed | Removing it restored two inputs per word. |
| G18, comparing growth laws | Capability gained | Both generations mattered at a freely drawn birth on a second lower layer. |

The restored inputs were different from the 24 intact inputs. Reimposing just the restriction made at 99 closed every restoration. In the three older deletions, reimposing just the original restriction also closed every restoration. All nine distinct comparison histories accepted the actual later payers. Checking all 30 starting knots individually, seven deletions reopened both words. Only `(1,11,21)` had all its restorations closed by either earlier reading alone. [Signed deletion checks](https://github.com/jscul/knotlab/blob/main/research/FREE-TWO-GENERATION-20261205-001/decision.md)

**Next step:** Research directions. I’d prioritize **#1**. We chose this lower layer because its reading at 99 was already known. Choosing the layer before that reading exists would test whether growth supplies the whole sequence in one history.

| # | Direction | Payoff | Concreteness | First step → stop | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Enroll the lower layer before either reading forms | 3/3 | 2/3 | Mark the first qualifying reading as it appears → one verified transfer or eight starts, counting starts that produce no source | Recommended |
| 2 | Test whether the reading at 114 can itself be reused | 3/3 | 2/3 | Fix its deletion and fresh-pair controls before new growth → one deeper witness or eight 96-birth continuations | Alternative |

**Corrections:** None. Both advisor models reached their usage limit. The independent checker verified all 482 offers and 616 tested readings.

**Goals:** G18, comparing growth laws, now has a two-generation witness whose final birth was freely drawn.

**Assumptions:** The result is conditional on one previously identified source and the registered 9-in-10 preference for existing distinctions. Its frequency across lower layers remains open.

**Scaffolds:** A401 records the chosen source, four-name reading and matched controls.

**Basket:** #1 is B381. #2 is B382.
