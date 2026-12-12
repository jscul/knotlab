# Can one birth keep changing what untouched groups can do?

**Yes, with probability one when a name is chosen uniformly and then a partner uniformly.** There is an endless succession in which each change involves groups grown from one of the two groups changed last time. With a uniform choice among legal pairs, almost surely there are only finitely many changes of this kind, even if we drop the descent requirement.

| Scope | Verdict | Why |
| --- | --- | --- |
| B432 · older intact groups | **Status:** Successful · proved and independently reviewed | The same offers give opposite eventual answers under two weightings |
| One change followed by another | Settled for descent | At selected losses one affected group can start the next trial |
| Reading the possible meetings | Capability gained | A projection test gives sharp bounds, with a four-word test when needed |
| G5 Dynamics and G17 Typical and rare meeting patterns | Capability gained | Repetition with actual descent can arise with no choice of the later births |
| G16 Learning and G18 Comparing growth laws | Causal question open | Following descendants has yet to show that removing one change prevents the next |

## What changed

Keep the [two seven-knot beginnings](../MEETINGS-AND-RETURNS-20261212-001/partners/proof.md). In one, four names met across two groups. In the other, they met within the groups. Use the last six names and their descendants. Each birth uses two names, gives six fresh ones and changes which pairs can meet. Draw the next legal pair in the first history. Make precisely the same move in the second. A [counted birth](instrument.md) leaves two whole older sixes untouched. All 36 meetings between them were possible in both histories. Afterwards all 36 are gone in the first and all remain in the second. A previous refusal cannot count again. One birth can do this to many group pairs at once.

The earliest case spends (39,40), (41,42), (45,46), then **(43,47)**. The groups 51–56 and 57–62 are left whole. In the first history the last birth forces an even number of ones on 51–56 in the missing words. Flipping one letter there together with one in 57–62 becomes impossible. The other history retains that change. Spending (43,44) instead keeps all 36 meetings in both. The original example on 43 and 57 involved a partly spent group.

* [All early possibilities](early/check.md) give three orders, accounting for 32,400 of 8,680,905 named histories. The weighted chance of a first loss through four births is $16/4641$ under **each** draw. The histories do not all have equal weight. [Independent check of the menus](draw/check.md).
* [One setting and four missing words](criterion/proof.md) decide each meeting. Choosing the births by hand can give arbitrarily many changes, with prescribed gaps of four or more.
* [Under uniform first names](names/proof.md) every available name is eventually used. That alone is insufficient. A six can already have grown before its role becomes clear. The [simultaneous bound](names/path.md) limits the chance of postponing a recognizable fresh trial along any path of length $m$ from a fixed birth by $(565/567)^m$. It covers competing trials in the same draw. A trial can succeed despite intervening births elsewhere, and one of its affected groups can carry the next trial. Iterating inside actual descendants proves the nested result.
* [Under uniform pairs](pairs/proof.md) one collection eventually takes part in every draw except spends of separate mixed pairs. After eliminating that collection's parity, all dependence on the earlier choice lies in a finite list which can only shrink. Later intact outputs eventually agree on all meetings with one another.

The [earlier finite result](../RANDOM-DIFFERENCES-20261212-001/decision.md) still holds under both draws for new divisions of **consecutive newborn** groups. Here both groups already exist when the change happens. The infinite conclusion uses a proof. The optional 128 histories were not run. No rate per birth follows. The selected succession need not be unique, and the earlier difference can still amount to a single bit. We have not shown that each step introduces a new kind of reading, or that the earlier loss was necessary for the later one.

## What the tensor comparison adds

OpenAI's [December announcement](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/history.md#december-12-2026) connects the transcendence papers to its earlier tensor work on algorithms. We used the [projection formula for codes](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L7006-L7038) as a question about our own tables. We rederived the part needed here, independently of the arithmetic claims. The [verification scope and three-letter example](tensor_checks/check.md) explain the distinction.

**Keep track of what survives forgetting.** On a missing list of one parity, forgetting two names loses one word for every pair of words differing just there. Count this once for the pair being spent and once for the pair being watched. These two counts give [sharp bounds](tensors/proof.md) on how often the two changes are possible together. The [reusable calculation](tensor_checks/projections.py) can certify a meeting, rule it out or ask for a joint check. This assumes the table or its projection counts are available.

On the [actual fourth birth](tensor_replay/check.md), those counts alone certify the three survivals across two choices of birth and two possible entrances. They leave the one disappearance open. Direct inspection gives zero sets of four words there versus 21,600 with the odd entrance. Every one of the 36 pairs agreed with direct projection of the physical histories. Two [designed controls](tensor_checks/check.md) agree on all 127 split ranks of their missing tables and all 28 initial offers. After the same birth they retain zero versus 15 of the old meetings. These are controls, with no claim the growth law produced them.

