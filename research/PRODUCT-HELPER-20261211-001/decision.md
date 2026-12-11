# Each return can need the products of all the earlier ones

**Result.** From one unmarked knot, one fixed rule supplies endlessly many returns. At each return a newly made product is essential in two different ways. A single knot on seven names can require the first two products to be made and used, even when both are hidden from the reading. The same construction gives a knot on nine names requiring three products, eleven requiring four, and in general 2m+5 requiring m+1. Every fair order supports all of these readings.

This answers [the previous second direction](../DEFERRED-INPUT-20261211-001/decision.md). The separate advance helper can go. The new question recommended below adds a bound on how often **any** distinction can occur.

## What the new product does

Think of the next return as requiring two inputs. In the previous rule the product helped make the first input, R. In the [new rule](instrument.md) the product also helps advance the other input, H. The product is never asked to pair with itself. At a guide H uses that product. In between guides it uses the unfinished R stream. Each other advance uses a name in the actual production of its input, except for the first advances of the five initial signals, which use one another in a chosen order. The comparison gives these first advances a sixth helper.

Start with one knot and allow any pair to take the next birth. Continue on the common pair to five knots. Never fix a hidden choice of roles. A pair may act if any consistent interpretation of the current knots permits it. Every birth adds one knot with one fresh name. It preserves every assignment on the old names. Fair means that a particular pair that stays on offer eventually gets used.

The [present-pattern proof](reading/proof.md) gives one interpretation consistent with the entire history. Fairness eventually leaves only that interpretation. There is no common size by which this has to happen. The [supply proof](supply/proof.md) shows that the products occur and advance H in every fair order. In one [replay](finite/replay.md) the first three returning streams started at 31, 79 and 183 knots. The other start took one more knot each time. The proof uses neither schedule. The [weighting proof](offers.md) shows that choosing each distinct physical offer with equal probability at every birth is fair almost surely. No waiting rate follows.

## Why the second use matters

Omit one of the two knots making the selected product. Leave the rest of the history in place. Restore Q, the immediate result of the product's earlier job, as a fact on its old name. This brings back the **entire** R supply. With the old H helper that is enough to bring back the next return. Here the return still fails. H cannot take its first step without the missing product. Conversely, omitting just that H step keeps the product and the entire R supply, yet the next return fails. Replacing the product itself after losing its birth restores all the old made readings. [Omissions and repairs](supply/proof.md#cuts-and-repairs) · [Allowed states and finite changes](logic/proof.md)

The applied changes are tests of necessity on a fixed set of written knots. They are outside the growth law. The bound with competing producers concerns the derivability of signals from the initial facts. The actual single producers determine the wider readings and finite changes.

## How one knot can need several returns

The [first reading](width/proof.md) asks for the value of each selected product. It has widths 5, 7, 10, 13 and onward, beyond the [old limit of eight](../FRESH-RETURNS-20261211-001/supply/width.md) for the earlier rule. Erasing a use of a product on H frees all words. Erasing the product's own birth leaves the two forbidden words missing. The reading itself has supplied the product's letter.

That negative control prompted the [second, separately frozen test](hidden_design.md). Hide every selected product. Supply the earliest inputs to the meetings instead. From the guide at first count 8 onward the earlier observations provide the next V input as well. The new reading has a different series of widths. Now **both** the birth of each product and its use on H matter. Omitting its other use in Q leaves this particular reading unchanged even though Q is necessary for the actual return. The two tests ask different questions. [Proof and physical checks](hidden/proof.md) · [Comparison with the products visible](crosscheck.md)

**Evidence and limits.** The same histories give both families of readings. The proof is unbounded. The extra finite checks go one size past the first four in each family. Independent implementations within this study checked the physical states and offer recovery. The [review](referee/review.md) found no outstanding gap. No external replication or novelty is claimed. The initial roles are interpreted from the knots, but the rule supplies the roles to look for, the count arithmetic and the meeting conditions. One name appears in every finish. Growth has no saved order and the rule can read the whole current pattern.

**Intuition.** Something new can happen to what is possible together without introducing a new kind of meeting. Forget one of the measured distinctions and every remaining combination is possible. Yet the only two lost words still become the all-equal words on exchanging the letters at two places. Under equal weight on all words of width w, the lost share is 2^(1−w). The number of needed products grows while the amount hidden by this particular restriction falls. This does not measure how much information the whole growing pattern contains.

