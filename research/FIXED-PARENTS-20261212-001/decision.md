# Can other births change the future of the same group?

**Yes. Two births using none of the group's names change which later meetings its descendants can have.** Every name that made the group stays the same. The change can still be detected after arbitrarily many births inside that part. Five births outside it can erase the difference, even just before we test it.

| Scope | Verdict | Why |
| --- | --- | --- |
| B434 · Same parents and same later births | **Status:** Successful · proved, computed and independently reviewed | All six orders work in both preparations. Four remove both sets of 36 meetings in the first preparation |
| Fixed-group comparison | Settled | Births four and five use only other names. Both the first three and last four births are identical |
| Keeping or erasing a difference | Capability gained | The full lists stay ordered under further growth. Outside births can make them equal |
| G5 Dynamics, G16 Learning and G18 Comparing growth laws | Capability gained | Two legal births can exclude one another without sharing an input. How to produce successive such choices remains open |

## What changes

A meeting is a pair of available names on which another knot could legally be born. Two intact groups of six have 36 possible meetings between them. The [previous exchange](../LOSS-DEPENDENCE-20261212-001/decision.md) prevented two successive losses of meetings, but changed an input of the group subsequently used. Keeping both its inputs as well as the same eight spent names was impossible there.

Add one more birth before using that group. In both preparations keep (39,40), (41,42) and (45,46) as the first three pairs. The second pair makes the group B. Now spend 43,44 from the original group and 47,48 from its first offspring in two births. These are the only pairs allowed to change.

- **Four orders** use one name from each group twice. After the earlier crosses, birth four takes away all 36 meetings between B and the third group. They stay absent at five.
- **Two orders** use two names of one group, then two of the other. All 36 meetings survive.

Make the same four further births from B. In every case all 36 meetings between the seventh and eighth groups are possible just before birth nine. In the first preparation precisely the same four orders lose all 36 again at nine. In the control with earlier meetings within groups, every order keeps all 36 at every check. Four out of six counts named orders. It is not a sampling probability.

