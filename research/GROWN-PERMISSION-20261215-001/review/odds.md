# Independent free-draw calculation

I derived the successor menus from the [previously proved missing predicates](../../COUNT-DEPENDENCE-20261215-001/balance/proof.md) and the [frozen event](../design.md) before reading the new primary price calculation. In a factor of fixed total parity, a pair is eligible precisely when both input fillings of one parity can be missing on the same exterior. If the new six \(U\) is mixed, the required two input fillings are opposite for even \(p(U)\), equal for odd \(p(U)\). The successor has the opposite total parity. Factors untouched by this payment retain their original missing predicates. Their fixed parities prohibit all cross-factor pairs.

## Next menus

Write \(M\) for both letters occurring, and addition of parities modulo two. For a part specified by one total parity and separately required mixed groups, paying in two different groups requires both remainders mixed. Paying twice in one group with remainder \(X'\) gives \(M(X')\lor p(U)=0\). The new group \(U\) must be mixed throughout. If a surviving group is required to be mixed at size two, it splits off as a fixed-parity pair. When the within-group remainder has length one, the condition forces \(p(U)=0\) and releases the new six as a separate factor.

These tests give the low template's entire next menu. Its groups have sizes 3, 5 and 6. The three payments within the group of three separate the fresh six from 12 old names. Its 33 payments crossing that group separate a mixed old pair from the 16 containing the fresh six. The remaining 55 have a single complete 18-name menu. In the common remainder parts the groups originally have sizes 6,6,6,6 or 4,6,6,6. A cross leaves sizes at least three. Paying twice in one group leaves at least two with the conditional mixedness just derived. Every such payment gives a complete 28-name or 26-name successor menu, respectively.

For the other two templates let \(X,Y,C\) have sizes \((2,6,6)\) in the middle template or \((4,4,6)\) in the high one. In both cases the old total parity is even, \(Y,C\) must be mixed, and \(M(X)\lor p(C)=0\). The following writes only the restrictions in addition to the new odd total parity and \(M(U)\). Letters in a row refer to the surviving names of that group.

| Paid groups | Other successor restrictions |
| --- | --- |
| XX | \(M(Y),M(C),\ [M(X)\lor p(C)=0\lor p(U)=0]\) |
| XY | \(M(Y),M(C),\ [M(X)\lor p(C)=0]\) |
| XC | \(M(Y),M(C),\ [M(X)\lor p(Y)=0]\) |
| YY | \(M(C),\ [M(X)\lor p(C)=0],\ [M(Y)\lor p(U)=0]\) |
| YC | \(M(X), M(Y),M(C)\) |
| CC | \(M(Y),\ [M(X)\lor p(Y)=0],\ [M(C)\lor p(U)=0]\) |

For XC the filling that makes old \(C\) odd has the consumed \(X\) bit equal to \(p(U)+p(C)\). If surviving \(X\) is constant with value \(x\), its odd size implies \(p(X)=x\). To keep old \(X\) mixed we need \(p(U)+p(C)=1+x\). The new total parity makes this precisely \(p(Y)=0\). For CC, old \(C\)'s parity is \(p(C)+1+p(U)=p(X)+p(Y)\). A constant surviving \(X\) has even size in this row and hence zero parity. The other rows follow by deciding which of the two old input fillings would make a group constant.

In the middle template XY and XC each have 12 choices. Surviving \(X\) is a singleton, forcing an even mixed old six to split off. The fresh names lie in the other 12. The 36 YC choices instead split off an old mixed pair. The 31 within-group choices leave one complete 18-name menu. In the high template all 91 choices leave one complete 18-name menu.

Here is a direct support check for those assertions. In any mixed block of at least three names, one marked flip can maintain mixedness by keeping two unmarked names opposite. Two marked flips in a block can be taken on opposite letters. Either prescribed initial parity is possible in such a block. This supplies witnesses for every pair in the stated complete parts, including the case of a free singleton with two large mixed groups to supply parity. If there is one conditionally mixed block of size two, keep it mixed except for a test reversing just one of its names. Start that test with the two equal and with its controller even, and let the reversal make the two mixed. Every other conditional block can stay mixed. A further large block can set the required total parity. In the middle XX case \(X\) is empty and the condition requires even \(C\) or even \(U\). For a reversal between these two groups start them with opposite parities and set \(Y\) even. For every other reversal one controller's parity can stay even. This leaves every pair supported. Each split displayed above is an actual product of fixed-parity predicates, so every pair that crosses it fails. No name is isolated in these menus.

