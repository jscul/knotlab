# How often does a large loss have a successor?

[Why there is only one candidate outside a small event](price.md) · [Physical comparison](lift.md) · [Independent races](../finite/race.md) · [Arithmetic](odds.py)

Use the uninterrupted free history from one knot with the uniform eligible first name and uniform legal partner. Use the A608 links, with the whole six paid strictly before each next loss. Count all later times and all routes in hindsight. We give a limiting distribution of the **maximum number of links from the loss being observed**.

* In a large ordinary opening \(h=X_3\times Y_{r+1}\) as in the price proof, with \(w\to\infty\) and \(U_0=o(w)\), the chance of at least one link tends to \(p_r\) below. There is no requirement on the current proportions of the different ordinary sizes.
* For the next actual loss in the following sampling sense, the chance of at least \(k\) links for fixed \(k\ge1\) tends to
\[
                 \frac{2}{2-\tau_3}\rho^k ,
\qquad \rho=\sum_{i=3}^6\tau_i p_{i-1}.
\]
Observe the next draw after rank \(n\), conditioning that **this draw** is a loss in a part of size greater than \(x\), taking \(n\) to infinity first, then \(x\) to infinity. The \(\tau_i\) are the limiting fractions of **names** in ordinary groups of size \(i\) in a continuing large part. This is about a randomly drawn large loss. It does not fix one particular beginning and then vary its size.
* Equivalently in this limit the first continuation has chance about \(0.08290\), and each additional link multiplies the probability by about \(0.07767\). The probability of any branching tends to zero. So does the probability of an endless line under this selection. No mean claim follows on the exceptional histories.

## The finite race

The group \(Y\) has \(r\) members left, one fewer than just before the loss. Until its last single, each member pays at rate two. The new \(W\) starts with six. In large parts its first four uses are singles with probability tending to one. After four it has an actual separate opposite pair whose **one** payment has rate two. In units where a single name has rate one the waiting rates of \(W\) are therefore \(6,5,4,3,1\). The rates of \(Y\) through its release are \(r,r-1,\ldots,3\). The two lists become independent for this race.

To verify the limit, stop on the two inventory failures in the [price proof](price.md). For any fixed time \(b\), these have combined probability at most \(e^{-w/8}+8(U_0+60b)/w\). While live, the probability over \([0,b]\) of a double or a shared hit among those at most eleven names before either pair separates is \(O(b/w)\), by their individual pair rates. The same holds for an internal double on the still large-side list thereafter. A contact with an untracked name during the race has probability \(O((1+U_0+b)/w)\) by the integrated price. All remaining single-slot rates are two up to \(O(1/w)\) if contacts with untracked are allowed, and the rate of a separated pair is exactly two. One can couple to independent clocks by using the smaller of the two rates for each matched transition and pricing the excesses by their time integrals. The waiting time through these finitely many changes has uniformly bounded mean, using the hit rates in the price proof and the compulsory pair's rate. Take the large-opening limit and then \(b\to\infty\).

