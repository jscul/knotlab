# Attaining one quarter with every output spent

Use the [four-service mechanism](../repeat/proof.md) and its [restart](../repeat/reset.md). Fix the number \(L\ge2\) of ordinary links between restarts **before** taking the large-rank limit. From the opening to the next opening count
\[
       L+1\text{ links},\qquad J=4L+12\text{ specified payments}.
\]
There are three doubles and a loss per ordinary link. At the restart allow two additional payments blocking earlier loss changes, three to spend the last issue, and seven in the released six including the new opening. These two additional payments are included even though the unrestricted upper bound allows bypasses. A preceding issue never waits to be spent until the target. The same intervening payments and physical slots work in the individual causal comparisons. It is essential that the **next** opening begins again with a payment made in a part of size thirty.

## What must be left untouched

Enter with an actual independent mixed even six. Count only trials following the specified seven opening payments in this family. Through a whole cycle from one opening constrain the actual descendants of its paying part, even the daughters which have already left the main part. The sum of sizes under restrictions is at most
\[
                            H=34+4J .
\]
At the instant of the next opening the comparison to its predecessor has ended. Older loss changes have already been excluded for its watch. The new single change now being considered at that opening acts in its own separate prepayment part. Future work anywhere else can be left unrestricted, including work in the old part in which the prior six was spent. The earlier-change argument for the next ordinary link uses only the mandatory mixing of the new sixes and both actual subsequent uses. Thus this release from the observation does not assume independence on an older rival at a time it is still needed. Every later payment of the actual family still competes globally.

Represent the drawing by a rate-one clock at each eligible name and a uniform partner. A specified pair in a part of size \(s\) has rate \(2/(s-1)\). Over a time interval of length \(u\le1\), the probability of exactly the required payment in the constrained family and no other there is at least \(2u e^{-Hu}/(H-1)\). This follows by integrating over its time, with total rates bounded by \(H\) on either side. If the last payment shrinks the set being constrained, use only the new set after that instant. Other clocks are left free. The auxiliary holding times do not change the distribution of the order of payments.

For \(p\) complete cycles use \(7+pJ\) such intervals in some fixed positive time \(h\le1\). The probability of a qualifying word producing at least \(p(L+1)\) links is at least
\[
             \exp\{-Jp\log p-O_{h,L}(p+\log(p+1))\}                 \tag{1}
\]
for \(p\ge1\), with the bounded initial factor included. This lower price allows many more payments in the same global history. It does not assert that an infinite list of specified payments has positive probability.

## Find the words without steering

Use [the free supply of sixes](../../WHICH-SEPARATION-20261214-001/free/supply.md) and the [rank conversion](../../PRICE-THE-STOCK-20261215-001/speed/stock.md#finding-this-price-on-the-unrestricted-history). At each rank \(m\) in a fixed progression \(m_i=\lfloor q^i\rfloor\) for \(1<q<\sqrt b\), almost surely eventually at least \(c m\) independent even sixes are present. Their descendants develop independently in auxiliary time conditional on that cut. For fixed \(0<\eta<1\) take
\[
          p=\left\lfloor{(1-\eta)\log m\over J\log\log m}\right\rfloor,
       \qquad 0<h<\min\{1,\log(q)/4\}.
\]
The price (1) is at least \(m^{-1+\eta+o(1)}\). With the required supply the conditional probability of no such word is at most \(\exp[-m^{\eta/2}]\) eventually. Independently of the need to find these words, the probability of elapsed time below \(h\) through the next rank of the progression is \(O_{q,h}(1/m)\) by summing the independent holding-time variances at total sizes \(8+4j\). Add these two error bounds without conditioning one event on the other. They are summable on the progression. Each large interval \((n,\lfloor bn\rfloor]\) contains an entire such interval. The ratio of the two logarithmic scales tends to one.

The almost sure lower coefficient is therefore at least \((1-\eta)(L+1)/(4L+12)\). Intersect the countable conclusions for the fixed \(L\)'s, rational \(b>1\) and rational \(\eta>0\), and only **then** increase \(L\) and decrease \(\eta\). Together with the [upper estimate](upper.md), the ratio of the maximum to \(\log n/\log\log n\) tends to \(1/4\), including when the earlier loss shortcut is forbidden at every watched link. This is a statement about the fastest line over different beginnings. The [fixed beginning question](family.md) has a different answer for short waits.
