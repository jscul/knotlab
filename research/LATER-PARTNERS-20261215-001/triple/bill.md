# All partners, including payment after the original competitors have gone

[Question](../plan/returns.md) · [Design of the charge](../plan/charge.md) · [Opening](../../PRICE-A-CHANGE-20261215-001/checks/causal.md) · [Arithmetic](price.py)

The total contribution of these detours, before any sharpening of the direct-return price, is at most \(4258249/26220000<0.163\) per starting fourteen \(J\). The detours have the specified four first services on the sixteen. All later partners and all waits are allowed, including partners from issues made by crossing different suppliers. Requirements on the two successive links are those of the [frozen return question](../plan/returns.md). This is an upper bound on a mean count. It need not be a good prediction of that count.

## Remove the common expense

At any intermediate payment \(g\) in an acting part of size \(s\) count every direct return to a whole fourteen \(J\) that \(g\) can cause. The useful upper price is
\[
                        b(s)=(s+4)\left[1+\frac{51}{280}(s-2)\right].             \tag{1}
\]
The immediate postpayment family has \(v=s+4\) names. Keep all payments on it and follow the [unrestricted pieces](../../PRICE-THE-SIX-20261215-001/price/general.md#what-can-be-tested-by-a-single-sum) obtained by removing its entrance constraint. They are computed **once** on the actual roster. No rival enters this calculation. A surviving meeting saved by some rival gives a joint test in these pieces. The six issued slots are matched and all individual inputs of subsequent births, including both watched names, must still be present. When the actual roster has a name missing in the comparison, fill that unused slot arbitrarily in the unrestricted test. On this roster there are at most \(v\) payments decreasing the number of flexible pieces. Even if every possible rival saves some meeting at each such payment, there is still just one payment to count. Give them all the first term of (1).

For the rest apply the [internal comparison at expiration](../../PRICE-A-CHANGE-20261215-001/return/partner.md#price-from-an-arbitrary-intervening-payment). Every different rival needs at least one of the \(s-2\) old names \(x\) not spent by \(g\). It must stay unspent through the later test. For a fixed \(x\) each remaining score is internal to one piece with even original size and input sum one forced. Allow the entire corresponding sum-one section from its creation. The independent-expiration prices \(T=9/25,\ U=43/100\) apply to mergers of two and of more original inputs respectively. An actual host of the private section contains an even number \(u\) of its names. When that host also contains \(x\), which is unused and outside the section, at least two of its names are outside. Thus the rate for any local touch or spending \(x\) is still at least the section size plus two. This is the shared-clock argument in the linked proof. There is no need to know which old name or section will work before the draw.

Before \(x\) pays, write \(L\) for the number of original inputs spent, \(D\) for payments merging two original inputs, and \(D_0\) for those still untouched at the stop. The same deadline proof gives \(\mathbb E L\le v/2,\ D\le L/2,\ \mathbb E D_0\ge\mathbb E D/7\). The [nested count](../../PRICE-THE-SIX-20261215-001/price/general.md#counting-nested-mergers) allows at most \(L/2-D_0\) larger even mergers. At any finite horizon the expected fee is therefore bounded by
\[
       \mathbb E[T D+U(L/2-D_0)]\le (T+6U/7)v/4=51v/280.
\]
Only this second bill is summed over \(x\). Increase the horizon to include every descendant. This estimate even allows costs prior to complete spending of the six. Requiring full spending can only lower the count. The first bill charges each decrease once across all rivals, while the combined bill (1) remains quadratic.

## Price one way to keep the first link

At the four-service cut there is one ordinary triple \(B\), four intact sixes and one old five. The four sixes need not be free of other tests. Their additional restrictions read their sums. In continuous time give each eligible name rate one, then choose uniformly among its partners. Follow the part containing the triple until the first payment on any of its names. Every outside payment retains its true rate. At a later size \(s\) an unordered pair inside has rate \(2/(s-1)\).

Use the [physical alternatives](physical.md) at the starting fourteen. A necessary condition for a link to the first use of the triple is the survival up to that use of at least one of the following seven tests.

* One of five specified original names of the opposite five is still present. This counts as five tests.
* The separate pair from the fourteen has not yet paid.
* The comparison spending two originals of the shortened side is still viable. In particular, before the first triple use the two classes in the physical proof have not crossed, and the required sums have remained possible.

The same payment can be charged under several tests. For each test during the wait the combined rate of the first triple touch and of events ending eligibility is at least
\[
                    8-\frac{12}{s-1}.
\]
Indeed the triple touch has rate \(6(s-2)/(s-1)\). A fourth specified name in that part gives the four-name rate above, and one outside, or the separate pair, adds two independently. For the last test the further cross has rate at least \(2(s-4)/(s-1)\) by the physical proof. This use of an additional competing event is important. A fourth old name surviving the wait is not generally required. If the triple has no legal outside partner, it cannot later acquire one by outside work.

## A quadratic allowance that pays through every division

Track the [simultaneous mixed groups](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words) of size three through six, with the triple excluded. Let \(X=(X_3,X_4,X_5,X_6,m)\) count these groups and the remaining individual names in the current part. Thus \(s=3+(3,4,5,6,1)\cdot X\), initially \(X_*=(0,0,1,4,0)\). When a payment misses the triple, provisionally retain all children other than opposite pairs released from groups. Denote the resulting counts by \(X+\Delta\).

* For different groups, shorten each paying group by one. From size three drop the released pair altogether. For individual names simply delete each. Add a six. Multiply the unordered rate by \(s-1\). This gives \(2h_i h_j X_i X_j\) for different types of sizes \(h_i,h_j\), and \(h_i^2X_i(X_i-1)\) for two different members of the same type, counting whole groups as members and using \(h_i=1\) for individuals.
* Within one group of size \(h_i\), put its remaining \(h_i-2\) names among the individuals and add a six. The multiplied rate is \(h_i(h_i-1)X_i\).

These are the [wide updates](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together). The unchanged triple remains together. Each retained mixed group is wholly inside one child, so the actual continuing count vector is bounded in each coordinate by the provisional one. No credit for other children is needed until after \(g\), because the only part that can contain the first triple payment is this one.

Take \(Q(X)\) to be the polynomial in [price.py](price.py) with coefficient list V in the order constant, single coordinates in the displayed order, then \(X_iX_j\) for \(i\le j\) in lexicographic index order. All coefficients are positive. Write \(w_\Delta\) for the multiplied rates above, retaining a separate term for each category. Two exact inequalities suffice:
\[
\begin{split}
 Q(X+\Delta)-Q(X)&\ge0 &&\text{when that payment exists},\\
 (8s-20)Q(X)-\sum_\Delta w_\Delta(X)\,[Q(X+\Delta)-Q(X)]&
 \ \ge 6(s-2)b(s).                                                    \tag{2}
\end{split}
\]

For the first inequality substitute \(X=Y+\) the minimum required memberships and check all coefficients in \(Y\). For the second expand directly in \(X\); all 56 coefficients of degree at most three in the difference are positive. This proves the assertions for every size. The first inequality makes it safe to include even the missed-triple events whose actual occurrence would kill an opportunity in the positive increment sum. It is the **provisional** increase that must be nonnegative.

Divide (2) by \(s-1\). While the opportunity is live, the expected rate of decrease of \(Q\) is at least the expected rate of bills through \(g\). At any stop set the remaining allowance to zero and at any first triple payment grant the entire postpayment bill (1), whether or not the first link worked. Equivalently divide again by the rate of the whole history and telescope in ordinary birth order up to any finite rank. This includes work in other parts that does nothing to the account, as well as work outside that destroys the opportunity. Take increasing limits on accumulated payments.

A single opportunity thus costs at most \(Q(X_*)=12774747/10000\). Use the [exact opening price](../../PRICE-A-CHANGE-20261215-001/checks/causal-price.md) of \(1/55062\) for the two choices of shortened side and all slot choices and orders. The separate pair may have paid before this cut. Granting its full allowance anyway gives \(7Q(X_*)/55062\) as claimed. No choice of which actual service to draw or which rival will work has been made by the law.

The arithmetic pilot fitted one 21-coefficient polynomial in 0.22 seconds, under 80 MiB. A repeat with rounded coefficients and the integer and fraction checks took less than a second each, within 2 GiB. Run `python3 -B price.py` in this directory to check the entire certificate without an optimizer. No sample enters (1) or (2).
