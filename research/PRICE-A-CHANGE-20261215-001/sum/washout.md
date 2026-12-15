# One realized sum forgets the supplied fair orientations

[Fair ranked-history orbits](../../CHANGE-THE-LOSS-20261215-001/signal/supply.md#how-much-the-exact-forecast-remembers-beyond-the-permission-sizes) · [Independent beta smoothing check](../checks/noise.md) · [Moment and bank estimates](moments.md)

Use the original unrestricted drawing and its single realized global sum $Y$. In an orbit $\mathcal O_n$ of matched prefixes, let $B$ be the vector of the still-dormant switched orientations and $K$ their number. The observer receives the orbit, including which slots qualify, while their actual orientations are hidden. For the earlier fixed stock scale,

\[
            I(B;Y\mid\mathcal O_n)=O_D(n^{-(1-\alpha)}\log(n+2))=o(1).
\tag{1}
\]

The same argument for the earlier geometric list of $O(\log\log n)$ scales, with preparation size $D\le C\log(n+2)/\log\log(n+3)$, gives $O(n^{-(1-\alpha)}\log(n+2)\log\log(n+3))$. The equal-price orbit comparison and its selection through rank $n$ must be used at each scale. No actual later favorable draw or auxiliary time is disclosed in that selection.

## Why the secret can be treated as small

Given the orbit, the bits are independent and fair. At a given scale all accepted cells have the same whole size. At either particular orientation their complete local states agree up to renaming across sites of that scale. The shares allocated to those sites are exchangeable, and their internal futures are conditionally independent. Since the observed square sum uses no part labels, its conditional law given all the bits depends only on the number $Z_D$ of ones at each scale. In particular, even if the vector labels are known after giving the orbit,

\[
           I(B;Y\mid\mathcal O_n)=I((Z_D)_D;Y\mid\mathcal O_n).
\tag{2}
\]

The count alphabet has at most $(N+1)^L$ values for $L$ scales and $N=4(n+2)$. This allows a polynomial total variation bound to give vanishing information. A bound using the full orientation alphabet would lose this property. The same conclusion about the orientation values holds on conditioning just on the current sizes and the list of counts $K_D$ of available slots **per scale**. Given those slot counts the fair vector is independent of the orbit, and the current sizes are determined by it, so granting the orbit can only increase that conditional information. If the slot counts are themselves unknown, the result concerns the orientation information conditional on them.

## Translation of the future allocation noise

Use the bank supply argument at $m=\lfloor n^{1/2}\rfloor$. It applies at this scale since $m\exp(-c n/m)$ is negligible and its proof uses the same fixed preparations and allocation estimates. With failure $O(n^{-(1-\alpha)})$ there are two suitable current parts of sizes comparable to $S\asymp n^{\alpha/2}$ and with a sufficiently large fixed size ratio. Both are outside the completed cells, whose sizes are at most polylogarithmic. Choose by the observed stock and size conditions on the eligible large parts. Their histories after the slot-selection cut lie outside every switched family, and the history before that cut is common to the orbit.

Condition on future local amplitudes and allocation data except the ratio $X$ between those parts. Apply the same high-probability inequalities for their local amplitudes and total share $T$ as in the [entropy proof](entropy.md#a-reliable-nonzero-slope). Conditional on this data, except on a further event of probability $O(1/S)$, the large-pair contribution is $F(X)=T^q\phi(X)$ with $F'(x)\ge c S^2/N^q$ on a fixed neighborhood $I$ of its beta mean. The beta density has peak $M=O(\sqrt S)$ and its mass outside $I$ is $O(1/S)$.

For a shift $u$, retain the beta mass only on $I$. Its pushforward density has bounded variation at most $C M/\inf_I F'$. This follows from unimodality of the beta density and monotonicity of $1/F'$ on $I$, with the two support endpoints contributing at most $2M/\inf_I F'$. Translation of a density with bounded variation costs at most its variation times the absolute displacement in $L^1$. Including the omitted mass before and after translation gives

\[
 d_{\rm TV}(\mathcal L(F(X)+u),\mathcal L(F(X)))
       \le C N^q |u|/S^{3/2}+O(1/S).
\tag{3}
\]

This linear bound uses the separated size scales and the corresponding nonzero slope. The [different bound without slope separation](../checks/noise.md#proof-of-the-translation-bound) also suffices for washout. For that bound choose $m=\lfloor n^{1/4}\rfloor$, use $S\asymp n^{3\alpha/4}$ and the modulus $C N^{q/2}\sqrt{|u|/S}$. The weaker rate is still polynomial because $3\alpha/4>1/2$.

## Compare to a bit-independent sum

For each switched family $j$, generate potential local futures with amplitudes $A_j(0),A_j(1)$, with their correct laws and independently of the bit used to select one. This is a coupling of possible future observations. Sample the family allocations with the original Dirichlet parameters. Reveal both potential local futures, the other local futures and all shares except $X$ for the purpose of the translation estimate. This revelation is independent of the bits given the orbit. The true switched contribution is $\sum_j P_j^q A_j(B_j)$. For the comparator replace it by its conditional mean $\tfrac12\sum_jP_j^q(A_j(0)+A_j(1))$. All other parts and the allocation noise are kept. Given the orbit the comparator is independent of $B$.

Write $\Delta$ for the difference between the true and comparator switched contributions. Averaging the fair conditional variances, using (1) in the [moment record](moments.md#a-uniform-second-moment-and-a-concentrated-upper-size-bound), gives

\[
 \mathbb E\Delta^2
 \le C\sum_j\mathbb E P_j^{2q}\,s_j^{4-2q}
 \le C N^{-2q}\,\mathbb E\sum_j s_j^4,
\]

where $s_j$ is the size of switch family $j$. The Dirichlet moment is $(s_j/4)_{2q}/(N/4)_{2q}$ with rising gamma ratios. There are at most $O(n)$ cells and $s_j$ is constant at a fixed scale, or $O(\log(n+2))$ for the geometric list. Thus $\mathbb E|\Delta|\le C\sqrt n\,N^{-q}$ times at most $(\log(n+2))^2$. Integrating (3) over this coupled displacement gives the good-data total variation error $O(n^{1/2-3\alpha/4}(\log(n+2))^2)+O(n^{-\alpha/2})$. At the exceptional data use the upper bound one on total variation. Since $\alpha>6/7$, the combined average error is $O(n^{-(1-\alpha)})$. The comparison averages over all the extra disclosure so the original experiment still has just one scalar.

For completeness, conditioning on the orbit, let $\delta$ be the total variation difference between the joint law of counts and the actual scalar and the joint law with the bit-independent comparator. Two laws at distance $\delta$ share a common component of mass $1-\delta$. Splitting each law using a binary indicator for its remaining $\delta$ component changes conditional entropy by at most $h_2(\delta)$. The two remaining conditional count entropies differ by at most the logarithm of the count alphabet size. The conditional mutual information is therefore at most $\delta L\log_2(N+1)+h_2(\delta)$. Average over the orbit and use concavity of binary entropy and the polynomial error above. This proves (1), including the geometric-list variant.

The fixed-scale mean forecast remembers the binomial count to logarithmic entropy at unit resolution, while the single global realization has vanishing information about the same fresh orientations given their orbit. The earlier realized-scalar positive control supplies the boundary of one prepared family and uses widely spaced preparations. Its sample omits arbitrary unknown exterior contribution, so it is a distinct observation.
