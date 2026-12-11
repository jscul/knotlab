# A product can carry the right restriction and still be the wrong choice

**The candidates’ own bindings settle the two saved choices. They do not always tell growth which product to use.** The [first study](../CANDIDATE-BINDINGS-20261211-001/decision.md) proved that two real products can look alike however many generations of their production we agree in advance to read. Holding the earlier combination fixed and testing one additional name at a time distinguished both pairs of candidates. Here we let every unused product compete. The [law](../PRODUCT-HELPER-20261211-001/instrument.md) still determines what may be written. It supplies the answer for checking, never for choosing.

## What two more births change

At the first saved choice with five starting knots, the earlier output is 77. The eligible product 129 was made from 87 and 125. Two other unused products are present. The query singles out 129. Now let growth write the two offered knots (87,85,158) and (158,1,159). This makes another product, 159, from 87 and 85. Growth still offers the pair (77,129) and refuses (77,159). These numbers identify the [literal replay](replay/results.json). The test is unchanged by renaming.

The comparison leaves out the input 87 that the two products share. In the earlier combination, either remaining input can have both letters. Requiring 5 to differ from the common finishing distinction makes 85 differ from it. Requiring 79 to differ from the finishing distinction does the same for 125. So **both products pass**. At the next return the eligible product’s other input is already forced. Only the refused product shows a new loss of freedom, so **the test picks the wrong one**.

In both starts there are three unused products before the extra claim, three while it is pending, and four at its finish. The scan of all names ties at count 4 and selects the refused advance at counts 8 and 16. The [proof](proof/proof.md) applies at all subsequent doublings in the same prescribed prefixes. With only the original thirds as extra names the refused advance wins already at 4. This is a legal counterexample. No weighting or claim about the frequency of these orders is involved.

**The old evidence survives.** With the two old candidates kept fixed, later births cannot change a successful answer or introduce another successful probe for an old input. Every old state extends. Setting a fresh output opposite the common finishing name is always possible. Giving a fresh private name that letter can only exclude two positive inputs, leaving the least feasible assignment available. [Persistence proof](persistence.md)

## What if both inputs count?

For the original thirds, keep both inputs of each candidate and count how many the test can force that were previously free. In both starts at 4, 8 and 16 the eligible product has **one**, the new rival **two** and each other product **zero**. This repairs those six comparisons. With all names available the two leading products each have two at 4, so the choice of what to try matters.

There is a separate obstruction to any choice confined to unused outputs. At the first saved choice, grow the other meeting product P, then start the permitted claim using P and the eligible product X. **Before the new product is finished**, X is gone from the unused list. The rule still offers precisely X with the earlier output. Even a perfect comparison within the list cannot select it. [Independent control](referee/review.md#separate-unfinished-q-claim-at-4)

## Checks and interpretation

The [design](instrument.md) kept the two earlier readings and compared every pair. The advisor predicted the shared-input conflict and proposed checking the unfinished claim. The [replay](replay/replay.md) and [review](referee/review.md) use separate implementations with the same earlier writer and scoring reader. They include both signs and renamed histories. The [comparison](compare.py) identifies the two fresh names, which the implementations number differently, and verifies the exact witnesses and all 144 pair comparisons across 18 stages and two scans. Run it with `python3 -B research/UNUSED-PRODUCTS-20261211-001/compare.py`.

**Intuition.** One restriction can pass to several products. A better test might ask which product completes a binding that would fail if any one of the earlier contributions were removed. The [wider binding](../CANDIDATE-BINDINGS-20261211-001/extra.md#the-inference-itself-is-a-binding) supplies a positive example. Its uniqueness among products that have already been used is open. [Prior work](prior_work.md)

## Position and decision

| Scope | Verdict | Why |
| --- | --- | --- |
| Identifying the partner | **Status:** Successful · counterexample proved | One more advance defeats the proposed test |
| Choosing among unused products | Retire | A legal birth can remove the only eligible product from the list |
| One binding producing another | Known alternative | Test the whole dependence of the product even after use |
| G5 Dynamics and G9 Witnesses | Obstruction learned | The restriction persists and more than one product can inherit it |

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Let the whole binding decide the offer | 3/3 — Barrier | 2/3 — Testable | Admit used products at the first two choices → unique partners through reuse or the first conflict | Selected · awaiting go-ahead |
| 2 | Recover the two earlier readings | 2/3 — Substantial | 2/3 — Testable | Compare overlaps → unique readings or an ambiguity | Alternative · deferred |
| 3 | Recover birth order | 1/3 — Incremental | 3/3 — Ready | Exchange the two known births → forced order or a valid reversal | Alternative · deferred |

**STOP on unused products.** Changing the score cannot put a missing candidate on the list. Direction 1 proposes a different offer rule. Start with the two small replays and intervening claim, keeping the known earlier products as a control. Require a binding on the initial input, earlier products, one more input, finishing distinction and candidate with every proper part free. The earlier proof supplies one such binding, but another candidate could supply it too. Direction 2 would remove supplied readings, though the known overlap test assumes their membership. For direction 3 the saved histories already allow order changes while preserving the offer.

**Corrections:** None. The earlier positive comparison was restricted to two supplied candidates.

**Goals:** G5 Dynamics and G9 Witnesses advanced. B404 closed on two obstructions.

**Assumptions:** Updated A514. A515 records the rule for including candidates.

**Scaffolds:** The growth law, earlier readings, example orders, comparison of unused outputs and permitted queries are given.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 concern deletion and order. Neither can restore a missing candidate.
