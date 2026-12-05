# Four starting knots suffice to determine 157 and carry that reading to birth 446

**The minimum is four at each birth.** With only the three previously necessary starting knots (0,9,23), (1,9,19) and (1,11,20), holder 157 can take either sign at birth 397. At 446 the reference and the two actual partners still admit all eight joint words. Adding just **(0,9,20)** fixes the sign at 397 and restores the six-word binding at 446. All 446 grown laws were retained up to the birth being read. [Frozen question](preregistration.md) · [Actual comparisons](../../artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots/actual/primary.json)

| Starting knots retained | Physical 157 at 396 → 397 | Allowed words before → after 446 |
| --- | --- | --- |
| Three individually necessary knots | Both signs → both signs on either pin pattern | 8 → 8 |
| Those three plus (0,9,20) | Both signs → the reference sign on each pattern | 8 → 6 |
| All 33 in the original layer | Both signs → the reference sign on each pattern | 8 → 6 |

The four original pins are 0, 9, 10 and 11. The patterns 1110 and 0001 give the respective signs 1 and 0 in the intact reference through 397. The table reads that reference with actual distinctions 75 and 156. With the three starting knots, the *physical* triple (157,75,156) still drops from eight words to six at the free birth. The two equal words, 000 and 111, return in the *reference* reading because physical 157 can disagree with the reference. [Full three-knot states](../../artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots/actual/three_full_states.json.gz) · [Four-knot states](../../artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots/actual/four_full_states.json.gz)

## Why the minimum is exact

In the [preceding single-deletion study](../ALL-READINGS-446-20261204-001/decision.md), each of the three starting knots, removed alone from all 33, reopened both the source and the binding. Every smaller set missing that knot also admits its witness, since removing constraints preserves an allowed state. Thus any sufficient set must contain all three. Their only three-member set fails both readings. The displayed four-member set passes both. This settles the two minimum sizes separately. Other four-member sets have yet to be tested.

On a pin pattern with reference sign t, original 0 and 9 both equal t. The added knot (0,9,20) forces original 20 to the opposite sign. With the other three, earlier grown laws then force both 21 and 30 to oppose t. Birth 397, on (21,30,157), forces 157 to t. The intact layer has another sufficient deduction that uses other starting knots in place of (0,9,20). That is why removing this particular fourth knot alone from all 33 was harmless. Every returned equal-word state after all thirty omissions must break (0,9,20) and at least one of the four additional lower knots in the other deduction. [Both source deductions](../../artifacts/ALL-READINGS-446-20261204-001/ALL-READINGS-446-20261204-001-E001_remaining_readings/source_and_use.json)

## What can change at 397

With the three starting knots, the saved actual examples restoring 111 and 000 at 446 have complete original inputs 0x71e1729 and 0x2e1f8d6 respectively. On each exact input, two allowed states after 397 differ **only at holder 157**. All 27 original values and every other grown value at that birth can stay fixed. [Signed witnesses](../../artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots/actual/primary.json)

There is an exact test for this one-distinction change on the prefix of *any* released state. Write t for the intact reference sign. In such a state, 75 and 156 both equal t, so birth 446 forces physical 157 to oppose t. The four pins and birth 7 force 21 to oppose t. Birth 397 then forces 30 to equal t. Since 21 and 30 are opposite, the knot at 397 admits either sign of 157 on that background. The only other knot through 397 that contains 157 is birth 351, on (75,104,157). Flipping just 157 therefore succeeds exactly when **104 opposes t**. If 104 equals t, the flip violates exactly birth 351. Both cases occur on each sign. [Independent flip check](independent/sealed_replay.json)

## What the fresh-pair control measures

The same private source, on the same three-knot intervention, admits eight reference-and-partner words before its final join and six afterward. Its sponsor is (75,104,227), where the private holder 227 has the reference sign t. When 75 equals t, the sponsor preserves a full released assignment exactly when 104 opposes t. This is the same condition as the one-distinction flip at 397. With 104 equal to t, the sponsor excludes the state before the final join. With 104 opposite t, the complete state survives until the join, which then excludes it. Both saved actual examples reach the private join with all 201 raw values preserved. The control therefore matches both examples and precisely that class of releases. It fails the stronger requirement of matching **every** actual release in this intervention. [Both cases on both signs](../../artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots/control/tables.json) · [Complete-state comparison](../../artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots/control/supplied_witnesses.json)

Independent replay rebuilt both signs, checked the prior singleton lower bound, and certified the decisive exclusions. The command below reproduces the comparison from the frozen design and published primary files.

```sh
.venv/bin/python -B research/THREE-AT-446-20261204-001/independent/static_three.py --freeze 7bf0970d5c506a36eccd4a20266f2222eafb6141
.venv/bin/python -B research/THREE-AT-446-20261204-001/independent/private_replay.py --freeze 7bf0970d5c506a36eccd4a20266f2222eafb6141 --seal a944963921eb7db392eb1d48142850a35f2f5065
```

**Next step:** Research directions — No next action selected. STOP at the two exact minima and the measured scope of the control. The first follow-up would isolate the final join on every released state.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a fresh distinction carry every released state up to the private join? | 3/3 — Barrier | 3/3 — Ready | Try the existing two-birth sponsor construction on held pair (75,104), fixing the rest of this comparison → one full-state match on both signs or a failed growth or comparison check | Alternative · deferred |
| 2 | Does an independently grown second layer produce the same lower dependence? | 2/3 — Substantial | 2/3 — Testable | Freeze an independent start, the source-selection rule and one offer weighting → first controlled witness or 600 accepted births in one history | Alternative · deferred |

For direction 1, add one fresh distinction h in (75,104,h), then join (75,h,227). On an actual released state choose h opposite t. Both added knots admit that extension for either value of 104, and the subsequent (75,156,227) excludes it. The outstanding tests are the ordinary growth checks on every added birth and the full matching requirements. This [previously specified construction](../LOWER-446-20261204-001/preregistration.md) supplies one bounded candidate. The literature's model-conservative extension gives the exact intuition for the required check on these released states: preserve the entire old assignment while choosing the new values. [Lutz, Walther and Wolter, definition 2](https://ijcai.org/proceedings/2007/71)

Direction 2 tests the reach of G18 beyond this single archived history. Its bounded protocol is available, but the time to a comparable free use in an independent history is unknown.

**Corrections:** None. The earlier complete fresh-pair match was established for single omissions. The simultaneous thirty-knot omission has a different result.

**Goals:** G18 Comparing growth laws now has an exact minimum for both a grown reading and its later free use. B350 is answered. B351 records the fresh-sponsor test.

**Assumptions:** A375 and A376 specify the reading, the complementary original anchors and the existing comparison. The intervention retains every grown law while changing the starting layer. The advisor and its fallback reached their account limit. Independent replay checked both endpoints and the control.

**Scaffolds:** One saved history from an independently grown layer, four pinned original distinctions, a separately named intact reference through 397 and a supplied thirty-knot private source with the recorded sponsor.

**Basket:** The open directions on further-reaching first meetings and on the joint part of a changing link address different observables. This ticket took the three-knot question from the previous comparison.
