# New information after every earlier name has paid

The [anonymous reading](../remote/proof.md) gives order \(n^\theta\) bits at opening rank \(n\), where \(\theta=\alpha/(2+\alpha)\). Here are two controls. The first grants exact real values, with no bound on the number of digits. The second requires actual spending. They work together.

In the notation of that proof there exist \(c_1,c_2>0\) and fixed \(0<v<D<\infty\) for which the following holds. Put \(b=\lfloor\kappa n^\theta\rfloor,\ Z_j=(b+2)^\alpha\Lambda_j\). Give the observer \(B_n\), the largest \(\lfloor c_1 n^\theta\rfloor\) exact limiting values, and **all** exact values above \(D\) in the \(Z\) units. Denote the latter two lists together by \(L\). A predetermined list \(Y\) of \(O(n^\theta)\) yes/no interval questions within \([v,D]\) still satisfies
\[
                       I(S_n;Y\mid B_n,L)\ \ge\ c_2 n^\theta .
\]
This also holds for the [finite report](../remote/window.md) computed from the anonymous \(18(8+4m)\) payments after any deterministic \(m\ge n\). In that comparison \(L\) remains side information, not an output claimed for the finite tape. We can take the report in the original proof, padding its interval range at the large end or simply asking its original questions. Thus the exact values of all earlier, larger ranges may be given at every step of a sufficiently widely spaced deterministic sequence of ranks.

## Why infinite precision cannot pay for all the signs

Let \(C\) denote the disclosed history class and flags used in the [proof](../remote/proof.md), including the opening part sizes. Let \(X=(X_1,\ldots,X_k)\) record its conditionally independent signs with unflagged entries fixed, \(k=\lfloor e b\rfloor\). The proof gives
\[
             H(X\mid C)-H(X\mid C,Y)\ \ge\ \beta k
\]
for a fixed \(\beta>0\), for either version of \(Y\). All variables in \((X,C,B_n)\) belong to the history through \(n\). The joint future report \((Y,L)\) is independent of this history given \(S_n\), by the anonymous Markov property. Hence
\[
 I(S_n;Y\mid B_n,L)\ge I(X;Y\mid C,L)\ge\beta k-I(X;L\mid C).
\]
The first inequality uses the Markov property also after conditioning on \(L\): the joint law of the two reports depends only on the present, and the additional disclosure can only lower the first entropy of \(Y\).

For index \(i\) let \(L_{-i}\) apply the very same ordering and threshold to the complete list with the rank-\(b\) family of \(i\) removed. The total normalization is unchanged. Where no such family was available the sign is fixed and no deletion is needed. Conditional on \(C\) and the other signs, \(L_{-i}\) is independent of \(X_i\). Within the disclosed class the vectors of all switching choices in the different families are independent. The equally priced flips commute and each flag restricts only its own family's vector. This product fact is needed in addition to independence of the signs. Indeed the switch did not change any other rank-\(b\) family, or the number of services of any family through \(n\). Future allocation between those families depends solely on their total sizes. One can use the very same future allocation and other families' internal draws at all values of this switch count. Absolute ranks and normalizations agree. No such coupling of the future **within** family \(i\) is required.

Write \(p_i\) for the probability that the report includes any entry from this family. Except on this event \(L=L_{-i}\). The chain rule and giving the other signs, then \(L_{-i}\) and the event indicator, give
\[
 I(X;L\mid C)\le\sum_i I(X_i;L\mid C,X_{-i})
               \le\sum_i [h_2(p_i)+p_i].
\]
An entry can cost arbitrary precision on the exceptional event, but the sign has only one bit given the flags. No independence of the exceptional events was used.

At most \(\lfloor c_1 n^\theta\rfloor\) families contribute to the specified largest values. The probability that any one selected six supplies a value above \(D\) tends uniformly to zero as \(D\) increases, in the upper limit over \(n\). Its largest value has the law \(U G_i^\alpha((b+2)/T)^\alpha\) conditional on the **rank-\(b\) past**, with a fixed finite local limit \(U\), fixed gamma marginal \(G_i\) and \(T/(b+2)\to1\) in probability. This estimate is made before revealing \(C\), with no restriction to good classes or successes. Thus the mean of the \(p_i\) is as small as desired by first choosing \(D\) large, then \(c_1\) small. Concavity gives disclosure cost below \(\beta k/2\). This proves the claim. It strengthens [deleting entries or giving coarser answers](../remote/proof.md#what-survives-deleting-readings-or-keeping-earlier-answers).

## Spending the entire opening

Let \(E\) be the event that every name present at \(n\) has paid by \(m\). While available, a particular name pays with probability \(2/(8+4j)\) at draw \(j+1\). A union bound therefore gives
\[
  \Pr(E^c)\le (8+4n)\prod_{j=n}^{m-1}(1-1/(2(j+2)))
             \le 4(n+2)^{3/2}/\sqrt{m+2}.
\]
Take \(m/(n+2)^3\to\infty\). With \(W=(B_n,L)\), the chain rule gives
\[
 \Pr(E)I(S_n;Y\mid W,E=1)
 \ \ge\ I(S_n;Y\mid W)-1-\Pr(E^c)\log_2|\operatorname{range}(Y)|.
\]
The last cost is \(o(n^\theta)\), since the alphabet requires only \(O(n^\theta)\) bits. This proves a positive multiple of the same bound in the ensemble **conditioned on complete replacement**. No stopping rule has selected a promising window, and no name matching is supplied.

For instance use \(m=\lceil(n+2)^4\rceil\) and take successive openings past the ends of the previous windows and sufficiently far apart to separate their limiting ranges. With probability one all but finitely many of these observations occur after complete spending, by summability. Every preceding exact range lies above the current \(D\) threshold, and any preceding leading list is shorter. One may also give all preceding finite binary reports at a cost bounded by their total length, \(o(n^\theta)\) along these ranks. The almost sure statement concerns spending. Information is measured in the distribution, without any assertion that each particular path decodes its earlier choices or that a causal line survives.

There is even a single conditioning event for the sparse sequence. Let \(G=\bigcap_{q\ge q_0} E_q\) require complete spending before **each** designated observation. For a common report length bound \(C n_q^\theta\), choose \(q_0\) with \(\sum_{q\ge q_0}\Pr(E_q^c)<c_2/(4C)\). Apply the last chain inequality with \(G\) in place of \(E\) for each \(q\), after granting the previous finite reports. This gives order \(n_q^\theta\) bits for all large \(q\) under the same law conditioned on \(G\). Conditioning here is a control. It is unnecessary to make the unconditional reading work. [Independent check](../controls/after.md)
