# Can one choice make the next two births exclude each other?

**Yes, after either first choice.** Take the first birth and the two later births become alternatives. Postpone it and both later births can happen. Try the first one now and it is refused, even though its two names are available. This can repeat for any prescribed finite number of choices.

| Scope | Verdict | Why |
| --- | --- | --- |
| B435 · Make another choice | **Status:** Successful · proved and independently reviewed | Either first choice changes what the next two can do together |
| Postponement test | Settled | All six orders and both branches |
| Continuing growth | Searching | We supplied the group to use next |
| G5 Dynamics, G16 Learning and G18 Comparing growth laws | Capability gained | Any finite number of earlier decisions can each matter to one later exclusion |

## What we held fixed

Start at the [two competing births](../FIXED-PARENTS-20261212-001/decision.md#two-births-that-rule-each-other-out). Call either one X. Follow the group of six on the other side that the refused birth would have used. On that group make the [same thirteen preparations](instrument.md) for Y and Z. Compare taking X immediately with withholding X while making all thirteen preparations. Match every new name by the birth and its place within it.

The [physical replay](replay/check.md) tests 230 actual proposals. All 18 refusals leave both inputs present. Four further attempts to use an old alternative are counted separately because one name had been spent. Moving X across the preparation, when X is taken in both cases, gives identical relations on 140 names in all four comparisons. Postponement keeps X available. It does not keep its old rival available.

| Earlier preparation | With X already taken | With X pending and all three prepared |
| --- | --- | --- |
| Two earlier meetings across groups | Either Y or Z, never both | Any two in either order. The third fails |
| Two earlier meetings within groups | Both Y and Z | All three in every order |

Fixing all 130 other available names at a [common setting within each case](exterior/check.md) gives 13 missing words on the six inputs in the first case and 14 at the odd setting of the control. Each of the three pairs of proposals in the first case has the four combinations needed to be taken together. No single word witnesses all three individual changes there. The control has the eight combinations for all three. An independent check filled the previously spent names afresh for each of 384 words across the six settings. The [review](review/main.md) confirms the two counts and their limits.

## How far it goes

The [proof](criterion/proof.md#corollary-for-any-fixed-finite-route) shows that after either choice the intact six on the opposite side has exactly the property required to begin again. For any $k\ge2$, prepare a fixed route with $k-2$ earlier decisions and two final offers. Once the inputs exist, take **any proper subset** of those $k$ proposed births, in any order. Every step succeeds. Taking all $k$ fails on the last one. In the control all $k$ succeed. At a single setting for each entrance the missing lists have $(3^k-1)/2$ and $(3^k+1)/2$ words respectively.

This is stronger than showing the same conflict twice. Leave out **any one** earlier decision and the two final births can both occur along with all the other selected decisions. No particular trial must come first once they are prepared. Only the first two choices were replayed. The general result follows by eliminating the intervening parities, with no extrapolation from the counts.

**Intuition.** The dependence belongs to the whole set of possible actions. Committing one leaves a smaller instance of the same dependence. The literature's [uniform matroid](https://people.csail.mit.edu/stefje/fall15/notes_lecture8.pdf#page=4) of rank $k-1$ on $k$ elements has exactly these possible subsets. What this adds is a way to realize them by actual legal births on disjoint inputs and to renew the choice on the group left over. This description applies only to the prepared trials. It gives no rule for finding the next six.

## The comparison with OpenAI

The [manuscripts and exact comparison](comparison/check.md) point to a shared interest in which structure a rule forces. Their tensor work studies the cost of converting or sharing information among specified parties. Here we need to preserve the names that future births can spend. Treat each of the three pairs as one party and a reversible linear change on just one party exchanges our two indicators. Keep the six names separate and four of the 31 divisions distinguish them, with ranks 5 and 8. The other 27 agree. This is a choice about how **we** represent the growth test. No external theorem is used in the growth proof.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can growth recognize the next six? | 3/3 — Barrier | 2/3 — Testable | Hide birth order and names after each choice → a rule that recognizes the next group twice or a symmetry moving it to a rival | Selected · deferred |
| 2 | Can the six separate inputs distinguish the preparations with the other names still free? | 2/3 — Substantial | 2/3 — Testable | Put the other names with one side of each division → a separating rank or agreement on the four tests and both branches | Alternative · deferred |

**STOP** on the matched choices. Their dependence and its finite repetition are settled. Recognizing the group is a separate decision about how much of the supplied procedure growth can replace.

1. Removing the supplied group would address the main remaining obstacle to G5. Limit the first check to the two recorded choices and their outcomes. A symmetry may exchange the desired group with a different one, or all equivalent groups may work. Do not distinguish names by their numbers. No new growth run was made.
2. The four exact rank differences give a targeted test for G16. Other assignments may erase them when the outside names are retained as additional columns. Even if the ranks differ, that would not yet select a group for growth.

**Corrections:** None.

**Goals:** B435 settled. G5, G16 and G18 advanced. B436 records direction 1.

**Assumptions:** A574 and A575 tested and retained. A576 added.

**Scaffolds:** Supplied preparations, pairings, route and the choice of names for each trial. The fixed outside settings and the two groupings belong to the comparison. No weighting or spontaneous selection is inferred.

**Basket:** Taken B435. Recovering birth order (ORDER-FREE-20261210-001#2) asks more than recognizing the next usable six. The repeated-knot test (FIX-PATTERNS-20261210-001#1) and B424's supply question do not by themselves select it.

## Final report as sent

2026-12-12 16:02 PST

**Lateral overall. The closest overlap is G1, space from a law.** OpenAI’s [November manuscript](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex#L167-L203) asks how geometry can follow from the rules for sharing information. Two links through a common party can supply one direct link. That forces the costs to obey the triangle inequality.

**They’re further along on the mathematics of those costs** and their [proposed applications to number theory](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/history.md#december-12-2026). They start with parties and allowed operations. We ask how the relationships themselves arise and whether one can produce the conditions for the next. I see a shared intuition. I don’t see evidence they’re converging on our full goal.

[Their December example](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L310-L334) shows how every division into two groups can give the same rank while the cost differs. In [two examples we designed](https://github.com/jscul/knotlab/blob/main/research/UNTOUCHED-GROUPS-20261212-001/tensors/proof.md#all-cuts-of-the-eight-letter-tables), all 127 ranks and all 28 initial offers agreed. After the same birth, one kept **all 15** remaining meetings between old names. The other kept **none**.

| Scope | Verdict | Why |
| --- | --- | --- |
| Can one choice produce another? | **Status:** Successful | Either first choice works |
| Prescribed repetition | Settled | Any finite number of choices |
| Growth choosing its own route | Open | We still picked the next six |
| G5 Dynamics | Capability gained | Each earlier decision can matter to the last |

[The new proof](https://github.com/jscul/knotlab/blob/main/research/CHOICE-FROM-CHOICE-20261212-001/criterion/proof.md#corollary-for-any-fixed-finite-route) gives a simple example. Take X and you can have Y or Z. Postpone X and you can have both, but then X fails. We proved this for arbitrarily many prepared offers. Any one can be omitted and all the others work in any order. Whichever comes last fails.

[In our direct comparison](https://github.com/jscul/knotlab/blob/main/research/CHOICE-FROM-CHOICE-20261212-001/comparison/check.md), a reversible linear change exchanges the 13-word and 14-word lists of missing combinations when we group the six inputs into pairs. Keep the six names separate and four of 31 divisions distinguish them. **The grouping can hide a difference that matters to growth.**

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can growth recognize the next six? | 3/3 — Barrier | 2/3 — Testable | Hide order and names → recognition twice or a competing symmetry | Selected · started |
| 2 | Do the ranks still differ with outside values free? | 2/3 — Substantial | 2/3 — Testable | Check the four divisions → difference or agreement | Alternative · deferred |

**GO** on #1 under the new goal. I’ll hide the order and names at the two saved choices and check for rival groups. If several groups look identical, the crucial test is whether any of them can renew the choice. #2 tests the reach of the comparison, but it still supplies the six inputs.

**Corrections:** None. The research checks passed. A wider check flagged an unrelated local policy edit and passed on committed files.

**Goals:** G5, G16 and G18 advanced. B435 closed. B436 records #1.

**Assumptions:** A574 and A575 retained. A576 added.

**Scaffolds:** We supplied the preparations, route and grouping. No claim about spontaneous growth.
