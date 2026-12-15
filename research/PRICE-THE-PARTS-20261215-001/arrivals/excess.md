# With arbitrary waits the excess cost grows at least linearly

Let \(T\) be the cost of a link. Count all the preceding loss's family services through its target, in actual order. For each such service add \(1/(c-1)\), where \(c\) is the size of the part acting. In particular a service of a separate pair costs one even if that pair offers no further influence. Other families continue to compete. For a physical line \(\pi\) of \(d\) links write
\[
          H_u(\pi)=\sum_{i=1}^d(T_i-u)_+ .
\]
Use the [ordinary single legal change](../plan/main.md) at each link. Under unrestricted uniform eligible first name then uniform legal partner, for every fixed starting loss and each \(0\le u<u_*\), almost surely
\[
 \liminf_{d\to\infty}\ \inf_{|\pi|=d} H_u(\pi)/d\ \ge\ \epsilon(u)>0,
 \qquad 10u_*=(1+5u_*)e^{-6u_*},\quad u_*=0.08547030\ldots .
\]
An empty family has infinite infimum. There is no bound on any wait. One may choose all the links after seeing the history. A line which ends is covered vacuously. This strengthens both [a limit on individual waits](../../COUNT-DOUBLES-20261215-001/audit/exposure.md) and [the logarithmic excess estimate](../unequal/excess.md). The logarithmic estimate has a better price for the initial size. Neither result decides whether the losses can continue forever.

## A random limit on observation only

Put an independent exponential variable of rate \(q>0\) at each physical payment, independently of growth. When a payment is first reached, give it the allowance \(U=u+\operatorname{Exp}(q)\) using its own variable. The starting loss is reached. Admit each later physical loss if it has a qualifying link from any admitted source that can afford the cost through that draw. Test **all** actual payments, with their real inputs, any intervening work and the actual servicing parts. Reveal the paying part before its uniform pair. At that time remove any source which could no longer pay the new cost. An unadmitted payment can still spend a name or take up time. Nothing steers the physical process.

Classify reached payments after the opening as \(A,B\) by the [supplier calculation](credit.md), with the affordability condition included in the eligible comparisons. Give them weights 1 and \(y\ge1\), writing \(W\) for their total. Count as \(D\) every first double in a new supplier before its fourth single made in any affordable service. Counting all of these includes extra charges. The rank inequality \(B\le I+D\), with \(I=s_0/2-1\) for initial size \(s_0\), holds on every prefix. Indeed a payment on the physical ancestry of an admitted loss must have been within some permitted window through that payment, by the argument of the [reduced list](credit.md). We do not require the improved discount on a last service.

At a source of type A reserve at most one candidate group for a fourth single, and at a source of type B at most two. Give the initial source two. Each \(A\) payment must be a fourth of some such earlier still affordable candidate. If several candidates would justify this same payment choose just one, by a fixed order on the choices known through this draw. Retire the chosen candidate. Other candidates can safely retain credit even if they no longer have a chance of paying. Thus the reward on a pair draw is either one, for \(A\), or \(y\), for \(D\), or zero. These two events cannot coincide.

## Exponential accounting on the whole observation

Fix \(t>0\). A source with \(k\) remaining candidates and remaining budget \(r\) has logarithmic allowance
\[
 k f_t(r)+g_t(r),\qquad
 f_t(r)=\log[1+(e^t-1)(1-e^{-6r})],\qquad
 g_t(r)=5(e^{ty}-1)r.
\]
Let \(P\) be the sum of these allowances. We first check conditional drift when spending an existing allowance. Each served source spends \(x=1/(c-1)\), unless it cannot afford that, in which case discard its entire remaining balance and use none of its candidates. If a candidate is chosen, the charge for that candidate drops by another \(f_t(r-x)\).

