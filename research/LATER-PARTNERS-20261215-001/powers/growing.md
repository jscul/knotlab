# How many exact powers the bounds can cover

[Fixed-list information](noise.md) · [Observed part supply](../audit/supply.md) · [Earlier orientations](washout.md) · [Size forecast](sizes.md)

Write \(\mathbf Y^{(d)}=(Y_2,\ldots,Y_{d+1})\), \(b=n+2\), and use natural logarithms for entropy. There are absolute constants \(C_0,C\) such that for \(b\ge \exp(C_0(d+1)^2)\),

\[
\begin{split}
 h(\mathbf Y^{(d)}\mid\mathcal F_n)
   &=-\tfrac{\alpha d}{2}\log b+O(d^4),\\
 h(\mathbf Y^{(d)}\mid B_n)
   &=-\tfrac{\alpha d}{2}\log b+O(d^4),\qquad
 |h(\mathbf Y^{(d)})|\le C d^4 .
\end{split}                                                     \tag{1}
\]

Thus the extra past information beyond sizes is at most \(C d^4\) bits, and the information that sizes or the entire history give about this realized vector is \((\alpha d/2)\log_2 b+O(d^4)\) bits. This identifies the leading term for \(d=o((\log b)^{1/3})\). For the fair orientations of the earlier dormant cells, either fixed-scale or geometric, there is a stronger conclusion on those choices. If \(d=d(n)=o(\sqrt{\log b})\), then

\[
   I(B;\mathbf Y^{(d)}\mid\mathcal O_n)
       \le b^{\,1/2-9\alpha/8+o(1)}=o(1)\quad\text{bits}.
                                                               \tag{2}
\]

