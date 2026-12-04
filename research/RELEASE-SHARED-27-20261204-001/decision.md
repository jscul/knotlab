# A free birth on 126 omitted 27 and fixed 126 on 94 original inputs

Growth admitted a knot on 126 omitting 27 at the saved birth 875. A separate free draw made such a knot on (3,87,126) and preserved every one of the 644 surviving original inputs. Of the 230 inputs that still allowed both values of 126, the new knot fixed 47 at zero and 47 at one. Growth went on to reuse 126 once. At the end of the registered window, 132 original inputs still admitted both values. The question of a second reading whose later use needs the lower layer remains open. [Frozen design](preregistration.md) · [Original inputs by identity](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/inputs/original_326.txt)

| Scope | Verdict | Why |
| --- | --- | --- |
| Legal birth on 126 omitting 27 | Successful | Fresh and existing distinctions both gave witnesses |
| Free birth followed to a second determination | Undetermined at the cap | 132 original inputs still allowed both values |
| Successive readings that need the lower layer | Unresolved | The only later use came while 126 was open |
| G18 Comparing growth laws | Capability gained | Growth made the holder's change depend on other distinctions on two inputs |

## Which offers the saved stage admitted

Birth 875 had 907 knots on 356 distinctions. Its two knots on 126 both contained 27. We recovered 2,364 different offers with three existing distinctions that included 126 and omitted 27, plus two that introduced the next fresh distinction. Each offer here starts from the same saved stage. Both fresh offers passed the whole-stage check. Neither changed the 644 surviving original inputs or the 230 on which 126 could take both values. [Endpoint checks](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/endpoint/summary.json) · [Independent gate and allowed-state checks](independent/endpoint.json)

| Offer | How the proposer could draw it | Original inputs surviving | Inputs with both values of 126 |
| --- | --- | ---: | ---: |
| (3,126,356) | Held pair (3,126), fresh third | 644 | 230 |
| (28,126,356) | Held pair (28,126), fresh third | 644 | 230 |
| (0,126,309) | Held pair (0,309), existing third 126 | 644 | 228 |

The old-only example was the 26th in the frozen order. It forced 126 to zero on original input `0x2d87187` and to one on its complement `0x5278e78`. Twenty-five preceding offers failed. The existence test ended at its first old-only witness, leaving 2,338 of those offers untested. [Complete offer roster and held pairs](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/endpoint/roster.json.gz)

## An actual birth chosen before its future

The original random stream ran from birth 876 through 1475. All five qualifying, nonrepeated proposals failed the registered check. The prespecified alternative restarted at the identical stage 875. Starting each independent seed there and using only its unforced first draw, the 921st seed was the first to draw a qualifying legal birth. Its held pair was (3,87) and its third distinction was 126. This became birth 876 on a separate history. We committed that selection before drawing its second offer, then used the same stream for exactly 600 further accepted births. This weighting conditions on a qualifying first draw. It supplies a finite existence witness and does not estimate a population frequency. [Sealed first birth and seed](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/stream/milestone.json) · [Independent natural stream](independent/natural.json) · [Independent first draws](independent/fallback.json)

| Birth on the selected history | All original inputs surviving | Both values of 126 | 126 can change alone | Both values require another change |
| --- | ---: | ---: | ---: | ---: |
| 875, shared starting point | 644 | 230 | 230 | 0 |
| 876, first free birth omitting 27 | 644 | 136 | 134 | 2 |
| 1272, just before the later use | 616 | 136 | 134 | 2 |
| 1273, later use on (126,144,415) | 616 | 132 | 130 | 2 |
| 1476, end of the window | 610 | 132 | 130 | 2 |

Birth 1273 fixed 126 on four further inputs, two at either value, and kept every input feasible at 1272. Among the original 326 inputs on which 126 was open at birth 275, the endpoint left 132 open, fixed 72 at each value and lost 50. Among the 230 still open at 875, the endpoint left 132 open, fixed 48 at each value and lost two. A pair of complete states on input `0x002afff` satisfies every one of the final 1,508 knots and differs only at 126. Its restriction to any prior stage certifies that 126 was undetermined there too. No later use met the registered condition for testing the 32 lower-knot deletions or the matched fresh-pair comparisons. [All input and sign transitions](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/inputs/summary.json) · [Control eligibility and terminal state pair](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/controls/eligibility.json) · [Independent terminal projections](independent/terminal_words.json)

