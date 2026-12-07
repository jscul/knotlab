# A lower bound on co-knotted step-ball growth

For the registered weighting and any name \(o\) in the union, almost surely

\[
\liminf_{r\to\infty}\frac{\log |B_r(o)|}{r}\ \ge\ \frac{1}{6e}.
\]

Here \(B_r(o)\) counts names reachable in at most \(r\) co-knotted steps. The [registered proof](../../ROUGH-WEAVE-20261206-001P/step_balls.md) obtains \(1/(10e)\) by counting names incident to one knot. The strengthening below uses the actual minimum of three knots required to close a name. Both statements bound growth from below. A matching upper rate remains open.

## Counting choices

Write \(n\) for births after the seed, \(L\) for the number of singly held pairs, \(C\) for the number of old closing offers, and \(T=L+C\) for all offers. The [invariants](retirement.md) identify the \(L\) exposed names with one cycle. Let \(q(x)\) be the current incident knot count, \(U\) the number of exposed names with \(q\le2\), and \(D=\sum_{\rm exposed}(3-q(x))_+\).

Every old offer has a distinct center of count at least three. Hence \(C\le L-U\) and the sum over all offers of the change in \(L\) is \(L-C\ge U\). Each fresh write contributes two units to \(D\) for its new name. Each previously exposed name counted by \(U\) loses one unit when touched. It can be touched by its two fresh pairs or by an old closing centered at either exposed neighbor. An old closing removes its own center from the sum for \(D\), and the removed summand is already zero. Thus

\[
\sum_{\rm offers}\Delta D\ge 2L-4U,\qquad
\mathbb E[\Delta(L+D/4)\mid\text{past}]\ge\frac{L}{2T}\ge\frac14 .
\]

On a fresh write \(\Delta D\) lies between 0 and 2. On a closing it lies between \(-2\) and 0. The increments of \(L+D/4\) are therefore bounded in absolute value by \(3/2\). Center them by their conditional expectations. The sum of those bounded centered increments, divided by \(n\), tends to zero almost surely: its variance through \(n\) is \(O(n)\) by orthogonality, so Chebyshev and summability give the result on square indices, and bounded increments fill the gaps. Since \(L+D/4\le 3L/2\), almost surely \(\liminf L_n/n\ge1/6\). The [finite check](small.json) independently totals this drift over every eligible written triple in each class through ten knots.

## An independent passage from writes to step balls

For this proof alone put independent exponential waiting times of rate \(T\) before successive writes. At the jump times the conditional probabilities of the marks are the registered uniform probabilities. One may construct the waiting times from independent mean-one exponentials \(E_j\), independent of the whole discrete history, by dividing \(E_j\) by its then-current \(T_j\). The series \(\sum_{j\ge1}(E_j-1)/j\) converges almost surely by independence and summable variances. The bound \(T_j\le2(j+3)\) therefore precludes explosion. The lower bound on \(L_j/j\), together with \(T_j\ge L_j\), gives \(\limsup \tau_n/\log n\le6\) for the time \(\tau_n\) of jump \(n\).

Assign height 0 to all seed names and height \(1+\min(h(u),h(v))\) to a fresh name on \(uv\). This records an actual route to the seed that persists. For \(S(t)=\sum_v e^{h(v)}\), a closing changes nothing. A fresh on \(uv\) adds at most \(e(e^{h(u)}+e^{h(v)})/2\). The rate is one per exposed pair and each exposed name occurs twice. The sum of rate times increase is at most \(eS(t)\). Stopping at \(m\) births first, integrating this inequality, applying Grönwall, then letting \(m\) increase gives \(\mathbb E S(t)\le3e^{et}\).

For each \(\epsilon>0\), the chance that \(S(k)>e^{(e+\epsilon)k}\) at integer \(k\) is at most \(3e^{-\epsilon k}\). Markov's inequality and summability, followed by monotonicity between integers, give \(\limsup_{t\to\infty}\max h/t\le e\) almost surely. Thus all names at jump \(n\) are within \((6e+o(1))\log n\) steps of the seed set.

After \(n\) writes there are \((n+L_n+3)/2\) names, since \(L_n=3+2F_n-n\) where \(F_n\) counts fresh writes. For every sufficiently large \(r\), take \(n=\lfloor\exp(r/(6e+\epsilon))\rfloor\). At least \(n/2\) names lie in the final seed ball of radius \(r\). Every other fixed name is within finitely many steps of the three seed names, which changes the radius by an additive constant. Sending \(\epsilon\) to zero gives the stated bound.

The proof for \(1/(10e)\) uses the same counting with \(U\) restricted to count one, the sum \(L+U/4\), and conditional drift at least \(1/8\). Its independent discrete-time passage uses \(S_n/\prod_{j<n}(1+e/T_j)\). The conditional one-step inequality makes this a nonnegative supermartingale. Bounded-time stopping gives an almost surely finite supremum, which suffices for the claimed bound.

## Sensitivity to payment and the metric benchmark

Give each available old closing weight \(c\) and each fresh write weight one, assuming a surviving single cycle and a minimum center count \(k\ge2\). Put \(D_k=\sum_{\rm exposed}(k-q)_+\) and \(U_k=\#\{x:q(x)<k\}\). The weighted sums of changes are at least \((1-c)L+cU_k\) for \(L\) and \((k-1)L-(2+2c)U_k\) for \(D_k\). With \(\alpha=c/(2+2c)\), the numerator of the drift of \(L+\alpha D_k\) is at least \([1-c+\alpha(k-1)]L\). A positive coefficient forces a linear lower bound on \(L_n/n\) and the same argument gives at least exponential step balls.

The one-slot law has \(c=1\). Even at count thresholds below three, a degree-one center cannot sew because its two partners already share its sole knot, so the count-one bound applies wherever every fresh remains available and the final cap is unreachable. With two physical payers per old closing, \(c=2\), the coefficient is \((k-4)/3\). Thresholds of five and higher still force exponential growth in any such law. This calculation leaves double-paid thresholds two, three and four undecided. At threshold two, further imposing all signed ternary projection tests can disable fresh payments: after 012, 013, 023, each of the three fresh choices loses two words on an unwritten triple. [Exhaustive word check](small.json)

The three-knot roster 012, 013, 024 has six next choices and produces four distinct isomorphism classes with multiplicities \(1,1,2,2\). Equal probabilities on the physical writes already give unequal probabilities on the unlabelled rosters at size four. The classical benchmark takes a limit of uniform measures on rooted completed maps and has fourth-power ball growth up to logarithmic factors. The lower bound above separates the two infinite distributions by an observable on their step balls. [Finite multiplicities](small.json) · [Angel and Schramm](https://arxiv.org/abs/math/0207153) · [Angel](https://arxiv.org/abs/math/0208123)
