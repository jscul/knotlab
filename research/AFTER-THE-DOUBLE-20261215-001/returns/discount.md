# Price only the fourteen that can repeat

[Question](../plan/main.md) · [Two new ways to reach it](../finite/check.md) · [Integer and rational check](bill.py) · [Independent cuts and service-three check](../audits/pair.md)

Count a payment only if its **whole acting part** is the fourteen \(J\), it pays between the two intact sixes and it loses a center-to-issue meeting of surviving names saved by the matched change. Each instance counts once. We need only targets where the two sixes are intact distinct physical issues. In the sixteen this follows from [the physical classification](../../TWO-RETURNS-20261215-001/main/entrance.md) and full spending of \(C\). In the released pair after redemption the initial six must itself pay to continue, so neither terminal six can predate that service. Every subsequent price retains the two intact issues as a condition on which payments can count. Where we cut the history after one of them has appeared, retain the physical grouping as an annotation for this upper bound. At any such cut these older intact groups are disjoint. No annotation governs the drawing.

Give each eligible name rate one, then draw its legal partner uniformly. Stop the count at an independent expiration of rate \(r\), equivalently weight each payment at elapsed time \(t\) by \(e^{-rt}\). These are upper prices for the complete remaining future under the three [earlier comparisons](../../PRICE-THE-SIX-20261215-001/context.md), restricted to these targets.

| \(r\) | \(T\), one mixed even six against odd | \(G\), per input at a general cut | \(U\), a mixed six and a remaining predicate sharing only a sum |
| --- | ---: | ---: | ---: |
| \(2\) | 0.360 | 0.480 | 0.430 |
| \(10/3\) | 0.200 | 0.480 | 0.430 |

All prices pay for preparations already made by the time an input sum first becomes forced. Prices of possible tests using the same cohort can overlap. A count of actual payments never has to count those overlaps. Use the [finite horizon induction](../../TWO-RETURNS-20261215-001/pair/discount.md). At a fixed horizon first establish \(G\) from \(T,U\) at shorter horizons. Then establish \(T\) using the shorter charges at the creation of each two- or four-input piece, and \(U\) using the new \(T,G\) and shorter phases. Finally increase the horizon. The bills below are uniform in that horizon.

## Why the target persists under a change of account

