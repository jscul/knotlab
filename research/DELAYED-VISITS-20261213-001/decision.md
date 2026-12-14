# Can a loss still act at a visit between losses?

**Yes.** One delayed visit to a whole part of ten can still carry arbitrarily many different earlier causes. In a [three-cause replay](advanced/check.md) the losses at births 16, 25 and 32 all reach their first ten along the continuing ancestry at birth 33. Removing any one of the three alone restores all twenty meetings lost at birth 35. This is **one** later payment. A different construction step gives [arbitrarily many distinct later payments that themselves have consequences](passage/side.md).

Draw an eligible first name uniformly, then a legal partner uniformly. A loss takes away a meeting between two surviving names. To test whether an earlier loss mattered, withhold that birth alone. Keep all the other births in order on their actual named inputs and outputs. The same meeting must be available before and after the later birth in the replay. A missing input fails. [Instrument](instrument.md) · [Prior results and checks](context.md).

## What survives and what it costs

**One earlier loss.** At any observed ten, one specified loss has at most **0.981256** expected directly dependent later losses, over the whole future including every descendant and outside competitor. This uses the worse of the internal and external estimates. Where the earlier six is outside, withholding its birth can change the constraints at only one place in the reduced description. The [conditional proof](bounds/proof.md) and [independent enumeration](review/site.md) cover 129 descriptions and 571 possible places. The estimate does not bound how many tens a new loss can leave.

**All earlier losses.** From the same sixteenth birth a [paid preparation](many/proof.md) brings any finite number k to one common first ten. The named preparation costs exp(−9 k log k + O(k)) under either drawing. Given that preparation under the main drawing, the mean number of distinct direct successors, and even the mean number followed by a genuine further loss through a new ten, grow without bound as k increases. Each member has a limited time to act. Having more members can keep the option open longer. Nothing guarantees the preparation recurs. [Separate renewed families](passage/side.md) · [Checks of the entrance](passage/review-many.md) · [Checks of the renewal](many/review-passage.md).

For a scale comparison at 8,192 causes, within two local services the chance some cause explains a later loss is greater than 699/2912. Any one chosen at entry has chance at most 24679/117117 over its entire future. The [fraction check](many/check.py) does not claim that the mean exceeds one at that specific size. From a fixed starting loss the [cost of reaching such visits](accounting/visits.md) is summable at every fixed number of changes of cause, even allowing other preparations.

**Reusing the estimate.** Charge each earlier loss still in play, keep its option after every competing use, and charge the new loss in every part it leaves. The [exact return proof](accounting/renew.md) gives three decreasing bounds. In one, after each loss the part followed can start at any size through ten. Starting at 12 through 20 it must reach a whole ten before the next loss on the line. There is no cap on earlier preparation, intervening size, outside work or how long that takes. All larger starting parts are included with an explicit waiting factor. After each change the expected total price on covered passages is at most 199/200 of the previous price. Almost surely no such line lasts forever, even chosen in hindsight. [Exact arithmetic](accounting/check.py) · [Second enumeration](review/recursive.md).

