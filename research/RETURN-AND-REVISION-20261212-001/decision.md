# Can a binding recover in time for its next use?

**Two first tests.** A later birth can force changes on many earlier distinctions. Two returning families can first contribute together at the same later age even when they returned at different ages. These are results under different growth laws. Whether the time between uses lets a binding recover remains open.

| Scope | Verdict | Why |
| --- | --- | --- |
| Changing earlier letters | **Status:** Successful · obstruction proved | No fixed allowance keeps the solution ready indefinitely |
| Two fresh releases | **Status:** Successful · exact count | Coincidence gives more ways for one pair to contribute |
| Continuous readiness | Retire under this test | Even random draws impose unbounded losses |
| Continuing production | Searching | Recovery at actual uses remains open |
| G5 Dynamics and G18 Comparing growth laws | Obstruction learned | Ancestry alone supplies no choice of what happens next |

**Changing earlier letters.** Give growth its actual legal pair. A strategy sees that pair and the whole past. It can change old values and choose fresh ones, keeping every knot valid. Count a change even on a name already spent. On one separate six a choice of the two ones in `110000` leaves four zeros. Swapping two old letters gives `011000`, which works. Of 450 possible first cases, 420 need no change and the other 30 each need two. [Exact checks](repairs/check.md)

Later, a chain of knots can require the successive pairs to disagree only after a single switch. For example, the parities can read `000111` but cannot read `001011` when this part is ready. Two different legal draws demand that the switch lie near different ends of the chain. Moving it requires changing earlier spent letters. With N middle knots, the best preparation for the two specified interior draws has worst repair cost `ceil((N−3)/2)+4` for N at least four. A smaller example with six knots in that part forces four changes at the seventh. [Chain proof](revision/proof.md)

**Random growth.** For a binding to force agreement of a pair at its use, the present available letters must differ from some missing word in just one place. Draw a uniform first name and then a uniform legal partner, conditional on everything already chosen. For each strategy with a fixed allowance, almost surely the minimum number of differences exceeds every fixed bound infinitely often. Many separate chains occur together, and consecutive draws can demand more changes than the strategy has in total. This proof permits changes anywhere. It gives no practical onset and allows a subsequent recovery. [Proof](global.md) · [Independent challenge](review/revision.md)

**Two returns.** In a supplied start of 21 knots the two families release every 16 and 24 parent steps. Use each fresh release at its actual age, allowing any intervening descendants. Releases at ages (95,95), (47,143) and (143,47) all first have a common descendant at age 178. They account for 112,896, 52,272 and 42,768 distinct earliest births respectively. Coincidence gives more than either other pair. At later ages the number of staggered pairs grows. Even restricting to ages admitting coincidence, its share tends to zero. The earliest age comes from a common word of length 13. These are counts under complete ordinary growth. They do not establish that a clock changes the other or that a logical knot binds them. [Proof](rhythm/proof.md) · [Counts](coincidence.md) · [Checks](clocks/check.md) · [Independent challenge](review/returns.md)

**Intuition.** The single switch has the form of the literature's [thermometer encoding](https://colinraffel.com/publications/iclr2018thermometer.pdf#page=2). Moving the switch by h places changes exactly h pair parities. Here that form follows from the allowed states. It suggests comparing the time needed to recover with the time between demands. The tests give no common clock for the two laws.

[Instrument](instrument.md) · [What was already known](prior_work.md) · [Larger checks](checks.md)

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can growth recover before the next use? | 2/3 — Substantial | 3/3 — Ready | Allow two changes per birth after a costly draw → least recovery time or a permanent obstruction on the chain | Selected · deferred |
| 2 | Can a joint birth change a later return? | 2/3 — Substantial | 2/3 — Testable | Match two preparations with the same return counts → changed subsequent output or no matched pair in the first family | Alternative · deferred |

**STOP at the breadth comparison.** Both first tests are settled. Continuous readiness failed and first common ancestry does not require coincidence. A deeper test needs a different success condition.

1. Recovery would connect G5 to the time between uses. The switch gives an exact cost to overcome. A first finite test would start with the six-knot part, allow only births elsewhere while it recovers, and use the same seven local knots throughout. Intermediate physical states can leave the missing factor.
2. Influence on a later return would distinguish productive change from common ancestry. The first common births are identified, but changing their presence while preserving both sources may be impossible.

**Corrections:** None.

**Goals:** G5 Dynamics, G7 Limits, G9 Witnesses, G17 Typical and rare meeting patterns and G18 Comparing growth laws advanced.

**Assumptions:** A557 and A558 added. A556 challenged with bounded changes.

**Scaffolds:** A fixed allowance on old values, the prepared chain, the conditional uniform draw, the supplied clock source, the packet readings and the count of first common births.

**Basket:** Took [the cost of revising earlier letters](../LIVE-SOLUTION-20261211-001/decision.md), direction 1. The second test revisits [two internal clocks](../FREEDOM-CLOCKS-AND-BIRTHS-20261120-001B/clock_proof.md) with both packets fresh.
