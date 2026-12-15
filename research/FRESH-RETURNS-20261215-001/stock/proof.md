# How many untouched preparations can occur in one part?

An issued six has two single uses against outside names, then a double on its remaining four. Call the two resulting survivors \(R\) and the issue of this double \(U\). Count that physical preparation while all eight names are still unused and lie in the same actual whole part. An old table merely admitting the same description gives no extra credit. Write \(K_C\) for their number in part \(C\) and \(M_n\) for the largest \(K_C\) over all parts and ranks through birth \(n\). Start at the original eight, draw a uniform first name and then a uniform legal partner. With natural logarithms,

\[
                 M_n=(1+o(1))\,\frac{\log n}{\log\log n}
                 \qquad\text{almost surely}.
\]

The same limit holds if the stock must be present immediately before an actual loss of the [prepared kind](../../OLDER-CAUSES-20261215-001/sizes/guard.md). Its paying part can also be required to contain at least \(A K\) spare ordinary sixes for its \(K\) guards, for any fixed \(A\ge0\). The triple used at the loss comes from an actual issued six. No survival assumption or preferred pair is used.

## Charge each new subset once

Live preparations are disjoint. A later four from a former \(U\) has already spent two of the former preparation's names. A supplier which was itself doubled at four has just two old survivors and cannot supply a second such double. Every eligible four thus uses four names outside all currently live guards. A division can distribute a guard to at most one child. A guard that loses the common part cannot return. Any existing subset of \(r\) guards in one part is destroyed when one of its \(8r\) names pays. A division separating that subset can also destroy it without a touch.

Use the rate-one first-name clocks to express the next-rank probabilities. Let \(N=8+4j\) at rank \(j\). An unordered pair in a part of size \(c\) has rate \(2/(c-1)\), and probabilities at the next rank are rates divided by \(N\). The total creation rate in a part is at most \(12\lfloor c/4\rfloor/(c-1)\le4\) when \(c\ge4\), zero otherwise. In a part containing a live guard, the unused eligible fours occupy at most \(c-8\) names, so the rate is at most 3. The touch rate for \(a\) specified names in that part is \(2a-a(a-1)/(c-1)\ge a\).

