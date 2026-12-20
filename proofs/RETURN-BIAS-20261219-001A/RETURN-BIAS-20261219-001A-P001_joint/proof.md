# The first return can repeat forever while passing the same state

**Finding.** Starting from one eight, with probability one there is a succession chosen as payments occur. Follow the first previously attached intact six to leave inside the family of the last such six. It repeats forever and each new family starts with exactly the same thirty missing words. This statement concerns the successive sixes. The system as a whole does not repeat.

## What counts as an ending

We follow *missing words*, the excluded rows of the current relation. A payment spends two names and issues six. A surviving row with new issue F must mix on F and allow both old payer settings of sum 1+π(F) at that same remainder, where π is parity modulo two. In a reached state the parts are complete sets of partners, every name is eligible and the missing rows factor across the parts. No two parts can rejoin. This is the [eight-name calculation](../../../research/EIGHT-MAKERS-20261211-001/proof/identities.md) and the [complete-menu result](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md). An ordered payer choice in a part of size c therefore costs 1/[N(c−1)] at whole size N. This keeps the full original weighting.

An intact issue counts here when its six names could still meet outsiders immediately before a payment and form a whole separate even mixed six, E, immediately after. An opposed pair P is the table 01,10. Forgetting the old roles, E has all even words except the two constants. The changed permission to meet outsiders acts immediately, and in P the next internal choice is forced. Which names were one earlier issue, that this was the first occurrence and the elapsed number of generations are our additional observations. The law need not remember any of them.

On a [surviving ordinary launch](../../COLLECTIVE-RENEWAL-20261219-001B/COLLECTIVE-RENEWAL-20261219-001B-P001_limits/proof.md), eventually every acted-on restriction other than ordinary mixing and the common total is a free single or a mixed six U with a remainder R of size 2, 3 or 4 required to mix when U is odd. Call the latter a guard. Eventually there is an ordinary payer at every service and there are spare ordinary groups. This is an almost-sure tail statement and does not select the next payment by looking ahead.

* An ordinary group shortened by one stays mixed. At size three it sheds P. Thus two triples can shed two P together. A double in a triple issues E directly. Larger ordinary doubles start a guard.
* A hit on R shortens it until at two, requiring both old values of the paid letter forces U even. U leaves as E and the surviving letter becomes free in the continuing part. A hit on U requires its residual five to mix and R to mix, hence at size two leaves R as P. At larger sizes this gives ordinary groups. An ordinary triple can shed its own P on the very same payment in either case.
* An ordinary payment with a free single adds no other release. A spare ordinary group can carry the common total for every remaining two-letter reversal. These are all proper outputs on that tail. The list is empty, P, two P, E or E together with P. Young parts have no such general restriction.

The two alternatives at a guard with two remaining names can use the very same first payer, at equal price for each specified partner. The companion groups left behind are different. Only the detached starts admit the following replacement.

## Joint futures and delays

At any observed cut, divide the roster into families consisting of complete parts. Give family i initial size vᵢ. Its chance of the next service after k further global services of which bᵢ have been its own is

    (vᵢ+4bᵢ)/(N+4k).

Indeed only that family's own payments can change its total and each adds four. We can first draw this allocation, independently draw a sequence of internal choices under the original law in each family and interleave them. Multiplication gives exactly the original price at every draw. Thus past suppliers cannot influence even joint future answers inside matched isolated factors once the sizes and full current tables agree. For instance two successively drawn services go to i twice with probability vᵢ(vᵢ+4)/[N(N+4)]. The change of timing from using the first service requires only sizes. A common trigger choosing the *types* of several daughters still correlates their unconditional futures.

For one family the chance of no service in h draws is the product of 1−vᵢ/(N+4j) over 0≤j<h. Equivalently insert independent rate-one clocks for each first name and keep the same partner draw. Parts then evolve independently, since a service resets only the local clocks and exponential residuals have the original law. Forget the holding times to recover the discrete law. The waiting time of P to issue E is exponential of rate two. The initial wait of E is of rate six. Thus if E and P leave together, E acts before P with probability 3/4 even with every other competitor present. For two P the corresponding probability is 1/2. After their first service E has ten names and P has six. At each one's *entry into E* an old release, a triple double and the redemption of P have identical complete local futures up to renaming. The earlier E may already have acted by the later entrance. A replacement at a common cut must use its actual current state.

