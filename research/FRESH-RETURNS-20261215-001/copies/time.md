# Paying for an unrestricted succession of fourth singles

[The allowed returns](../price/proof.md) · [Law and drawing](../context.md)

Follow either of the two prospective successions in the sixteen just made by J. Follow a physical group down from five to four to three survivors, or start a later stage at four or three. A double in the followed group ends the succession. At three, a single finishes its fourth use. Follow the other payer's physical six if this service was among its first three singles and it has had no internal double. Otherwise stop. Even a failed causal test may continue in this upper estimate. A handover to another group is chosen by the actual physical pair. There is no condition on spending the newly issued names or on timing.

Here is a bound with **no cutoff** on this procedure. Use the rate-one clocks on first names. The expected duration from either initial five is less than 61. More importantly, the expected number of doubles on other clean fours that could enter the [return calculation](../price/proof.md) is at most 96 per initial five. The means allow every intervening payment and any earlier preparations within this family. The constants are deliberately rounded up.

## Bookkeeping through a change of part

Track an ordinary collection as in the [physical group argument](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part). Initially track the two fives and the new six. Besides mixing on each tracked group, the missing predicate depends on them only through their combined sum. Groups contain three to six names. A cross touching a tracked group shortens it and gives a new tracked six. Put aside any resulting pair. A double inside a tracked group removes it from the collection. Otherwise keep every untouched group. Follow the child containing the collection. Until the succession ends, the current candidate is always tracked, using the following additional promotion.

If a single from a tracked group pays with a name in a previously untracked physical group Y having at least four names and only singles so far, track Y's survivors as well. At issue Y entered through its mixing requirement and its sum. The single-use argument preserves this form even with arbitrary work elsewhere. At this cut, the combined mixing tests multiply a predicate \(F(a,p(Y),z)\), where a is the total of the previously tracked groups and z the remaining exterior. Indeed we can first substitute any mixed tracked letters at the same total and then any mixed Y at the same Y sum. In reversing the cross let the remaining tracked sum be b, the remaining Y sum d, and the new issue sum w. Both
\[
                F(b+x,d+1+w+x,z),\qquad x=0,1
\]
must hold. The requirement sees only \(b+d+w\). Each shortened group must still mix. Thus promotion preserves the description. All tracked groups with at least three names stay together since they admit the two simultaneous flips at their total. Projecting away separate parts of fixed parity preserves the description. The rule concerns the actual history only.

Write c for the current part's size, \(r=3,4,5\) for the candidate size, \(n_j\) for the number of tracked groups of size j, \(g=\sum j n_j\), \(x_j=j n_j/c\), \(x=g/c\). Every pair in the part acts at rate \(2/(c-1)\). Other parts can do any work and do not change the current state. All integrals below mean **the expectation of an integral over live time**, first stopped at an arbitrary bounded time and bounded global rank. Every bound is uniform in those stops, so increasing them gives the full estimates. For drift calculations one may condition at each jump and sum expected changes, equivalently integrate the jump rates. Write \(I(h)\) for this expected integral of h and \(I_r(h)\) for its restriction to phase r. Terminal values of accounting quantities are specified below. Local part size increases by at most four at a service.

## What can pay for other fours?

Put \(D_r=I_r(1/(c-1)), D=\sum D_r,\ T_r=I_r((3n_3-3{\bf1}_{r=3})/c)\). A double on the candidate always stops. In phase three a single with any other tracked triple also stops. These disjoint terminal rates imply
\[
         6D_3+12D_4+20D_5+6T_3\le1.
\]
In particular \(D\le1/6\). A continuing line cannot evade a cost just by waiting in phase four or five. We next pass the bound on other triples back through those phases.

