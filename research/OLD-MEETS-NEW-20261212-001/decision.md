# Can a survivor meet a new name?

**Yes. For this eight-name law, the present relationships tell us what the pattern can do next.** Give just two exact fractions for every pair of available names. Among the missing words, how many cease to be missing when those two letters exchange, and how many have different letters there? Give one legal pair to spend. The fractions determine exactly which survivors can meet any of the six fresh names. This holds after every finite legal history from the seed.

There is a stronger consequence. The fractions recover the whole named relation, so they determine both numbers again after the chosen birth. The same argument applies after every further choice. Different pasts can give the same present. Under one matching of the available names they can never have the same two tables and then disagree about what is permitted after the same change.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · B438, old names meeting new ones | **Status:** Successful · proved | Every finite history, every permitted pair and every corresponding survivor |
| Local direction · Predicting changes from two numbers per pair | Continue | The complete numerical update follows from the recovered relation |
| Broader exploration · Whether one choice can renew another | Known alternatives | Earlier work gives returns along prescribed choices and arbitrarily long finite runs under one random order |
| Long-term goals · G16 Learning the rules behind what a system allows, G5 Dynamics and G1 Space from a law | Capability gained | The present relationships recover the grouping and all finite options. They leave selection open |

## Why the three products missed it

At [49 births](replay/check.md) all three products were $196/6075$. Yet the individual comparisons inside two pairs gave unequal shares $5/6$ and $31/36$. The corresponding ratios of simultaneous flip shares were $1/3$ and $4/27$. After spending 4 and 79, fresh name 303 could meet 166 and could not meet 25. The reader correctly admitted **108 of 202** surviving names. It also agreed on all 924,176 triples inside the acting part. This is a failure of a shortcut, exactly as in the [earlier record](../TWO-COUNTS-20261212-001/reduced/control.md).

In the [ten-birth control](fair/replay.md) fixing either value on an attachment left all 507 internal comparisons in two grown branches unchanged. Checking the branches against the remaining names revealed that exactly one of three branch values had to be zero. All 276 old–new trials agreed. An unmarked arm can matter even when one cannot see its value inside either of the two arms being compared.

## How the proof works

1. Read which names can meet now and how often two letters can flip together while a word stays missing. Both follow from the two measured fractions. Find the [knots with four or more changing places](changing/proof.md). If a parity equation beside one of them cannot yet be distinguished, keep their outward parts together temporarily.
2. Between those knots, test small groups of branches. An ordinary parity equation allows a joint flip at every supported outside setting. Requiring exactly one zero loses a pair of values. A restriction on four invariant places has a different signature, including what must remain possible at each outside setting. Two balanced branches can look identical against every other name. Even then, [how the remaining names compare to one another](review/fair.md) separates the two types.
3. Each successful test groups branches at the same actual site in **every** pattern agreeing with the measurements. Combining them gives the counts for another test. One direction can be left unknown throughout. That is enough to [resolve the earlier tie](review/outgoing.md) from the other directions. Once the grouping is read, the fixed law determines the signs.

[Complete proof](general/proof.md) · [Reader](general/read.py) · [Independent assembly review](review/assembly.md) · [Final referee](review/referee.md). The induction compares all matching histories and all symmetries within one history. Earlier steps include the [single parity equation](tie/proof.md), [arbitrary alternations](alternating/proof.md), [mixed groups of six](decompose/biased.md) and [invariant four-place restriction](decompose/four.md). The calculations use no external manuscript as a premise.

**Checks.** The [separate enumeration through 22 names](bound/proof.md) found 925,868 distinct measured patterns in a necessary superset. Every tested symmetry generator preserved the whole relation. The [executable reconstruction](general/check.md) independently recovered the site partitions on all 34,930 descriptions through 18. On a 132-birth history, it resolved the additional tie and predicted 278 permissions and 256 refusals. These are checks of the mathematics. Review was by separate agents within this task, with no external replication or proof assistant.

**Intuition.** A pair can lose information which its relationships to other names still carry. Here that information can be read repeatedly because the law restricts how groups can fit together. Nothing in the argument recovers which past occurred, establishes physical space or gives a comparable inverse for arbitrary logical relations. Exact fractions and the entire named pattern matter. No practical cost bound or robustness to rounding has been established.

