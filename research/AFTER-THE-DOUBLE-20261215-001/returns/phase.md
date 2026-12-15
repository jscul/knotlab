# Waiting for either contributing sum to be fixed

[Prices and event](discount.md) · [Exact check](bill.py) · [Earlier phase argument](../../PRICE-THE-SIX-20261215-001/factors/proof.md) · [Why the first fixing payment cannot score](../audits/pair.md)

This is the rate-two \(U\) bound. The two possible ways a phase can end compete for the same time. Using a separate maximum for each of them would be too expensive. Work in the complete standalone section as in the earlier argument. Take
\[
                    T=0.36,\quad G=0.48,\quad U=0.43 .
\]
Write \(H\) for the latest fresh mixed six and \(B\) for the remaining predicate. They share only a total. Until either sum fixes, \(h,b\) are the numbers in the respective factors able to change individually in their raw tests with no total imposed. They are even and all lie in one actual part. Detached parts factor out at either sum and can be ignored. A private payment increases its side's active size by at most four. A cross begins a new phase. If a side has only two active names they are free in the raw predicate, neither side can make a distinguished test until one of those two pays, and that payment starts a fresh phase. Charge at most \(2U/3\) in that case. A factor fixed on entrance gives at most \(T\) if only \(H\) remains.

For \(h,b\ge4\) the rates of the three kinds of payments, multiplied by the size of the acting part minus one, are
\[
          A=h(h-1),\quad B_0=b(b-1),\quad D=2hb .
\]
The expiration rate in these units is at least \(e=2(h+b-1)\). Use this lower value throughout. The first fixing payment cannot be the scored target. If \(B\) fixes first, only the subsequent tests within \(H\) can score on this account. As in the earlier phase proof they require even \(H\) on the actual histories, since every private list viable on even also works on odd. If \(H\) fixes first, all later tests on this account are in \(B\). Its remaining \(b\) active names then have allowance \(bG\) at the cut. These rules apply also when the actual part previously had several additional possible explanations.

## Pay for the six on reaching its third service

