# The six issued when the four goes to three

At a single on the prospective four its three survivors and the six just issued are attached to the same physical block. Let \(s\) be their present part size and \(T\in[4\theta,1]\) the live clean balance from the [two-sided price](proof.md). For the next use of those same three names the mean payment and continuing balance together cost at most
\[
 T-\frac{A(T)}{s+D},\qquad
 A(T)=\frac35(T-\theta)+9T[1-(65/66)^{46}].
 \tag{1}
\]
The constant \(D\) is uniform in the setting, phase history and \(T\). The large explicit value below suffices. All names and draws in other work remain present. This saving applies to the newly made triple with its companion six. An arbitrary previously shortened triple need not have that companion.

## A finite set of actual descendants

Start one mark on that attached six. On an ordinary single using a marked group of size \(j=3,4,5,6\) with a payer outside both the marked groups and the watched triple, keep its residual if it has at least three names. Mark the issue as a new six if the allowed generation depth is positive. The residual keeps its depth and the new six has depth one lower. Give the initial six depth 45. On a double in a marked group or a meeting of two marked groups discard the participating marks. These choices identify a subset of actual groups on the growing history. They impose no condition on which payment occurs. Close the observation when the watched triple is hit.

Every surviving mark remains in the triple's part. All are clean holders attached to the same physical block: payments elsewhere can merge that block, and a single against the exterior at one such holder attaches the issue and residual there. Two names from different such groups of at least three can be flipped together, choosing opposite companions, without changing the block's sum. [Attachment under singles and later work](../../KEEP-TRIPLES-20261215-001/price/proof.md#the-physical-block) The rule never marks the watched triple. Each holder produces at most four marked issues. Thus a bound on all marked names at any time is \(K=6\sum_{i=0}^{45}4^i\).

At the watched triple's next touch assign reward \(T-\theta\) on its own double and \(T\) on a single against another marked triple. The latter finishes both clean fourths, with neither payer eligible for another clean handover. Its opposed pairs cannot transmit the tested earlier change into a redeemed six. A marked triple cannot be one of the eight names of an intact guard involved in a simultaneous first release. The other possible touches, including both types of first use of a different guard, are fully funded in mean with reward zero by the eight equal-rate alternatives in the [ordinary-handover calculation](proof.md#ordinary-handovers-and-five-small-size-exposures). Thus the expected reward from just these two classes is a lower bound on the available saving. Its current rate is \(\Gamma/(s-1)\), where
\[
 \Gamma=6(T-\theta)+18T n_3
\]
and \(n_3\) counts all currently marked triples.

For a remaining depth \(\ell\) and group size \(j\) put \(a_{\ell,2}=a_{-1,6}=0\) and solve
\[
 (10+2j)a_{\ell,j}=18T{\bf1}_{j=3}
       +2j(a_{\ell,j-1}+a_{\ell-1,6}).
\]
These are auxiliary accounting coefficients. Write \(a_*=6(T-\theta)/10\) and
\(A=a_*+\sum_{\ell,j} n_{\ell,j}a_{\ell,j}\). Consider the potential \(A/(s+D)\) until the watched triple's next touch, with zero afterwards. Every coefficient is between zero and \(3j/2\le9\): substitute \(a_{\ell-1,6}\le9\) and use the recurrence successively through \(j=3,4,5,6\). At a live cut define
\[
 I=\sum_{\ell,j}2j n_{\ell,j}
      (a_{\ell,j-1}+a_{\ell-1,6}-a_{\ell,j}).
\]
The recurrence says \(I+\Gamma=10A\).

In the full eligible-first drawing each live name is spent at rate two. If each incidence of a marked payer earned the indicated independent single increment, the rate of increase of its numerator would be \(I\). The actual numerator increments on draws avoiding the watched triple are at least \(I-E/(s-1)\) in rate, where \(E=72(K^2+6K)\). The only affected draws have two marked payers, or one marked payer and one of the watched three. Their total rate is at most \([K(K-1)+6K]/(s-1)\). For each such draw two ideal increments cost at most six coefficient bounds in absolute value and two removed marks at most two more. A hit of the watched triple is treated as a termination separately, with no ordinary numerator increment then. Other exterior draws cannot remove an existing live mark.

Let \(L\) denote the expected change rate, equivalently global one-draw change multiplied by the eligible population. The watched triple has hit rate at most six, and the part has rate \(s\). On nonterminal draws its size increases by at most four. Since the entire postpayment numerator is nonnegative, replacing its new denominator by \(s+4+D\) is a lower estimate, including after a split. It follows that
\[
 (s+4+D)\left[L\frac{A}{s+D}+\frac{\Gamma}{s-1}\right]
 \ \ge\ I-\frac{E}{s-1}
 +\Gamma\frac{s+4+D}{s-1}
 -\frac{6(s+4+D)+4s}{s+D}A .
\]
Use \(D=100(K+6)^2\). The last coefficient is at most 10 since \(D\ge6\). The added \(\Gamma(D+5)/(s-1)\) covers \(E/(s-1)\) because \(\Gamma\ge18\theta>2\). The right side is nonnegative. The potential is bounded by one. Summing to a finite rank, then taking limits, shows that its initial value is at most the expected terminal reward. Indeed the watched triple has touch rate at least three at every live cut, while the global per-draw normalization is \(N_0+4n\); the probability of still waiting tends to zero.

To evaluate the initial value, one size-six mark's own triple reward term is
\[
 \frac{18T}{16}\frac{12}{22}\frac{10}{20}\frac{8}{18}=\frac{3T}{22}.
\]
Its issue terms multiply \(a_{\ell-1,6}\) by the sum of the four successive products of \(2j/(10+2j)\), for \(j=6,5,4,3\) in descending order. The sum is \(65/66\). Therefore
\[
 a_{45,6}=\frac{3T}{22}\sum_{i=0}^{45}(65/66)^i
         =9T[1-(65/66)^{46}],
\]
which gives (1). The geometric sum is an exact finite calculation with drift inequalities for every real draw. No independence approximation to the marked histories is used.

## Which four sizes may repeat without cost?

At a first touch on the four with prepayment size \(c\), its double has six possible pairs. The \(4(c-4)\) singles give the just-issued companion, in a new part of size at most \(c+4\). Group this single with the next touch of its shortened triple, using (1). The expected continuation expense over the whole four-touch calculation is at most \(T\) if
\[
 \frac32[H F_1(c-4)-T]\,(c+4+D)\ \le\ A(T)(c-4).
 \tag{2}
\]
At four the guard has zero exterior-success chance, so the case is free directly. Later draws may take place at any sizes while waiting for that next touch. Successive grouped uses do not overlap: end the group when the triple pays, then follow the other group if a new candidate was created. A three-to-three handover outside such an interval is charged separately by the ordinary balance.

For all \(T\in[4\theta,1]\), \(A(T)\) increases and \(\tfrac32(H-T)\) decreases. At \(T=4\theta\), the former exceeds 2.26 and the latter is less than 2.12. Also \(A(T)<10\). Consequently every \(c\ge 50(D+4)\) satisfies (2), even replacing \(F_1\) with one. This deliberately large explicit threshold establishes a uniform high-size statement. A four at such a paying size consumes no small-size allowance, including after five earlier exposures have used that allowance. At a lower size use the five-step calculation instead. The distinction between the two types of draw can be made from the size at the cut before the payment. Thus the rates of doubles and singles at that same cut are compared before learning the outcome. On each actual single covered by (1), its guaranteed expected credit can be spent at entry to the subsequent three-name wait, without conditioning on any later behavior. Other globally intervening draws keep their usual weights throughout.

The denominator in (1) pays for every possible collision among the finitely tracked holders. Its size makes this a tail bound, with no useful numerical claim about the least sufficient size. What it adds to the five-exposure result is unlimited exposure in that tail. Uniform coverage of the intervening sizes would require a sharper collision or termination price, or a separate way to limit the number of exposures there. Each independent activation of another pre-existing guard would incur an additional waiting expense beyond (2).

## Eight smaller touches using a direct terminal charge

Even after forgetting the issued companion entirely, a triple can always double within itself at its next use. In a current part of size \(s\), its conditional probability of doing so is at least \(B_0(s)=3/[5(s-2)]\). At a local draw the six ordered internal pairs pay the event immediately. The \((s-3)(s-4)\) ordered pairs missing the triple leave size at most \(s+4\). Thus one needs
\[
 6+(s-3)(s-4)B_0(s+4)-s(s-1)B_0(s)\ge0 .
\]
After multiplying by \(5(s-2)(s+2)/3\) the left side is \(28s-64>0\) for every relevant \(s\ge4\). The triple almost surely has a next use. Its own double saves \(T-\theta\) against the balance.

For two further local steps improve both bounds without enumerating physical histories. For \(i=1,2\) set
\[
 F_i(z)=\frac{16z+z(z-1)F_{i-1}(z+4)}{(z+7)(z+8)},\qquad
 B_i(s)=\frac{6+(s-3)(s-4)B_{i-1}(s+4)}{s(s-1)}.
\]
The \(F_i\) are increasing in \(z\) and dominate \(8z/(8z+28)\), by the convex combination in the [guard estimate](proof.md#the-price-at-the-four-double). The \(B_i\) are decreasing in \(s\) and at most \(1/(s-2)\). Indeed \(B_i(s)\) combines \(1/(s-2)\) and \(B_{i-1}(s+4)\) with weight \(6(s-2)/[s(s-1)]\) on the larger quantity. Both terms and that weight decrease for integers \(s\ge4\). Consequently even if unrelated work splits the part, \(F_i\) is an upper bound at the guard and \(B_i\) a lower bound at the triple.

Use \(V_0=4\theta\). On the small-size four touches charge
\[
 V_{k+1}=V_k+\max_{c\in\{4,6,\ldots\}}
 \frac{[6(H F_2(c-4)-V_k)-4(c-4)(V_k-\theta)B_2(c+4)]_+}{4c-10}.
\]
Here \(4c-10\) counts all pairs hitting the four. A single covered by this rule makes a new triple immediately, and its *next* touch is included in the same step. The ordinary balance settles the other handovers and simultaneous openings as in (1). For the large-size rule continue using (1) and (2) at the current \(V_k\). At exhausted small-size allowance a single still continues. Each pair of grouped services ends at exactly the next triple use, so its credit is used only once.

| Smaller touches covered | Maximizing even size | Upper bound rounded up |
| ---: | ---: | ---: |
| 1 | 8 | 0.592147 |
| 2 | 10 | 0.695544 |
| 3 | 12 | 0.774115 |
| 4 | 12 | 0.837108 |
| 5 | 14 | 0.888096 |
| 6 | 14 | 0.930606 |
| 7 | 16 | 0.966352 |
| 8 | 16 | 0.996977 |

All entries are evaluated as fractions in [the arithmetic check](check.py). At \(c\ge80\), the increment is at most \(3(H-V_0)/155<.028\), below the smallest of the eight maximizing increments. At the eighth row the exact value is \(12944400276658784763603107659907931871/12983651907708034966500653288378906250\). With the same \(C=1\), \(j=43/20\), this yields a strict repeated factor below \(0.997\). Using a ninth row of this particular recurrence already costs more than one at size 18. This identifies a failure of the estimate and does not show that a ninth exposure is productive. The earlier five-row calculation uses no prospective saving at three for its smaller-size turns and gives a shorter independent bound for that class.