**All lines.** A second bound uses visits to ten **or fewer**. It includes an additional allowance for changes missing that visit and for first visits reached too early from parts larger than eighteen. In any surviving line whose followed parts immediately after losses eventually have at most twenty names, more than one transition in a hundred must eventually be of these exceptional kinds. This is a necessary condition for survival. With no size limit the proof bounds the sum of the logarithms of the sizes at exceptions and permits them to be sparse. [Every line](accounting/renew.md#a-necessary-condition-on-every-surviving-line) · [Two changes together](passage/proof.md) · [Any number of changes before a bounded visit](accounting/visits.md) · [Review](review/tags.md).

**Still open.** A line must revisit [some bounded size](../RENEW-CAUSES-20261213-001/renewal/bounded.md). Those visits can be farther apart in number of causal losses, larger or earlier than these estimates pay in full. We need to control the cumulative effect of exceptions alongside covered passages. A chosen preparation with an unbounded conditional count gives no proof of positive survival from a fixed loss. Under [uniform legal pairs](../FREE-CAUSE-20261212-001/turnover/pairs.md) every line dies out almost surely.

**The matched control.** [Two whole presents](verification/check.md) agree by identity on 96 names after birth 22. The same twenty meetings disappear at 24. Omitting birth 15 restores all twenty in one history and none in the other. Moving the double to after that loss gives the same contrast. The present determines the permitted future. To decide what an earlier omission changes we still need information about the past. [Paper and replay](https://github.com/jscul/knotlab/tree/e31d4738b65a8cf48d65f62d9c5819805ec78025/notes/what-the-present-remembers).

**Intuition.** Different earlier causes can give the same later permission a longer time to change. This resembles the literature’s first-moment method for branching processes. Here shared work and shared expiry make independent reproduction an unjustified assumption. The contribution is an inequality on actual payments and their named omissions that does not require independent branches.

| Scope | Verdict | Why |
|---|---|---|
| This attempt · earlier influence at ten | **Status:** Successful | A common first visit, unbounded conditional counts and three reusable bounds |
| Local direction · one charge for a whole visit | Practically exhausted | Unboundedly many distinct renewed visits can follow it |
| Broader exploration · survival from one fixed loss | Searching | An infinite line must pay for repeated exceptions |
| G5 Dynamics | Obstruction learned | Work done earlier remains usable, but keeping it available has a cost |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
|---|---|---|---|---|---|
| 1 | A second loss before the return | 3/3 — Barrier | 2/3 — Testable | From twelve, pay every change before reaching ten or fewer → a reusable bound with one such change, or the first unpaid case | Selected · deferred |
| 2 | Early visits from a large part | 2/3 — Substantial | 2/3 — Testable | From 22 names, keep the actual receipt location → cover early first tens or isolate the split that exceeds the allowance | Alternative · deferred |

**STOP** on charging one ten independently of its history. That price fails even after shared payments are counted once. The first alternative tests how the line can avoid paying by changing causes more than once before a small visit. It reaches the timing gap in G5 with existing rational checks, but the intervening loss can leave several competing parts. The first pass would start at twelve, allow one intervening change and check a finite table with the analytical allowance for larger sizes. Only the stronger restrictions in this study were checked. The second alternative starts at the first size with a delay in the exact-ten certificate. It could improve the waiting bound with the existing split counts but leaves skipped visits unresolved. Both follow-ups are deferred. The 26-name refinement was left aside.

**Corrections:** None to earlier claims.

**Goals:** G5 Dynamics, G6 Growth of emergent information, G16 Learning the rules behind what a system allows and G17 Typical and rare meeting patterns advanced. B450 closes. B451 records the selected question.

**Assumptions:** A591 records how an earlier comparison enters a visit between losses.

**Scaffolds:** Both drawings, prescribed preparations, physical correspondence and what counts as an observed visit. Proof prices cannot select a birth.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 concern how much is learned or forgotten. Neither prices a change of cause before the next visit.

## Final report as sent

2026-12-13 21:38 PST

**Yes. Earlier losses can still matter after a delayed return to ten names.** In the [checked history](https://github.com/jscul/knotlab/blob/main/research/DELAYED-VISITS-20261213-001/advanced/check.md), losses at births 16, 25 and 32 first reach the same ten at birth 33. Withholding any one of them restores all twenty meetings lost at birth 35. We counted birth 35 once.

Under a uniform eligible first name followed by a uniform legal partner, one earlier loss specified at the visit has at most **0.981256** expected direct successors. With many earlier causes still usable, the expected number of distinct productive returns can grow without bound **conditional on reaching that preparation**. The [chance of the prescribed preparation](https://github.com/jscul/knotlab/blob/main/research/DELAYED-VISITS-20261213-001/many/proof.md) falls as exp(−9 k log k + O(k)) for k causes. [Unrestricted survival remains open.](https://github.com/jscul/knotlab/blob/main/research/DELAYED-VISITS-20261213-001/decision.md)

| Scope | Verdict | Why |
|---|---|---|
| B450 · delayed visits | **Status:** Successful | [Three reusable bounds](https://github.com/jscul/knotlab/blob/main/research/DELAYED-VISITS-20261213-001/accounting/renew.md) count every competing part. One pays for returns to ten from parts through size 20 with a factor of 199/200 per change of cause. |
| Local direction · one charge per ten | Retire | The same ten can carry arbitrarily many earlier causes. |
| Broader question · survival | Searching | If the parts followed just after losses eventually stay at 20 names or fewer, over 1% of transitions must miss a visit to ten or fewer before the next loss, or arrive too early for the bound. |
| G5 Dynamics and G16 Learning | Capability gained | We can bound future influence even when the present hides which earlier birth mattered. |

**[What the Present Remembers v1.1](https://prespatial.org/papers#what-the-present-remembers) is published.** The [independent replay](https://github.com/jscul/knotlab/blob/main/research/DELAYED-VISITS-20261213-001/verification/check.md) confirmed identical allowed assignments on all 96 names at birth 22. Both histories lose the same twenty meetings at 24. Omitting birth 15 restores **twenty versus zero**. The present determines future permissions while concealing past causes.

[PDF](https://prespatial.org/notes/what-the-present-remembers.pdf) · [Source and replay](https://github.com/jscul/knotlab/tree/main/notes/what-the-present-remembers) · [Zenodo v1.1](https://doi.org/10.5281/zenodo.25177118) · [Series](https://doi.org/10.5281/zenodo.25166464) · [Preserved v1.0](https://doi.org/10.5281/zenodo.25166465). I verified the files, byline and citation links.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
|---|---|---|---|---|---|
| 1 | A second loss before the return | 3/3 — Barrier | 2/3 — Testable | From twelve, pay every change before reaching ten or fewer → a reusable bound with one such change, or the first unpaid case | Selected · deferred |
| 2 | Early visits from a large part | 2/3 — Substantial | 2/3 — Testable | From 22 names, keep the actual receipt location → cover early first tens or isolate the split that exceeds the allowance | Alternative · deferred |

**STOP** on treating a ten as one opportunity. I recommend **#1** because it tests how a continuing line could escape the bound. The first pass needs one intervening loss and the existing finite checks. Its competing outcomes are the uncertainty. #2 could tighten the timing estimate but leaves skipped visits open. The separate 26-name refinement stayed deferred.

**Corrections:** None. The scoped checks passed. An unrelated local skill edit failed the workspace policy check. The committed policy files passed.

**Goals:** G5, G6, G16 and G17 advanced. B450 closed. B451 records #1.

**Assumptions:** A591 records how visits are counted.

**Scaffolds:** The drawings, chosen preparations and visit tests. Under [uniform legal pairs](https://github.com/jscul/knotlab/blob/main/research/FREE-CAUSE-20261212-001/turnover/pairs.md) every line dies out almost surely.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 were deferred. Neither prices the missed visit.