The [general cut argument](../../PRICE-THE-SIX-20261215-001/price/general.md) puts a nonexceptional distinguishing payment and the saved meeting in one input piece forced to original sum one. There the whole eligible section of that piece factors out, since every good word at that sum gives the same test of the old inputs. Recovering this exact section at the earlier merger, and charging all its possible private continuations at issuance, includes the whole actual pretarget part on each success. No member of that part can lie in an independent factor outside. In the two-factor argument, once one factor fixes its sum, it too separates. All subsequent tests it permits are identical for the two sums of the combined part, or the proposed change cannot make the shared history. Detached fixed factors earlier in the price affect neither side. This is precisely the [factor substitution](../../PRICE-THE-SIX-20261215-001/factors/proof.md#which-payments-need-a-charge).

Thus in any continuation charged to a smaller roster the entire target fourteen, when actually scored, belongs to that roster and its subsequent issues. An intact older issue at the target must already have belonged to that roster in full. If a physical issue had a member elsewhere it cannot be used as one of the two intact groups in this charge. One may equivalently work throughout with arbitrary disjoint designated sixes at the start of a general charge, and the actual intact issues created later. This avoids assigning a new physical ancestry to any standalone representation used only for the price.

## A general cut

Start with \(v\) names. As in the general cut proof, remove the entrance restrictions, retain all subsequent reverse tests and stop at the first crossing with the outside. Use \(p=2/(2+r)\). Write \(L\) for the number of original names spent, \(D\) for original-original payments and \(D_0\) for those whose issue is untouched when the count stops. If the roster includes a smaller protected section, use the standalone section for its charges. We have
\[
 E L\le pv,\qquad D\le L/2,\qquad E D_0\ge [r/(12+r)] E D.
\]
Indeed one name is spent at rate two and each untouched six has total touch rate at most twelve. Early termination can only increase the chance that an issue awarded at birth remains untouched.

Pay first for the rate-two case. There are at most \(L/2-D_0\) larger even mergers by the [nested merger count](../../PRICE-THE-SIX-20261215-001/price/general.md#counting-nested-mergers). Charge \(T\) at every original double and \(U\) at each larger even merger for subsequent scores that leave the number of variable pieces unchanged.

For decreases of the variable count, split off targets using an older intact six from the cut. Each of at most \(v/6\) such sixes gets at most one chance. At any instant when it could win, of the 63 pairs touching it in the fourteen at most 36 can win. Against expiration and the first touch the rate ratio is at most
\[
                   (72/13)/(126/13+2)=9/19 .
\]
Elsewhere the numerator is zero. Integrating the two competing hazards up to the first touch or expiration gives the bound even through outside work. This contributes at most \(3v/38\).

For all other targets each whole paying six belongs to a single piece with at least two original inputs. A first internal restriction to zero cannot score. Indeed a watched meeting must touch that same piece, since it uses a surviving member of a paying issue. A joint test crossing out of that piece would require its raw sum to vary after it had fixed. A viable internal joint test with the same sole sum zero can still use the actual exterior. Thus any remaining scored decrease joins two nonsingleton pieces. There are at most \(D-D_0\le L/2-D_0\) such mergers. Each internal merger of two nonsingletons consumes one of the units created when two singletons first merge, and each untouched original double still holds its unit. This charges the actual payment as well as a possible later piece at that same merger. It suffices that
\[
          3/38+\tfrac14\max\{1+U,T+(6/7)(1+U)\}\le G .
\]

## From one mixed even six

A rescued payment that decreases the number of variable pieces occurs **only at service three**, by the [whole-part check](../audits/pair.md). In brief the payment must merge two pieces with a full issue each. Three variable pieces would either require a singleton as payer or bring at least four extra names into the fourteen. Four variable pieces require two original doubles with the last two originals untouched. Any prior service in either issue leaves some still flippable terminal name outside a purported younger intact issue in that same piece. This would again exceed fourteen. The only crossing has chance \((6/45)(36/91)\) in the original six's own history.

Use the [earlier opening prices](../../TWO-RETURNS-20261215-001/pair/discount.md#from-the-mixed-six) with the new \(T,U,G\) for the other scores, replacing the old separate charge for decreases by
\[
                   \frac{24}{455}\prod_{s=6,10,14}\frac{s}{s+r}.
\]
All their continuation estimates are upper bounds on waiting, counts of future pieces or advance charges at issuance, independent of the immediate score. In particular \(U\ge T\), and the [mixed group estimate](../../PRICE-THE-SIX-20261215-001/price/exposure.md) still applies with \(U/G\le5/2\). A last ordinary-group double there cannot itself carry the saved comparison. Use \(0.462G\) in place of \(0.66G\) for a protected four formed with mixed groups of sizes \(5,5,6\). The exact exposure calculation gives \(0.4614767G\) there. This is every one of the 36 crossings after two disjoint original doubles. After the second draw crossed an original with the first issue, it is the 18 pairs joining one of the three loose originals with the new six. The other 15 join a loose original with the older five, yielding \(4,6,6\), and retain the \(0.66G\) price. The whole bill is \(904201499/2519400000<0.360\) at rate two and \(28364192271747/150912944000000<0.200\) at \(10/3\).

## Two factors and the released pair

Use the [two-factor proof](../../PRICE-THE-SIX-20261215-001/factors/proof.md), with a fresh mixed six \(H\) and remaining predicate \(B\) sharing only a sum. A first fixing payment cannot score a \(J\). A successful payment and watch at this step would have to lie in different factors. Yet the whole intact six contributing to both is in just one, since a crossing creates a new phase. The [independent factor test](../audits/pair.md) verifies the obstruction even without relying on the intact issue annotation.

At rate two use [the simultaneous allowance](phase.md). Once this induction is complete, retain the proved rates for \(U,G\) at the shorter deadline of rate \(10/3\). Their subsequent payments cost no more. Only the induction on \(T\) is repeated at this faster rate. The [rational calculation](bill.py) checks all constants, including the waiting through the first three private payments. It took 0.04 seconds and 11,932 KiB under an eight second, 512 MiB cap.

Consequently, with **all delays and full retirement of the issue of the original loss**, the entire released pair supplies at most
\[
     10(0.0781894318)(3/8)(0.200)=0.05864207385
\]
expected direct copies of this particular kind by the [independent expiration argument](../../TWO-RETURNS-20261215-001/pair/proof.md). This uses all source rivals, no prospectively preferred later payment and no rank cutoff. The larger [bound for later losses of arbitrary kind](../../TWO-RETURNS-20261215-001/pair/paths.md) still has its own scope.
