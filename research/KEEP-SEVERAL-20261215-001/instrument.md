# Evidence and checks

[Controls and definitions](context.md) · [Fixed questions](plan/width.md) · [Additional information](plan/extra.md)

| Question | Proof or computation | Independent checks |
| --- | --- | --- |
| What if a clear period later fails? | [Elapsed time to the last risk](duration/proof.md) | [Prices of failures](audit/review.md) |
| Can a fixed number of retained parts suffice? | [Combined price at a common observation](width/roster.md) · [An unbounded allowance that also fails](width/slow.md) | [Contrasts between old alternatives](audit/review.md) |
| What would suffice if survival is positive? | [Common duration, full preparation and population bound](reproduction/proof.md) | [Distinct fresh copies and cost](audit/review.md) |
| Can two equally paid histories with equal sizes differ? | [Change a triple's partner](information/switch.md) | [A whole seed replay](controls/check.md) · [Exact prices](controls/exchange.json) · [Code](controls/exchange.py) |
| Can the extra information grow? | [Accuracy for any good opening](information/noise.md) · [Information with the sizes given](information/proof.md) | [Past disclosures and future observation](controls/check.md) |

The short replay is reproducible with `python3 -B research/KEEP-SEVERAL-20261215-001/controls/exchange.py` from the repository. It ran again in 0.06 seconds under a two GiB limit and matched the saved file exactly. No numerical run stands in for the large-rank proofs. The independent reviews are mathematical and computational checks. No formal proof checker was used.

**Intuition.** A fixed number of places can be enough to pass something along in a chosen order and still be too few when every trial has a chance to end. The literature's [branching processes with a bound on the number retained](https://www.mathnet.ru/links/ea078eb5717897114bcfb29d3667f4cc/tvp5545.pdf#page=4) suggest comparing successful replacement with that chance of losing every remaining option. Here a cause can depend on what happens in another part. The fixed-capacity proof includes those dependencies. Independence enters the converse only after matching entire fresh families and paying for the intervening work.
