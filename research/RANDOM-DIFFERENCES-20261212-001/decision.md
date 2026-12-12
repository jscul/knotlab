# Drawing the same pairs after different beginnings

**Almost surely there is a last new difference, if there is one at all.** But even after that birth the next one remains possible. From every finite prefix the number of further new differences has positive chance of being exactly zero, exactly one or any other finite number. This holds for both random draws tested here.

| Scope | Verdict | Why |
| --- | --- | --- |
| B431 · new differences | **Status:** Successful · proved and reviewed | Almost surely finite under either weighting. Finite expectation under uniform first names |
| Inherited differences | The drawings disagree | Infinite repetition has positive probability under uniform first names, zero under uniform pairs |
| G5 · Dynamics | Consecutive outputs settled | Seeing an old division on new descendants can continue after the last new division |
| G17 · Typical and rare meeting patterns | Capability gained | Both draws offer exactly the same continuations from each prefix |

## What the comparison measures

Start with [two histories of seven knots](../MEETINGS-AND-RETURNS-20261212-001/partners/proof.md) that paired the same four names differently. Draw only in the last six names and their descendants. In the history made with two earlier crosses, draw a first name uniformly then a permitted partner uniformly, or give every permitted pair equal chance. Use each chosen pair in both histories. Keep both full earlier records for testing permission. This is one coupled draw, restricted to the supplied part. [Instrument](instrument.md) · [Earlier work](prior_work.md)

Look at two consecutive births that leave both groups of six entirely available. We count a difference when none of the 36 possible meetings between groups works in the first history and every one works in the other. A new division requires that their four inputs could all meet each other **before either birth**. Otherwise the division was inherited. A meeting is tested without taking it.

The four inputs give an exact test. With all the other values held at one setting, can all eight words of one parity on those four inputs be missing? If so, the outputs can meet. The answer is the same for any executable pairing of those four names. Reversing the births can change which one made the division. The four names can all be arbitrarily many steps from the original group. [Proof](criterion/proof.md) · [Replays](draw/check.md)

## What happened, and why

The [exact census](early/check.md) covered all 8,680,905 named histories through four births. By birth three the chance of a new difference is $16/455$ under either draw. By birth four the chances are $5864/69615$ (8.42%) under uniform first names and $1423064/25270245$ (5.63%) under uniform pairs. Every double report this early reuses an output. At a split into groups of two and sixteen, the chance of spending the separated pair next is $1/9$ under uniform first names and $1/121$ under uniform pairs. These are exact probabilities under the specified draws.

* Under [uniform first names](counts/proof.md), every name gets a turn almost surely. But some new parts separate identically in both histories, and all their descendants can be set aside when looking for a difference. The [share still able to matter](names/proof.md) falls fast enough, together with a bound on the number of choices that can make a new division, to give a finite expected count.
* Under [uniform pairs](pairs/proof.md), the number of offered pairs grows quadratically almost surely. The two draws that can make a new difference require an exceptional concentration of four inputs. The [count](counts/support.md) includes a genuine exception found by the referee, where all four came from one earlier group. The [15-birth control](counts/traces.json) gives zero versus 36 there, changing to 36 in both histories when one earlier test is omitted.
* [Every finite count](counts/exact.md) remains possible. There is always a continuation giving another new report. There is also a way to start a separate group with identical answers. Under uniform pairs its descendants have a positive chance of taking every later draw. Under uniform names, a sufficiently long finite stretch there makes the expected number of further new reports smaller than one.
* For **inherited** comparisons, [uniform first names](names/inherited.md) give a positive chance that two separated parts both grow enough to keep supplying consecutive fresh outputs. Each of two earlier outputs contributes through actual births to the corresponding later groups. On the constructed event, the number of disjoint inherited reports through birth $n$ eventually exceeds a positive history-dependent constant times $n^{0.747644}$. This is a lower bound. Probability one has not been shown. Under [uniform pairs](pairs/inherited.md) even these comparisons occur only finitely often almost surely.

The advisor proposed the four-input check, the third-birth count and the independent identical part. The [independent review](review/main.md) checked these and both probability arguments. The proof reached the stop, so the planned 64 histories of 256 births per weighting were **not run**. The two disposable 16-birth timing paths enter no estimate. The result concerns consecutive births in the whole supplied part. It leaves open how often an older meeting is lost elsewhere.

**Intuition.** In the literature's [decisive Markov chains](https://www.pure.ed.ac.uk/ws/portalfiles/portal/17904285/Abdulla_Henda_ET_AL_2007_Decisive_Markov_Chains.pdf), a target is almost surely reached or becomes unreachable. Here the target of a new difference stays reachable even along a future that never shows it. Recording the last two births makes the target a property of the current record. The contribution here is deriving this behavior and the distinct inherited outcomes from the physical choices of one growth law. The comparison supplies no proof premise.

