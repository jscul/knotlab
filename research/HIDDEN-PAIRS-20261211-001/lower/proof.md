# How many full observations a hidden change can require

Let \(n\) count physical knots. There are constants \(c_0>0\) and \(n_0\) such that, for every \(n\ge n_0\) and \(0<\delta\le 1/3\), an estimator recovering the labelled visible incidence with success at least \(1-\delta\) on every admissible history with \(n\) knots needs at least
\[
  c_0\, n^{\,2\log_2(65/2)}\log(1/\delta)
\]
independent observations. Each observation contains every visible letter of a uniformly sampled complete allowed assignment. The bound holds even if the four named parts in the construction, their entire internal incidences and their groups of visible letters are disclosed in advance. Only their arrangement at two hidden knots is left to learn. The argument compares the full laws of the observations and applies to every estimator. The model, weighting and target are those of the [frozen instrument](../instrument.md).

## Counts passed through one pair

Write \(++,+-,-+,--\) for the four assignments to an ordered pair. The order only indexes the four assignments. At a physical knot divide the six positions into three pairs, using shared pairs and pairing any remaining visible positions. The knot allows an odd number of mixed pairs, or six letters all equal.

Consider a part entered through one pair. For a fixed observation of all the visible letters in the part let \(F(u)\) count its allowed completions at entering assignment \(u\). A bare visible pair contributes \(F(u)={\bf1}_{u=\mathrm{observation}}\). Define
\[
 E=(F(++)+F(--))/2,\quad M=(F(+-)+F(-+))/2,\quad
 D=(F(++)-F(--))/2 .
\]
When a knot joins two children, an entering mixed pair allows both children equal or both mixed. An entering \(++\) or \(--\) allows one child mixed and the other equal, together with the single constant case of its own sign. Summing the child counts gives
\[
 \begin{aligned}
 E'&=E_1E_2+4(E_1M_2+M_1E_2)+D_1D_2,\\
 M'&=4(E_1E_2+M_1M_2),\\
 D'&=E_1D_2+D_1E_2 .
 \end{aligned}                                                    \tag{1}
\]
In particular the two entering mixed assignments have identical counts at any genuine knot. A bare visible pair can distinguish the two mixed assignments, but only their sum occurs in (1).

Set
\[
 z=(1+\sqrt{65})/8,\quad k=1/z,\quad \epsilon=1/(4z),\quad c=k/z .
\]
Then \(z-k=1/4\) and \(z+k=\sqrt{65}/4\). For each visible word let
\[
 Q=E+kM,\quad t=(E-zM)/Q,\quad d=D/Q,\quad
 a=E/Q=(z+kt)/(z+k),\quad b=M/Q=(1-t)/(z+k).
\]
Here \(|d|\le a\le1\) and \(-z^2\le t\le1\). Substitution into (1) gives
\[
 \begin{aligned}
 Q'&=4zQ_1Q_2(1+\epsilon d_1d_2),\\
 t'&=\frac{-ct_1t_2+\epsilon d_1d_2}{1+\epsilon d_1d_2},&
 d'&=\frac{\epsilon(a_1d_2+a_2d_1)}{1+\epsilon d_1d_2}.
 \end{aligned}                                                     \tag{2}
\]
At a bare pair \(Q>0\) for every word. The first identity, with \(1-\epsilon>0\), preserves positivity. At each part take the reference law \(\nu\) on its words proportional to \(Q\). Simultaneously complementing all letters preserves \(Q,t,a,b\) and negates \(d\). Consequently \(\mathbb E_\nu d=\mathbb E_\nu(td)=\mathbb E_\nu(ad)=0\). Under the two children's independent reference laws the mean of \(1+\epsilon d_1d_2\) is one. The reference law of the combined word therefore has exactly this density relative to their product. The two children may have different shapes.

## Uniform bounds through many common levels

Take the base class of parts to consist of a bare visible pair and a single knot with two bare visible pairs. At level \(h+1\) a knot may combine any two level-\(h\) parts. Thus substitutions at any subset of the original leaves are included. Let \(v_h,s_h,T_h,\tau_h\) be the suprema over level-\(h\) parts of \(\|d\|_\infty,\ \mathbb E_\nu d^2,\ \mathbb E_\nu|t|,\ \mathbb E_\nu t^2\), respectively. We will prove
\[
 v_h\le\rho^h,\qquad s_h\le C\lambda^h,\qquad
 \tau_h\le C\lambda^{2h},\qquad
 \rho=\frac{2\epsilon}{1-\epsilon}=\frac z2<0.57,\quad \lambda=\frac{2}{65}. \tag{3}
\]
Constants do not depend on the substitutions.