For \(r=2\) the group has already left. Otherwise let \(F(k,r)\) be the limiting probability of finishing the issue first when its next rate is \(k\). Put \(F(0,r)=1\) for \(r\ge3\), \(F(k,2)=0\). Then
\[
 F(k,r)=\frac{kF(k',r)+rF(k,r-1)}{k+r},\quad
         (k,k')=(6,5),(5,4),(4,3),(3,1),(1,0).
\]
This gives the first row. The second row instead stops on the first \(W\) payment, strictly before the \(Y\) release.

| Required use | \(r=2\) | \(r=3\) | \(r=4\) | \(r=5\) |
| --- | ---: | ---: | ---: | ---: |
| Full spending, \(p_r\) | 0 | 5/168 | 8/105 | 17/132 |
| First touch only | 0 | 2/3 | 13/15 | 31/33 |

For example, assigning the last two independent lives would give \(1/84\) at \(r=3\). The compulsory joint payment matters even in the limit. The pilot and the exact recurrence each took 0.01 seconds under 512 MiB. The decimal constants use the algebraic specification below.

## A race win really earns a link

The [upper estimate](lift.md) alone would give only necessary conditions. To see sufficiency with probability tending to one, start with all other tracked groups. Up to any fixed time \(b\), with probability tending to one there remain arbitrarily many groups whose entire **old** membership is untouched. Track the number of such groups. Each has hit rate at most twelve, and a payment removes at most two. At every stage these groups are still in the common part while the reserve holds. For example, if \(m\) are initially marked then the drift in their count \(M\) is at least \(-12M\), with integrated squared-jump rate bounded by \(24m\) per unit time. Thus \(e^{12t}M(t)\) is the sum of its initial value, a nondecreasing drift and a martingale of second moment at most \(24mb e^{24b}\) for \(t\le b\). Stopping on the first drop below \(m/2\) of that rescaled count proves the assertion. These labels count opportunities, they do not steer the draws.

At a winning fourth, select two such unused groups and a further one to supply an untouched outside watch member. Instead of \(h\), take one member of each of the first two groups. They keep at least two mixed names each and are untouched on the common tape. The third group permits either sum even when asked to flip its watched letter. The original \(X\) remains a triple until the actual pair redeems, if it does. At redemption the two orientations on this pair work with its extra idle letter exactly for an independent even issue. That issue and all its later work therefore agree. The \(Y\) remainder has **one extra** unused name, so that at the proposed loss it is still a mixed triple. The old \(W\) membership and every later slot are the same. Every other test is unchanged, by the separate-predicate calculation in the lifting proof. The common total is fitted by an additional untouched group. Thus a meeting of a remaining \(Y\) member with the outsider is possible on both tapes before the loss and survives only on the changed tape. The original \(X\) meeting with that outsider is saved at \(h\) too. All the intervening payments are legal. The choice of rival after observing the tape is part of the test. This argument also applies at every fixed number of successive races, by taking the unused groups from the very first cut. Literal omission would remove the required \(W\) slots.

## Which partners are next?

Write \(v_i\) for the entries of the positive right eigenvector in the [growth estimate](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size) normalized by \(\sum i v_i=1\). Thus \(\tau_i=i v_i\), where
\[
       (\lambda+2i)v_i=2(i+1)v_{i+1}\quad(3\le i\le5),\qquad
       (\lambda+6)v_6=3v_3+4v_4+5v_5 .
\]
The positive root is \(\lambda=3.4952893386\ldots\). In order the four name fractions are approximately \(0.12618,0.19968,0.28693,0.38721\).

Suppose initially the ordinary group counts divided by the paying size \(s_0\) tend to these \(v_i\), with \(U_0=o(s_0)\). On any fixed time interval the four counts divided by \(s_0\) converge uniformly in probability to \(e^{\lambda t}v\). Here are details to allow observation at the times of the losses. Stop at the inventory failures above. The expected sum of positive additions to \(U\) up to time \(b\) is at most \(60b+\tfrac32\mathbb E\int_0^{T_b}U\,dt\), with \(T_b\) the inventory stop truncated at \(b\). This is \(o(s_0)\). The conditional rate of change of the four counts is the linear map of the displayed eigenvector equations (right sides minus the terms with \(2i\) or 6) applied to the counts, plus \(O(1+U)\). Indeed the use rate of each name is two. Only internal doubles of bounded total rate and services involving untracked names of total rate at most \(2U\) require bounded corrections. The increments are bounded, with rate dominated by the total family size, of expectation \(O_b(s_0)\). Divide by \(s_0\). Each centered term has expected squared variation \(O_b(1/s_0)\). The square maximum bound and the integral inequality for the linear equation give the asserted uniform convergence. The stop has vanishing probability.

At the successful terminal single the outside partner therefore has limiting size distribution \((\tau_i)\). For precision, the rate to partners in each size list is the common single rate times that list's current fraction up to \(O(1/s)\) for the finitely many excluded names. Replace these rates on a bounded interval by their limiting values as in the race coupling. Errors are bounded and converge to zero in probability, hence also in mean. This proves the partner law **jointly** with the outcome of each preceding race. A partner from a triple releases a second pair and ends the line in the comparison. Any other size starts the next race with \(r=i-1\). All assertions apply for every fixed number of races, by the same bounded-duration argument. A first source of type \(r\) therefore has probability tending to \(p_r\rho^{k-1}\) of reaching length \(k\). No estimate is obtained by assuming independence between overlapping physical histories.

## From one knot

Use the [whole-part limiting distribution](../../ONE-HIDDEN-SUM-20261214-001/free/limit.md) and its [large-size calculation](../../ONE-HIDDEN-SUM-20261214-001/free/tail.md#counting-the-age-of-each-part). For any fixed \(x\) the next source, pair and subsequent test have their limiting mass by convergence on complete relations. The test depends only on that relation and the pair. Single changes at this or later payments do not require recovering the history before the sampled part.

As \(x\) then increases, the conditional mass on parts admitting ordinary descriptions with fractions within any fixed tolerance of \(v\) and untracked fraction below that tolerance tends to one. Indeed in the age integral for large parts, insert the indicator of **failing** to admit such a description. On each largest-child history the earlier growth estimate supplies that description eventually. The rescaled integrand goes to zero, with exactly the same integrable bound using \(H_D\) as in the cited proof. The total rescaled mass of the tail has a strictly positive limit. This argument uses the existence of a description, leaving no historical labels as inputs to the causal test.

A uniform pair there makes a loss with limiting probability \(2\tau_3-\tau_3^2>0\). Pairs other than crosses between two tracked groups are negligible, and these crosses lose old meetings precisely when some group is a triple. Count either ordering with the other group of size \(i\ge4\) and give two-triple draws zero continuation probability in the limit. Summing \(2\tau_3\tau_i p_{i-1}\rho^{k-1}\) and dividing by \(2\tau_3-\tau_3^2\) proves the announced formula. The same reasoning works for first touch only, with its own row of the table. Both limits record the odds of actual links from a loss chosen without reference to its future. A different choice, such as singling out an exceptionally prepared loss or the best beginning in a history, need not have these odds.