The [advisor's prediction](instrument.md) of this split, a specific assignment of the other letters and a difference surviving renaming all passed the [physical replay](replay/check.md), [setting checks](settings/check.md) and [independent review](review/main.md). All 108 written prefixes and 2,160 trials were checked. The two ways of pairing change how many pairs of knots share two names. No renaming can erase that difference.

## How a possible meeting can disappear

B on its own still permits all 64 words in every case. The [decisive bit](criterion/proof.md#which-future-permissions-follow) asks whether some missing word of the **whole** pattern has an odd number of ones on B. In the first preparation, grouping the names within their sources leaves 169,200 settings of the other new letters with that option per supported original setting. The four orders that cross the groups leave zero. Each of the 169,200 settings rules out 32 odd B words. If the two histories support the same complete setting, their B words there are identical.

After the crosses the missing list is strictly contained in either of the other two lists. A proposed birth requires both of two particular old words to be missing together. The larger list passes every such test the smaller list passes, even after any common legal continuation. Thus the extra possibilities for growth come from extra combinations of values being ruled out. A meeting concerns what growth can add. It differs from an assignment to a group.

In the first preparation, after any common run of $n$ births confined to B and its descendants, a difference in offers can still be exposed within $7n+4$ further common births and one trial. This follows from the [earlier continuation theorem](../DIFFERENCE-AFTER-20261212-001/limits/proof.md#the-separating-pair-is-a-fresh-report). Some orders keep every internal meeting possible at every stage, so the difference need never show itself along a given run.

## Two births that rule each other out

Take either order with two pairs made within their groups in the first preparation. B and the six made from (43,44) can each have odd parity in a missing word. **They cannot both have it in the same missing word.** Prepare the same four births separately on each. Both final trials are possible. Taking either makes the other impossible, although all names needed by the other are still available. In the control preparation both trials can be taken in succession.

This is a [deduction from the exact lists](criterion/proof.md#how-outside-writes-can-erase-the-difference) with [independent checks](review/main.md#outside-writes-can-remove-the-difference). It uses the earlier four births and a trial as a chosen test. The six measured histories stop at birth nine.

Completing the five births on the six made from (43,44), or the same named six in the crossed history, leaves exactly the same allowed states on all available names in the two histories of the first preparation. We may wait through any finite common B-only history before doing so. An additional offer then disappears. No earlier refusal is reversed. Those same five births do not suffice for full equality in the control preparation. Applying the five births separately on the fourth and fifth outputs gives equality across all six orders within each preparation. The written knots remain different.

**Intuition.** One choice can settle what happens in another part without ever spending its names. A legal continuation can even bring different readings to exactly the same result. The literature's [synchronization of finite automata](https://www.mathnet.ru/php/archive.phtml?jrnid=rm&option_lang=eng&paperid=10005&wshow=paper) uses the same equality after a common sequence. Here the names grow, and we have shown equality for specified beginnings and choices only. The next test is whether a choice can prepare a fresh one of the same kind.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can one choice make the next two births exclude each other? | 3/3 — Barrier | 2/3 — Testable | Follow an untouched group of the refused meeting, then postpone the earlier choice as a control → dependence after either choice or a failed branch | Selected · deferred |
| 2 | Will random growth erase a difference on its own? | 2/3 — Substantial | 2/3 — Testable | Draw common legal pairs uniformly in the smaller list → bound the chance of reaching equal lists or exhibit a persistent alternative | Alternative · deferred |

**STOP** on the fixed-parent test. Both pairings, both earlier preparations and the limits of the effect are settled. Direction 1 changes the question from affecting one group to generating the next choice. Keep the same proposed births after either decision and make sure the new exclusion disappears when the earlier decision is postponed. Direction 2 would measure whether the supplied erasure occurs without our choosing it. It does not by itself test whether one decision can generate another.

**Corrections:** None. The earlier obstruction kept the shorter list of spent names.

**Goals:** B434 closed. G5, G16 and G18 advanced. B435 records direction 1.

**Assumptions:** A572 and A574 challenged and retained. A575 added.

**Scaffolds:** The two prepared beginnings, fixed input and output names, the two prescribed middle births, the later four births and the outside tests. The choice of where to grow is supplied.

**Basket:** Taken B434. The tests of repeated knots (FIX-PATTERNS-20261210-001#1) and order recovery (ORDER-FREE-20261210-001#2) do not test whether one decision creates another. The supply question B424 also needs a rule for continuing both parts.

## Final report as sent

2026-12-12 15:34 PST

**Yes. Growth elsewhere changed the future of the very same group.** Its two original inputs stayed fixed. Only the pairings of four other names changed.

| Scope | Verdict | Why |
| --- | --- | --- |
| [All six orders](https://github.com/jscul/knotlab/blob/main/research/FIXED-PARENTS-20261212-001/replay/check.md) | **Status:** Successful | Four lost all 36 meetings at birth four and another 36 at birth nine. Two kept both sets |
| [Earlier-history control](https://github.com/jscul/knotlab/blob/main/research/FIXED-PARENTS-20261212-001/settings/check.md) | All six kept both sets | The effect depends on what grew before |
| [How long it lasts](https://github.com/jscul/knotlab/blob/main/research/FIXED-PARENTS-20261212-001/criterion/proof.md#how-outside-writes-can-erase-the-difference) | Proved | A test remains possible after any amount of growth inside the group. Five births elsewhere can erase the difference |
| G5 Dynamics, G16 Learning, G18 Comparing growth laws | Capability gained | Growth can revise what another part can do without using its names |

**The most interesting finding is a choice.** We proved that two births can each be legal, yet taking either rules out the other. They share no input. In the control, both can happen in succession.

The group alone still allows all 64 combinations of its six values. What changed was how those values could fit with the rest of the pattern.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can one choice create the next choice? | 3/3 — Barrier | 2/3 — Testable | Follow the group left untouched after either choice, then postpone that choice as a control → dependence on both branches or a failed branch | Selected · deferred |
| 2 | Can random growth erase the difference? | 2/3 — Substantial | 2/3 — Testable | Draw legal pairs uniformly from the more restricted history → bound the chance of erasure or find a persistent alternative | Alternative · deferred |

**STOP** on the [fixed-parent comparison](https://github.com/jscul/knotlab/blob/main/research/FIXED-PARENTS-20261212-001/decision.md). I’d pursue #1 because we can now test whether each new choice **needs the previous one**.

**Corrections:** None. Independent review upheld the advisor’s prediction. All 108 prefix checks and 2,160 meeting trials passed. The broader policy check passed on committed files and failed on an unrelated local edit, left untouched.

**Goals:** B434 closed. G5, G16 and G18 advanced. B435 records #1.

**Assumptions:** A572 and A574 retained. A575 added.

**Scaffolds:** Two prepared beginnings and prescribed births. The six orders give no frequency under random growth.

**Basket:** Taken B434. B424 remains open on whether both parts can keep growing.