## Decision

**Yes. The products can take over the helper’s job.** Under one fixed rule, growth from a single knot keeps going in every fair order. Each return needs two inputs. The same product helps supply both. Restoring just its old contribution leaves the return blocked.

**The stronger result came from hiding the products.** In the first example, seven visible distinctions allow every combination except **1111001 and 0000110**. Remove any one of the eight knots that make the two hidden products or put them to work, and both combinations become possible. [Seven-name example and proof](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/hidden/proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Replace the advance helper | **Status:** Successful · proved | No separate starting helper is needed |
| Successive returns | Proved at every finite depth | 2, 3, 4 hidden products bind 7, 9, 11 names, and so on |
| G5 Dynamics and G6 Growth of emergent information | Capability gained | The binding widens while the same logical form repeats |
| G17 Typical and rare meeting patterns | Proved for one weighting | Uniform draws among currently offered pairs give every finite level almost surely |

At six hidden products, **all 24** individual omissions freed the 15-name reading. All 12 comparison omissions left it constrained. [Independent review](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/referee/review.md) · [Physical checks](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/hidden_audit.json)

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Limit how often every distinction is used | 2/3 — Substantial | 2/3 — Testable | Replace the one shared finishing name → two returns or a failed repair | Selected · awaiting go-ahead |
| 2 | Let products determine when to meet | 2/3 — Substantial | 1/3 — Stated | Remove the supplied count test → necessary return or bypass | Alternative · deferred |

**STOP on helper replacement.** I recommend #1 because every distinction except one already occurs in at most 13 knots. That last one appears in every finish. For #2 we still lack a way for growth to recognize the right meeting.

**Corrections:** None. All five proof records passed their checks. A broader check flagged a pre-existing omission in the research instructions.

**Goals:** G5, G6 and G17 advanced.

**Assumptions:** Updated A511 and added A512.

**Scaffolds:** The starting roles, meeting arithmetic, access to the whole pattern and the chosen readings remain supplied.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 address other questions about deletion and order.

## Final report as sent

2026-12-11 13:52 PST

**Yes. The products can take over the helper’s job.** Under one fixed rule, growth from a single knot keeps going in every fair order. Each return needs two inputs. The same product helps supply both. Restore the first input after removing that product, and the second still fails.

**The stronger result came from hiding the products.** In the first example, seven visible distinctions allow every combination except **1111001 and 0000110**. Remove any one of the eight knots that make the two hidden products or use them to advance the second input, and both combinations become possible. [Seven-name example and proof](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/hidden/proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Replace the advance helper | **Status:** Successful · proved | No separate starting helper is needed |
| Successive returns | Proved at every finite depth | 2, 3, 4 hidden products bind 7, 9, 11 names, and so on |
| G5 Dynamics and G6 Growth of emergent information | Capability gained | The binding widens while the same logical form repeats |
| G17 Typical and rare meeting patterns | Proved for one weighting | Uniform draws among currently offered pairs give every finite level almost surely |

At six hidden products, **all 24** individual omissions freed the 15-name reading. All 12 comparison omissions on the first input left it constrained. [Independent review](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/referee/review.md) · [Physical checks](https://github.com/jscul/knotlab/blob/main/research/PRODUCT-HELPER-20261211-001/hidden_audit.json)

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Limit how often every distinction is used | 2/3 — Substantial | 2/3 — Testable | Replace the one shared finishing name → two returns or a failed repair | Selected · awaiting go-ahead |
| 2 | Let products determine when to meet | 2/3 — Substantial | 1/3 — Stated | Remove the supplied count test → necessary return or bypass | Alternative · deferred |

**STOP on helper replacement.** I recommend #1 because every distinction except one already occurs in at most 13 knots. That last one is needed to finish every production. For #2 we still lack a way for growth to recognize the right meeting.

**Corrections:** None. All five proof records passed their checks. A broader check flagged a pre-existing missing instruction about keeping other tasks separate.

**Goals:** G5, G6 and G17 advanced.

**Assumptions:** Updated A511 and added A512.

**Scaffolds:** The starting roles, meeting arithmetic, access to the whole pattern and the chosen readings remain supplied.

**Basket:** FIX-PATTERNS-20261210-001#1 and ORDER-FREE-20261210-001#2 address other questions about deletion and order.
