# Prices for predicting the present and rejecting a permanently different future

Use the [original pieces and singleton tuple test](proof.md) from a complete matched \(N\)-name opening. Write \(c_S\) for the number of initial permission parts under the actual relation \(S\), and \(M_S=N-\max\{N/4,c_S\}\). This merger bound follows from the [whole-state count theorem](count.md). For a separately isolated physical entrance use \(M_S=N-c_S\) instead. Every probability below includes the work of all parts in the declared experiment. The auxiliary time uses a rate \(N+4j\) after \(j\) births. Its exponential waiting time is independent of the pair at each fixed history. The observer only needs birth ranks and paid names.

For \(a>0\) with \(a\le N\), let \(D_{N,m}^{(a)}(n)\) be the probability of fewer than \(m\) successes in \(n\) independent Bernoulli trials with probabilities \(a/(N+4j)\), \(j=0,\ldots,n-1\). In particular

$$
D_{N,1}^{(a)}(n)=\prod_{j=0}^{n-1}\left(1-\frac{a}{N+4j}\right).
$$

Before the actual tuple pins, a payment joining two original pieces or ending the wait has conditional probability at least \(2/(N+4j)\). One can take the lowest such fraction of a uniform variate at each step as a counted success. After pin, continue the independent count fictitiously. At most \(M=M_S\) joining payments are possible, and if all \(M\) occurred there can be no further joining offer. Hence

$$
\Pr_S(T_S>n)\le D_{N,M}^{(2)}(n)
 =O_N\big((1+n)^{-1/2}(1+\log(1+n))^{M-1}\big).
$$

For the elementary estimate factor out the zero-success product. Each \(r\)-success term divided by this product is at most \((\sum_j 2/(N+4j-2))^r/r!\). In the independent exponential clock the time to pin is dominated by the sum of \(M\) independent exponentials of rate two. Indeed one can assign constant rate two to part of the eligible merger offers while the test is live, restarting the rate-two wait at each successive merger. Any other payment pinning the tuple shortens the wait. The bound for elapsed auxiliary time \(t\) is \(e^{-2t}\sum_{r=0}^{M-1}(2t)^r/r!\). In particular its mean is at most \(M/2\). These are upper bounds. No claim of sharp pin-time exponents is required.

## Local control when the whole exterior is removed

The following case occurs for isolated physical parts, such as the [two-triple and odd-six entrances](ordinary.md). The whole-state count theorem proves it is impossible for whole one-seed comparisons. Condition on a finite \(S\)-legal cut at which \(S\) has pinned and the still-viable \(H\) has several tuples. All pieces have even original size, hence even current size. Complementing the letters of *one* such piece preserves every good-word test in it and fixes every input sum. The full current \(H\) relation is invariant under this operation. Each \(H\) part has fixed parity, so its intersection with this piece is even. For a piece whose parity varies on \(H\), some \(H\) part has \(x>0\) names inside and \(y>0\) outside. Both are even. The price, per unit auxiliary time, of its offers across the piece is therefore at least

$$
             \frac{2xy}{x+y-1}\ \ge\ \frac83 .
$$

The same bound also follows from the even total size of the piece and of all permission parts. If exactly one part is mixed its two counts must be even, and if at least two parts are mixed their rates sum to at least four. This strengthens the rate two used before pin. The inequality \(8/3\) is sufficient, and tightness on reachable whole openings is not assumed.

