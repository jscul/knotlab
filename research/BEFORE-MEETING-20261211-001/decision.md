# Can earlier bindings choose which two inputs meet?

**B407.** They can choose among legal offers, with one correct meeting in every order once that meeting is available. They cannot replace the rule which decides eligibility by matching counts. This is an obstruction for the precise comparison of earlier bindings that worked [after the product existed](../WRITTEN-CHOICES-20261211-001/recovery.md). Other readings of the same knots remain open.

[Question and prior work](prior_work.md) · [Frozen comparison](instrument.md) · [Proof](proof/proof.md) · [Independent review](audit/review.md)

## A tie even with one input given

At the first comparison in the five-knot start, the earlier requirements are 5, 21 and 65. The eligible meeting takes 125 and 87. Consider instead 125 and 85. Both proposals use the same two fresh names on separate copies. In one copy write (125,87,128), (128,1,129). In the other replace 87 with 85. On 1, 5, 21, 65, 125, 129 the only missing words are 011110 and 100001 in both copies. In both, only 125 supplies the extra distinction and it leads to 77. Neither proposed use changes the recovered past.

Why does 85 work? The inputs of 85 are 65 and 37. Making 87 takes 85 and 65. To force either one opposite the finishing letter requires the same three earlier names. With the other input 125 fixed, even the **full sets of allowed words** agree for every question the comparison asks. The trial with 85 is refused by the law. Reading 87 and 125 together with the proposed result does distinguish the trials, but tells us which pair the observer used. The actual growth record has neither result at the moment of choice.

## What the count says

The first rival settles the question. For controls we compared the full list at the four frozen stages. Of [21,284 proposed pairs](replay/replay.md), 528 returned the correct partner, 46 were genuine offers on completed products, and four did both. They are the four actual meetings. Two different starts give the same results. [Independent signed checks](referee/review.md) agree on the precise assignments in all 380 comparisons with the actual guide kept fixed and the other input exchanged with its predecessor. All the other old words persist because any old assignment extends through both fresh writes. The proposed replacements are finite observations. The law was unchanged.

For the ordinary writer the exact number giving the right partner is the number of positive advances of the last selected product times the number of positive advances of the current V. In every order with that meeting open the ordinary count is a lower bound. Any finite number of additional advances may occur before the meeting. Advancing the two real inputs once each is already enough to defeat a preference for unused inputs. The [order and larger-reading checks](controls.md) include 16 as a targeted check of the predicted family. At 16 the exact count is proved, with no exhaustive trial census at that size. No weighting is involved.

The [reconciliation](compare.py) compares the full set of names returning the right partner with the proof's predictions and the physical offers. It also matches the independent substitutions, every named table count and the distinguishing wider word. Run `python3 -B research/BEFORE-MEETING-20261211-001/compare.py` after the three checks above. All computations finished in seconds under memory caps. The advisor's predecessor rival, counts, unused-successor control and legal comparison were upheld in review.

## Intuition and limit

[One binding can replace earlier work](../RELATION-RETURNS-20261211-001/whole.md) when computing a specified later binding. The same act of forgetting can hide **which** earlier input carried it. Here is the precise link. If two sets of knots allow the same words on a list, and new constraints touch the old names only through that list, the possibilities on the list and the new names are identical after either substitution. For each word accepted by the new constraints take the old extension of its shared letters. This is the familiar elimination of a private variable, stated here directly. The two proposed meetings really do agree on the specified list at 4 and 8. Actual later growth may also use names outside it, as the four-letter control illustrates.

This suggests testing what the tie costs. Would the earlier input work just as well in the next two returns if the intervening product stays hidden? The [earlier omission test](../PRODUCT-HELPER-20261211-001/hidden/proof.md) avoids supplying the very product whose creation must matter. Changing even one refused input would be an intervention, with legal growth under a revised law still to be established. No such substitution in a later history is claimed here.

## Position and decision

