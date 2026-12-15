# The total cost of the smaller children

At each service under the uniform eligible name and then uniform partner drawing, continue one current succession with a largest child, resolving ties from the past. Call every other child a new start. If \(v\) is the size of a new start and \(s\) its global birth rank, then from the original knot
\[
                  \mathbb E\sum_{s\le t}(v^2+v)\le C(t+1),
\]
where the sum counts all starts, including several at the same service. This replaces use of a bound on the *largest* small child for *every* start. The ingredients are the [two-color count](../../RENEW-CAUSES-20261213-001/escape/proof.md#two-sides-of-one-physical-supplier) and the [charge to a fixed incidence](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#one-large-division-must-have-passed-a-preliminary-test). Here the colors are for proving an estimate. They are not given to growth.

## Charge per supplier

Each new issue supplies six names, and the seed supplies eight. At the creation of a supplier fix one of at most sixteen possible rules for assigning two colors to all other suppliers. Its own names are neutral. The older connected part after removing that supplier starts with one color. For each subsequent use of two neutrals together specify the new color by one of four bits fixed at the start. A single neutral passes on the other payer's color. A payment between like colors preserves it. Stop at a payment between unlike colors with neither payer neutral. Before this stop the construction covers any division into colors of the connected components after deleting this supplier, by choosing the bits appropriately. This is the physical incidence test in the cited argument, distinct from the division into permission parts.

For this fixed rule write \(J\) for the sum over current permission parts of the smaller of the two color counts therein. Initially \(J=0\). A payment of a neutral adds at most six and there are at most eight such payments. A nonneutral increase costs a pair of the strictly smaller color in its part and adds at most four. Such pairs have combined price at most half that of the stopping pairs, including competition in all parts. A division itself cannot raise the sum relative to keeping the whole output together. Thus, conditional on this supplier's creation, the number \(Z\) of nonneutral increases before stopping has \(\Pr(Z\ge j)\le3^{-j}\), allowing unlimited waits. Along the whole still valid history
\[
                              J\le48+4Z.
\]
This estimate is for each rule separately. There is no conditioning on a desired final separation.

Consider any new start of size \(v>14\). Use its residual component after the physical payment and choose the first fixed incidence toward the component of the chosen largest child. For distinct departing children the selected incidences are distinct, as the component on the departing side determines the selection at that incidence. Its incident supplier already existed. Splitting the incidence tree at that position gives one of this supplier's still valid colorings. Each of these two children contains at least \(v-14\) names other than neutral or newly issued names, on opposite sides. Immediately before the payment all these names were together in the acting part. Thus \(v\le14+J_{\rm before}\le62+4Z\). After the payment **no** permission part contains both colors for this coloring. The incidence is fixed and every residual component is on one side. Names of the chosen supplier do not carry either color. The incidence partitions the complete postpayment tree, also for parts separate before the service.

Without another neutral use, separate one-color parts cannot make a two-color part again. Consequently at most nine services can be charged to this supplier and rule, and at any one of them at most eight selected incidences can belong to the supplier, whose physical degree is at most eight. This is also the bounded multiplicity in the [earlier trial calculation](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#one-large-division-must-have-passed-a-preliminary-test). A single valued assignment of each large departing child to a possible incidence and coloring therefore charges at most
\[
                     72\big((62+4Z)^2+62+4Z\big)
\]
to a rule through the entire future. Its expected cost is uniformly finite at the supplier's creation. Sum over at most sixteen rules for each of the \(t+1\) suppliers ever present through rank \(t\). Smaller starts cost a constant apiece and their number is at most the final number of parts, since parts never rejoin. This proves the estimate.

## How many final sizes compete

For a family of size \(v\) starting at rank \(s\), the [conditional size estimate](../../ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md#when-a-new-family-is-small) bounds the chance that any descendant ever reaches \(x(j+2)^\alpha\) at a rank \(j\ge s\) by \(C(v^2+v)x^{-2}(s+2)^{-2\alpha}\). Use a threshold smaller by a factor two to allow equality. For all starts with ranks in \([u,2u)\), the estimate above gives a combined expected count at most \(C x^{-2}u^{1-2\alpha}\). The conditional estimate is applied at the actual birth, with no further conditioning on its later role. Sum over \(u=b,2b,\ldots\), using \(2\alpha>1\).

In particular at \(t\ge2b\) take \(x\) a fixed small positive constant times \(b^{-\alpha}\). Each succession started by \(b\) or earlier supplies only one continuing part at \(t\), and any other current part has its own later start. The expected number of parts of size at least \(c((t-b)/(b+2))^\alpha\) is therefore \(O_c(b)\). The bound concerns the actual draw at rank \(t\). It is not a statement about independent integer counts before enforcing their sum. [Use for anonymous matching](../information/matching.md)
