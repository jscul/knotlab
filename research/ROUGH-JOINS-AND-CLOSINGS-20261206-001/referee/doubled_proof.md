# Exponential step balls when a closing has two payments

Condition only on the current singly held cycle. Write \(L\) for its length and \(q(x)\) for the number of knots touching a name \(x\). There are \(L\) fresh options and two payments for each of the \(C\) available old closings, so \(T=L+2C\) is the denominator. The old center must have odd \(q\ge3\). Rejecting additional old centers is allowed in the counting proof. The cycle persists under the stated common-neighbor rule by the [earlier incidence proof](../../ROUGH-WEAVE-20261206-001/referee/retirement.md).

Mark a cycle name \(O\) if its count is odd and at least three, and \(Q\) otherwise. These are proof marks read from the current roster. Let \(D\) count the singly held pairs with two \(Q\) endpoints. Define \(W\) as the sum on the cycle of weights 6 at count one, 5 at even counts, and 4 at \(O\) names. An increment of a surviving name's count changes its weight by \(-1\) at \(Q\) or \(+1\) at \(O\).

**First count.** Sum changes in \(W\) over actual payments. A fresh payment puts a new 6 on the cycle. Each old closing removes one 4 at its \(O\) center, twice in this sum. Each exposed name increases its count on exactly two fresh choices and on two payment slots for each of its neighbors that can close. Thus, writing \(m=|O|-C\), the exact sum is

\[
  8m+2\sum_{x\in O}\#\{\text{closable cycle neighbors of }x\}
    +2\sum_{x\in Q}\#\{\text{cycle neighbors of }x\text{ that cannot close}\}.
\]

This follows by collecting a contribution 6 per name, its two fresh endpoint changes, the two removed center weights where present, and its two copies of each old-neighbor change. All displayed terms are nonnegative. Every \(Q,Q\) pair contributes 4 to the last term. Hence \(\sum\Delta W\ge4D\).

**Second count.** Each \(O\) endpoint of a fresh payment becomes an even-count \(Q\) beside the newborn \(Q\). The resulting new \(Q,Q\) pairs are distinct. Summed over fresh payments this gives at least \(2|O|\) new pairs. An existing \(Q,Q\) pair can be destroyed only when the fresh payer is that pair or either of its two immediate neighbors. An old center cannot be one of its two \(Q\) endpoints. Only the two neighboring outside centers can change either endpoint, with two payments per center. This accounts for every change to an existing \(Q,Q\) pair, including on a short cycle. Therefore

\[
  \sum\Delta D\ge 2|O|-7D .
\]

Together the counts give \(\sum\Delta(W+D/2)\ge |O|+D/2\). Counting endpoints on the cycle gives \(2|O|=L-D+\#(O,O)\), whence \(T=L+2C\le4|O|+D\). Dividing by the actual \(T\), the conditional drift of \(W+D/2\) is at least \(1/4\).

**Checking the stronger count.** Put \(X=\#(O,O)\) and \(E=\#(O,Q)\). Each \(O,O\) pair with two offered centers contributes 4 from its two ends. Cover the remaining such pairs from the \(8m\) term in the displayed exact sum, charging up to 4 for each of at most two pairs incident to a blocked center. These charges use no part of the \(Q,Q\) contributions. Therefore \(\sum\Delta W\ge4(D+X)\).

Each old mixed pair \(ab\), with \(a\in O,b\in Q\), supplies an additional gain in \(D\). Choose the fresh write on \(a\)'s other singly held pair. It changes \(a\) to \(Q\) and leaves \(b\) and their mutual pair untouched. The cycle has at least three different names, so even at length three this other write omits \(b\). These gains are indexed by (chosen write, old mixed pair). Two distinct old pairs converted by the same write give two different counted pairs. None of them contains the newborn, so none duplicates the \(2|O|\) creations in the preceding bound. Consequently \(\sum\Delta D\ge2|O|+E-7D=2L-9D\), using \(2|O|=2X+E\). The lower bound on \(\sum\Delta(W+D/2)\) is now \(L-D/2+4X\), whereas \(T\le L+2|O|=2L-D+X\). The conditional drift is at least \(1/2\). [Independent complete small-state sums](menu_pressure.json)

One write deletes or changes at most four old cycle pairs and creates or changes at most four new ones. It also changes the weights of at most three old names and creates at most one new weight. The increments are bounded by an absolute constant. Centering by the conditional expectations yields a bounded-difference martingale whose value divided by \(n\), the number of writes, tends almost surely to zero. Its second moment is \(O(n)\), so Chebyshev's inequality at square indices and bounded increments between consecutive squares give the result. As \(W+D/2\le13L/2\),

\[
   \liminf_{n\to\infty}L_n/n\ge1/13\quad\text{almost surely}.
\]

For a fresh name on \(u,v\) put \(h=1+\min(h(u),h(v))\), starting at zero on the seed names. This remembers a real route and is used only in the proof. In \(S=\sum_x e^{h(x)}\), the sum of increases over all possible fresh writes is at most \(eS\), since each cycle name contributes to two pairs. Neither copy of an old payment increases \(S\). In the discrete clock the conditional bound is \(S(1+e/T)\). Dividing by the successive product of these factors gives a nonnegative supermartingale with almost surely finite supremum. Since eventually \(T_n\ge L_n\ge cn\) for each \(c<1/13\), almost surely \(\limsup_n\max h/\log n\le13e\). At least \(n/2\) names are present by birth \(n\) because \(L_n=3+2F_n-n\) where \(F_n\) is the number of fresh writes. Substituting \(n=\lfloor \exp(r/(13e+\epsilon))\rfloor\) and then sending \(\epsilon\) to zero proves, at every fixed center \(o\),

\[
    \liminf_{r\to\infty}\frac{\log |B_r(o)|}{r}\ \ge\ \frac1{13e}.
\]

Every name has finite step distance from the seed, which makes the change of center an additive change of radius. This lower bound excludes polynomial volume. Individual legal histories can have linear balls. The consecutive triples \(\{i,i+1,i+2\}\), for \(i\ge0\), form one such history. The proof above shows that the set of all histories with only polynomial growth has probability zero under the doubled weighting.

Every name also closes in finite time almost surely under this weighting. In the four-step trial of the [retirement proof](../../ROUGH-WEAVE-20261206-001/referee/retirement.md), a protected name has two possible fresh payments and two for each of at most three old closings, giving at most eight paid slots. With at most three protected names, the chance of the required next local action is at least \(1/24\), and the hazard of a protected touch is at least \(1/[3(n+3)]\). All such waiting times end almost surely. Repeating trials with success probability at least \(24^{-4}\) gives the conclusion, local finiteness and one end. A closing remains one physical knot in all these counts. The duplicated payer changes the probability of that knot.