Before its first three private services, \(H\) has respectively 6, 10 and 14 active names with all private pairs available. Its raw predicate admits every single-letter flip somewhere. The section at even entrance has a complete menu and the first two services lose no meeting. Before the third, this holds in all three second-service cases. The [physical classification](../../PRICE-THE-SIX-20261215-001/factors/proof.md#the-six-fixes-first) verifies these properties. Hence until that third draw the sequence of the two service kinds and the other factor's evolution do not reveal the private pairs inside \(H\). One can first draw the payment categories and the \(B\) choices, postponing the uniform private pairs inside \(H\) until they are needed. This is an averaging argument in the standalone process. It would fail if the observer could choose a different path after seeing the identities. If the remaining horizon is short, unused payments can be included for an upper bound.

After \(i=0,1,2\) private services a \(B\) fixation may therefore charge \(H\)'s future at the **averaged** price
\[
                 T,\quad 4T/3,\quad 8T/5
\]
respectively. In the standalone \(T\) calculation the waits for those services beat expiration with probabilities \(1,3/4,5/8\). At the third private service pay in advance for the part of the future that would run in \(H\) if \(B\) subsequently fixes before any cross. Its price averaged over the first three choices is at most
\[
                    W=(64/35)T-24/455 .
\]
Indeed the standalone mixed even six reaches service three before expiration with probability \(35/64\), and the service **itself** already costs \(24/455\) conditional on reaching it. It cannot be an immediate target with both sums still variable. The shorter-horizon price includes that standalone service if three have occurred. Use the already established \(T\) at the current finite horizon when needed. Work in \(H\) after its third service, up to a later fixation of \(B\), is still charged from this earlier date. For each internal prefix capable of such a later effect the even-only section is present at an exterior. Its internal rates are no larger than in the standalone calculation and an outside touch ends this attempt. The [standalone prefix bound](../../PRICE-THE-SIX-20261215-001/price/general.md#why-charging-at-its-creation-is-valid) therefore applies.

After this advance charge the only additional bill in this phase is a restart or delivery of \(B\) when \(H\) fixes first. Conditional on three private services, the fourth private service cannot fix \(H\) if all eighteen in the even section still meet. The probability of an incomplete menu is \(136/455\). The \(128/455\) from lost old meetings alone misses the \(8/455\) draws where the three old survivors of the mixed second payment give an independently even issue. This is a division with no old meeting lost. In the other cases without old losses both sums of the latest issue occur. Both the issue and the remaining old roster have all their internal meetings, so two separate parts would incorrectly fix the issue sum. [Opening cases](../finite/check.md) · [Independent calculation](../audits/pair.md)

## A numerical bound with the whole tail included

For this remaining bill an analytic bound at all sizes is
\[
                  L_0(h,b)= U+G\min(h/2,b).
\]
A cross can cost \(U\). For the first of the two component bounds an internal \(H\) payment can add \(2G\) or cost \(bG\) in all. Both are affordable by \(2A\le(D+e)h/2\) and \(Ab\le Dh/2\) for the respective cases. An internal \(B\) payment adds nothing. For the other bound only a \(B\) service can require more, and \(4B_0\le(D+e)b\). This price works for every number of later services and phases by induction with the restart allowance \(U\), including the case of small sides handled above.

For an already proved nondecreasing upper bound \(L\) an improved upper at the next service is
\[
     \frac{A\max\{bG,L(h+4,b)\}+B_0 L(h,b+4)+DU}{A+B_0+D+e}.
\]
Increase it to at least \(U\) and to the maximum for all smaller even arguments in the checked rectangle. Take its minimum with the preceding upper. Thus the result stays nondecreasing and valid. In `post_reserves` do this sixteen times. For a boundary step retain all the successors needed in the previous rectangle. At any uncomputed argument use the original analytic bound. For the last rectangle this gives the entries through \(h=22,\ b=92\).

Let \(S_b,F_b\) bound the residual charge just after the third private service, with \(h\le18\), according as an immediate fixation by the next private \(H\) service is impossible or allowed. Initially take the last \(L(18,b)\) above in both cases. Improve it by the same formula, maximizing over \(4\le h\le18\), using the corresponding previous \(S\) or \(F\) value at \(b+4\) only in the \(B_0\) term, and omitting \(bG\) from the maximum in the \(S\) case. For an internal \(H\) use the earlier bound \(L(h+4,b)\). While only \(B\) acts, \(H\)'s conditional ability to fix is unchanged. Apply thirty such improvements through \(b=88\), with the same increasing majorant, minimum and fallback at larger values. This evaluates upper inequalities, with each new quotient rounded upward in billionths. It never assigns zero to an unexamined state.

Finally before the third private service take constant reserves
\[
 K_0=U,\qquad K_1=(8/5)U,\qquad
 K_2=K_1+\{80(K_1-U)+26K_1\}/90 .
\]
Each covers the corresponding \(B\)-first fixation cost above. Internal \(B\) work leaves the same reserve or fixes. At \(h=6,10\) the required inequalities for \(i=0,1\) are
\[
               A(K_{i+1}-K_i)\le D(K_i-U)+eK_i .
\]
Both hold already at \(b=4\). At \(h=14\) use instead
\[
 \frac{182[W+(319S_b+136F_b)/455]+28bU}
      {182+28b+2(13+b)}
                    \le K_2 .
\]
Averaging over third outcomes here is valid before seeing that service. No independence between the future charges within \(H\) and the delivery of \(B\) is required. In the [exact check](bill.py) the greatest left side through 88 is \(534995506219/485000000000\) at \(b=6\), below \(6278/5625\). Above 88 substitute \(U+9G\) for both bounds, check 90, and use the limiting ratio \(28U/30\) since this fraction is affine over affine. This proves the fresh phase allowance at every finite horizon and hence for the entire count.
