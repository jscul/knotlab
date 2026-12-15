# Three payments to spend the old six, one more for the new loss

Start from the eight-name knot, with the [unrestricted drawing and the actual single-change test](../plan/main.md). Let \(F(n,bn)\) be the maximum number of links on any line of losses with all endpoints in \((n,\lfloor bn\rfloor]\). For each link all six names of the earlier loss have paid strictly before the later loss. All intervening payments on all daughters and away from the family occur as usual. A payment may help as many different comparisons as it really can.

**Upper bound.** For every fixed \(b>1\), almost surely
\[
                  \limsup {F(n,bn)\over \log n/\log\log n}\le {1\over4}.
\]
The [earlier coefficient](../../PRICE-THE-STOCK-20261215-001/speed/sharp.md) allowing the cause to keep its own names is one. Simply counting three intervening payments would not prove the improvement. In a large part almost all draws can be intervening payments. A payment using the six can also make another restriction available for its own later loss.

## Contributions kept at each real payment

Use the [physical charge](../../PRICE-THE-STOCK-20261215-001/inherited/proof.md) on each **actual** part. At a service in size \(s\) let \(K\le s-2\) count the marked nonaffine restrictions, including the seed while active. Let \(P\) count terminal singles on ordinary groups, \(d_3\) a first double on three remaining names and \(d\) a first double on four to six. These groups have to be the real, previously undoubled issues. If the payment produces \(1+P+d_3+e\) parts, then
\[
                 e\ge0,\qquad \sum_i K_i\le K+d-e.
\]
In particular every individual daughter satisfies that last bound. The first doubles are lossless. A paid group that becomes affine may be dropped from the count. For terminal singles or first doubles use the same physical convention as in the charge proof. A group that has already paid internally can never give a new first double under this convention.

From any starting loss keep all lines of subsequent actual losses. At any part retain one copy of a line on its unique descent from the last loss of the line, whether its legal comparison still works or not. A change made in an unrelated part cannot cause a loss here. Omit copies to the \(P\) released opposite pairs only. Their payment cannot lose any meeting and the [actual redemption obstruction](../../CROSSED-RETURN-20261214-001/free/barrier.md) bars an earlier change from any effect after their payment. This still leaves at least one daughter because a fresh six remains.

Each line of length \(j\) with latest source \(h\) is worth
\[
                   z^{4j+u_h}\, B(s)^K,\qquad
   B(s)=2(1+\min\{s,z\}),\quad z\ge2.
\]
Here \(u_h\) counts **payments**, capped at three, using at least one name issued by \(h\), anywhere. This includes work on other daughters. The same scalar applies to every surviving copy. Existing lines are kept. On a real success add the extension of each qualifying line just once, whatever the number of working alternatives. Its unadjusted value relative to its parent before the draw is exactly \(z\), since \(u_h=3\) before extending and the new progress is zero. A payment incrementing progress cannot also extend that same line. Taking both old and new values, the relative factor before adjustment is therefore at most \(1+z\). Distinct histories of linked losses sharing a last payment may coexist in this upper count.

Start at the paying part of a proposed source, right before seeing its pair. If it is a loss, create the line of length zero and give it to all required daughters. The following estimates also cover this start. They never condition the choice of pair on being a loss.

## One estimate for every size

Let \(Q=\exp(4)\) for \(s<z\), \(Q=1\) otherwise. Each daughter has size at most \(s+4\) and \(K_i\le s-1\), hence \(B(s_i)^{K_i}\le Q B(s)^{K_i}\) by \(1+x\le\exp x\). Conditional on selecting this part, take one existing line-copy. Compare its expected total cost in all daughters, including the possible extension, with its old cost.

* Outside first doubles there are at most \(1+e\) required daughters. For \(e\ge1\), even charging every extension or progress change gives ratio at most
\[
               Q(1+e)B(s)^{-e}(1+z)
               \le Q(1+z)/(1+\min\{s,z\}).
\]
For \(s\ge z\) this is at most one. Below \(z\) the excess is at most \(Qz/s\).
* For \(e=0\) outside first doubles there is just one daughter. An extending loss requires a terminal single on a roster previously paid by the source. Otherwise no released pair could have its meeting saved and any other separation costs an extra division. The [nomination argument](../../PRICE-THE-STOCK-20261215-001/speed/upper.md#what-can-raise-the-sum) allows at most two specified triples per source. At least one of at most six particular names must pay, with chance at most \(12/s\). Increasing progress also has chance at most \(12/s\). Pay the base \(Q\), and charge at most \(24Qz/s\) extra in expectation.
* At a first double, \((1+d_3+e)B(s)^{d-e}\le B(s)\). Its chance is at most \(5/(s-1)\). The part of its cost without progress is at most \(5QB(s)/(s-1)\) in expectation. For a simultaneous progress change **both payers must come from the line's own last issue**, since each physical name has exactly one issuer. There are at most fifteen such pairs. The further expected cost is bounded by
\[
                        {30 Q B(s)z\over s(s-1)}.
\]
Replacing fifteen by the count of doubles throughout the part would lose the result. Here use \(B(s)\le2(1+s)\) on this cross term and \(B(s)\le2(1+z)\) on the previous term.

In all, the conditional factor is at most \(1+300\exp(4) z/s\), using \(s\ge2\) and \(Q-1=0\) for \(s\ge z\). The estimate for the initial line costs at most this same factor times \(B(s)^K\) on its entrance, since its opening on a loss needs neither an extension nor a hit.

Now the part acts with probability \(s/N\). If a different part acts, this copy stays put, but up to six names there could advance its progress. Unconditionally their chance is at most \(12/N\), even summing over every such part. Thus at each global draw the sum of all prices for an existing beginning has conditional expected growth factor at most
\[
                    1+Cz/N,\qquad C=300\exp(4)+12.
\]
Each name can indeed be used only once. The same payment may create progress on many lines, including copies on different daughters. Linearity prices all of them. No independence is needed.

## All possible beginnings

For a part chosen by the uniform first name, the [factorial bound](../../PRICE-THE-STOCK-20261215-001/inherited/moment.md) gives \(\sup_i\mathbb E(K_i!)^\gamma<\infty\) for fixed \(0<\gamma<1\). Consequently the unconditional price of starting at any fixed rank is at most
\[
 (1+300\exp(4)z)\,C_\gamma\exp\{\gamma [2(1+z)]^{1/\gamma}\}.
\]
Indeed \(y!\ge(y/e)^y\) and maximization gives the estimate for the factor \(B^y/(y!)^\gamma\). After entry, over ranks from \(m\) to \(2bm\) the sum of the reciprocal global sizes stays bounded in terms of \(b\). The cost of competing work thus multiplies this bound by at most \(\exp(O_b(z))\). A line of length \(j\) present at any earlier cut leaves cost at least \(z^{4j}\) at the end, since its old label always has a retained daughter.

Choose \(z=(\log m)^{1-\delta}\) and \(1-\delta<\gamma<1\). Summing over the possible starting losses from \(m\) to \(2bm\), the probability of length at least \(j\) is bounded by
\[
                  m^{1+o(1)}\exp[-4j(1-\delta)\log\log m].
\]
For any proposed coefficient greater than \(1/4\) choose \(\delta>0\) small enough to give a negative power of \(m\). Sum on \(m=2^a\) and cover all intervening windows. Taking countable rational coefficients and ratios proves the assertion. The argument also pays for a specified history leading to the entrance, averaged under its true distribution. No assertion follows for an arbitrarily chosen expensive opening presented free of charge.