The two substantive results are the four-input test and the two probability arguments. One closure records them. The checks support these results and add no separate theorem.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a birth keep changing what untouched groups can do? | 3/3 — Barrier | 2/3 — Testable | Follow lost meetings without requiring consecutive births → proof, obstruction or bounded estimate | Selected · deferred |
| 2 | Can favoring small groups make another new division unavoidable? | 2/3 — Substantial | 2/3 — Testable | Give each complete menu equal chance → test whether the finite-count argument survives | Alternative · deferred |

**STOP** on B431. Both weightings answer the consecutive question. Direction 1 changes the observation, keeping the two draws. It tests whether a requirement we supplied explains the limit on repeated change. A meeting between 43 and 57 already ceases when 47 and 51 meet, with neither supplier used. Require a change between two entirely intact groups across one birth, with the groups' birth times unrestricted. Stop at an argument for recurrence, an obstruction or a timed comparison of up to 64 paths of 256 births per weighting. Direction 2 changes the draw. The 1/9 versus 1/121 check shows why the weights might matter, but both previous choices still give a finite total of new reports. The first direction is closer to the question of revising earlier relationships.

**Corrections:** None. The single-group exception was found and tested before the claim left this study.

**Goals:** B431 closed. G5, G16, G17 and G18 advanced. B432 records the changed observation.

**Assumptions:** A525, A568 and A569 challenged and retained. A570 and A571 added.

**Scaffolds:** The matched beginnings, supplied six, coupled draws and consecutive-output comparison. Draws and the treatment of inheritance were varied. A prescribed finite beginning in a positive-probability proof does not prescribe the later random history.

**Basket:** Deferred the repeated-knot deletion check and the order reconstruction question (FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2). Reconstructing the order would not test whether adjacency in that order explains the limit.

## Final report as sent

2026-12-12 13:01 PST

**Under both random draws, consecutive births reveal only finitely many new divisions, with probability one.** Yet after any finite history, there’s a positive chance of exactly zero more, exactly one more, or any other finite number. Nothing in the present pattern announces the last one.

We started with two histories that paired the same four names differently. We drew a name and then a legal partner uniformly, or drew a legal pair uniformly. We replayed the same births in both histories. Sometimes two fresh groups of six could meet in **all 36 ways** in one history and **none** in the other. We counted a division as new only if every pair among the four inputs was legal before either birth.

| Scope | Verdict | Why |
| --- | --- | --- |
| New divisions | **Proved and reviewed** | Almost surely finite under both draws |
| Old divisions on fresh descendants | The draws differ | Infinite repetition has positive probability with uniform first names and zero with uniform pairs |
| First four births | Exact census of 8,680,905 histories | Chance of at least one by then was 8.42% with uniform first names and 5.63% with uniform pairs |
| G5 Dynamics | Open beyond consecutive births | One birth can change a meeting between two names it never uses |

**What matters for recursion is the difference between creating a division and passing it on.** Both sides can keep producing descendants that reveal the same old division. With uniform first names, this can happen infinitely often. Its exact probability remains open.

[Published result](https://github.com/jscul/knotlab/blob/main/research/RANDOM-DIFFERENCES-20261212-001/decision.md) · [Exact census](https://github.com/jscul/knotlab/blob/main/research/RANDOM-DIFFERENCES-20261212-001/early/check.md) · [Independent review](https://github.com/jscul/knotlab/blob/main/research/RANDOM-DIFFERENCES-20261212-001/review/main.md)

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can births keep changing what untouched groups can do? | 3/3 — Barrier | 2/3 — Testable | Track formerly possible meetings lost in one birth → proof, obstruction or bounded estimate | Selected · deferred |
| 2 | Can favoring small groups make another new division unavoidable? | 2/3 — Substantial | 2/3 — Testable | Give each complete menu equal chance → test whether the finiteness proof survives | Alternative · deferred |

**STOP** on the consecutive-birth question. I’d take **#1**. We saw 43 and 57 lose the ability to meet when 47 and 51 met. That gives us a way to test your idea about revising earlier relationships while keeping the growth law and both draws unchanged. **#2** changes the weighting, which already affects inheritance.

**Corrections:** None. We confirmed the advisor’s 16/455 chance by birth three and reproduced a four-input exception the referee found before publication. The proof covers it. Study checks passed. An unrelated instruction edit still fails the repository policy check.

**Goals:** B431 closed. G5, G16, G17 and G18 advanced. B432 records #1.

**Assumptions:** A525, A568 and A569 challenged and retained. Added A570 for the common draws and A571 for what counts as new.

**Scaffolds:** Two prepared histories, a supplied starting six and identical later draws. The proof settled the question, so the planned 64 histories per weighting were not run.

**Basket:** Deferred the deletion and order checks. Neither tests whether a birth changes an untouched group’s options.
