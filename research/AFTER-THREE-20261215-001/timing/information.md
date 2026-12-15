# What repeating the identical-start, five-payment test can retain

The [fully pooled common-start comparison](all.md) has a nonzero timing effect. Even unlimited repetitions at each possible initial stock size have a finite information ceiling when the later observer sees just the anonymous terminal states or their future. This conclusion is specific to the following physical experiment and its conditional distribution under the original drawing.

Begin with \(m\ge4\) whole physical sixes in each part instead of four. The five-service test and all same-payer controls are unchanged. Its terminal types have the same one triple and one four versus none, also the same number of fives (one versus three) as before, and extra sixes. Main size is \(v=6m+18\), increasing to \(6m+32\) under the common spending of the primary's six. Let \(p_m\) be the probability that the four-rich side's primary was earlier, given one completed stock of each type and the specified class on both. The two final fourth-use sites have the same full price and every possible partner in each is admitted. Define \(\rho_m=2p_m-1\).

## Why the bias decays

Each named tape count is a polynomial \(\sum_{j=2}^5 c_j \binom mj\). Seven of its ten paid slots belong to the two groups \(A,B\), leaving only three slots for all other groups combined. Hence at most five of the original \(m\) groups are used. Once the set of \(j\) used old groups is chosen, the multiplicities of all possible paths and relative fresh roles do not depend on the unused old groups. Members of an old group are still individually available. This is an integer statement before inserting any probabilities. Thus the coefficients are obtained *exactly* by computing the integer recurrence for \(j=2,3,4,5\) available old groups and subtracting smaller subsets. Those small evaluations serve only to count the individual slots. The physical controls used here have spare groups. Supersets with six and seven supplied groups verify the interpolation one and two steps beyond the algebraic bound. [Reproduction](orders.py)

| All five preparatory draws, physical class of the main result | \(c_2\) | \(c_3\) | \(c_4\) | \(c_5\) |
|---|---:|---:|---:|---:|
| \(U\), fourth | 466560000 | 2332800000 | 2239488000 | 0 |
| \(U\), fifth | 940896000 | 7208352000 | 8957952000 | 0 |
| \(V\), fourth | 335923200 | 3359232000 | 7838208000 | 5038848000 |
| \(V\), fifth | 223948800 | 5542732800 | 21835008000 | 20155392000 |