Given the actual acting part, the chance of a specified candidate receiving this credit is at most \(1-e^{-6x}\). This is the [single-service inequality](../../COUNT-DOUBLES-20261215-001/audit/exposure.md), since its three remaining names must be in this part. Consequently the expected factor over one for that reward after deleting its candidate is bounded by
\[
  (1-e^{-6x})(e^{t-f_t(r-x)}-1)
              = e^{f_t(r)-f_t(r-x)}-1 .
\]
For a first double assign it to just one affordable source. Its chance is at most \(5x\) even before specifying this assignment, since a first name has at most five partners of its own issue. Its excess factor is at most
\[
  5x(e^{ty}-1)\le e^{g_t(r)-g_t(r-x)}-1 .
\]
All these excesses are nonnegative and refer to disjoint assigned outcomes. One plus their sum is at most the product of one plus each. Every term of that product is paid by the decrease of \(P\) on this service. Therefore the conditional mean multiplicative factor in \(\exp[t(A+yD)+P]\), **before adding a newly reached source**, is at most one. This argument allows arbitrarily many overlapping clocks and the actual death of rival alternatives.

For a newly reached source of weight \(w\in\{1,y\}\), put \(k_w=1,2\) respectively, using the second value for B also if \(y=1\). There are \(q,y,t\) and \(0<\rho<1\) such that
\[
        E\exp[k_w f_t(U)+g_t(U)]\ \le\ e^{t\rho w}
\]
for both types. Indeed at \(t=0\) both sides are one. The derivative on the left is
\[
       k_w a+y b,\qquad
       a=1-e^{-6u}q/(q+6),\quad b=5(u+1/q).
\]
The derivative follows by integration since \(U\) has an exponential tail and \(g_t(U)\) has sufficiently small coefficient for small positive \(t\). For large enough \(q\) we have \(a(1+b)+b<1\), by the strict hypothesis on \(u\). Hence one may choose \(y>1\) with
\[
           2a/(1-b)<y<(1-a)/b .
\]
Both derivatives are then strictly below \(w\). Choose \(\rho<1\) close enough to one and then \(t>0\) small enough. A new allowance is drawn only after its actual admission, independently of that decision. Subtracting \(t\rho W\) in the exponent thus pays for all earned restarts. The initial allowance has finite exponential mean \(C_0=E\exp[2f_t(U)+g_t(U)]\).

We have a nonnegative supermartingale
\[
               \exp[t(A+yD-\rho W)+P] .
\]
At the \(d\)-th new admission, \(A+yD\ge W-yI\) and \(W\ge d\). Stop there or at any fixed global rank, then increase the rank. The probability of at least \(d\) new admissions in this enlarged experiment is at most
\[
                C_0 e^{tyI}\exp[-t(1-\rho)d].
\]

## Return to unrestricted growth

Given the entire physical history, any particular length-\(d\) qualifying path from the opening survives these auxiliary limits with probability **at least** \(e^{-qH_u(\pi)}\). It suffices for the independent variables attached to its \(d\) different sources to allow their individual links. These variables were assigned to physical payments, so other admissions cannot change which allowance a path uses. If there are several paths of cost at most \(\epsilon d\), choose the first one in a fixed enumeration of finite physical paths, using only the physical history. It follows that
\[
 \Pr(\exists\pi,\ |\pi|=d,\ H_u(\pi)\le\epsilon d)
 \ \le\ C_0 e^{tyI}\exp[-(t(1-\rho)-q\epsilon)d].
\]
Choose any \(0<\epsilon<t(1-\rho)/q\). Summing the bounds proves the result. A countable union covers every finite start, and rational \(u\) approached from above covers all real \(u<u_*\) simultaneously.

The term exponential in the initial size has a purpose. A [large conditional supply](../unequal/bank.md) can make very long successions cheap after the preparation is already in place. Also, an excess growing linearly need not mean a positive fraction of large **individual** waits if a few waits are exceptionally long. The argument bounds a sum over competing physical work. It does not turn a large sum into a probability of extinction.
