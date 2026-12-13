# Can one loss keep reaching new parts?

**Yes for any finite demand.** Start from one eight-name knot. Choose the first eligible name uniformly, then one of its legal partners uniformly. Almost surely a **single history**, without any preferred preparation or timing, contains a common earlier loss whose effect reaches as many separate parts as we ask for, with as many further links in each as we ask for. Every fixed finite demand is met infinitely often. Different demands can use different starting losses. For **each** starting loss and followed collection, its number of first departures is finite almost surely. Whether one loss can have an endless line across changes of part remains open under this draw.

## What was necessary

A payment removes a possible meeting between two names that still exist. Leave out one earlier payment and keep every other birth, its inputs and the same proposed meeting. The earlier payment counts if the meeting becomes possible again. A missing input fails the test. The next link gets its own test. A departure counts when the loss happens among descendants of a part that separated from the collection being followed. The births still act on the whole pattern. [Definition and controls](instrument.md) · [Prior results and intuition](prior_work.md)

* [Which payment mattered?](replay/check.md) For the five-name group, removing the payment that visibly separated a pair restored none of ten watched meetings. Removing an earlier payment restored all ten. Both alternatives after doubling a four worked separately. Paying either prevented the other. [Reason and limits](exception/proof.md) · [Review](exception/review.md)
* [A common cause](challenge/proof.md) can need a further payment before its effect is seen in many parts. In the [eight-group replay](fan_check/check.md) the 88th birth was needed at the next loss. That loss in turn mattered at five different parts on one later history. In one of the two tests the 88th birth alone restored none of those later meetings. In the other it also restored three. A direct shortcut is a real possibility.
* [A further three rounds](fan_check/hits.md) in a separate four-group replay put the same tests on eight meetings each time. Only omitting the immediately preceding loss restored them. The [general argument](renewal/long.md) shows that on this continuation each later watched meeting has one individually necessary earlier payment. Other preparations **can** also matter at the first loss inside a ten. [Independent comparison](late/long.md)
* One prepared family with $m$ terminal groups can give at least $\lfloor\sqrt m\rfloor$ separate departures, each with $\lfloor\log m/(30\log\log m)\rfloor$ more links after its first loss. The conditional probability tends to one under **either** uniform first names or uniform legal pairs as the preparation grows. This prices the intervening payment as well as the later ones. It gives no such frequency for making the preparation. [Independent probability check](late/review.md) · [Why all fixed finite demands occur under first names](renewal/long.md#inside-one-history-from-the-seed)

## What can run out

Here and below the quantitative bounds use uniform first names. Upper bounds conditional on a loss begin at an observed prefix. One may look back afterwards to find the successful descendants. Choosing the start because its future succeeded would change the comparison.

* [In a large continuing collection](late/proof.md), a specified late ordinary loss at local draw $n$ has at most order $1/n$ chance of a direct departure on the stopped regular continuation. Allow internal links first, and the expected number of distinct parts reached is at most order $(1+U_n)/n$, with $U_n$ the untracked names. [Different roots keep succeeding](late/occurrences.md) on every surviving collection almost surely. [Review](challenge/review.md)
* When a group is used twice at one birth, its remaining names and the new six may still have to be tested together. For the [specified rules for following such groups](renewal/proof.md), the expected number of direct successor losses is at most $552/721$. It is almost sure that an endless line cannot stay within those rules. [Counting distinct departing families](renewal/first.md) gives less than $3/4$ even with unrestricted service once they separate. Most further payments taking both names from a still-joint group end the estimate there. No payment is prevented.
* [One exception](renewal/twelve.md) matters. A group of twelve can produce another such twelve after three payments. Omitting the preceding loss restores the watched meeting. Omitting one two returns earlier leaves it impossible. The [exact three-payment return](challenge/twelve.md) has chance $1/4180$ including all interchangeable choices. Even allowing every later intervention inside that twelve, the expected number of direct successor losses is at most $1365/3344$. A chosen infinite repetition is legal and this particular way of continuing has probability zero.
* [Count the groups with at most two names left](restart/proof.md). Each can add at most one independent restriction of the kind needed for another split. For a designated independent even six the expected number of loss births before the omitted payment's outputs are used is at most $4/5$. The [chance of any restored loss there](restart/earliest.md) is at most $881/6240$. [Rank and price review](exception/renewal_review.md)
* In each prepared ten, [the first tested loss leaves a pair and a sixteen](restart/after.md). From that observed loss, the chance that even one later loss needs it is less than **13.5%** and their expected number is less than **0.678**. This includes arbitrary later activity in both families. [All 4,095 two-payment histories avoiding the new six](fan_check/hits.md) leave all 276 remaining offers open at the second step. [The price check](renewal/checks.md) also gives the exclusion for alternation with the specified twelve.

The positive and negative claims therefore fit together. The construction spends earlier preparation to provide many opportunities. Each individual successful continuation can be expensive. Its next payment can leave a different group with a different price. Uniform pairs still [almost surely exclude an endless line](../FREE-CAUSE-20261212-001/turnover/pairs.md). Under first names the [zero-or-one question](../FREE-CAUSE-20261212-001/turnover/frontier.md) is still open. This is a dependence among possibilities. An observer checks the refused meetings. Growth never had to try a refused proposal.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · first departures | **Status:** Successful | A bound below one and a family that defeats it outside its scope |
| Local direction · counting departures alone | Retire | A single prepared group can release arbitrarily many parts |
| Broader · one endless line | Unresolved | The starting loss changes as the demand grows |
| G5 Dynamics · G17 Typical and rare meeting patterns | Capability gained | Each later loss can need its immediate predecessor alone |

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can one line rebuild the ability to split? | 3/3 — Barrier | 2/3 — Testable | Follow the sixteen after a split → a second split needing that loss or an obstruction | Selected · deferred |
| 2 | Can the present identify the one necessary payment? | 2/3 — Substantial | 3/3 — Ready | Exchange the two fives → recover the cause or exhibit a tie | Alternative · deferred |

**STOP** on trying to give every starting loss the same price independent of preparation. Counting the visible groups or repeating a larger prepared history cannot repair the counterexample. Direction 1 would address the missing renewal of preparation. We priced one generation in the sixteen. The new test would allow two fresh tens to be prepared inside its descendants and ask whether a common necessary loss can reach both by a line from the original loss. Start with this one finite pattern of two departures. The chance for repeated returns is a separate question. Direction 2 uses the exceptional uniqueness in the later rounds to test a predictor of the earlier payment. The two fives give an immediate exchange control, though a common permission table can hide which payment occurred. I prefer the renewal question for G5.

**Corrections:** None to earlier results. The first attempt at a full projection reached its memory cap. Exact successive projections passed the same physical tests.

**Goals:** G5, G6 and G17 advanced. B443 answered at its stopping test. B444 records the renewal question.

**Assumptions:** A584 added. A583 retained.

**Scaffolds:** We chose the draws, monitoring rules, finite preparations and proposed meetings. The random histories use no preference for them.

**Basket:** Took B443 over the repeated-knot deletion and birth-order checks. The one-bit comparison helps distinguish repeated use from a growing number of necessary inputs. The causal test directly answers the selected first-departure question.

## Final report as sent

2026-12-13 09:31 PST

**Yes, for any finite number of parts and any finite number of further links in each.** Start from one knot, draw an eligible name uniformly, then draw a legal partner uniformly. Almost surely, one history meets every such finite demand. For each, the separate effects share a common earlier cause. [Proof](https://github.com/jscul/knotlab/blob/main/research/FIRST-DEPARTURE-20261213-001/renewal/long.md)

A loss means two surviving names could meet before a birth and cannot meet afterwards. In [one replay](https://github.com/jscul/knotlab/blob/main/research/FIRST-DEPARTURE-20261213-001/fan_check/check.md), an earlier loss mattered to a second one. Omitting the second payment restored meetings in **five separate parts**. Omitting the original cause alone restored none of those meetings. In [a separate three-round replay](https://github.com/jscul/knotlab/blob/main/research/FIRST-DEPARTURE-20261213-001/fan_check/hits.md), only omitting the immediately preceding loss restored all eight watched meetings each time.

We also found [a twelve-name part that makes another of its kind in three births](https://github.com/jscul/knotlab/blob/main/research/FIRST-DEPARTURE-20261213-001/challenge/twelve.md). It can repeat indefinitely by prescription. Under uniform first names, each exact return has chance **1 in 4,180**.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · first departures | **Status:** Successful | A bound below one and a family that defeats it outside its scope |
| Local direction · counting departures alone | Retire | A single prepared group can release arbitrarily many parts |
| Broader · one endless line | Unresolved | Different demands can use different starting losses |
| G5 Dynamics · G17 Typical and rare meeting patterns | Capability gained | Each later loss can need its immediate predecessor alone |

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can one line rebuild the ability to split? | 3/3 — Barrier | 2/3 — Testable | Follow the sixteen after a split → a second split needing that loss or an obstruction | Selected · deferred |
| 2 | Can the present identify the one necessary payment? | 2/3 — Substantial | 3/3 — Ready | Exchange two five-name groups → recover the cause or exhibit a tie | Alternative · deferred |

**STOP** on counting departures alone. After the tested loss inside a ten-name part, [the chance of even one further loss needing that payment](https://github.com/jscul/knotlab/blob/main/research/FIRST-DEPARTURE-20261213-001/restart/after.md) is below **13.5%** under uniform first names. A later payment can leave a different pattern, so that bound cannot settle survival forever. Uniform legal pairs still exclude an endless line almost surely.

#1 starts with the sixteen names left together and asks whether they can produce two fresh parts that both still need the earlier loss. That tests renewal directly. #2 has an immediate exchange test for what the present pattern remembers.

**Corrections:** None.

**Goals:** G5, G6 and G17 advanced. B443 closed. B444 records #1.

**Assumptions:** A584 added. A583 retained.

**Scaffolds:** We chose the drawings, comparisons and finite examples. No preference steered the random births.

**Basket:** Took the first-departure question over repeated-knot deletion and birth-order recovery.

[Published study](https://github.com/jscul/knotlab/blob/main/research/FIRST-DEPARTURE-20261213-001/decision.md). The replays reproduced. One calculation hit its memory cap and passed when checked in stages. The tracker found zero problems and 121 warnings on other records. The policy check passed on committed files. An unrelated local instruction edit still fails it.