For \(r=4,5\) count the fraction of names in **other** tracked triples during phase \(r-1\), zero at other phases and once stopped. Its expected net change is at most one. During its own phase it loses at most \(10+2(r-1)\) times that fraction in rate. Indeed denominator growth costs at most four times it, a particular triple is hit at rate at most six, and the phase can change at rate at most \(2(r-1)\). Outside that phase there is no negative change. From phase r all singles on the candidate enter phase \(r-1\). The total rate is \(2r(c-r)/(c-1)\). They keep all other triples except possibly one touched triple and increase c by at most four. The inflow in mean is thus at least
\[
          2r T_r-2r(r+6)D_r .
\]
The errors divided by \(2r\) charge \(r-1\) for the single-use rate, four for the denominator and three for the one potentially touched triple, all with denominator \(c-1\). Therefore
\[
 T_4\le1/8+2T_3+10D_4,\qquad
 T_5\le1/10+(9/5)T_4+11D_5.
\]
With \(Y_j=I(x_j)\) we get
\[
 Y_3\le 9/20+(33/5)T_3+3D_3+28D_4+11D_5
       \le 9/20+28/12=167/60.
\]
The bound includes the candidate's own triple.

For the remaining fractions, keep the last provisional collection at a terminal payment, with denominator \(c+4\), including all surviving tracked groups. If the process is still live use its actual part size. A size-j group loses membership at rate at most \(2j\). Every single hitting a tracked group of size \(j+1\) contributes j names to the next j class. Each such group is hit by singles at rate \(2(j+1)(c-j-1)/(c-1)\). Count both if two groups qualify. Denominator growth costs at most four times the old fraction per unit time. On gains use \(c+4\) and \((c-j-1)c/[(c-1)(c+4)]\ge1-(j+4)/(c-1)\). Integrating the resulting lower drift and using the upper bound one on the terminal fraction gives
\[
       2jY_{j+1}\le1+(2j+4)Y_j+2j(j+4)D,\qquad j=3,4,5 .
\]
Successive substitution yields \(Y_4\le215/36<6,\ Y_5\le125/12,\ Y_6\le971/60\) and \(X=I(x)\le1591/45<36\).

## Time outside the ordinary collection

A doubled group could leave many other usable names in untracked conditions. Write \(W=\sum(j-2)n_j\) while live, so \(3W/2\le g\le3W\). Start with \(W=10,c=16\) and use the natural logarithm of \(W/c\), which is at most zero. At the terminal event use \(\max(1,W')/(c+4)\) for the ratio, with \(W'\) the last provisional value. Outside the collection W need not gain at all. A tracked–untracked payment gains at least three units, two different tracked groups gain two, and an internal double loses at most four.

The positive rate from tracked–untracked payments is at least
\[
          {2g(c-g)\over c-1}\log(1+3/W)\ \ge\ 6.6(1-x).
\]
For \(W=1,2,3\) use \(g\ge3,4,5\) respectively. For \(W\ge4\) use \(g\ge3W/2\) and the increasing function \(W\log(1+3/W)\).

Initially charge all tracked–tracked payments as if different groups had paid. Their contribution is at least
\[
 {g(g-1)\over c-1}\log(1+2/W)
          \ \ge\ 3x-{21\over c-1},
\]
by \(\log(1+y)\ge y-y^2/2\) and the two bounds on g. Correct the internal doubles at total rate at most \(5g/(c-1)\). The correction costs at most \(150/(c-1)\), since
\[
      g\log\!\left({W+2\over\max(1,W-4)}\right)\le30 .
\]
Indeed \(3W\log(W+2)\le15\log7\) up to W five. From five onward \(W\log(1+6/(W-4))\) decreases by differentiation. Denominator growth costs at most four. Thus the log ratio has drift bounded **below** by
\[
            2.6(1-x)-x-171/(c-1).
\]
The terminal value is at most zero and the initial one is greater than minus one. Hence
\[
          I(1-x)\le {1+X+171D\over2.6}\le 449/18<25.
\]
Therefore total mean time is less than 61. Among all physical clean fours, those tracked occupy fraction \(x_4\) and the others at most \(1-x\). The rate of their doubles is at most \(3c(x_4+1-x)/(c-1)\), even including the candidate itself. Integrating gives
\[
        3[Y_4+I(1-x)+D]<96 .
\]

These duration and preparation bounds are unconditional from the fresh sixteen under the stipulated drawing. They do not use a lower limit on the observed fraction of terminating partners, eventual large-size limits or any choice of handover times. They cover all physical fourth-single handovers in this part. Other types of intervening loss require a new argument.
