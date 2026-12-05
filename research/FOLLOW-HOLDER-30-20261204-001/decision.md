# Holder 30 stayed open through 600 further free births

Holder 30 could still take either value on **80 of the 480 surviving original inputs** at birth 798. Five accepted births contained 30 during this continuation. Each occurred while 30 was still open, and all five preserved the exact set of allowed original inputs and holder values. The two inputs chosen before birth 198 kept their opposite, definite values through the stop. [Frozen study](preregistration.md) · [Signed history of every original input](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/signed_history.json) · [Independent replay](independent/terminal_receipt.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| A free use after global determination of 30 | No qualifying birth through 798 | Both values survived on 80 original inputs |
| Lower dependence of such a use | Untested | The required determination never occurred |
| How 30 can still change | Two grown distinctions suffice with a fixed original input | Five earlier knots restrict 30, 37 and 55 |
| G18 Comparing growth laws | Obstruction learned in one free history | Joint change can persist for 600 further births |

## What the free history did

The lower layer comprised 33 knots grown separately on 27 original distinctions. We restored all 753 raw draws in the sealed history through birth 198 and both random-generator states. The next 2,005 draws under the same weighting gave 600 accepted births, 1,371 refused offers and 34 repeats. An independent replay checked the decisions, the refusal certificates and the birth checks through 798. Growth was read after every accepted birth. Two complete states at 798 agree on original input `0x3f801d2` and disagree on 30. Restricting them to the distinctions present at any earlier stage gives an explicit witness there too. [Free history](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/stream/terminal.json) · [Endpoint states and eligibility](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/intervention/eligibility.json)

| Allowed values of 30 at 198 | Both at 798 | Only 0 | Only 1 | Original input disappeared |
| --- | ---: | ---: | ---: | ---: |
| Both, on 120 inputs | 80 | 8 | 8 | 24 |
| Only 0, on 317 inputs | 0 | 192 | 0 | 125 |
| Only 1, on 317 inputs | 0 | 0 | 192 | 125 |

A total of 34 initially open inputs acquired a definite value at some point. Sixteen kept that value and remained feasible. Eighteen subsequently disappeared. Another six lost both values in the same birth. Each of the eight births that fixed a previously open input omitted 30. The last was birth 675 on (137,180,208), which fixed eight inputs and left the full original domain at that birth intact. Those eight all survived to 798. At the five accepted births that contained 30, the numbers of open original inputs were 102 at birth 348, 98 at births 397, 422 and 424, and 96 at birth 483. The two originally selected inputs, `0x003a53f` and `0x7fc5ac0`, kept 0 and 1 respectively. There was no eligible occasion for individual or paired lower-knot deletion or the matched fresh-pair comparison. [Complete table at 198](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/intervention/census/baseline.json) · [Complete table at 798](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/intervention/census/birth-0798.json) · [Every first loss](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/signed_history.json)

## What still has to change with 30

The endpoint check found that on all 80 open inputs, some other distinction must change with 30. The independent replay located the first such obstruction at birth 104. Before 104 there is a pair of full states that differ only on 30. By 104, five actual grown knots each joined 30 to one consecutive pair in this order, with the last name returning to the first.

`5, 22, 10, 37, 55, 5`

For the holder to have both values with the other distinctions fixed, each of those five pairs would have to differ. If a pair agrees, its common value forces 30 to take the opposite value. Five successive changes of a binary value cannot take it back to its starting value. This is the literature’s odd-cycle obstruction. Each one-knot omission from these five alone permits a solo change. These local omissions concern the five grown knots. The original 33 lower knots enter the registered intervention only at an eligible later use. [Five actual knots and all 32 assignments](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/intervention/solo_obstruction.json) · [MIT mathematics notes](https://web.mit.edu/neboat/Public/6.042/rec6.pdf#page=2)

After the primary stop we used this observation to identify the remaining choice precisely. On every open input, original names 5 and 10 have the same value, call it *b*, and 22 has the opposite value. Otherwise one of the first two pairs would already fix 30. With that original input fixed, **30 equals *b* exactly when 37 and 55 both have the value opposite to *b***. In every other allowed case 30 has the opposite value. Holding 37 and 55 fixed therefore determines 30, even in the larger history. The table was first derived on the five knots alone and then tested on all feasible completions of each open original input at both ages. The reference identity for an alternating binary list was checked at lengths 3, 4, 5 and 6. [Exact five-knot reading and projected word tables](../../artifacts/FOLLOW-HOLDER-30-20261204-001/FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/five_knot_reading.json)

| Distinctions sufficient to predict 30 once the original input is known | Open inputs at 198 | Open inputs at 798 |
| --- | ---: | ---: |
| 37 alone suffices and 55 alone leaves a choice | 0 | 8 |
| 55 alone suffices and 37 alone leaves a choice | 78 | 52 |
| Either single distinction leaves a choice, and the two together suffice | 42 | 20 |

These figures refer specifically to the two grown distinctions in the five-knot calculation. On a given open input, knowing their values fixes 30. Which values the rest of growth can still realize controls whether 30 is determined by the original input alone. All eight inputs on which 37 alone sufficed at 798 had needed both names at 198. Independent projection matched the full tables on all 200 input-stage observations. [Independent check of the two distinctions](independent/companion_reading.json)

There is a familiar two-input function here. Write 0 for a value equal to original name 5 and 1 for a value different from it, using that convention for 37, 55 and 30 alike. The resulting output is 1 on 00, 01 and 10, and 0 on 11. This is NAND. All four input pairs actually occur on each of 16 fixed original inputs at birth 198 and six at birth 798. For example, at the endpoint on original input `0x003bd3f`, whose name 5 is 1, 30 takes 1 when (37,55) is 00 and takes 0 on 01, 10 and 11. Growth produced the five knots. Choosing the original input and the reference for reading its bits specifies this conditional truth table. [Exact tables and feasible states](independent/companion_reading.json)

**Next step:** Research directions — No next action selected past the registered cap.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Did birth 348 use the conditional reading made at 198? | 3/3 — Major | 3/3 — Ready | On the two preselected inputs, free original pins before testing birth 348 → one conditional deletion and fresh-pair comparison, or an ineligible reading | Alternative · deferred |
| 2 | How did birth 675 settle eight inputs through 37 and 55? | 2/3 — Substantial | 3/3 — Ready | Read the allowed pairs on those eight inputs at 674 and 675 → identify the vanished cases and test one explanation | Alternative · deferred |

**STOP** at birth 798. For a new study I would take the first direction. Birth 348 was the first subsequent use of 30 and all three distinctions were already present. The two original inputs were selected before 198 and survived until 348 with opposite holder values. Releasing pins in fixed orders can test for a reading on larger sets of inputs. Verify that the upper binding removes exactly the two equal words under that reading before attributing any release to lower deletions. A success would concern conditional use. The second direction tests the mechanism behind the eight resolutions made by a knot omitting all of 30, 37 and 55. It needs only two stored prefixes, although several other grown knots may help explain the change.

**Corrections:** None.

**Goals:** G18 Comparing growth laws gains one bounded negative on global reuse and a checked account of how two other grown distinctions carry the residual freedom in this history.

**Assumptions:** A374 records the fixed holder, one stream, 600-birth horizon and conditional comparison choices. The two configured advisor versions returned the account limit. The independent referee examined the design and replayed the history.

**Scaffolds:** One separately grown layer on 27 original distinctions, one preselected holder, held-pair weighting with old-third probability 0.9 and a check after every birth. The explanation using 37 and 55 was selected after the history stopped.

**Basket:** The further-reaching first meetings (WIDENING-ROSTERS-20261125-001#1) and the changed joint part of a link (LINKED-UNDER-CAP-20261126-001#1) address separate questions. This history took the first proposed direction on the preceding two studies. [Preceding decision](../LOWER-AND-REPEAT-20261204-001/decision.md)