For an issue required intact at five, replace the two fourth-rank rows by \((342144000,2052864000,2239488000,0)\) and \((130636800,2127513600,6494515200,5038848000)\). The other rows remain unchanged. Each rank-four list has \((6m+15)/(6m+13)\) times the probability of a rank-five list, owing to the earlier separation before its final family draw. The probability that the true parent is fourth within its local history tends to \(1/5\) on **both** sides. Their difference is \(O(1/m)\). The common probability multiplier has the same first-order effect on both. For a row pair of degree \(d\) write \(u,v\) for the two top coefficients and \(u',v'\) for their coefficients at degree \(d-1\). Its unweighted fourth-rank share has coefficient \(d(u'v-uv')/(u+v)^2\) at \(1/m\). Combined with the [shuffle formula](proof.md#where-the-age-enters), the correlation is
\[
 \rho_m=-{407\over3240m}+O(m^{-2}),\qquad
 \rho_m^{\rm spent}=-{8183\over251940m}+O(m^{-2}).
\]
The respective exact shuffling probabilities for local ranks four versus five are \(h_5(4,5)=7/9\) and \(h_{10}(4,5)=5669/8398\). Both full ensembles retain the singly paid earlier and later roles in every finite group of experiments.

## All repetitions of this test

Consider any finite number \(M_m\) of separately prepared qualifying pairs for each \(m\). In the product experiment condition on exactly one \(U\) and one \(V\) per pair, the specified physical parent in each, and one free qualifying fourth use in each pair. Permit all relative orders of the local words and all individual fates in their observed classes. This distribution is realized by pricing those finite events in distinct families of the seed process. Internal pair choices and their relative two-family shuffles factor, conditional on the allocation of ranks to each *pair of families*. A report giving the separate order of ranks of the two hosts within a pair would change the ensemble. The observer may know the bank sizes, all common preparations, the count in every size class and its age bins. Index trials in a fixed past order independent of the hidden within-pair shuffles and final payer choices. The observer has no correspondence from a past pair to a later physical part. Exterior histories in this experiment are common or independent of its outcomes.

For a given \(m\), encode which site the final payment served by \(X_i\in\{-1,1\}\), and whether the selected parent was early by \(A_i\in\{-1,1\}\), with the sign conventions chosen so \(\mathbb E A_iX_i=\rho_m\). Each sign is fair. Across the \(M=M_m\) pairs these two-sign channels are independent. Given \(X_1,\ldots,X_M\), the anonymous terminal relation and any subsequent anonymous draws depend on the signs only through the count of \(+1\) among the \(X_i\). In fact the earlier chronology has then disappeared from the unmarked state. The remaining partner choices are exchangeable within each site type, including the choices on the untouched side. A permutation of trials preserves the whole unmarked relation. The conditional distribution of the count of \(X_i\) given the full age list similarly uses the count of \(A_i\) only. Granting the observer the whole count of \(X_i\) in each size class can therefore upper-bound its information about even the **ordered** age lists, without requiring a proof that the free future discovers those counts.

For completeness define \(P_j(A)=\binom Mj^{-1/2}\sum_{|T|=j}\prod_{i\in T}A_i\), including \(P_0=1\). These \(M+1\) symmetric functions are orthonormal under independent fair signs. They form a basis for functions of the total count since that count has \(M+1\) possibilities. Independence across distinct trials gives \(\mathbb E[P_j(A)P_l(X)]={\bf1}_{j=l}\rho_m^j\). In the product of the two count distributions the joint likelihood ratio consequently has coefficients 1 and \(\rho_m^j\) on these diagonal products, zero elsewhere. Its mean square is \(1+\sum_{j=1}^M\rho_m^{2j}\). Jensen applied to the logarithm under the joint distribution bounds the mutual information of the two counts by the log of this mean square. Therefore any such collection has, in bits,
\[
 I(\text{age lists};\text{anonymous terminal state and its entire future})
 \ \le\ \sum_{m\ge4}-\log_2(1-\rho_m^2)<\infty.
\]
Both local primary ranks have strictly positive probability at each \(m\) (embed the four-group paths), so there is no singular small-size term. The tail converges by the calculated \(1/m\) order. With one pair at each size, the whole terminal relation in this controlled ensemble identifies the serviced side from the unserved size-\(v\) part. It gives \(1-h_2((1+\rho_m)/2)=\Theta(m^{-2})\) bits for a sufficiently large individual \(m\). This also explains why ever more copies at a fixed size cannot turn the weak common-start age bias into unbounded information by anonymous pooling.

The ceiling prices exactly the five-service physical mechanism, with or without the stated later spending. It applies to the signs indicating the earlier or later of the two parents. Absolute rank records, access to the earlier-to-later matching, freely variable numbers of preparatory rows and different causal mechanisms are outside it. The [unequal-ready comparison](stock.md) shows why a conditioning on other preparations can remove this ceiling. Neither the finite response nor the capacity calculation decides survival of any fixed loss.

## Numerical ceilings with rational certificates

The full series is below **0.014 bits** without compulsory issue spending and **0.00083 bits** after the stated retirement. Write \(a,b,c,d\) for the four count polynomials in table order and \(u=6m+15,w=6m+13\). Write \(2h_L(4,5)-1=l/k\) with positive integers. Then \(-\rho_m=T/G\), where
\[
 T=luw(cb-ad),\qquad G=k(ua+wb)(uc+wd).
\]
Let \(z=4\) or 16 for the respective versions. As polynomials in \(m\), \(T\) has degree at most ten (the two leading products cancel), and \(G-zmT\) has degree at most eleven. Their successive forward differences at \(m=4\) are positive through degrees ten and eleven respectively, and vanish above those degrees, as checked by [the integer recurrence](orders.py). These differences are the coefficients in the basis \(\binom{m-4}{j}\). Therefore \(0<T/G<1/(zm)\) at every integer \(m\ge4\). The same script checks by exact fractions
\[
 {3\over 2(1-1/(4z)^2)}\left[\sum_{m=4}^{63}(T/G)^2+{1\over63 z^2}\right]
 < \begin{cases}14/1000,&z=4,\\83/100000,&z=16.\end{cases}
\]
This bounds the series because \(\sum_{m=64}^\infty m^{-2}\le1/63\), and \(-\log_2(1-x)\le 3x/[2(1-x)]\) since \(\log 2=\int_1^2 dt/t\ge2/3\). The complete polynomial, odds and ceiling check took 0.06 s at 12,820 KiB under the 2 GiB cap.

The [independent coefficient calculation](../controls/coefficients.json) and [audit](../controls/check.md) corroborate the two ceilings and their scope.