Put \(F_r=\sum_C\binom{K_C}{r}\), \(F_0=\#\{C\}\le N/2\). Only a creation in \(C\) can add a subset, and adds at most \(\binom{K_C}{r-1}\). Existing subsets expire at rate at least \(8r\) each. Linear expectation permits all of them to expire on the same payment. With \(\beta_1=4,\ \beta_r=3\) for \(r\ge2\),

\[
 N\,\mathbb E_j\Delta F_r\le\beta_r F_{r-1}-8r F_r .
\]

Set \(b_0=1/2,\ b_r=\beta_r b_{r-1}/(8r)\). Induction gives \(\mathbb E F_r(j)\le N b_r\). For \(N\ge8r\) the coefficient on \(F_r\) in the next-step bound is nonnegative. For \(N+4<8r\) there is no subset even at the next rank. At the boundary \(N=8r-4\) the current term is zero and the creation bound alone gives \(8r b_r=(N+4)b_r\).

The mean number of newly formed \(r\)-subsets at any rank is at most \(\beta_r b_{r-1}\). From the seed, every first attainment of \(r\) is one of these creations. Hence

\[
              \Pr(M_n\ge r)\le n\beta_r b_{r-1}.
\]

This counts creations through the whole history, including all daughters, without charging a persisting subset repeatedly at subsequent ranks. At dyadic \(n\), take \(r=\lceil(1+\epsilon)\log n/\log\log n\rceil\). The bound is \(n^{-\epsilon+o(1)}\), summable on that sequence. Monotonicity between consecutive dyadic ranks preserves the leading constant.

## A stock of \(r\) at a genuine loss

Here and below constants can depend on the fixed spare ratio \(A\). Starting from a whole independent mixed even six, we construct the required part and pay its source in \(O_A(r)\) family services with probability at least

\[
                         \exp[-r\log r-O_A(r)].
\]

The introductory fixed word recovers the two *newly issued* mixed sixes at odd total in the [six-to-seed calculation](../../ONE-HIDDEN-SUM-20261214-001/free/limit.md#a-common-contribution-from-every-part). It doubles once, crosses twice, then doubles two disjoint pairs in the surviving four and crosses those two issues. The two retained mixed sixes form a whole part with no earlier guard. Cross their old names in three disjoint pairs. This leaves two issued triples and three ordinary new sixes in the main part. Reserve one triple \(X\) and one six \(O\). Grow from the remaining two full sixes while the extra triple and all other reserved groups wait. Every ordinary group used below is a physical issue followed only by single uses.

Let \(q=\lceil(A+3)(r+1)\rceil\). At \(144q\) consecutive services cross any two different growth groups currently of size at least four. No remainder falls below three. After \(j\) such services, the sum of size minus three over the growth groups is \(6+j\), since every cross shortens two groups and adds a whole six. At least \(2(6+j)\) names are in groups of size four through six. If there are \(a\) of these names, at least \(a(a-6)\) ordered pairs choose different groups. Every such pair is legal under the common total because the outgoing tails can mix with either sum. The total size of the entire original six's family is \(O(1+j)\), so the conditional chance of an accepted cross is at least a positive constant independent of \(j,r\). This includes all competition from the other parts in that family.

There are now at least \(16q\) groups of a single size among four, five and six because each group contributes at most three units to \(6+144q\). If the large class is six, make \(4q\) crosses on pairs of its original groups, each group used at most once. This supplies \(8q\) clean fives. If starting with fives, they already number at least \(16q\). From at least \(8q\) fives make \(2q\) five-by-five crosses to obtain \(4q\) clean fours. An initial class of fours already suffices. At all these draws a linear number of eligible groups remain in a family of \(O_A(r)\) names, giving a constant lower price per service. Next use \(\lceil A r\rceil\) four-by-four crosses and reserve every resulting ordinary six. At least \(2q\) clean fours remain. The same constant lower price applies.

At the next \(r\) services double any pair from one of the remaining clean fours. At each service at least \(r\) such fours are still untouched, with six legal pairs in each. Thus the conditional price is at least \(c_A/r\) each time. Every double leaves the actual raw predicate \(M(U)[M(R)\text{ or }p(U)=0]\) coupled to the other groups only by their common total. To see that these new eight names stay in the same part, use \(U\) even for a one-letter change on \(R\), or \(R\) opposite for a one-letter change on \(U\). Pair the change with a change in an ordinary group and use another group to fit the common total. All other waiting guards may choose any compatible mixed words. Earlier guards are physically untouched. The reserved groups \(X,O\) stay ordinary. Now pay \(X_1,O_1\). It separates the two remaining \(X\) names from \(O_2\), costs at least a constant times \(r^{-2}\), and all \(r\) guards remain in its continuing part. The linear number of spares excludes \(O\). The product of the prices gives the claimed exponent. The preparatory crosses cost only \(\exp[-O_A(r)]\). Allowing all eligible four-name groups supplies the factor of order \(r\) at each guard issuance.

The whole-family holding times at successive services are independent exponentials of rates \(6+4i\) and independent of the ranked choices. For any fixed \(T>0\), the word can finish by \(T\) at further cost at most \(O_A(r)\) in the negative log probability. For a bound \(m=O_A(r)\) on its length, require the first \(m\) waits to last at most \(T/m\) each. Their probability is bounded below by \(\prod_{i<m} c_T(i+1)/m\ge\exp[-O_T(m)]\). If the pre-source state must instead be kept waiting until a later fixed time, stop the word before paying \(X_1,O_1\) and charge idleness of the whole family from completion to that time at rate \(O_A(r)\).

## Many trials on one free history

At rank \(\lfloor n/2\rfloor\) there are at least \(\gamma n\) disjoint, untouched, independent mixed even sixes eventually almost surely, for some \(\gamma>0\), by the [ready-six supply theorem](../../WHICH-SEPARATION-20261214-001/free/supply.md). Their next local tapes and clocks are independent conditional on this observed cut. Choose fixed \(T<(\log2)/4\). The time between ranks \(\lfloor n/2\rfloor\) and \(n\) tends almost surely to \((\log2)/4\), by summing the holding means and the convergent series of centered waits. Do not condition the individual trials on this time comparison.

Set \(r=\lfloor(1-\epsilon)\log n/\log\log n\rfloor\). On a prefix with the stated supply, the probability of *no* completion by \(T\) is at most

\[
        \exp\{-\gamma n\,\exp[-r\log r-O_{A,T}(r)]\}
             \le \exp[-n^{\epsilon+o(1)}].
\]

Sum the probabilities on good prefixes along dyadic \(n\). The supply and time comparison both hold eventually, independently of this summation. The paid source therefore occurs before every sufficiently large dyadic cutoff. Monotonicity, then countably many \(\epsilon\)'s, give the claimed lower constant. Neither repeated trials from one fixed six nor survival of any one source is asserted.

Thus in every part of size \(s\gg\log n/\log\log n\) through rank \(n\), the fraction represented by these live physical guards tends to zero uniformly. At the extremal logarithmic scale one can put a positive fraction of a finite part into the preparation even at an actual loss. The [single-birth estimate](birth.md) quantifies this distinction for a payer selected by the unchanged law.

Two refinements follow at the same price. First, the maximum **currently present** has the same asymptotic at every sufficiently late rank. In each successful trial keep the post-source family idle until fixed time \(T_2>(\log4)/4\) from its start at \(\lfloor n/2\rfloor\). This costs another \(\exp[-O_A(r)]\). Almost surely the same stock is then present through the entire rank interval \([n,2n]\) for every sufficiently large dyadic \(n\). Second, the factorial upper bound has logarithm at most \(\log n-r\log r+C r\), and the mean number of conditionally independent lower trials succeeding on a good prefix is at least \(n\exp[-r\log r-C' r]\). Take \(r\log r\) respectively just above \(\log n+(C+2)r\) and just below \(\log n-(C'+2)r\). The corresponding upper and lower failure bounds are summable at dyadic \(n\). Moving an integer threshold one unit changes \(r\log r\) by \(O(\log r)\). It follows that \(M_n\log M_n=\log n+O(M_n)\) almost surely, equivalently

\[
                 M_n=\frac{\log n}{\log\log n-\log\log\log n+O(1)} .
\]

The same argument gives this precision for the current maximum and the running maximum at the specified paid sources with any fixed spare ratio.
