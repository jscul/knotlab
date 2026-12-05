# A later birth uses a lower-dependent knot while the same input survives

At the 130th offer, growth could add (2,15,28) as birth 28. It used the four-name knot made at birth 27 to settle grown distinction 28. Before the birth all 16 words on (5,10,28,19) occurred. After it exactly 0101 and 1010 were impossible, and all eight words remained on every choice of three names. Each lost word had 84 complete original inputs. All 168 inputs survived. On each of them both letters of 28 had been possible, and the birth left just one. [Sealed search](../../artifacts/REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use/result.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Next birth using a lower-dependent knot | **Status:** Successful | First controlled use at offer 130 |
| Preserving the input while settling the holder | Established for both signs | All 84 plus 84 supporting inputs survive |
| Freely selected growth on other layers | Unresolved | One fixed parent and ordered offers |
| G18 Comparing growth laws | Capability gained | A derived restriction can settle a later answer on the same complete input |

The original inputs are the full assignments to the independently grown layer’s 27 distinctions. On the 84 that admitted 0101, the birth left 28=1. On the other 84 it left 28=0. On every complete state with the losing letter, flipping only 28 gave a state that survived. For example, on one complete original input, the two old states differed only at 28. The other 30 values could stay just as they were. Across the *whole* parent the number of possible original inputs fell from 6,008 to 5,840. Those 168 lost inputs were different from the 168 just described. [Signed input census](../../artifacts/REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use/original-inputs.json.gz)

## How a missing possibility does work at the next birth

Try the forbidden word 0101 on (5,10,28,19). This sets 5=28=0 and 10=19=1. The earlier four-name knot on (5,10,15,19) ruled out 0111, so 15 must be 0. A second requirement comes from two earlier knots. Birth 24, (5,22,28), requires 22=1 when 5=28=0. The starting knot (2,10,22) now requires 2=0. The proposed values would give birth 28 the triple (2,15,28)=000. Its three letters must include both values, so no completion works. Reversing all the letters explains 1010.

The old four-name knot and the new birth alone permit the lost word by setting 2=1. The two earlier knots involving 22 explain why that alternative is unavailable. Their four-name reading on (5,10,28,2), the old four-name knot and the new birth together give exactly the 14 observed words on the target. The larger set of six-name combinations also depends on the rest of the history.

## Which deletions undo the new result?

Keep the final birth. Remove just source birth 27, (15,19,27), and both target words return. In a separate history remove just the starting knot (6,15,19), and both return again. Why credit the old four-name knot itself? In each shortened history every restored 0101 requires *exactly* the previously excluded source word 0111. Every restored 1010 requires 1000. Forbidding just those two original words again rules out every restoration. Here is why the last check matters. An earlier offer, (0,21,28), passed both deletions on another reading but also admitted restorations through allowed original words 0011 and 1100. That case had another explanation. [Both deletion tables](../../artifacts/REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use/readings/rank-130.json.gz) · [Earlier case with an alternative](../../artifacts/REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use/readings/rank-054.json.gz)

In the paid comparison the very same final birth used (15,28). Births 11 and 16 already held that pair. It remained a legal payment in the actual history and the three private branches. After re-adding the starting knot and the true source birth, both target words were excluded. Independently replacing the source birth, or omitting the starting knot with the true source birth present, restored each signed word on the exact complete real state supplied by its corresponding deletion. The entire 16-word reading agreed in each matched branch. [Paid comparison with complete states](../../artifacts/REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use/controls/rank-130-h28-s2-0101.json.gz)

The stopped search checked 130 distinct payable offers, of which 21 were lawful and 109 failed the whole-stage gate. Of 336 four-name readings after lawful births, four lost a complementary pair. One passed the full test, one had another explanation in both cuts, one passed only one deletion and one passed neither. The other 70 offers in the registered window of 200 were left untested. The growth law admitted the witnessed birth. Discovery used a fixed order. Its frequency across freely sampled starting layers remains open. [Prospective design](preregistration.md)

**Next step:** Continue — selected #1. Finish the explanation of the two earlier requirements and their reliance on the original input. The search stops at the verified witness.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Explain how the two earlier restrictions jointly force the answer | 3/3 | 3/3 | Read the small joint table, check all original inputs and the free proposer’s support for this particular path → exact account of the witness | Selected · started |
| 2 | Seek a repeat on a newly sampled starting layer | 3/3 | 2/3 | Select a grown source by its formation alone, before its later uses, and freeze a paid comparison valid for that new history → controlled repeat or a predeclared sample limit | Alternative · deferred |

**STOP** for the one-parent existence search. Direction 1 converts the result into an explanation that can be checked on paper and shows which earlier requirements a repeat would need. Its classical counterpart is eliminating unobserved letters from simultaneous Boolean constraints. Direction 2 would test transfer beyond this chosen history. A source-selection and payment rule fixed before seeing later growth is the outstanding design choice for that study.

**Corrections:** None to the registered test of the later birth. The earlier study records the premeasurement correction to its sponsor construction.

**Goals:** G18 gains an example where growth reuses a lower-dependent restriction and settles an answer while the complete starting input survives.

**Assumptions:** A387 records the selected source, offer order, one-letter replacements and exact reinstatement test. Both advisor versions returned the account usage limit. Independent implementations checked the gates, paid payments, signed intervention and original-input census.

**Scaffolds:** One independently grown starting layer, one saved prefix, an ordered offer window, 16 chosen readings, and a private payment using three fresh distinctions. Selection of input and output names is a reading of the relation.