**Where renewal stands.** Two counts give all finite possibilities after any chosen birth, including joint permission, by the [common-setting criterion](../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md#predicting-joint-permission-before-any-birth). Growth can reproduce the same kind of productive choice. A [preference](../READ-THE-NEXT-SIX-20261212-001/policy/proof.md) keeps one line going. With a [uniform eligible name followed by a uniform legal partner](../READ-THE-NEXT-SIX-20261212-001/policy/random.md), every finite length of the tested return occurs almost surely, but one line of those immediate returns almost surely ends. Predicting all finite possibilities leaves open whether an interrupted line can keep repairing itself.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can an interrupted choice renew itself? | 3/3 — Barrier | 2/3 — Testable | Allow one intervening birth in a released six's continuing part → a repaired choice that still needs the earlier one, or exhaustion through four births | Selected · deferred |
| 2 | How precisely must growth read the two fractions? | 2/3 — Substantial | 2/3 — Testable | Vary the branch counts in the measured ties → two whole tables arbitrarily close with opposite permissions, or a separation bound in this family | Alternative · deferred |

1. Finding a repair would test whether a continuing line can survive an interruption. The three-birth return and matched postponement are already explicit. A fourth birth could remove the old dependence. A genuine repair must lose its later exclusion when the earlier choice is postponed, with the subsequent inputs held fixed.
2. This tests the use of exact fractions. Varying branch sizes is concrete, but all entries under one correspondence must approach one another, including those inside the arms.

**STOP** on B438. The all-history question is answered. Both directions are deferred under the requested stop.

**Corrections:** None. The earlier bounds and tied products stand. The earlier open case is now answered.

**Goals:** B438 settled. G1, G5 and G16 advanced. B439 records direction 1.

**Assumptions:** A579 records the measured permission question. A525, A577 and A578 retained.

**Scaffolds:** The eight-name law, both exact fractions on every available pair, equal weight on missing words and a proposed birth. The roots, replays and finite lists are checks or calculation choices. No grouping, chronology, preference or weighting of histories is supplied to the theorem.

**Basket:** B438 taken. The earlier [interrupted return](../READ-THE-NEXT-SIX-20261212-001/decision.md) becomes the selected test. The competing precision question leaves the existence of such a repair open.

## Final report as sent

2026-12-12 18:47 PST

**Yes. Under the eight-name law, the two fractions on every pair determine every next meeting.** Two reachable patterns with identical measurements under one matching cannot disagree about which survivor can meet a fresh name after the same birth.

The [proof](https://github.com/jscul/knotlab/blob/main/research/OLD-MEETS-NEW-20261212-001/general/proof.md) goes further. Count how often exchanging two letters takes a word off the missing list, and how often those letters differ. Together these fractions recover **the entire set of missing words**, with each name in its place. That settles the earlier numerical question too. After any chosen birth, both fractions can be determined again, and the calculation can repeat after every further choice.

The key was comparing the branches with the rest of the pattern. In one [ten-birth replay](https://github.com/jscul/knotlab/blob/main/research/OLD-MEETS-NEW-20261212-001/fair/replay.md), all 507 comparisons inside them stayed unchanged when their branch values were fixed. Comparisons with the remaining names revealed which restriction joined them.

| Scope | Verdict | Why |
| --- | --- | --- |
| B438 · Old names meeting new ones | **Status:** Successful · proved | Every finite reachable history, including symmetries |
| Predicting changes | Continue | At [49 births](https://github.com/jscul/knotlab/blob/main/research/OLD-MEETS-NEW-20261212-001/replay/check.md), all 108 permissions and 94 refusals matched despite the tied products |
| Continuing production | Open | Predicting the options leaves the choice of birth open |
| G16 Learning the rules behind what a system allows, G5 Dynamics and G1 Space from a law | Capability gained | The relationships recover the grouping without supplied order or layout |

The [reader](https://github.com/jscul/knotlab/blob/main/research/OLD-MEETS-NEW-20261212-001/general/check.md) recovered all 34,930 tested patterns through 18 names. A [separate check](https://github.com/jscul/knotlab/blob/main/research/OLD-MEETS-NEW-20261212-001/bound/proof.md) covered 925,868 through 22. The [independent referee](https://github.com/jscul/knotlab/blob/main/research/OLD-MEETS-NEW-20261212-001/review/referee.md) upheld the proof within this task. External replication and formal verification remain open.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can an interrupted choice renew itself? | 3/3 — Barrier | 2/3 — Testable | Allow one intervening birth → a return still needing the earlier choice, or exhaustion through four births | Selected · deferred |
| 2 | How precise must the fractions be? | 2/3 — Substantial | 2/3 — Testable | Vary the tied examples → arbitrarily close tables with opposite permissions, or a separation bound | Alternative · deferred |

I’d pursue #1 because it tests whether growth can keep one productive line alive. #2 tests how much precision that prediction costs. **Stopped here as requested.**

**Corrections:** None. The tracker found zero problems and 122 warnings, including the deferred follow-up. A wider policy check failed on an unrelated local edit and passed on committed files.

**Goals:** B438 complete in about 43 minutes. G1, G5 and G16 advanced. B439 records #1.

**Assumptions:** A579 added. A525, A577 and A578 retained.

**Scaffolds:** Both fractions are exact and every missing word counts equally. The chosen histories are controls. No weighting of histories.