## Weighting

Conditional on hitting one part of size \(s\) in the opening, each of its \(\binom{s}{2}\) pairs is equally likely. The probability of hitting it is \(s/4984\). In its successor all 4,988 names are eligible and the fresh six have a common degree \(d\). Choosing a fresh name first and a different fresh name second gives the full reuse probability \(30/(4988d)\). This includes both possible draw orders. The degrees after the first payment and their named multiplicities are as follows.

| Opening part | Successor sizes, with fresh part first | Degree \(d\) | First pairs |
| --- | --- | ---: | ---: |
| Low | (6,12), (16,2), (18) | 5, 15, 17 | 3, 33, 55 |
| Middle | (12,6), (16,2), (18) | 11, 15, 17 | 24, 36, 31 |
| High | 18 | 17 | 91 |
| Common 24 | 28 | 27 | 276 |
| Common 22 | 26 | 25 | 231 |

Define \(m_L=(3/5+33/15+55/17)/91\), \(m_M=(24/11+36/15+31/17)/91\), and \(m_H=1/17\). In the whole opening with template multiplicities \(n_L,n_M,n_H\), the exact event price is

\[
\frac{30}{4984\cdot4988}\left[14(n_Lm_L+n_Mm_M+n_Hm_H)+\frac{24}{27}+\frac{137\cdot22}{25}\right].
\]

All eligible names have a partner at both draws. The probability of an early stop is zero. Each next-menu part is complete, so each individual name also has second-draw marginal probability \(1/4988\) because each of its \(d\) partners can select it with probability \(1/(4988d)\). The probability of exactly one fresh payer is consequently \(12/4988\) minus twice the reuse probability. Together these give the remaining probability for two old payers and all three sum to one.

## Prices and challenges

**PASS.** The registered two-payment distributions, conditional only on their respective openings, are

| Number of fresh payers at the second payment | 139 middle | 27 low and 112 high |
| ---: | ---: | ---: |
| 0 | 8077042021/8093990190 | 354469901/355222140 |
| 1 | 7212014/4046995095 | 9423461/5150721030 |
| 2 | 2524141/8093990190 | 2968009/10301442060 |

The reuse difference, middle minus mixture, is \(179325/7554390844\). Its sign survives both controls below. The registered draw can be coupled to select precisely corresponding first payers using the given correspondence between the identical current menus. The difference therefore comes from how the new names can compete after that first choice. A continuation retaining one complete grown part after every payment would give all three templates \(d=17\) and would erase the difference, since both openings have 139 templates.

* For uniformly sampled unordered pairs at both meetings, every first pair has price \(1/44572\). After a payment in the part of size \(s\), replace \(\binom{s}{2}\) by the sum of the pair counts of its successor parts in the table. The new denominator is the total number of legal pairs, and the second-event numerator is always 15. The resulting probabilities are \(657427583049637510735/1956853514614451748045674\) and \(328653224047126624850/978426757307225874022837\), with difference \(242827335/3922711841778994\). The sign survives the change of weighting, while the magnitude changes substantially.
* Removing the 3,038 common names leaves 1,946 initial and 1,950 second-draw competitors. Applying the original name-first rule to these reduced systems yields \(5989/5530525\) and \(64811/69885725\), with difference \(4782/30749719\). Merely omitting the common terms while keeping the real population denominators instead subtracts \(13663/93225720\) from each absolute price and conceals that omission in their difference.

As a separate numerical check I enumerated all survivor weight tuples for each first-pair type. For every fresh weight \(y\), I tried all four hidden settings against the original odd-or-constant rule and the old explicit predicate. A tuple is missing if every setting permitted by the fresh rule is missing on the old side. I then tested support for each pair of surviving groups, including opposite letters in a single group, and checked that every individual partner set is exactly its reported complete part minus itself. One within-group trial in the 24-name part took 0.005 seconds. The 38 group cases and the rational price sums took 0.10 seconds including startup, with 11,696 KiB peak under a 256 MiB cap. Every successor size and price agreed with the hand calculation. After that check I compared against the [primary calculation](../odds.md) and [separate pricing receipt](../pricing/check.json). They agree. This checked difference meets the specified stopping rule at two payments.
