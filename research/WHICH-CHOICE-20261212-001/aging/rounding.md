# The full tables agree at every fixed positive binary precision

**Theorem.** Take the two matched outcomes at even entrance. Apply the same four extra \(X\) replacements to \(T\) and its successive continuing sixes, and then replace every six by its three doubles for \(n\) generations. For each integer \(b\ge 1\), there is an \(n_b\) such that, for every \(n\ge n_b\), every corresponding entry of both whole named tables has the same value under

\[
 R_b(x)=2^{-b}\left\lfloor 2^b x+\tfrac12\right\rfloor .
\]

The correspondence is fixed by the births before any entries are read. The individual offer between descendants of \(V,W\) still differs, as does the joint permission of the two trials on descendants of \(W\). With \(b=0\) the individual offer distinguishes the rounded tables at every age. [Four extra replacements](extra.md) · [Permissions and exact-table convergence](proof.md)

## The side of a possible rounding tie

Call a six present before the \(n\) uniform generations a root. Write \(p_{r,n}\) for the odd probability of root \(r\), with one unit per distinct current missing word. This probability includes the effects of the other roots. For a child group with \(j\) generations below it, its odd probability as a function of its parent's odd probability \(p\) is

\[
 f_j(p)=\tfrac13+\lambda_j p,\qquad
 \lambda_j=\frac{3z_j^2-1}{3(1+3z_j^2)}\in(0,\tfrac13).
\]

Here \(j\) is the height of the **child**, \(z_j=O_j/E_j\) counts relative fillings of its two sectors, and \(z_j\to\infty\). The same map applies in both histories and at every place of the indicated height. [One-replacement counts](proof.md#counts-through-one-replacement)

There is a common reference probability \(\pi_j\) for each height. In \(f_j\circ\cdots\circ f_{k-1}([0,1])\) the closed intervals are nested as \(k\) increases, and their lengths are at most \(3^{-(k-j)}\). Their single common point obeys \(\pi_j=f_j(\pi_{j+1})\). Also \(\pi_j\to 1/2\). Indeed

\[
 |f_i(1/2)-1/2|=\frac{1}{3(1+3z_i^2)} .
\]

The discrepancy at height \(j\) is at most \(\sum_{\ell\ge0}3^{-\ell}\sup_{i\ge j}|f_i(1/2)-1/2|\), which tends to zero. If \(p_{r,j,n}\) is the actual odd probability at a group of height \(j\) below \(r\), affine composition gives the exact identity

\[
 p_{r,j,n}-\pi_j
   =\left(\prod_{i=j}^{n-1}\lambda_i\right)(p_{r,n}-\pi_n).
\]

The product is positive. In the part containing the decision, the two limits of \(p_{r,n}\) for every matched root lie strictly on the same side of \(1/2\). In particular, at the last continuing six descended from \(T\) these limits are \(20/41\) and \(20/81\). Thus, for all sufficiently large \(n\), the sign on the right agrees between histories, simultaneously at all those roots. Every detached opening part has identical root distributions in the two histories, so its within-root entries agree directly. [Root probabilities after the four replacements](signs.md)

## Measurements at bounded and growing heights

For two different names of one terminal six, the exchange loss is zero. Their disagreement fraction is \(1/2+(1-p_{r,0,n})/30\). For names in different terminal sixes, each whole six can be complemented separately, so \(u=1/2\) and \(d=(1-h)/2\), where \(h\) is the probability that both marked bits can be flipped together.

Suppose the two terminal sixes first share an ancestor at height \(j\ge1\). Use \(E,O,F\) at height \(j-1\), where \(F\) counts even fillings whose marked letter can flip to an odd filling. The reverse flip gives the same count in the odd sector. Conditional on that ancestor being even or odd, respectively, the two-letter survival probabilities are

\[
 h_{\rm even}=\frac{2F^2 E}{E_j},\qquad
 h_{\rm odd}=\frac{2F^2(E+O)}{O_j}.
\]

At an even ancestor the unmarked third child must be even, and one of the two marked children is odd. At an odd ancestor either parity of the third child works, with two orientations of the marked parities in each case. In each counted filling the flip fixes every other descendant name. Consequently \(h=(1-p_{r,j,n})h_{\rm even}+p_{r,j,n}h_{\rm odd}\). Every entry at a fixed height is an affine function of the appropriate \(p_{r,j,n}\), with the same coefficients on both sides. It converges to the value obtained at \(\pi_j\). A constant function gives equality for every \(n\). A nonconstant one approaches its limit from the same strict side in both histories, by the sign identity. If the limit itself is a rounding boundary, the two entries therefore eventually occupy the same adjacent rounding interval.

For growing heights put \(\kappa=47/48\). In either parity the one-letter survival probability through \(j-1\) generations is at most \(\kappa^{j-1}\). Given the child parities the two marked children fill independently. Thus \(h\le\kappa^{2(j-1)}\). Across distinct roots the same argument conditional on all root parities gives \(h\le\kappa^{2n}\), even if the root parities are coupled. Fix \(b\ge1\) and choose \(J\) with \(\kappa^{2(J-1)}<2^{-b}\). For \(n\ge J\), every pair from different roots and every within-root pair with \(j\ge J\) has

\[
 \tfrac12-2^{-(b+1)}<d\le\tfrac12 .
\]

This entire interval rounds to \(1/2\). Only finitely many root and height choices with \(j<J\) remain, independent of \(n\). The fixed-height argument supplies one cutoff for all of them. Diagonal entries are identical. This proves the simultaneous whole-table claim, including exact ties. With \(r\) starting sixes, its inputs have \(6r\,3^n\) names. The cutoff can depend on the precision. Fixed-grid agreement for the preparation omitting the four extra replacements remains open.

Finally the two opposite \(V,W\) sectors after \(Y\) share an exterior with \(T\) even. The extra replacements have a filling at this \(T\) parity that works for both sectors. Every extra replacement also allows either entrance parity, so it preserves the two outcomes of the joint trial on \(W\). Following the same descendant marks as in the individual offer gives \(h_X=0<h_Y\) at every age. Hence \(d_X=1/2>d_Y\) on that named pair. Half-up rounding with \(b=0\) sends these entries to 1 and 0, respectively. An exact threshold at \(1/2\) sees the same distinction at every age. [Named offer and joint trial](proof.md#actual-permissions-on-the-last-descendants)
