# The first factor to have a fixed total

[Question](../plan/questions.md) · [Two factors](../../ONE-HIDDEN-SUM-20261214-001/inside/two_factors.md) · [Unweighted account](../../PRICE-THE-SIX-20261215-001/factors/proof.md) · [Growth of one part](../../LATER-PARTNERS-20261215-001/triple/general.md#drift-with-outside-competition)

## What this pays for

Use the standalone comparison in [the general count](../../PRICE-THE-SIX-20261215-001/checks/general.md#why-the-standalone-section-has-physical-menus). It is a physical table at a fixed total, compared with the other total. Before imposing the total write the product as a fresh mixed six \(H\) times a complement-invariant factor \(B\) on an even number of names. Both factors initially admit both totals unless indicated. Keep a separate expiration at rate \(\delta\in[3999/2000,2]\). A unit of time gives an actual part of size \(s\) service rate \(s\), with unordered pair rate \(2/(s-1)\). External services remain in the clock.

Start a fresh phase at every cross between factors, with the newly issued six in the role of \(H\). Stop on expiration or when a factor first has a fixed total. On fixation let \(v\) be the number of still individually flippable names in the *other* factor just before the service. Also charge \(s^{8/5}\) if the fixing payment itself can be a saved loss, where \(s\) is the size of its actual paying part before the payment. The loss tests the same old meeting, separately possible before the payment and still possible afterwards on the changed entrance. We prove a finite constant independent of the initial \(B\), preparations, number of crosses or horizon for
\[
  \mathbb E\left[{\bf1}_{\rm fixation}\,v^{18/5}
            + {\bf1}_{\rm saved\ at\ fixation}\,s^{8/5}\right].               \tag{1}
\]
A factor fixed on fresh entry leaves at most the six. No charge here counts the later services of a surviving factor. The [induction](weighted.md) buys them using this estimate.

## Which part and which service

The two-factor result cited above gives one actual part containing precisely the singly flippable names of the two unrestricted factors. Write its size \(s=h+b\), both counts positive and even. All other parts factor out at both totals, and their work does not change \(h,b\). An internal payment may add at most four to its own count and cannot change the other. A cross begins again with a freely mixed six by reversing the two payers independently in the product. On reaching two active names in one factor, these two are free before imposing the total. Until one of them pays no saved loss is possible. A fixation in the other factor delivers only two names. A payment spending one or both restores the fresh-phase form. This is the two-singleton case in the unweighted account, also when the older factor has fixed at the new phase. Thus the extra reserve below can be zero during this wait.

Otherwise \(h,b\ge4\). Write \(i\) for the number of services on \(H\) inside the continuing part since the last fresh phase. The first three such services cannot fix its total. This is the [three complete menus](../../ONE-HIDDEN-SUM-20261214-001/inside/all_four.md) check, applied to the stand-alone even six and the still viable odd section, as justified in [the fixation calculation](../../PRICE-THE-SIX-20261215-001/factors/proof.md#the-six-fixes-first). The disjoint watch is also a proposal. A simultaneous test saving the loss requires one fixing proposal on each side. Thus no extra \(s^{8/5}\) is due for \(i<3\), even on a payment fixing \(B\). In that case the delivered size is at most fourteen. Omit these bounded delivery terms from the drift and add \(18^{18/5}\) once at the end. There is at most one delivery across all phases.

## A reserve reset at each cross

Let \(V\) be the wide weight of the acting part, \(s/10\le V\le s/4\), and put \(z=1000+V\). The provisional weight \(V+D\) dominates the continuing child's weight. For every service, including one that ends the account, \(0\le D\le2\) and \(s\,\mathbb E D\le3.5 V+14\), by the growth calculation linked above. For \(p=3/5,8/5,13/5\),
\[
 s\,\mathbb E[(1+D/z)^p-1]\le3.5p.
\]
Indeed the linear term costs \(p(3.5V+14)/z\). By concavity or the second derivative on \([1,1.002]\) the remainder costs at most \(8ps/z^2\le80p/z\).

Use a constant reserve \(P\) throughout, plus this extra amount \(W\), with \(a=\min(h,b)\).
\[
 W=\begin{cases}
 0 & i=0,\\
 C_1 z^{3/5}&i=1,\\
 C_2 z^{8/5}&i=2,\\
 C_3 a z^{13/5}&i\ge3.
 \end{cases}
 \qquad C_3=10^5,\quad C_2=10^5 C_3,\quad C_1=10^5 C_2.
\]
Set \(W=0\) on the two-name wait and \(P+W=0\) after stopping. At a cross the extra amount resets to zero. A fixation also removes it. Except for a bounded drift paid out of \(\delta P\), the extra amount covers its own change, expiration and any charges in (1).

First take \(s\ge10000\) and \(i\ge3\). The minimum can grow by at most four, only on an internal payment on a smaller side, of rate at most \(a(a-1)/(s-1)\). A tie needs no such increment. Applying the provisional growth estimate on all payments, then subtracting at least the old \(W\) on every cross, bounds drift divided by \(W\), before the two charges, by
\[
 9.1+4.1\frac{a-1}{s-1}-\delta-\frac{2a(s-a)}{s-1}\le -a/10.               \tag{2}
\]
Here \(4(1.002)^{13/5}<4.1\). After adding \(a/10\) the left side is convex in \(a\). At \(a=4\) it is at most
\(9.1+0.4-3999/2000-8+36.3/(s-1)<0\).
At \(s/2\) it is at most \(9.1+2.05-0.45s<0\).

Even allowing every internal payment to fix, delivery of the larger side costs at most \(2a^2s^{13/5}\) per time, using the required smaller-side rate \(a(a-1)/(s-1)\). Delivery of the smaller costs at most \(s a^{18/5}\le a^2s^{13/5}\). Charging the terminal loss at every service costs at most \(s^{13/5}\). Together these are below \(aW/10\), since \(C_3/(10\cdot10^{13/5})>4\). This proves coverage at every later private count. The smaller-side rate is essential. At a payment within the larger side, only the smaller one can be delivered.

Now \(i=1,2\) with \(s\ge10000\). Here \(h\le14\) and the cross rate is at least \(8(s-4)/(s-1)>7.99\). On all payments provisionally keep the current exponent \(p\). That growth costs at most \(5.6 W\) per time. A cross removes at least \(W\). For a payment internal to \(H\), allow the full next amount again. Its rate times its cost divided by \(W\) is bounded by
\[
   \frac{182}{s-1}\,\frac{18}{10^5}\,z(1+2/z)^{p+1}<1,
\]
since \(z\le0.35s\). A service fixing \(B\) was already accounted for by the single bounded terminal allowance. The only remaining stage \(i=0\) has upward drift at most \(30 C_1 (z+2)^{3/5}/(s-1)\), bounded by \(60 C_1\). Services elsewhere have zero drift. On a two-name wait the extra reserve cannot increase upon restarting.

For \(s<10000\) every next continuing size is at most 10004. For example \(P=10^{40}\) more than covers the exceptional drifts everywhere. At small sizes, multiply the sum of the largest next reserve **excluding** \(P\), \(10004^{18/5}\) and \(10004^{8/5}\) by 10000. This is below \(\delta P\). At large sizes \(60 C_1<\delta P\). The constant \(P\) is paid only once on entry. Its expiration term runs at every stage even when \(W=0\).

At any finite horizon, multiply the drift inequality by the mean time to the next event, equivalently divide by the current total rate including unaffected services and expiration. Sum through that horizon. Nonnegative terminal reserves can be dropped. By increasing the horizon the bound in (1) is at most \(10^{40}+18^{18/5}\). There is no estimate of the frequency of a specific return here. In particular this large constant does not yield a mean below one.
