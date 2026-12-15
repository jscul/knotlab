# Every charged preparation must have a working alternative

At the [three-service limit](../plan/main.md), retain the whole law from a fixed loss \(h\) on \(s_0\) names. Each further loss is reached by some already reached loss replacing its own actual payment by one legal alternative with the remaining physical services fixed. This may include several alternatives of several earlier losses. It still gives one admission. The part sizes at loss and at target can be different. No lower bound on target size is imposed in the price below.

## Who can still earn the charge?

Use the [reduced list only for the rank count](../../PRICE-THE-PARTS-20261215-001/arrivals/credit.md). On each finite prefix keep all reached losses and their actual physical ancestry within the family back to the start. Write \(A\) for reached losses besides \(h\) with a successful incoming comparison saving a meeting on a newly released clean pair. These are the last two names of an issue new since and including \(h\) after four singles before any double. Other reached losses after \(h\) count in \(B\). Let \(D\) count retained internal first doubles with 4, 5 or 6 names of a new issue still present before the double and used only singly so far. With \(L\) the sum of the [extra divisions](../../PRICE-THE-PARTS-20261215-001/arrivals/surplus.md), we have
\[
               B+L\le s_0/2-1+D .
\]

For each such double \(d\) on the reduced list, take the **first reached loss** \(f\) in the descendants of its acting part strictly after it. It exists by retention because \(d\) cannot lose an old meeting. Choose a working incoming source \(i\) of \(f\). It must precede \(d\). Indeed it cannot be \(d\), it cannot be later inside by first occurrence, and it cannot be later outside because no payment in an independent part can change the target there. A source outside cannot alter either the test on those names or the actual inputs in their already separate family. Therefore the entire interval from \(i\) through \(f\) contains \(d\) and costs at most three family services after \(i\). There is an actual single-change comparison **from this very source** at \(f\).

To price such a double, in the complete family of each reached source admit every first double on one of its next two turns having any later direct qualifying target of that source in the double's descendants by turn three. This overcount uses only actual services through the current cut. In particular it permits several doubles leading to the same target. Even if success depends on later alternative scopes, it suffices to retain all legal changes inside the part where the source acted. A change there leaves that part's whole family membership, including every slot issued at the source, unchanged as a set after replacing the two paid names with the two survivors of the alternative. Work outside this family is disjoint on both routes. This test of a *direct* cause is a local test on its whole family tape. A rival taking a later needed name cannot work. The selection of where to charge a retained double need not be known in advance. Every charged double has earned its prospective credit by the cut on which it counts. Each physical payment can instead be charged to just one eligible source when the applicable test is known, but the overcount suffices.

For \(A\) credit every prospective completion to the parents that paid one of the earlier singles, at most one candidate at an \(A\) source and two otherwise by the [fourth-single test](../../AFTER-RESET-20261214-001/fourth/proof.md). These upper prices can also require the restoration itself. In either case use the prospective [conditional accounts](../../PRICE-THE-PARTS-20261215-001/arrivals/credit.md#pricing-only-successes-without-steering-the-draw) of the full family tape. One positive price exceeding a source's own weight is a failure of that estimate. It does not show that even one further source of the same kind will be reached.

## Uniform bill even at a large split into small parts

Write \(s\) for the source's acting size and \(M_j=s+4j\) for its family before the \(j\)-th subsequent service. Condition on the part of size \(c\) served at \(j=1,2\). The chance of any first double in a qualifying group is at most \(\min(1,5/(c-1))\). On this event, for there to be **any** service in those descendants in time, the first such service must occur at one of \(j+1,\ldots,3\). Until it does, the family in question has precisely \(c+4\) names. Later rivals need their own actual success but
\[
 \Pr(\text{charge at }j\mid\text{past, part})
 \le\min(1,5/(c-1))(c+4)\sum_{\ell=j+1}^3 M_\ell^{-1}
 \le 10\sum_{\ell=j+1}^3 M_\ell^{-1}.
\]
Consequently the mean number of double charges is at most \(10/(s+8)+20/(s+12)\), also at most \(20/(s+8)+10/(s+12)\). For each candidate the three single-use chances sum to at most \(a(s)=\sum_{j=1}^3 6/M_j\). Give \(A\) weight one and \(B\) weight \(4/3\), dropping extra division credits. At \(s\ge50\) each price divided by its own weight is bounded by the larger of
\[
 a(50)+\tfrac43 [10/58+20/62],\qquad
 \tfrac32 a(50)+10/58+20/62 ,
\]
both below \(0.98\). This bound counts later targets of **all** sizes, including unused small parts. The uniform tail leaves a finite set of smaller **source** sizes for this particular account. There is no independent mean-offspring interpretation of the individual prices. They pay a common rank debt.

## General service limit

With \(R\) family services through the target in place of three, the same argument bounds the expected double credits by
\[
       10\sum_{\ell=2}^R\frac{\ell-1}{s+4\ell}
       \le \frac{5R(R-1)}{s+4}
\]
and the single-candidate allowance by \(6R/(s+4)\). No bound on the number of daughters and no independence of the clocks is used. With equal prices one thus gets strict slack at \(s+4>5R^2+7R\) even **without** restricting the target size. Allowing enough time for every descendant to be served destroys this estimate. Existing [target thresholds](../../COUNT-DOUBLES-20261215-001/payments/proof.md) can be much smaller because a small child can then be left out altogether.