**Intuition.** A recording of how much two parts share can lose which changes fit together. In the literature's [state space theorem](https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/1b67ae9f5c124c3bd56c8649afa5af47_chap10.pdf#page=5), equal or disjoint sets of completions give a count across a division. For a binary affine table an available two-name change then preserves **every** word. That meeting survives any legal sequence avoiding those two names. Our loss requires a different pattern of completions. It does not establish an arithmetic result or a general computational speedup.

[Design for the comparison](tensor_comparison.md) · [Independent review and limits](review/main.md)

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does one loss enable the next? | 3/3 — Barrier | 2/3 — Testable | Change the first four pairings while keeping the same names and later births → a legal control that removes the next loss, or exhaustion on the eight-birth example | Selected · deferred |
| 2 | Can identical two-name observations hide different choices? | 3/3 — Barrier | 1/3 — Stated | Compare the projection control with uniform physical assignments on the hidden histories of B426 → a realizable collision or an obstruction for this construction | Alternative · deferred |

**STOP** on the recurrence question. Both weightings are settled. The first direction tests whether the dependence follows the descent. There is a short replay, but a changed beginning may make the later births illegal. Keep the first test to the eight-birth history and its finitely many re-pairings. The second would limit what a learner can recover. Agreement of projection counts in designed tables does not give equal observed frequencies in grown histories. The first has the more direct test of the hierarchy question.

**Corrections:** None. The earlier result on consecutive groups concerns a different observation.

**Goals:** B432 closed. G5, G16, G17 and G18 advanced. B433 records the separate question of necessity.

**Assumptions:** A570 and A571 challenged and retained. A572 and A573 added.

**Scaffolds:** Two supplied beginnings, the restricted common draws, both weightings, the untouched-group test and the designed tensor controls. No later birth was prescribed in the recurrence theorem.

**Basket:** The unresolved hidden-history comparison B426 supplies the alternative. The earlier order reconstruction and repeated-knot deletion checks remain separate.

## Final report as sent

2026-12-12 14:08 PST

**One affected group can grow the groups affected next, without end.** We replayed the same births after two different beginnings. One birth removed all 36 meetings between two groups without using either group. In the other history, all 36 remained possible.

Choose a name uniformly, then a legal partner uniformly, and an endless succession of these losses through actual descendants occurs with probability one. Choose uniformly among legal pairs, and almost surely there are only finitely many losses. [Proof and independent review](https://github.com/jscul/knotlab/blob/main/research/UNTOUCHED-GROUPS-20261212-001/decision.md)

**The OpenAI connection is concrete.** The [December release](https://github.com/openai/math/blob/main/history.md#december-12-2026) connects the transcendence papers to earlier work on algorithms. I rederived the [binary projection formula](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L7006-L7038) and built a [reusable test](https://github.com/jscul/knotlab/blob/main/research/UNTOUCHED-GROUPS-20261212-001/tensor_checks/check.md) for which meetings survive. No unverified conjecture enters our proof. The [release notes](https://github.com/openai/math/pull/8) list 27 new verification challenges and say Lean and Comparator weren’t run during preparation.

| Scope | Verdict | Why |
| --- | --- | --- |
| First loss | **Successful · verified** | Birth four, 16/4,641 (0.345%) under either draw |
| Repeated losses | Proved and reviewed | The weighting changes the infinite answer |
| Tensor test | Useful with a limit | Two counts settled [three of four cases](https://github.com/jscul/knotlab/blob/main/research/UNTOUCHED-GROUPS-20261212-001/tensor_replay/check.md). The loss itself required checking four words together |
| G5 Dynamics and G18 Comparing growth laws | Causation open | We proved descent. The next loss might still happen without the first |

Two designed examples agreed on **all 127 split ranks** and all 28 starting offers. After the same birth, one kept all 15 old meetings and the other kept none.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does one loss enable the next? | 3/3 — Barrier | 2/3 — Testable | Re-pair the first four births, keep the next four fixed → a legal change preventing the second loss or exhaustion | Selected · deferred |
| 2 | Can grown histories hide different choices behind identical observations? | 3/3 — Barrier | 1/3 — Stated | Try to realize the matched statistics in grown histories → a collision or obstruction | Alternative · deferred |

**STOP** on recurrence. Both draws are settled. I’d choose #1 because the eight-birth replay gives a direct test of dependence. #2 would limit what a learner can recover, but matching ranks alone doesn’t match observed frequencies.

**Corrections:** None. The earlier finiteness result concerned consecutive newborn groups.

**Goals:** B432 closed. G5, G16, G17 and G18 advanced. B433 records #1. B426 remains open.

**Assumptions:** A570 and A571 retained. A572 and A573 added.

**Scaffolds:** Two prepared beginnings, restricted draws and designed tensor controls. The random proof prescribes no later births.

All four replays reproduced exactly. The tracker found zero problems and 121 unrelated warnings. A wider check still flags a pre-existing wording change in the direction-search skill.