The last formula of (2) gives \(v_{h+1}\le\rho v_h\), starting with \(v_0\le1\). For the same formula squared, the change of reference law cancels one denominator. Bound the remaining reciprocal by \(1/(1-\epsilon v_h^2)\) before expanding the nonnegative squared numerator. The cross term in its independent expectation vanishes since each \(\mathbb E_\nu(ad)=0\). Thus
\[
 s_{h+1}\le \frac{\epsilon^2}{1-\epsilon v_h^2}
 \sup_{1,2}\left(\mathbb E a_1^2\,\mathbb E d_2^2+
                  \mathbb E a_2^2\,\mathbb E d_1^2\right)
 \le q s_h,\qquad q=\frac{2\epsilon^2}{1-\epsilon}=\frac18.        \tag{4}
\]
Children's expectations use their own reference laws. From \(s_0\le1\) this already gives \(s_h\le q^h\).

At a bare pair the two equal words have \(Q=1/2,t=1,d=\pm1\). The two mixed words have \(Q=k/2,t=-z^2,d=0\). Hence \(\mathbb E|t|=z\) and \(\mathbb E|d|=\mathbb E d^2=1/(1+k)\). From (2), after cancelling the denominator against the reference density,
\[
 \mathbb E|t'|\le c\,\mathbb E|t_1|\,\mathbb E|t_2|
                   +\epsilon\,\mathbb E|d_1|\,\mathbb E|d_2|.       \tag{5}
\]
A single knot above two bare pairs has \(\mathbb E|t|\le 1+\epsilon/(1+k)^2<1.07<z\). By (4) its \(\mathbb E|d|\le\sqrt{q/(1+k)}<1/(1+k)\). The two base types therefore give \(T_0\le z\) and the same upper bound \(1/(1+k)\) on \(\mathbb E|d|\). Applying (5) once more gives \(T_1<1.07\) even with different base types. Thereafter
\[
 T_{h+1}\le cT_h^2+\epsilon s_h .
\]
Since \(1.07c<0.84\), \(\epsilon<0.222\) and \(s_h\le0.13^h\), the bound \(T_h\le1.07\) persists for \(h\ge1\), and \(T_{h+1}\le0.84 T_h+0.222(0.13)^h\). Summing this inequality gives \(\sum_h T_h<\infty\).

Set \(a_*=z/(z+k)\). The displayed expression for \(a\) and boundedness of \(t\) give \(\mathbb E a^2\le a_*^2+C T_h\). Returning to (4),
\[
 s_{h+1}\le \lambda(1+C T_h+C\rho^{2h})s_h,\qquad
 \lambda=2\epsilon^2a_*^2=2/65.
\]
The product of the parenthetical factors is bounded by the exponential of the sum of their deviations from one. This proves the bound for \(s_h\) with its exact exponential base.

