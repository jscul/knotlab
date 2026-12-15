# A present-only supply of two large noise parts

[Beta bound](noise.md) · [Independent even-six supply](../../WHICH-SEPARATION-20261214-001/free/supply.md) · [Centered ordinary stock bound](../../AFTER-THE-DOUBLE-20261215-001/stock/bound.md)

There are constants \(c_0,\varepsilon>0\) such that at a large deterministic rank \(n\), except with probability \(O(n^{-\varepsilon})\), the present has two different parts of size at least \(n^{5/8}\). Each has an ordinary stock of tracking weight at least \(c_0\) times its own size. This assertion uses the unrestricted name-first drawing from the seed. The ordinary stock can have other distinctions around it, provided their missing predicate couples to the stock only through its one total. The two parts can be chosen by a test on the present and kept invariant under any switches confined to otherwise separate families of bounded size.

## Finding the parts in the present

At rank \(b=\lfloor n^{1/8}\rfloor\), take all or a fixed positive fraction of the separate mixed even sixes in the ready-six theorem. Its one-rank error is \(O(b^{2\alpha-2})\). In each separate whole family, use auxiliary exponential time. During a fixed time window demand a finite preparation of a large but fixed ordinary stock. The finite word starts from the input even six, uses the ordinary expansion of two mixed sixes, and leaves at most its bounded new opposite pairs outside the main stock. Its probability, including all competing draws in the family and holding its parts to the end of the window, is a fixed positive constant. Conditional on the state at \(b\), the narrow tests inside the distinct whole families have independent clocks.

After the finite preparation, let \(H\) denote its initial ordinary weight and \(P_j,Q_j\) the one- and two-exponent products in family service rank \(j\). Its wider squared weight is initially \(H^2+O(H)\), since the other parts are bounded and there are \(O(H)\) of them. Apply the centered maximal argument with a threshold \(x=H/4\) chosen once for this preparation. Increasing the fixed initial stock makes the probability of the good event at least \(9/10\). On it the tracked stock stays active at all ranks and \(A_j/P_j\in[H-x,H+x]\). The wider estimate also gives
\[
 \frac{V_j^2}{P_j^2}\le\frac{F_j}{Q_j}
 \le x^2+2H A_j/P_j-H^2\le (H+x)^2
\]
for the part containing the stock. Since its physical size is at most \(10V_j\), its ordinary weight is at least a fixed fraction of that size at all those ranks.

Set \(t_-=\frac14\log(n/b)-1\) in auxiliary time from rank \(b\). At this time the number of services in one successfully prepared family is at least a constant times \(n/b\) with probability bounded below. Use the first and second moments of the population growing by four at rate equal to its size, and Paley–Zygmund. The holding times of the whole family are independent of its internal service choices, so one can require both this service count and the centered good event with probability bounded below. These trials are independent across the initially separate families. The global rank \(n\) is reached at or after \(t_-\) except with probability \(O(1/b)\), from the mean and variance of its exponential holding times. Subtract this error by a union bound without conditioning the trials on the global bracket.

At that rank the continuing stock and part have size at least a constant times \((n/b)^\alpha\). Indeed their lower bound holds at every subsequent local service rank on the centered event. Here \(7\alpha/8>5/8\). Conditional binomial lower tails give many successes with exponentially small error in \(b\) when enough sixes were present. Together with the ready-six and holding-time errors this proves the asserted polynomial bound.

The good events involving future formation or survival are sufficient witnesses in the proof. Selection at rank \(n\) only tests the current size and the existence of a suitable ordinary stock in each current part, and breaks ties by a fixed naming convention. That test can quantify over all groupings of a finite relation. No efficient recognition algorithm is required for this selection, and it is supplied only to the proof. A fixed-size switched family and its complete current parts lie below the size threshold for sufficiently large \(n\).

## Lower bound on the selected noise in the next free future

At any fixed cut choose such an ordinary stock of initial weight \(A_0\ge c_0s\) in one part of size \(s\). Independently follow that whole family. Stop on the exit from ordinary tracking. The narrow drift before exit is at least \((\lambda A_j-C)/(s+4j)\) and each increment up to and including exit is bounded by an absolute constant. These statements are the narrow stock rule and its exit estimate. Dividing by \(P_{j+1}\), and retaining the actual final increment at exit, gives a process bounded below by
\[
 A_0-C\sum_{j\ge0}\frac1{(s+4j)P_{j+1}}+M_k
\]
through the stopped rank \(k\), where \(M_k\) is the sum of stopped martingale differences. Its second moment is at most \(C\sum P_{j+1}^{-2}=O(s)\), because \(2\alpha>1\). The deterministic sum in the lower bound is \(1/\lambda\). The martingale maximal inequality shows that the normalized narrow weight ever falls below \(A_0/2\) with probability \(O(1/s)\). For sufficiently large \(s\) this excludes exit, since the exit leaves at most 31 units of stock and \(P_j\ge1\). On success the family's squared limiting size sum is at least \(c_1s^{2-2\alpha}\). This follows from the lower bound on \(A_j/P_j\) and \(P_j/(j+s/4)^\alpha\asymp s^{-\alpha}\). Thus the lower noise bound does not require a small exterior already at rank \(n\).

For raw gamma units take the larger selected size \(s_+\), its future coefficient \(A\), and the sum \(C\) of both independent share gammas. The gamma mean and variance give \(\Pr(C<(s_++s_-)/8)=O(1/s_+)\). The foregoing estimate gives \(A\gtrsim s_+^{2-2\alpha}\) except with probability \(O(1/s_+)\). Hence \(C^{2\alpha}(A+B)\gtrsim s_+^2\) outside a polynomially small set. After conditioning on the gammas' sum and the independent local coefficients, their remaining division is still beta. This is the noise scale needed for the translation bound. The scalar observation may still be the whole global sum, because this construction only exposes a conditional source of uncertainty in its proof.