The bounds concern a list of successive powers. The full anonymous limiting size list obeys a different bound on the counts and the individual slots. [Full-list bounds](washout.md#bounds-that-hold-for-the-full-anonymous-size-list)

## Size and gradient estimates with controlled constants

Choose the small-to-main ratio of each beta pair to be a fixed sufficiently small constant, allowing a fixed multiplicative width. The local square-sum good event and the one persistent size in the earlier proof give bounds on each local \(p\)-amplitude by \(c^p s^{p(1-\alpha)}\) and \(C^p s^{p(1-\alpha)}\), simultaneously for every \(p\ge2\). The exceptional probability remains \(O(1/s)\). Hence one fixed small-to-main ratio works in the derivative estimate for all these powers. With any common size scale \(L>0\), rescale row \(p\) by \(N^{p\alpha}/L^p\) and put \(r_\ell=s_\ell/L\). The rescaled matrix \(J\) has positive entries satisfying

\[
 e^{-C p}r_\ell^p\le J_{p,\ell}\le e^{C p}r_\ell^p,\qquad
       |\partial_{x_\ell}J_{p,\ell}|\le C p\,J_{p,\ell}.
                                                               \tag{3}
\]

For the last inequality, differentiate the two terms of the derivative in the beta interval. They are separated by at least a factor two, and both \(x_\ell\) and \(1-x_\ell\) are bounded below by positive constants for the chosen ratio. This bounds the absolute derivative by \(C p\) times the difference. The comparability bound in (3) also holds for separately averaged columns.

Take successive main size ratios at least \(\exp(A d)\) for a large fixed \(A\). In any full determinant or square minor, an adjacent inversion of the column assignment can be removed with a gain of at least \(10d\) in its term. Indeed the larger power differs by at least one, the main sizes have the stated separation, and the entry factors that change in the two rows cost at most \(\exp(C'(d+1))\). Therefore a term with \(k\) inversions is at most \((10d)^{-k}\) times the term of the sorted assignment. The sum of these factors over all permutations of at most \(d\) columns is bounded by \((1-1/(10d))^{-d}\): insert each new column in sequence and sum the generating powers for its possible new inversions. In particular the sum over nonsorted assignments is less than half the sorted term. This proves determinant dominance, and also the needed estimate for the averaged columns.

When all \(r_\ell\ge1\), every inverse entry of \(J\) is bounded by \(\exp(C d^2)\). For this, the size-only sorted products in a cofactor and in the full matrix have ratio at most one. If row \(i\) and column \(\ell\) are removed with \(i\le\ell\), the ratio is

\[
 r_\ell^{-p_\ell}\prod_{k=i}^{\ell-1} r_k^{p_{k+1}-p_k}
                      \le r_\ell^{-p_i}\le1 .
                                                               \tag{4}
\]

For \(i>\ell\), the ratio is \(r_\ell^{-p_\ell}\prod_{k=\ell+1}^i r_k^{p_{k-1}-p_k}\le1\). The row multipliers in (3) cost \(\exp(C\sum_i p_i)\), and the sum over cofactor terms and the determinant lower bound cost fixed factors in addition. Finally \(|\partial_{x_\ell}\log|\det J||\le C d\) since differentiation changes only column \(\ell\), every differentiated term costs at most \(C(d+1)\) times its original product, and the sum of absolute terms is at most a fixed multiple of the determinant. These estimates control the derivative of the transported density even with entries of \(J\) of very different sizes.

## Supply windows for this many powers

Let \(S=(b/(m+2))^\alpha\). Use main size centers between \(S e^{-C d^2}\) and \(S\), in successive ratios \(\exp(A'd)\), and a fixed smaller partner ratio at every center. Use one narrow relative width throughout, with \(A'\) large enough for the required separation even after this tolerance. The existing observed supply proof can be used with constants explicit for these windows. Its single prepared part, its internal eventual growth test with a fixed relative width, and the probability of that test are all fixed before choosing the windows. The new window centers require independent gamma numerators between \(\exp(-C'd^2)\) and a fixed upper bound. Each such multiplicative interval has probability at least \(c\exp(-C''d^2)\) for the fixed positive gamma shape, by integrating its density on the interval.

Start the dyadic scale tests at \(m_0=\lceil\exp(C_1(d+1)^2)\rceil\) with a sufficiently large fixed \(C_1\), and end by \(n^{1/4}\). For \(m\ge m_0\), each window has at least order \(m^{3/4}\) successful trials in mean, counting the independent fixed local-bank event and the small gamma intervals. The lower-tail errors from the \(2d\) windows are at most \(C d e^{-c m^{3/4}}\). The errors in the number of services received by those families have exponentially small bounds since their conditional mean is at least \(c(n-m)m^{-5/4}\). The common gamma denominator and the supply of the prepared parts at \(m\) are priced as in the fixed-window proof, with arbitrarily high fixed inverse power of \(m\) available there. Thus, for each fixed \(D\), the probability of failing to find sixteen blocks at any one tested scale is at most \(C_D(m+2)^{-D}\), with constants independent of \(d\) in this range. The same proof works at the single scale \(m=\lfloor n^{1/4}\rfloor\).

The first good scale has \(\mathbb E[\log(M_n+2);\text{success}]=O((d+1)^2)\) by summing the failures from \(m_0\) upward. Choose \(C_0\) large enough that the tests are nonempty and each selected main or partner size at \(n\) is at least \(b^{3\alpha/4-\varepsilon}\) for a fixed small \(\varepsilon>0\), for example \(\varepsilon=1/16\). Each of sixteen blocks then fails future viability with conditional probability \(O(d b^{-3\alpha/4+\varepsilon})\), independently across blocks before imposing the common denominator condition. Their simultaneous failure is \(O(b^{-5})\); the central beta and denominator errors meet the same bound. Thus the good flag and the dyadic exceptional-layer construction retain their claimed probability costs uniformly.

## Uniform entropy and forecast bounds

The determinant lower bound from (3) and domination is at least

\[
         e^{-C d^2}N^{-\sum_i p_i\alpha}\prod_\ell s_\ell^{p_\ell}
                                                               \tag{5}
\]

in original units. The product beta peak contributes at most \(\prod_\ell C\sqrt{s_\ell}\). In the good-data entropy calculation use
\(\log s_\ell\ge\alpha\log b-\alpha\log(M_n+2)-C d^2\).
This costs \(O(d^4)\) in the entropy after averaging the selected scale, since \(\sum_\ell p_\ell=O(d^2)\). Hold the tested dimension fixed at \(d\) across its later fallback cuts. The good density is bounded by \(\exp(Cd^2)b^{C d^2}\) uniformly, so the dyadic exceptional-layer cost is \(O(d^2 b^{-5}\log b)\) by the same entropy argument. The joint entropy lower bound in (1) follows.

For the other bound the constants in the [size-only absolute-error proof](sizes.md) can be taken to give

\[
     \mathbb E\left|Y_p-b^{-p\alpha}\sum_{s\in B_n}s^p\right|
                    \le e^{C p^3}b^{-\alpha/2}.
                                                               \tag{6}
\]

Here are the parameter charges. The Taylor constants of the wider \(p\)-power drift are at most \(p^2 e^{Cp}\), since the changed weight differs from the old weight by a bounded amount and the old weight is bounded below. The product error at each induction level is at most \(\exp(Cp^2/s)\) when started with size \(s\). Summing \(Q_{p-1}(j)/(N_jQ_p(j+1))\) uses a bound \(\exp(Cp^2/s)(N_j/s)^{-\alpha}/N_j\), whose sum is at most \(\exp(Cp^2)\) times a constant. The moment induction from power two therefore costs at most \(\exp(Cp^3)\). Real powers in the stock-error calculation follow by interpolation of adjacent moments, using the same bound with their next larger integer. The relative normalization error in the lower and upper local comparisons is bounded by \(\exp(Cp^2)/s\), from the same product estimate. Multiplying by initial weights to power \(p\) costs \(\exp(Cp)s^p\).

In the global tracking test choose cutoff \(K\) the smallest sufficiently large even threshold above a constant times \((p+3)\log b\). The existing uniform size test has probability at most \(C b^C e^{-cK}\) of failure, with absolute constants. Its weighted composition error uses \(\mathbb E \sum \sqrt{s}\|Z\|^2\le C(bK^{5/2}+b^{3\alpha/2})\), at most \(C(p+3)^{5/2}b^{3\alpha/2}\). The separate \(K\sum s^{p-1}\) stock error also fits (6), since \(3\alpha/2>1\) and \(b^{\alpha/2}\) dominates \(\log b\). Applying Cauchy at power \(2p-5/2\) uses a moment with parameter at most \(2p\), still bounded by \(\exp(Cp^3)\) times its stated power of \(b\). For the allocation term, the gamma bound for the beta moment of order \(2(p\alpha-1)\) adds at most \(\exp(Cp^2)\) to its constant. These charges give (6).

Compare with conditional product exponential errors at scales \(\exp(Cp^3)b^{-\alpha/2}\) for each coordinate. The sum of the log prefactors is \(O(d^4)\). This bounds conditional entropy from above even when only the present sizes are given. For the unconditional lower entropy use one fixed rank of order \(\exp(C_0(d+1)^2)\) and the joint lower bound just proved. The unconditional upper entropy follows from the product exponential reference with means \(\exp(Cp^3)\), which bound all unconditional coordinate means by the moment estimates. This proves (1).

## Quantitative washout in a growing list

For the translation comparison at fixed absolute rank \(n\), use the single scale \(m=\lfloor n^{1/4}\rfloor\) with \(S\asymp b^{3\alpha/4}\). Set \(L=cS e^{-C d^2}\) so that \(s_\ell/L\ge1\) and \(L\ge S e^{-C' d^2}\) for every chosen block. The bounds (3)–(4) replace the inverse and log-determinant bounds in the [variation proof](washout.md#the-translation-estimate-in-common-units). Beta peaks are at most \(C\sqrt S\). The sum of the partial gradient integrals and of the face terms costs at most \(\exp(Cd^2)\sqrt S\). In particular the face multiplier cancels the determinant, leaving the bounded \(J^{-T}\). A displacement \(w\) thus costs at most \(\exp(Cd^2)\sqrt S\sum_p N^{p\alpha}|w_p|/L^p\) in total variation, plus the omitted central-interval mass.

Using (6) of the [coupling calculation](washout.md#a-coupled-bit-independent-comparison), the average distance is bounded above by

\[
    O(b^{-5})+
      e^{C d^2}\sqrt{bS}\sum_{p=2}^{d+1}
                  e^{C p^3}\bigl(C\log(b)/L\bigr)^p.
                                                               \tag{7}
\]

The logarithm includes all geometric-scale cell sizes and also upper-bounds the fixed ones. For \(d=o(\sqrt{\log b})\), uniformly over the retained powers we have \(d^2=o(\log b)\) and \(p^3=p\,o(\log b)\). In particular \(L\ge b^{3\alpha/4-o(1)}\), and after inserting the factors in (7) the sum is bounded by a geometric sum with leading exponent at \(p=2\). The result is \(b^{1/2-9\alpha/8+o(1)}\). The count alphabet factor and binary-entropy term grow at most by logarithms, which preserves this exponent. This proves (2).

For any sequence of diverging dimensions, the information about the whole past and about sizes grows faster than \(\log n\) by monotonicity and the fixed-dimensional lower bounds. The variance and determinant estimates above give rates for an explicit smaller range, and the full-list count bound controls each labeled fair slot without an upper limit on the number of exact powers. The recovery of the counts from the complete size list remains open.

As an arithmetic check, for \(2\le d\le6\) I enumerated the inversion weights \((10d)^{-k}\) as rational numbers and checked the bound \((1-1/(10d))^{-d}<3/2\). I checked both cofactor index shifts on main sizes \(2,4,\ldots,2^d\) for every omitted row and column. The algebraic estimates above give the uniform bounds.