## A function for the first return

On a current isolated complete part H let f(H,t) be the probability of no qualifying departure anywhere in its family through auxiliary duration t. Mark intact issues only to identify the requested event. With c names, a first unordered pair p uniform on the c choose 2 pairs, I(p) indicating that this payment does **not** qualify, and Hᵢ(p) all resulting parts,

    f(H,t) = exp(−ct) + ∫₀ᵗ c exp(−cu) average_p [ I(p) ∏ᵢ f(Hᵢ(p),t−u) ] du.

The initial term allows no service. The product uses the complete tables at that payment, without testing any unchosen rankings. For P, f is the survival function for an independent rate-two delay followed by the wait from E. For several parts multiply their functions. In discrete draws use the allocation above and decrement the horizon by one at each service. This gives a recursion on measured probabilities. It does not give the growing relation a rule for computing them.

From E no first or second payment qualifies. The first leaves a mixed four and a six at odd total. Among 45 possible second payments, six doubles in the four leave two original names T and two mixed sixes A,B at even total, excluding simultaneous odd A,B. A cross of T with A forces B even, since A has to take both signs, and conversely. These give 24 of 91 third payments. A double on T or within the other issue still permits the candidate six to be odd. For the remaining 15 doubles or 24 crosses at step two there is only one unspent issue. At sizes 4,4,6 or 3,5,6 the all-mixed rows with that six odd allow every proposed payment outside it. Thus the first possible return has price

    (6/45)(24/91) = 16/455

at service three. Requiring those to be the next three global draws multiplies this by ∏ⱼ(6+4j)/(N+4j), j=0,1,2. The [wider test of any lost permission](../../../research/PRICE-THE-PARTS-20261215-001/replay/first.md) gave 128/455. [Independent counts](../../../research/RETURN-BIAS-20261219-001/checkCE/report.md)

## Depth along one history

Use the [protected waits result](../../../research/TIMELY-RELEASES-20261211-001/online/proof.md) within any nonempty family. From any observed cut take one part's next service, then watch that issue's trial for an opposed pair and, on success, its redemption. These are observations with all other services still running. The first service costs mean at most 1/2, the five possible waits at most 5/6 in total, and redemption at most 1/2. Its stated chance of reaching the pair is at least 16/495. At the new E observe three services averaging 1/6+1/10+1/14. Thus an attempt costs mean at most d=76/35 and succeeds with probability at least p=(16/495)(16/455). A qualifying release elsewhere in the family would make the wait even shorter. Restarting attempts within the family is allowed at every failure. In each interval of length 2d/p the conditional chance of a qualifying release is at least p/2 by the mean bound. In particular the first waiting time W from E has an exponentially bounded tail and finite positive mean μ. This argument does not assume a failed trial leaves E.

Start with the first such redeemed E from the seed. Take the **first** later qualifying release anywhere in its descendants and repeat inside the resulting E only. If two leave together use earlier issue order to break the tie. Each start is determined by the past at the payment. Its complete input is exactly E. Its first payment spends two of that E, so the next intact issue is a different one. By the independent clocks and the restart at these stopping times the successive waits are independent copies of W. Hence the depth by time t divided by t tends almost surely to 1/μ. Global rank n occurs at a sum of independent exponentials of rates 8+4j. Their variances sum to a finite number and the means sum to (log n)/4+O(1). Consequently

    depth by birth n / log n  →  1/(4μ)   almost surely.

The fraction of links resolved at service three tends to 16/455. Counts of raw global draws need not have finite mean. The chosen family can change several times before a release. This is one actual succession without a growing repertoire at its successive starts. Independent substitution with the same starting state at every link would give exactly the same observations. [Detailed independent audit](../../../research/RETURN-BIAS-20261219-001/reviewA/report.md)
