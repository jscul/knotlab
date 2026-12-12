# Counting all completions gives one limit

**Fix the order of growth.** Stop at a finite stage, leave the last letters free and give every complete allowed assignment the same weight. Keep enlarging the record. The probabilities on any earlier finite list converge to the same answer however the cutoffs go to infinity. This holds for every order of two-input growth with odd totals and both constant words allowed, even when each new knot can have a different finite even number of names, at least six. [Proof](proof/proof.md) · [Independent review](audit/review.md)

How far the cutoff reaches around the earlier knots matters. With $L$ successive layers of neighboring knots included, the error is bounded by a constant times $(39089/40000)^L$. The constant depends on the observed prefix and the names it shares with later knots. No number of **births** gives the same guarantee uniformly over orders. A pair can wait arbitrarily long before its first use changes the earlier probabilities. [Example](comparisons.md)

**What can still change?** If the number of places per knot is bounded, then almost surely finite changes can realize every possible finite prescription. If that bound is dropped, the answer can reverse. In one legal order, almost surely every name can change but eventually each new pair keeps its parity under every finite alteration. One can recover a whole sequence of signs by looking beyond any finite list. No particular sequence has positive chance. Even conditioning on different events in that sequence preserves the same uniform rule for filling any finite part given the rest. [Construction and recovery](proof/proof.md#an-atomless-reading-from-outside-every-finite-list)

| Scope | Verdict | Why |
| --- | --- | --- |
| B419, do the cutoffs agree? | **Status:** Successful · proved and independently reviewed | Every increasing exhaustion by finite induced sets gives the same free limit on that order |
| Does this settle every way to sample letters? | No | Choosing each new completion uniformly or fixing distant letters can change even the seed probabilities |
| Are all joint possibilities accessible by finite changes? | Bounded arity, almost surely. Unbounded arity, depends on the order | The growing paired example has a permanent joint restriction despite every name being changeable |
| G7, G11 and G17 | Capability gained | A unique free limit can itself retain information visible beyond every finite list |

**Checks.** On 33 finite sets the calculation agreed with 1,112 directly counted sign products. At six places a paired example with mixed end pairs retains eight of 34 seed words. The free count retains all 34. [Controls](controls/check.md) · [Design](instrument.md) · [Context](prior_work.md)

**Intuition.** Leaving distant letters free can make the early counts settle. Observing those distant letters is a different test. The literature calls events that can be read beyond every finite list tail events. Here a proof by counting distinguishes what an observer could read from what the act of moving a free cutoff selects.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can distant letters retain information even with six or eight places fixed? | 3/3 — Barrier | 2/3 — Testable | Bound the information in all descendants about an earlier pair → a proof of loss, a persistent event, or a precise limitation on the class | Selected |
| 2 | Where does the growing-arity example change behavior? | 2/3 — Substantial | 2/3 — Testable | Slow the increase and compare the two probability sums → a sufficient threshold or a gap | Alternative · deferred |
| 3 | Does one earlier probability select the weighting? | 1/3 — Incremental | 2/3 — Testable | Keep the same growth order and vary its completion weights → distinct laws agreeing on the seed or an identification result | Alternative · deferred |

**GO on #1.** The ability to make finite changes proves that every finite possibility remains accessible. It does not by itself say whether the probabilities can still carry a signal from arbitrarily far away. A two-child calculation provides the first test. The second direction varies the supplied arities, and the third keeps only seed observations.

**Corrections:** None to prior claims. The uniform rate refers to the geometric factor.

**Goals:** G7, G11 and G17 advanced. B419 answered. B421 asks about information surviving at bounded arity.

**Assumptions:** A535.

**Scaffolds:** A fixed order, uniform complete counts and free end letters. The fully paired order, rising numbers of places, successive uniform choices and forced ends are comparisons.

**Basket:** The earlier source result applied to every possible free limit. This closes the question of whether there can be two such limits on the same order.