Every one of these offers is forbidden in \(S\). The same conclusion holds anew at each cut of every \(S\)-legal common continuation, with any number of unrelated payments. If \(N'\) is the whole name count at the conditioning cut, then under \(H\) the chance that another \(n\) payments all remain \(S\)-legal is at most

$$
D_{N',1}^{(8/3)}(n)=O_{N'}((1+n)^{-2/3}).
$$

For elapsed auxiliary time the bound is \(e^{-8t/3}\). Under \(S\) the chance that \(H\) stays legally viable forever from this cut is one. The legal future thus differs even after every originally present name has paid. Each original name still alive has chance exactly \(2/(N'+4j)\) to be an endpoint of the next draw, giving probability zero of avoiding payment forever. The continuing difference can be witnessed on entirely newer names under the same original matching.

The likelihood ratio has a direct price on a particular observed suffix. All \(S\) permission parts are contained within \(H\) permission parts because every \(S\) pair is \(H\)-legal. On a common paid pair let \(s_S,s_H\) be those two sizes. The ratio of its \(H\) probability to its \(S\) probability is exactly \((s_S-1)/(s_H-1)\). Let \(Z_n\) be the product over \(n\) further actual births, normalized to one at this cut. Conditional expectation of its next multiplier under \(S\) equals the total \(H\) probability of all \(S\)-legal offers. Consequently

$$
E_S Z_n = \Pr_H(\text{all next }n\text{ payments are }S\text{-legal})
   \le D_{N',1}^{(8/3)}(n),\qquad
\frac{Z_n}{D_{N',1}^{(8/3)}(n)}
\ \text{is a nonnegative supermartingale.}
$$

Stopping the latter ratio at its first crossing of \(L\) bounds that crossing probability by \(1/L\), first at a finite horizon and then at all horizons. Thus \(Z_n=O_\omega((1+n)^{-2/3})\) almost surely under \(S\). Early finite likelihood factors before actual pin can favor either opening. On finite coalescence all new corresponding prices are identical, so prior likelihood differences on the prefix remain.

## Exact overlap of the two complete future laws

For each common finite tape \(h\) at which the complete current states first agree, let \(p_S(h),p_H(h)\) be the products of the actual pair prices up to that cut. Include the empty tape if the initial states agree. The first-agreement cylinders are disjoint, and the two conditional continuation laws agree on each one. Their probabilities on all remaining infinite tapes are mutually singular. For complete one-seed openings, \(S\)-almost every such tape is refused by \(H\) at a finite cut and this event has \(H\) probability zero. For isolated comparisons there can additionally be permanent discrepancy on the actual tape, which has probability zero under \(H\) by the previous section and a countable sum over the finite cuts reaching it.

The total variation distance of the complete named future laws, with maximum value one, is exactly

$$
        1-\sum_h\min\{p_S(h),\,p_H(h)\}.
$$

Through rank \(n\) let the corresponding distance be \(V_n\). For whole one-seed openings, \(0\le V_\infty-V_n\le\min(D_{N,M_S}^{(2)}(n),D_{N,M_H}^{(2)}(n))\). Indeed the additional overlap counted by finite observation can come only from a common prefix where full equality has yet to occur. Each model is unpinned on every such prefix. Sum the smaller cylinder mass using either model's bound. For isolated comparisons one may use the sum of the two bounds, since at least one model must still be unpinned. At the [observable whole-state stopping rank](count.md#a-stopping-rule-computed-from-the-observed-tape-alone), each alternative refusing the tape has posterior probability zero and the still-viable openings all evolve identically. Their posterior weights at this cut stay fixed after every subsequent birth. This statement applies to every prior on whole openings assigning positive mass to the observed tape. Differences in the earlier prices may retain information about the opening.

For complete openings the [sharp probability bound](../scale/clock.md) improves the finite-horizon gap estimate to \(\binom{3N/4+1}{2}\prod_{j<n}(1-2/(N+4j))\), also bounded above by one. Hence the sequence of finite total variation distances, computable from the two starting tables and all successive menus, approximates the complete-future distance with a certified error \(O_N((1+n)^{-1/2})\). The [bounded test](decision.md) separately decides whether that distance is one and whether the two laws are identical. No efficiency of the enumeration is claimed.

All these probability statements use the declared eligible-first drawing on the complete named future. A quotient observation that forgets the match can merge distinguishable events. A different drawing requires its own rates and likelihoods.
