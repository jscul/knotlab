# Several realized powers lose the earlier fair orientations

[Test](switch-plan.md) · [Earlier scalar result](../../PRICE-A-CHANGE-20261215-001/sum/washout.md) · [Joint inverse and density](noise.md)

Use the unchanged unrestricted drawing, and the earlier matched classes \(\mathcal O_n\) of ranked prefixes with disjoint dormant cells of either orientation. Conditional on the class, the original orientations \(B\) are independent fair bits. Each source's issue has already been spent, and the class is chosen through the observed rank using equal-price histories. An observer gets the class and the anonymous realized vector \(\mathbf Y\) of a fixed list of integer powers \(p\ge2\). Put \(p_*=\min p\). The information about these orientations tends to zero. Quantitatively, it is

\[
 \begin{cases}
 O\big(n^{1/2-\alpha(p_*-1/2)}\log(n+2)\big)
    &\text{for one fixed stock scale},\\
 O\big(n^{1/2-\alpha(p_*-1/2)}
               (\log(n+2))^{p_*+1}\log\log(n+3)\big)
    &\text{for the earlier geometric list}.
 \end{cases}                                                     \tag{1}
\]

The constants depend on the fixed powers. This applies to the full orientation vector and allows arbitrary outside work. The separate calculation for an increasing list of powers is in the [growing-list proof](growing.md).

## The translation estimate in common units

Use the separated observed blocks, all of whose parts are much larger than the at most polylogarithmic-size switched families. Their selection through rank \(n\) and the realized history of each candidate part are constant on the matched class. Indeed the histories before the original candidate-slot cut agree, and the later differences are confined to the disjoint small switched families. The selected gamma totals and potential local future outcomes can be exposed outside the translated noise. Let \(S\) be the common size order in one selected block, \(S\asymp((n+2)/(M_n+2))^\alpha\). Each of its \(2d\) sizes lies between fixed multiples of \(S\). For good amplitude and gamma-total data, leave the \(d\) internal beta ratios hidden. In the translation argument keep their full law and charge the mass \(O(e^{-cS})\) outside the central rectangle.

Scale row \(i\) of the block contribution by \(N^{p_i\alpha}/S^{p_i}\), and call the resulting map of the ratios \(f\), with derivative matrix \(J\). In these units the entries and first coordinate derivatives of \(J\) are uniformly bounded on the rectangle. The determinant lower bound and the averaged-column proof give a uniformly bounded \(J^{-1}\) and a globally Lipschitz inverse there. Also \(\nabla\log|\det J|\) is uniformly bounded. These bounds depend on the fixed powers and chosen ratios.

On the rectangle write \(g(x)\) for the product of the original beta densities, without renormalizing. Its partial derivatives have integrals \(O(\sqrt S)\), using unimodality and the peak bound of each one-dimensional beta. The pushforward density \(u=f_*g\) has values \(g(x)/|\det J(x)|\) at \(f(x)\). The integral of its absolute gradient in the image is at most

\[
 C\int_{\mathrm{rectangle}}
         \bigl(|\nabla g|+g\,|\nabla\log|\det J||\bigr)\,dx
                 \le C\sqrt S.
                                                               \tag{2}
\]

On each image of a face normal to coordinate \(\ell\), the surface measure multiplier is \(|\det J|\,|J^{-T}e_\ell|\). Multiplying by the density cancels the determinant. The face contribution to the variation of the density extended by zero is thus bounded by \(C\) times the beta density at that face, or \(C\sqrt S\) after summing the finitely many faces. This proves a total variation bound on its distributional first derivatives. For a density with such a gradient bound, its \(L^1\) translation difference is at most the bound times the displacement. This follows by integrating the line derivative for a smooth approximation and then taking the approximation in \(L^1\).

Putting back the omitted beta mass, translation in the original units by \(w\) costs at most

\[
 C\sqrt S\sum_i N^{p_i\alpha}|w_i|/S^{p_i}+C e^{-cS}
                                                               \tag{3}
\]

in total variation distance. The constants in this derivation will also be used below with explicit control as the exponent list grows.

## A coupled bit-independent comparison

For each switched family of size \(s_h\), generate two possible internal ranked futures, one for each orientation. Keep the correct joint law of each local vector and the same allocation \(P_h\) for both orientations. Conditional on the class, these disclosures are independent of the fair choices. Replace the switched contribution by the mean of its two possible vector values conditional on these disclosed futures and shares. Keep the other contributions, including the block noise, fixed under the coupling. The resulting vector is independent of the orientation bits given the class.

The displacement \(\Delta_p\) for power \(p\) is a sum of conditionally independent centered terms with weights \(P_h^{p\alpha}\). We use the uniform local moment

\[
     \mathbb E Y_{p,s}^2 \le \exp(Cp^3)s^{2p(1-\alpha)}
                      \qquad(p\ge2\text{ integer}).             \tag{4}
\]

