# What each conclusion uses

[Law and controls](context.md) · [First-turn plan](plan/visits.md) · [Rate plan](plan/rates.md)

| Claim | Evidence | Independent test |
| --- | --- | --- |
| A surviving line would need many continuing causes | [One common exterior deadline](visits/proof.md) · [Every potentially useful first small return](physical/returns.md) · [Live unused payments](visits/growth.md) | [Posterior, costs and strict copies](competition/review.md) |
| At least one route would eventually stay within fixed finite limits | [Repeated use of one finite trial](visits/bounded.md) | [Choice of timing and copy](competition/review.md) |
| Several exterior payments can remove the last comparison together | [Control on the pair and sixteen](replay/check.md) · [Code](replay/last.py) · [Record](replay/results.json) | [Prepared family with arbitrarily many competing exteriors](physical/collective.md) · [Rates with and without overlaps](competition/proof.md) |
| The future reveals a growing number of bits beyond all current sizes | [Free-history proof](information/proof.md) · [Which final sizes can be confused](information/matching.md) | [Conditional count and disclosure checks](controls/check.md) |
| The cumulative expected squared starting sizes grow at most linearly | [Charge to the original supply](visits/mass.md) · [Entropy of the size list](information/size-entropy.md) | [Independent review of the charge and endpoint](controls/mass.md) |

The proof uses the full finite list of possible tests on small parts. It requires neither an effective list of positive types nor an estimate of the large size from which the common price starts to apply. This is a logical implication. No finite positive instance is supplied. The physical preparations are checks on the competing explanations. They do not stand in for the unrestricted history in either proof.

The exact controls were timed and run under a two GiB memory cap. An independent invocation of the combined replay matched its output exactly in 7.38 seconds using 701,988 KiB. See [commands and limits](replay/check.md#reproduce). Independent checks are mathematical and computational, without formal proof certification.

**Intuition.** If even the first turn seldom arrives before an opportunity expires, repeated passage needs many alternative ways to get back. If that turn can come while the opportunity is still open, a short series of turns can fit as well. The literature's [branching processes with bounded retention](https://www.mathnet.ru/links/ea078eb5717897114bcfb29d3667f4cc/tvp5545.pdf#page=4) are a useful comparison. Here different alternatives can be ended together by the same outside payments. The bound on all small visits makes no independence assumption about those successes.

A second [implementation](replay/collective.py) checks [every subset for one and two outside sixes](replay/collective.json) against the arbitrary-number construction. The [pilot](replay/collective-pilot.json) took 0.76 seconds and the full check 9.95 seconds using 473,188 KiB under the same cap.