Finally \(\tau_h\le z^2 T_h\to0\). Square the formula for \(t'\) in (2), change reference law and bound the denominator before expanding the numerator, as in (4). This time the cross term vanishes because \(\mathbb E(td)=0\). It follows that
\[
 \tau_{h+1}\le
 \frac{c^2\tau_h^2+\epsilon^2 s_h^2}{1-\epsilon v_h^2}.
\]
For all sufficiently large \(h\) the first term including the reciprocal is at most \((\lambda^2/2)\tau_h\). The second is at most \(C\lambda^{2h}\). Dividing by \(\lambda^{2(h+1)}\) gives a recursion with coefficient \(1/2\) and bounded additive term. This proves (3).

## Changing the arrangement of four parts

Use the same four level-\(h\) parts, indexed \(1,2,3,4\), in each candidate. The two middle knots share a pair. One candidate attaches \(1,2\) to one knot and \(3,4\) to the other. The second attaches \(1,3\) and \(2,4\). Under the product \(\nu=\bigotimes_i\nu_i\) define
\[
 \begin{aligned}
 e_{ij}&=a_i a_j+4(a_i b_j+b_i a_j)+d_i d_j,\\
 m_{ij}&=4(a_i a_j+b_i b_j),&
 j_{ij}&=a_i d_j+d_i a_j,\\
 G_{ij|kl}&=e_{ij}e_{kl}+m_{ij}m_{kl}+j_{ij}j_{kl}.
 \end{aligned}
\]
By (1), summing over the four assignments of the middle shared pair gives exactly \(2(\prod_i Q_i)G_{ij|kl}\) complete allowed assignments for the observed word. In particular these polynomials are nonnegative on the words. The visible law has density \(G_{ij|kl}/\mathbb E_\nu G_{ij|kl}\) relative to \(\nu\).

To check the cancellation, set all \(d_i=0\) and expand the expression for \(G\). Choose one of \(a_i,b_i\) in each part. For \(0,1,2,3,4\) choices of \(b_i\), respectively, the coefficient of the resulting monomial is \(17,4,16,0,16\), independent of the particular indices or arrangement. All remaining monomials contain \(d\)'s from at least two distinct parts. The polynomial uses each part only once in each monomial, and each of \(a,b,d\) is uniformly bounded. Under the product reference law every term containing \(d\) has mean zero. Consequently the two arrangements, denoted \(A,B\), have a common normalizer \(N=\mathbb E_\nu G_A=\mathbb E_\nu G_B\). Summing the squared monomials and using independence between distinct parts gives
\[
 \mathbb E_\nu(G_A-G_B)^2\le
 C\sum_{i<j}\mathbb E_{\nu_i}d_i^2\,\mathbb E_{\nu_j}d_j^2
 \le C\lambda^{2h}.                                                \tag{6}
\]

At \(t_i=d_i=0\) all \(a_i=a_*>0\), \(b_i=1/(z+k)>0\), and both polynomials have strictly positive values. By continuity, for a fixed small \(\eta>0\) and all large \(h\), both are bounded below by a fixed positive constant whenever \(\max_i|t_i|\le\eta\). Here (3) supplies the required uniform smallness of the \(d_i\). The complementary event has reference probability at most \(4\tau_h/\eta^2=O(\lambda^{2h})\). The polynomials are uniformly bounded everywhere, and the good event bounds \(N\) away from zero. On the good event divide \((G_A-G_B)^2\) by \((\sqrt{G_A}+\sqrt{G_B})^2\). On its complement use \((\sqrt{G_A}-\sqrt{G_B})^2\le G_A+G_B\). From (6) the complete visible laws satisfy
\[
 H^2(P_A,P_B):=1-\sum_x\sqrt{P_A(x)P_B(x)}
 =\frac{\mathbb E_\nu(\sqrt{G_A}-\sqrt{G_B})^2}{2N}
 \le C\lambda^{2h}.                                                \tag{7}
\]
This last division is restricted to words for which a positive denominator is known. The estimate permits zero completion counts on the remaining words.

A direct finite check shows why zeros matter. For four bare pairs, enumerate their \(4^4\) possible observed words and the four assignments of the middle pair. The two completion counts \((2G_A\prod_iQ_i,2G_B\prod_iQ_i)\) take values \((0,0),(0,1),(1,0),(1,1),(2,2),(3,3)\) with frequencies \(80,16,16,16,126,2\), respectively. Each history has 290 complete assignments. Their affinity is \(274/290\). Enumeration over every spent-pair assignment also agrees with (1) for both switches at six knots and at seven knots with the first bare pair extended. In each case the check used the four words with every pair of the same type, then 24 and 12 further words, respectively, drawn successively by Python's \(\mathtt{Random(418).randrange(4)}\) with a single generator. The mathematical bounds use (1)–(7).

## Every sufficiently large prescribed size

With bare pairs at its base, a level-\(h\) part uses \(2^h-1\) physical knots and ends in \(2^h\) visible pairs. The four parts with their two middle knots use \(4\cdot2^h-2\) knots. Replacing one bare pair by a knot with two new bare pairs adds exactly one knot. Given \(n\), choose
\[
 h=\left\lfloor\log_2((n+2)/4)\right\rfloor,\qquad
 r=n-(4\cdot2^h-2).
\]
Replace any \(r\) of the \(4\cdot2^h\) bare pairs in both arrangements, using the same spots. The bounds on \(h\) give \(0\le r<4\cdot2^h\). Both candidates have exactly \(n\) knots. The uniform bounds for the two base types already incorporate every new visible letter. There are \(2n+4\) visible letters, so parametrizing size by that number gives the same exponent.

To realize the candidates, start with one middle knot, write its middle neighbor, then build the four parts outward with parents written before children. Always spend two unused names from the same parent knot. Remaining names of a single maker belong to one set with every internal pair offered, including the new four at any birth. Thus each of the selected writes is legal at its own prefix. This uses the [six-name law's proved menu and maker provenance](../../SIX-CHOICES-20261211-001/proof/proof.md). For \(h\ge1\) both middle knots spend all their names. The four parts can receive the same birth order and fresh names in both histories. Switching which spent middle pairs were used changes none of the visible labels. Choosing a representative visible pair from each part distinguishes the two incidences. The subtree connecting the four representatives, after suppressing its degree-two vertices, groups \(1,2\) together in one incidence and \(1,3\) together in the other. Renaming spent names cannot exchange labelled representatives.

## Testing with all the observations

Write \(\mathcal A=\sum_x\sqrt{P_A(x)P_B(x)}\) for the affinity. With \(m\) independent observations the affinity is \(\mathcal A^m\) by factorization. Applying Cauchy–Schwarz to \(|p-q|=|\sqrt p-\sqrt q|(\sqrt p+\sqrt q)\) bounds the total variation of these product laws by \(\sqrt{1-\mathcal A^{2m}}\). An incidence estimator with error at most \(\delta\) on each candidate gives a test with the same error bound, hence their total variation must be at least \(1-2\delta\). Consequently
\[
 m\ge \frac{\log(1/[4\delta(1-\delta)])}{-2\log \mathcal A}.
\]
If \(\mathcal A=1\) no such test exists. Otherwise (7) bounds \(-\log\mathcal A\le C\lambda^{2h}\) for all sufficiently large \(h\). The numerator divided by \(\log(1/\delta)\) is positive and continuous on \(0<\delta\le1/3\) and tends to one at zero, hence has a positive uniform lower bound. Since \(2^h\) lies between fixed positive multiples of \(n\), the claimed lower bound follows. It establishes the power and a necessary small-error factor. A possible extra \(\log n\) for simultaneous reconstruction is outside this two-candidate comparison.
