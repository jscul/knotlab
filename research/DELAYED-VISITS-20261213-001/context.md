# Earlier work at a delayed visit

**Question.** At a whole part of ten, an older payment may still change a later refusal, even if the ten was made after that payment. Does every competing use, including a return under a new cause, fit a price that can be used again? [Instrument](instrument.md). This is the question left by [immediate small returns](../SMALL-RETURNS-20261213-001/decision.md). It does not refine the separate calculation about one intervening loss on 26.

**Premises.** Use the [eight-place relation](../EIGHT-MAKERS-20261211-001/proof/identities.md), [whole permission parts](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md), [physical descriptions](../TWO-COUNTS-20261212-001/reduced/proof.md), [original-name control](../FIRST-DEPARTURE-20261213-001/restart/earliest.md), [receipt isolation](../PAY-RETURNS-20261213-001/review/isolation.md), [disjoint predicates](../PAY-RETURNS-20261213-001/first/menus.md), [marking argument](../PAY-RETURNS-20261213-001/accounting/depth.md), [necessary bounded returns](../RENEW-CAUSES-20261213-001/renewal/bounded.md), [small-side pair count](../SMALL-RETURNS-20261213-001/parts/near.md) and [physical loss accounting](../SMALL-RETURNS-20261213-001/accounting/bill.md). The [uniform legal-pair theorem](../FREE-CAUSE-20261212-001/turnover/pairs.md) is a control. It is not the drawing used for the new inequalities.

**Design challenges.** Start with the same actual earlier loss for all preparation lengths. Check a first visit along the continuing ancestry, not just a later ten of the right form. Advance two payments on every nonfinal continuing six. Carry all earlier comparisons in parallel and deliberately test a bound pricing the observed ten just once. Charge the preparations in the probability from the fixed loss. Check the time multiplier on the service that creates the visit. Replace all earlier numerical allowances together when adding new entries. The separate proposed refinements for a triple or for an internal fourteen are unnecessary and not assumed. The policy for transferring prices is a proof choice and never reads future draws to select a birth.

## Checks and their scope

The seed [knotlab check](../EIGHT-MAKERS-20261211-001/seed/primitive.py) reproduced the saved K1–K3 result. The new assertions are about finite physical payments and probability on their continuations. No infinite allowed relation is claimed to be a knot.

* **Finite tapes.** The [independent whole-relation replay](verification/check.md) starts from the physical rows in the [previous data](../SMALL-RETURNS-20261213-001/replay/results.json) and an independent treatment of the hidden parities. The [advanced orders](advanced/check.md) include all single omissions through two and three earlier losses. The [side-family test](passage/side.md) retains three outside services. These are literal replays. No conditional chance was estimated by sampling.
* **Arithmetic.** Reruns reproduced the [two-service fractions](many/check.py), all five [conditional calculations](bounds/proof.md#finite-checks) and the [three recursive certificates](accounting/check.py). The latter check uses only the saved integers and exact arithmetic. Timed pilots preceded the larger checks. Individual checks took less than a minute under memory limits. Prior evidence remains unchanged.
* **Independence.** Repeating a calculation gives V0. The [independent section enumeration](review/site.md), [separate partition enumeration](review/recursive.md), [visit argument](review/tags.md), [two- and three-loss replay](advanced/check.md), [first-visit review](passage/review-many.md) and [two-change review](many/review-passage.md) provide V1 checks of those arguments. These are internal checks, with no outside referee or formal verification of the general proofs.

A reader can also reproduce the two equal presents in [What the Present Remembers, version 1.1](https://doi.org/10.5281/zenodo.25177118) with [the archived standalone replay and sources](https://github.com/jscul/knotlab/tree/e31d4738b65a8cf48d65f62d9c5819805ec78025/notes/what-the-present-remembers). The paper keeps the earlier examples distinct. The full causal estimates here are separate from that paper.

~~~sh
set -eo pipefail
d=research/DELAYED-VISITS-20261213-001
prlimit --as=536870912 -- python3 -IB "$d/verification/raw_verify.py" \
  research/SMALL-RETURNS-20261213-001/replay/results.json | cmp - "$d/verification/results.json"
python3 -IB "$d/many/check.py"
python3 -IB "$d/accounting/check.py"
~~~