To check the constant in (4), set \(F=\sum V^2\) in the wider accounting. Its dominating one-step value \(F_*'\) from the [scalar moment proof](../../PRICE-A-CHANGE-20261215-001/sum/moments.md#a-uniform-second-moment-and-a-concentrated-upper-size-bound) satisfies \(|F_*'-F|\le C\sqrt F\), absorbing the additive constant since a nonempty family has \(F\ge1/25\). Also \(\mathbb E_j(F_*'-F)\le 2\lambda F/N_j+C\). For integer \(r\), Taylor expansion about \(F\), with \(F_*'\le C_0 F\), gives

\[
 \mathbb E_j (F')^r
      \le (1+2r\lambda/N_j)F^r+C_r F^{r-1},
        \qquad C_r\le r^2 e^{Cr}.
                                                               \tag{5}
\]

Here \(N_j=s+4j\) is the local family size. The product for the \(r\)-th moment differs from \((N_j/s)^{2r\alpha}\) by a factor between \(\exp(-Cr^2/s)\) and \(\exp(Cr^2/s)\), by summing the squared logarithmic errors. Dividing (5) by this product and inducting uses the summable ratio bounded by \(\exp(Cr^2/s)(N_j/s)^{-2\alpha}\). Its sum is at most \(\exp(Cr^2)O(s)\). Starting from \(F_0^r\le s^{2r}\) gives a moment bound \(\exp(Cr^3)s^{2r}(N_j/s)^{2r\alpha}\) for all \(j\). Apply Fatou with the rough size comparison \(c\le10V\), and \(Y_{p,s}^2\le Y_{2,s}^{p}\). This proves (4), including for a family that already has several parts.

The beta allocation moment of order \(2p\alpha\) is bounded by \(\exp(Cp^2)(s_h/N)^{2p\alpha}\). For example, divide the gamma moment of a numerator by the gamma moment of the total using independence of the total and the proportions. Bound the former by its next integer moment via Hölder, and bound the denominator below by Jensen. Therefore

\[
     \mathbb E[|\Delta_p|^2\mid\mathcal O_n]
       \le \exp(Cp^3) N^{-2p\alpha}\sum_h s_h^{2p}.             \tag{6}
\]

There are at most \(O(n)\) distinct cells. In the fixed-scale case \(s_h\) is constant, and for the geometric list \(s_h=O(\log(n+2))\). Both bounds are uniform over the matched classes. The observable depends on the amounts of unrestricted later work in the cells, and (6) prices those random allocations.

## From the coupling to the orientation counts

Conditional on the matched class, replacing the bits by any permutation within a scale does not change the joint law of the anonymous observable. The local states match within each orientation and scale, their future histories are independent, and the shares of equal-size cells are exchangeable. It is therefore enough to compare the count at each scale. There are at most \((N+1)^L\) count vectors for \(L\) scales. These claims also hold for the whole anonymous size list.

For fixed powers the earliest successful scale \(M_n\) in the block test has uniformly bounded moments of every fixed order on success. Indeed, its tail at a tested dyadic \(m\) is bounded by failure of the size supply there, which decays faster than any fixed power of \(m\). Use (6), conditional on the class, in (3) and then average \((M_n+2)^{\alpha(p-1/2)}\). On the exceptional data take the upper bound one on total variation, using as high a polynomial reliability as needed through the observed supply and a larger fixed number of blocks. The bad local data tests occur independently across unnormalized blocks, and exponential denominator and central-interval tails remain. This yields average distance \(O(n^{1/2-\alpha(p_*-1/2)})\) for the joint law of the counts and the true vector from the joint law with the bit-independent comparator. The geometric list adds a factor \((\log(n+2))^{p_*}\): for the fixed list of powers any larger exponent of the logarithm is offset by a strictly smaller power of \(n\) for its coordinate.

For a discrete count alphabet of size \(A\), if two joint laws with common count marginal have total variation distance \(\delta\), their conditional count entropies differ by at most \(\delta\log_2 A + h_2(\delta)\). To see this, decompose the laws into their common component and distinct components of mass \(\delta\); the indicator of the component changes the conditional entropy by at most \(h_2(\delta)\). Average over classes and use concavity of the binary entropy. With \(A\le (N+1)^L\) and the independence of the comparator, this proves (1).

## Bounds that hold for the full anonymous size list

For each scale with \(K>0\) fair slots, let \(Z\) be its orientation count. Even seeing the complete anonymous limiting size list informs the orientation vector only through these counts, by the same permutation argument. A specified slot at that scale has posterior probability \(Z/K\) of orientation one given the count and the matched class. Using \(\log u\le u-1\) gives

\[
 I(B_{\rm slot};\text{whole list}\mid\mathcal O_n=o)
  \le \frac{4}{\log 2}\,\mathbb E\big[(Z/K-1/2)^2\mid o\big]
  =\frac{1}{K\log 2}\ \text{bits}.                             \tag{7}
\]

The slot can be chosen using the supplied class. A joint decoder can improve its average fraction of correct slot labels by at most \(1/(2\sqrt K)\), since even with the count its best marginal guess has accuracy \(1/2+|Z/K-1/2|\). The information about the whole vector of bits per scale is at most the binomial count entropy, bounded by \(\tfrac12\log_2(K+1)+O(1)\). For example, add an independent uniform variable on an interval of length one to the integer count and use the Gaussian entropy bound at its variance \(K/4+1/12\). These bounds apply after spending the original issue and after unrestricted subsequent growth. They leave open how much of the counts themselves the whole list reveals.

The list of all integer power sums determines the complete anonymous limiting size list. The largest remaining size is the limit of the \(p\)-th roots of the remaining \(p\)-sums as \(p\to\infty\), since the sizes have finite square sum. Subtract its powers and repeat, using repeated removal if a size has multiplicity. Thus (7) applies even to all exact power readings. For any fixed rank \(n\), information from the finite power vectors increases to that from the whole size list, by convergence of conditional probabilities of the finitely many pasts. The finite-vector washout statement takes a limit in \(n\) and the full-list count bound allows count information to remain.
