# Even an enduring family here would have to grow slowly

Use the [same two parts and all timings](drop.md). From a fresh third payment J let \(R_n\) count **all** distinct later losses reached by these links through global rank n. Count even those without fresh daughters, and permit all earlier rival explanations. Conditional on any finite starting history through J,
\[
       \sum_{j>i}\Pr(j\text{ reached}\mid\text{start})j^{-3/50}<\infty,
       \qquad R_n=o(n^{3/50})
\]
in mean and almost surely. Here i is the starting rank. The same exponent works for ranks in that one whole family. Finite nonzero counts of starts or waiting preparations change constants. This is an upper estimate on how many different effects could persist through this class. It allows an infinite sparse succession.

### Discount by the birth count

Value a whole clean succession C at one, a guard G at \(57/200\), and J at \(211/100\). Use \(u=6/25\). From any starting cut put weight one there, and from every prepayment rank l to the next multiply the weight by \(1-u/N_l\) where \(N_l\) counts all available names. Write \(w_l\) for the weight before a service. On an episode that begins at a random cut use the relative weights from that cut; products across successive episodes give the original weights. All conditional estimates hold for every actual prefix.

From the start of a C step up to and including its last draw, each rank has conditional weighted opportunity for new guards at most
\[
                   w_l G\,3v_3/N_l,\qquad v_3=3/11.
\]
Indeed the rate of other candidate doubles is at most \(3(c-r)/(c-1)\) and the [first activation calculation](../price/proof.md#guards-prepared-while-a-clean-candidate-waits) buys an eventual G per such double with probability at most \(v_3\), including a simultaneous release if it realizes the charge. Pay the guard at its preparation weight, without asking for any further discount until its actual activation. The weight then can only have decreased. The terminal child itself costs at most G with the weight just **after** the last draw. The latter statement is conditional on the terminal draw: its possible independent opening has conditional cost \(qJ<G\), and a terminal four-double starts at most one G.

Let W be the weight immediately after termination relative to the start. Sum to a finite truncation with no terminal fee in an unfinished episode, then increase the truncation. The exact telescope \(\sum_{\rm live} u w_l/N_l=1-W\) (in relative weights) gives total expected child cost at most
\[
        G\left[(3v_3/u)(1-\mathbb EW)+\mathbb EW\right]
                \le G\,3v_3/u=171/176<1 .
\]
For G and J, ignore any additional delay. The [unmodified bounds](../price/proof.md#the-guard-and-the-two-simultaneous-possibilities) give ratios below one including both parts. The expected sum of starting weights of all accounting steps is finite by geometric summation with the largest ratio. This pays even for overlapping future explanations, using one registration per guard within an episode. Its weight at actual activation is at most that allowed at nomination. The continuation bound starts from this activation without conditioning on which future succeeds.

A C step includes a potentially long succession of fourth singles. In a live step only a candidate down to three can supply the next one. Its rate is at most six, so the expected discounted number of these actual payments per unit starting weight is at most \(6/u\) by the same telescope. A G or a J step pays for at most one corresponding release or fresh third payment. Immediate releases coinciding with a counted fourth cost no additional payment. Every distinct reached payment has coverage. Hence the expected sum of their actual discounted weights is finite.

Finally \(N_l=N_i+4(l-i)\), so \(w_l\) is between positive multiples depending on the start of \((1+l)^{-u/4}\). Take logarithms of the product and sum its square-summable error. Nonnegative summation gives almost sure finiteness as well. Divide the counts through n by \(n^{u/4}\), split at a fixed earlier rank, and bound the later contribution by the tail of the summable series. This proves both claims. No exponent optimality is asserted.

### Closing the small margin

The [independent check](../inventory/rank.md) sharpens the exponent from 0.06 to \(513/8800\). At \(u=513/2200\), the expected ratio at C is at most one. Every paid child of C is a G or a J since the clean handovers are internal to C. Both kinds contract strictly. Taking two generations at a time therefore preserves the geometric bound. There is no corresponding positive lower estimate.