| Scope | Verdict | Why |
| --- | --- | --- |
| Choosing the meeting | **Status:** Successful · obstruction proved | A rival survives even with one true input supplied |
| Choosing among legal offers | Proved | Only the intended meeting passes |
| Growth directing its own production | Open | The matching rule still supplies information |
| G5 Dynamics and G9 Witnesses | Obstruction learned | The same dependence can reach growth through different inputs |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Would the rival product do the same work? | 3/3 — Barrier | 3/3 — Ready | Substitute 85 for 87 and hide the product → first lost dependence or two returns that still need it | Selected · awaiting go-ahead |
| 2 | Can the previous return tell growth how far to advance? | 2/3 — Substantial | 2/3 — Testable | Match advances to earlier uses at 4 and 8 → unique inputs or a tie after delay | Alternative · deferred |
| 3 | Tell the two inputs apart before a trial | 1/3 — Incremental | 3/3 — Ready | Read one more earlier name with each input → first differing word or exhaustion at 4 | Alternative · deferred |

**STOP on choosing the exact pair by this test.** I’d take #1 because growth might only need a product that works. The [existing deletion test](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/hidden/proof.md) can check two returns. Substituting 85 would be an intervention outside the law. #2 could recover the schedule but risks putting the counts back in. #3 is easy to check, though distinguishing two inputs still leaves the choice open.

**Corrections:** None. The study checks passed. A broader check flagged a pre-existing omission in unrelated project instructions.

**Goals:** G5 and G9 advanced. Closed B407 and recorded #1 as B408.

**Assumptions:** Updated A517 and added A518.

**Scaffolds:** The growth law, trial pairs and choice of readings were supplied. No frequency was measured.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 test deletion and order. Neither tests whether a rival product can sustain later bindings.

## Final report as sent

2026-12-11 15:39 PST

**The earlier bindings pick the right pair from the legal offers.** Once the intended meeting is available, that works in every order. Take away the law’s rule for matching counts and [this test leaves many pairs tied](https://github.com/jscul/knotlab/blob/main/research/BEFORE-MEETING-20261211-001/proof/proof.md).

In the five-knot start, growth brings **125 and 87** together. Try **85** in place of 87. Growth made 87 from 85 and an input that 85 already needed. So both carry the same dependence on earlier choices. Both proposed products give the same partner, 77, and [every word the test reads agrees](https://github.com/jscul/knotlab/blob/main/research/BEFORE-MEETING-20261211-001/referee/review.md). Growth permits only 125 with 87.

Across both starts we [checked 21,284 proposed pairs](https://github.com/jscul/knotlab/blob/main/research/BEFORE-MEETING-20261211-001/replay/replay.md). Of those, 528 returned the intended partner. That’s **40 pairs at doubling 4** and **224 at doubling 8** in each start. At 16 we [checked the 640 predicted pairs](https://github.com/jscul/knotlab/blob/main/research/BEFORE-MEETING-20261211-001/controls.md). Just one pair was legal in each group. Delaying the meeting can make the tie arbitrarily large. Choosing unused inputs can even select the wrong pair.

| Scope | Verdict | Why |
| --- | --- | --- |
| Choosing the meeting | **Status:** Successful · obstruction proved | A rival survives even with one true input supplied |
| Choosing among legal offers | Proved | Only the intended meeting passes |
| Growth directing its own production | Open | The matching rule still supplies information |
| G5 Dynamics and G9 Witnesses | Obstruction learned | The same dependence can reach growth through different inputs |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Would the rival product do the same work? | 3/3 — Barrier | 3/3 — Ready | Substitute 85 for 87 and hide the product → first lost dependence or two returns that still need it | Selected · awaiting go-ahead |
| 2 | Can the previous return tell growth how far to advance? | 2/3 — Substantial | 2/3 — Testable | Match advances to earlier uses at 4 and 8 → unique inputs or a tie after delay | Alternative · deferred |
| 3 | Tell the two inputs apart before a trial | 1/3 — Incremental | 3/3 — Ready | Read one more earlier name with each input → first differing word or exhaustion at 4 | Alternative · deferred |

**STOP on choosing the exact pair by this test.** I’d take #1 because growth might only need a product that works. The [existing deletion test](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/hidden/proof.md) can check two returns. Substituting 85 would be an intervention outside the law. #2 could recover the schedule but risks putting the counts back in. #3 is easy to check, though distinguishing two inputs still leaves the choice open.

**Corrections:** None. The study checks passed. A broader check flagged a pre-existing omission in unrelated project instructions.

**Goals:** G5 and G9 advanced. Closed B407 and recorded #1 as B408.

**Assumptions:** Updated A517 and added A518.

**Scaffolds:** We supplied the growth law, the form of a trial and which words to compare. No frequency was measured.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 test deletion and order. Neither tests whether a rival product can sustain later bindings.