## What had to change with 126

On the two complementary original inputs `0x000affd` and `0x7ff5002`, birth 876 made it impossible to change 126 alone. For example, the only allowed triples of values on (28,87,126) were 001 and 110. Fix either input and compare any two complete allowed states giving 126 opposite values. At birth 876 every such pair differed on 28, 29, 87, 95, 105 and 107. One pair differed on exactly those six other distinctions. At birth 1476 the minimum was thirteen other distinctions. Nine specific names had to differ in every pair, and all nine were already present at birth 875. These comparisons count differences between two allowed states and require no sequence of single-name moves. [Exact bounds and full witness pairs](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/inputs/companion_changes.json) · [Independent bounds](independent/companion_minimum.json)

Following the same two inputs through the sealed history located every increase after the marked birth. The successive minima in other distinctions were 6, 7, 8, 9, 10, 12 and 13. The increases occurred at births 937, 1000, 1025, 1173, 1347 and 1392. All six used existing distinctions and omitted 126. Restricting an opposing pair to an earlier stage can only decrease the number of differences, so equal endpoint minima exclude a hidden change between them. The sole later birth using 126, at 1273, left this minimum at ten on these two inputs. These are retrospective, exact comparisons on the recorded history. [Independent checks on every increase](independent/companion_timeline.json) · [Reproducible paired-state check](../../experiments/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/companion_changes.py)

The marked knot also restricts some assignments to the other names even when the complete original input survives. Remove the knots containing 126. A setting of the remaining names gives 126 no possible value precisely when one incident pair of partners is 00 and another is 11. At birth 875 this never occurred. At 876 there was such a setting on six original inputs, and at the terminal stage there was one on 196. Each of those original inputs still had another allowed completion. [Counts and complete examples](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/inputs/summary.json)

## Verification and limits

The registered check read every birth singly, starting from the independently grown layer with 32 knots on 27 original distinctions. All accepted prefixes passed. The independent check reconstructed the draws, the endpoint witnesses, the original input counts and both values of 126 on the recorded branch. It compared all 2,320 offers after the committed milestone, checked every recorded prefix and paired-state witness, and verified the minima at both ends separately. The project advisor was unavailable at freeze after both configured calls encountered its account limit. Two independent implementations checked the decisive calculations. [Full selected history](../../artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/stream/followup.json) · [Independent replay](independent/terminal_clock.json)

**Next step:** Research directions — No next action selected beyond the registered windows.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a legal birth fix 126 on either of the two inputs that require joint change? | 3/3 — Major | 3/3 — Ready | Test single offers at the saved stage 1476, keeping the original input feasible → first example or predeclared bound | Alternative · deferred |
| 2 | Does the increase in the smallest joint change recur in independent growth? | 2/3 — Substantial | 2/3 — Testable | Mark a second qualifying history before its future → classify the least changes on its open inputs at two fixed stages | Alternative · deferred |

**STOP** the two requested searches at their registered limits. The first next direction looks directly for a remaining freedom being resolved on a surviving input. A positive single-offer example would give a new mechanism to seek in free growth. The second asks whether the joint changes seen on a complementary pair of inputs recur elsewhere. Counting the smallest number of names on which two allowed states differ gives an exact comparison between histories. A second sample is needed to learn how far this observation transfers.

**Corrections:** None.

**Goals:** G18 Comparing growth laws gained an independently checked legal birth omitting the previously shared name and two inputs on which growth increased the changes required elsewhere.

**Assumptions:** A369 records the stage, proposal weighting, rule for marking a history and finite observation limits. The minimum-change comparison counts each differing name once.

**Scaffolds:** One independently grown lower layer, a partial ordered search among old-only offers, a first-draw-conditioned continuation, and two 600-birth windows. The existence and endpoint claims are specific to their registered stages and branch.

**Basket:** The further-reaching first meetings (WIDENING-ROSTERS-20261125-001#1) and the one-rule-at-every-layer proposal (TWO-UP-20261130-001#1) remain separate approaches. Both directions selected for this ticket are complete.
