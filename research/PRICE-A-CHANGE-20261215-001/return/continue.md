# All direct effects in the released pair and the two fourth singles

[Question and fixed checks](../plan/exterior.md) · [Earlier account](../../TWO-RETURNS-20261215-001/pair/proof.md) · [Exterior clock](../../TWO-RETURNS-20261215-001/checks/clock.md) · [Sixteen](../switch/proof.md)

Start at one \(J\). Until a particular rival can no longer save a meeting, keep the entire physical prefix and every other draw. The resulting upper bound on the **mean number of distinct direct successors** in the following union is
\[
 \frac{261620781249}{400000000000}+\frac{2869}{8316}
       =\frac{830809604216671}{831600000000000}<0.99905 .
\]

* In the released pair's family, allow **every** direct successor of any kind through any delays after the six from \(J\) have paid.
* In the sixteen, include the fourth singles of either original six on which its five surviving originals have not already paid an internal double, with a saved meeting involving a released original as in the [private count proof](../switch/proof.md). In particular this includes all direct effects in the sixteen before a first double on either old five.

That mean is for the **first step from this kind**. The resulting payments can be of other kinds. Using the same number again at every new starting point would be unjustified. A [reachable intervening loss](../checks/causal-stock.md) can have arbitrarily many later children in conditional mean.

## Keep charging the exterior after its third private service

Use the [same exterior calculation](../../TWO-RETURNS-20261215-001/pair/pool.md) for each of ten possible spare names \(x\), with independent first-name clocks. One old five is \(L\), the other minus \(x\) and the original issue \(C\) form \(H\). Keep the labels on new issues until a cross. At time \(t\) since \(J\) require \(x\) still unspent, all \(C\) spent, and viability of odd redemption against the actual work in the sixteen. Both before and after the third private service on \(L\), spending \(x\) or crossing \(L,H\) ends that test. The complete part of \(x\) contains \(b\ge1\) names on \(L\), \(h\ge2\) on \(H\). Each other part is monochromatic with even size. Thus \(b\) is odd and \(h\) even. The killing rate is at least \(r=10/3\). As before, until failure remove that much killing rate and charge viability under the tilted rates; the changed total at rank \(j\) is the deterministic \(16+4j-r\). Multiply back by \(e^{-rt}\) for the actual time-slice price.

Before \(L\)'s third private service its successive \(b\)'s are 5, 9, 13. Keep the original upper account for the \(H\) summary. After that service, **continue**, allowing \(b=1\) anew at every step. This is an inequality, independent of which of the 78 third pairs can actually leave one flippable name. Do not give up on spending \(C\).

For the inequality, fix admissible \(h\), the tracked mixed groups, the loose issue members inside and outside, and the upper values for every next summary. Let \(v\) be the value of an unchanged summary at the next rank. Relative to the default of \(v\) at every nonkilling choice, the only terms depending on \(b\), before division by the new total rate, are
\[
                         \frac{D-2bhv}{b+h}.
\]
Here \(D\) is the sum of the changes from \(v\) over ordered \(H,H\) choices in that part. Subsequent private work on \(L\) keeps the same stage in the accounting. The expected credit for loose issue members outside that part uses the same possible rates as before. Nonnegativity gives \(D\ge-h(h-1)v\). Differentiating the fraction leaves numerator \(-D-2h^2v\le0\). Replacing \(b\) by one can only enlarge the admissible range for \(h\) and the outside allowances. Detached names never become input to an earlier private part again. For fixed counts of the marked loose members the calculation after multiplication by \(b+h\) is affine in \(h\), so the two endpoint checks still suffice.

[Exact enumeration](continue.py) uses the earlier integer recursion with positive credits rounded up in units of \(10^{-10}\), now with the continuing fourth state above. The old summary retains up to two other mixed groups, keeping a mixed remainder of \(C\) separately; after it drops, the remaining \(C\) names are still charged. The clocks at fixed time are a mixture of fixed ranks independent of the transition draws. The early and late bounds below cover every rank.

| Call after `python3 -B continue.py` | Largest earlier value | Tail charge | Seconds | KiB |
| --- | ---: | ---: | ---: | ---: |
| 12 | 0.0217538592 | 0.1181292944 | 0.06 | 10496 |
| [64](continue.txt) | 0.0374856951 | 0.0739431191 | 3.24 | 14320 |
| [192](longer.txt) | 0.0466442880 | 0.0682131523 | 32.81 | 24588 |
| [384 192](later.txt) | use previous row through 191 | 0.0678125405 | 0.72 | 35708 |

The first three calls grant survival alone at the cutoff. For the last, stop at the first live rank **at or beyond 192** where \(C\) has all paid, or grant every live state at 384. This dominates every qualifying time slice at or beyond 192, by the first applicable stopping rank. The runs were capped at 1 GiB and 120 s each. [Independent category check](../checks/pool.md).

## Apply the existing three price inequalities

Keep all targets in the pair after its redemption, using the [all-kind price inequalities](../../TWO-RETURNS-20261215-001/pair/discount.md) at \(r=10/3\). Smaller simultaneous upper prices \(T=2.572,G=2.255,U=5.264\) satisfy them. Here \(T\) is for the even six tested against odd, \(G\) for each input of a general problem and \(U\) for the two-factor calculation. The [rational check](bill.py) gives \(207431/92000\le G\), \(21053/4000\le U\), and \(1474725104380863/573469187200000\le T\), respectively. It includes \(U/G\le5/2\) and the reserve inequalities. The induction remains over finite remaining horizons before taking a limit.

The independent redemption time has rate two, so its discount contributes \(2/(2+r)=3/8\). Every saved meeting in those descendants needs odd redemption and the exterior condition at its actual time. The charge through the pair is therefore at most \(10(0.0678125405)(3/8)(2.572)\) as asserted. The added price for the sixteen uses the accurate first service there, including every competitor. Overlapping explanations may be charged more than once in upper bounds only.
