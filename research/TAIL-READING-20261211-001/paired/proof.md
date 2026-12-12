# Loss of the whole distant observation on paired histories

**Theorem.** Fix an infinite history in which each new knot uses two names from one earlier maker. Use uniform complete assignments at free cutoffs and their limiting law \(\mu\). Suppose all arities are even, at least six, and bounded. For two possible assignments on the same finite chronological prefix, the total variation distance between their conditional laws on all sufficiently distant physical names tends to zero. For a fixed prefix the bound decreases geometrically in the number of included descendant levels, uniformly over the shapes of the parts. Consequently every event measurable outside each finite list of names has \(\mu\)-probability zero or one. No weighting on histories is required. [Fixed-order free limit and full support](../../LIMIT-WEIGHT-20261211-001/proof/proof.md)

For a fully spent history with a common number \(b_j\) of outgoing pairs at each of the \(N_j\) knots on level \(j\), the same question has an exact answer at any arity. Divergence of \(\sum_jN_j4^{-b_j}\) gives a trivial tail. Convergence gives an atomless sequence of signs readable beyond every finite list. The series also decides whether there are almost surely infinitely or finitely many constant knots, respectively.

Each child uses a disjoint pair of its maker's fresh names. Pair up any permanently unused names of that maker arbitrarily. Their number is even and the local constraint is symmetric in them. Every nonseed knot then has one entering pair and \(b=(r-2)/2\ge2\) outgoing pairs. At a permanently unused pair the descent ends. The seed has \(r/2\) pairs. These are labels for the calculation on the given history. Births that use different makers can join previously distinct descendant parts. A [separate proof for cross-use](../general/proof.md) applies when all but finitely many holders retain a permanently unspent name.

## What the outside can learn about one pair

Consider any finite truncation of such a descendant part. It may include arbitrarily many generations beyond the observation. At depth zero reveal the exact entering pair. At positive depth, if the pair has a child, reveal the depth-one-shorter observations in each of its outgoing parts. If it has no child, observe nothing there. Thus a pair that ends before the specified depth is integrated out. Given the exact pairs reached at the specified depth, the remaining descendant observations beyond those pairs can be generated without the original entering pair. This follows by conditioning in the finite complete count, since the different remaining parts have disjoint names apart from their own entering pairs.

Let \(F_j(o)\) be the number of allowed completions giving observation \(o\) when the entering pair is \(j\in\{00,01,10,11\}\). In particular, revealing that pair at depth zero gives
\[
 F_j(o)={\bf1}_{o=j}f_j,
\]
where \(f_j\) counts *all* its free continuations in the chosen truncation. Give \((j,o)\) probability proportional to \(F_j(o)\). Let \(\nu\) be its observation marginal, and use posterior probabilities given \(o\) on its support. Write \(p_+\) and \(p_-\) for the probabilities of \(00,11\), respectively, and put
\[
 y=\Pr(\mathrm{equal}\mid o)-\Pr(\mathrm{mixed}\mid o),\qquad
 d=p_+-p_-,\qquad p_\pm=(1+y)/4\ \pm d/2.
\]
A bar denotes expectation under \(\nu\). Complement symmetry gives \(\bar d=0\). The two unconditional mixed orientations have the same mass, as do the equal ones. At positive depth the two mixed orientations have identical conditional observation laws as well, since the present knot uses just their parity and a mixed input excludes the constant alternatives.

Use independent reference marginals from the \(b\) children, define \(Y=\prod_i y_i,\ C_\pm=\prod_i p_{i,\pm}\), and set \(C=(C_++C_-)/2\). For a mixed entering pair the permitted mass at the parent relative to the independent children's count is \((1+Y)/2\) because the outgoing mixed-pair count must be even. For an equal input of the specified orientation it is \((1-Y)/2+C_\pm\). The additional term is precisely the constant word of that orientation. Summing over the four possible inputs shows that the parent observation marginal has density \((1+C)/(1+\bar C)\) relative to the independent children. It also gives
\[
 y'=\frac{-Y+C}{1+C},\qquad d'=\frac{C_+-C_-}{2(1+C)}.                 \tag{1}
\]
Here \(\bar Y=\prod_i\bar y_i\) and \(\bar C=\prod_i\bar p_{i,+}=\prod_i\bar p_{i,-}\) are expectations under the independent product. In particular \(\bar y'=(-\bar Y+\bar C)/(1+\bar C)\). The reweighting is retained in every estimate below.

Write \(u=f_{00}/f_{01}\) for the ratio of free counts per specified pair word. Both counts are positive, since odd words can extend any input. At a bare end \(u=1\). In general \(\bar y=(u-1)/(u+1)\) and \(\bar p_\pm=u/(2(u+1))\). The unconditioned version of the same count gives
\[
 u'=\frac{1-\bar Y+2\bar C}{1+\bar Y}.
\]
Inductively \(1\le u\le5/4\). Indeed in this interval \(0\le\bar y\le1/9\), \(\bar y\le\bar p_\pm\), and \(1/4\le\bar p_\pm\le a=5/18\). Hence \(u'\ge1\) and \(u'\le1+2a^2<5/4\). This applies to every finite shape, including the counts that tilt the observed pairs at depth zero.

## A uniform contraction for all shapes

Let \(T_h,V_h,D_h\) be suprema over eligible finite parts and their arbitrary free continuations of
\[
 \mathbb E_\nu|y|,\qquad \mathbb E_\nu|y-\bar y|,\qquad
 \mathbb E_\nu|d|
\]
at observation depth \(h\). An absent child at positive depth gives \(y=d=0\). Fix an upper bound \(B\) on outgoing pair counts. When the exact outgoing pairs of a present child are observed, \(|Y|=1\). Except on the two constant outgoing lists, \(C=0\) and \(|y'|=1\). On each constant list \(Y=1,C=1/2\), so \(|y'|=1/3\). Each such list has product-reference probability \(\bar C\), with the two child orientations having equal total free counts. After reweighting,
\[
 \mathbb E_{\nu'}|y'|=\frac{1-\bar C}{1+\bar C},\qquad
 \bar C\ge4^{-b}.
\]
Consequently \(T_1\le (1-4^{-B})/(1+4^{-B})<1\). In particular, observing the first generation already loses information even when the number of its free continuations depends on its letters.

Equation (1) and the change of marginal now give
\[
 T_{h+1}\ \le\ f(T_h),\qquad
 f(t)=\frac{t^2+c}{1+c},\quad c=a^2 .
\]
This uses \(\mathbb E|Y|=\prod_i\mathbb E|y_i|\), \(b\ge2\), \(\bar C\le c\), and that \((t^2+x)/(1+x)\) increases with \(x\) for \(0\le t\le1\). For \(c<t<1\), \(f(t)<t\), and iteration from such a value converges to \(c\), the smaller of its fixed points. Thus \(T_h\le\theta=1/6\) after some \(h_0(B)\), and forever afterwards.

For \(h\ge h_0(B)\), telescope the products one child at a time. For \(Y-\bar Y\) all other factors have expected absolute value at most \(\theta\). For \(C_\pm-\bar C\) all other factors are nonnegative with expectations at most \(a\). The factors from different children are independent under the product reference. Consequently
\[
 \begin{aligned}
 \mathbb E|Y-\bar Y|&\le b\theta^{b-1}V_h,\\
 \mathbb E|C-\bar C|&\le b a^{b-1}(V_h/4+D_h/2),\\
 \mathbb E|C_+-C_-|&\le b a^{b-1}D_h .
 \end{aligned}                                                         \tag{2}
\]
For the last inequality replace \(p_{i,+}\) by \(p_{i,-}\), with difference \(d_i\). To obtain the centered parent estimate, multiply \(y'-\bar y'\) by \(1+C\). The numerator becomes \(-(Y-\bar Y)+(1-\bar y')(C-\bar C)\). Here \(0\le\bar y'\le1/9\). The observation density cancels the same \(1+C\) when taking absolute means. The largest values of \(b\theta^{b-1}\) and \(ba^{b-1}\) for integer \(b\ge2\) are attained at \(b=2\). Equations (1) and (2) give
\[
 V_{h+1}\le(17/36)V_h+(5/18)D_h,\qquad
 D_{h+1}\le(5/18)D_h .
\]
It follows that \(V_{h+1}+2D_{h+1}\le(17/36)(V_h+2D_h)\). These are error estimates for the full observed word, independent of its length.

The conditional density of the observation at entering word \(j\) relative to \(\nu\) is \(\Pr(j\mid o)/\Pr(j)\). The smallest of the four input probabilities is at least \(2/9\). At positive depth the individual mixed posteriors equal \((1-y)/4\), and the equal ones are \(p_\pm\). Thus the total variation from \(\nu\) for any one conditional law is at most \((9/4)(V_h/4+D_h/2)\). Any two of the four conditional laws on the entire observed word differ by at most \(C_B(17/36)^h\). Additional letters beyond those observations have a common conditional law given the frontier, so observing them along with the frontier cannot enlarge the bound.

## From descendant levels to all distant physical names

Fix a finite chronological prefix and two allowed full assignments on its names. Only finitely many pairs join that prefix to further knots. Given either assignment, in any later chronological free cutoff its different remaining parts are independent uniform completions conditional on their own entering pairs. This is an exact count: the sets of possible fillings are a Cartesian product once those joining names are fixed.

Include in a finite list the whole prefix and all pairs strictly before depth \(h\) on the joining descents, including every permanently unspent name at those levels. Here the joining pairs have depth zero. The list is finite. Every remaining name is in the depth-\(h\) list or in a descendant part beyond it. A part ending early contributes nothing outside the list. Thus any finite observation on the remaining names has conditional variation at most \(k C_B(17/36)^h\), where \(k\) is the number of joining pairs. This follows by the product bound, obtained by changing one factor at a time, and then forgetting any unobserved letters. The estimate is uniform in all sufficiently large chronological cutoffs. Cylinder probabilities converge and the two prefix probabilities are positive, so it passes to the conditional free limits. The same estimate holds for every event on the whole infinite remainder. Indeed under the sum of the two conditional laws the events approximable in measure by finite-coordinate events form a sigma algebra containing all the outside cylinders.

For any tail event the two conditional probabilities therefore agree. This holds for every possible prefix assignment and every prefix, so the event is independent of every finite cylinder. Applying the same finite-event approximation to the event itself gives probability equal to its square. The finite lists can be included in sufficiently late chronological prefixes, although there is no rate in the number of births from this comparison. If later observations include occurrences as well as newly made names, pass also beyond the last occurrence of each name in the finite list. Every physical name occurs at most twice.

## Some histories of unbounded arity

Number knots by their descendant depth from the seed for this comparison only. Let \(B_L\) be the largest number of outgoing pairs at a knot of depth \(L\), a finite maximum on each level. A sufficient condition for the same tail conclusion is
\[
  \liminf_{L\to\infty} \frac{B_L}{L}
    <\frac{\log(2/(1+c))}{\log4},\qquad c=(5/18)^2.                 \tag{3}
\]
In particular \(B_L=o(L)\) suffices. No shape or common arity is required within a level.

Take a subsequence on which \(B_L\le\alpha L\) with \(\alpha\) strictly below the right side. Expose the outgoing pairs of knots at this absolute level. For every knot there, the first-step estimate gives \(1-T\ge4^{-B_L}\). Missing descents can be integrated and have zero error. Moving one level toward the prefix, the upper bound \(T\mapsto f(T)\) sends a guaranteed gap \(e=1-T\) to \(e(2-e)/(1+c)\). Choose \(1<\gamma<2/(1+c)\) with \(\alpha\log4<\log\gamma\). Until the gap first reaches a sufficiently small positive number depending on \(\gamma\), it increases by a factor at least \(\gamma\) per level. This takes at most \(B_L\log4/\log\gamma+O_\gamma(1)\) levels. A fixed number more iterations gives \(T\le1/6\). A positive fraction of the levels then remains before any fixed prefix, throughout which (2) contracts. Thus the whole outside conditional laws agree in the limit along these levels, which suffices for a tail event. Arbitrary growth in arity admits an opposite example with an atomless tail observation. [Growing-arity counterexample](../../LIMIT-WEIGHT-20261211-001/proof/proof.md#an-atomless-reading-from-outside-every-finite-list)

## Exact criterion when the arity is specified by level

Suppose now **every pair is eventually spent** and each knot at level \(j\ge1\) has the same number \(b_j\ge2\) of outgoing pairs. Let \(N_j\) count these knots, so \(N_1\) is the number of seed pairs and \(N_{j+1}=b_jN_j\). Then
\[
 \begin{array}{ll}
 \displaystyle\sum_{j\ge1}N_j\,4^{-b_j}=\infty
    &\Longrightarrow\ \text{the free tail is trivial},\\
 \displaystyle\sum_{j\ge1}N_j\,4^{-b_j}<\infty
    &\Longrightarrow\ \text{the free tail contains an atomless sign sequence}.
 \end{array}                                                       \tag{4}
\]
The arity sequence may oscillate. These histories are legal at every prefix: recursively force either input-pair parity by requiring one or two outgoing pairs mixed and the rest equal. The mixed pair rules out a constant. At the seed require two mixed pairs and the rest equal to obtain a missing word. Omitting one exterior name allows all knots to be made odd by solving toward it along the shared pairs. [Legality and the finite-change comparison](../../LIMIT-WEIGHT-20261211-001/proof/proof.md#what-finite-changes-preserve)

For an entering pair at level \(j\), take the free law on its entire part with this pair free. This exists by the earlier free-cutoff theorem, applied with the entering pair as two unspent names at the first knot. The finite sums used in (1) pass to every fixed collection of levels by taking complete cutoffs farther out. The four input probabilities stay bounded below. Write \(\bar y_j\) for the unconditional parity mean and put
\[
        c_j=\big((1+\bar y_{j+1})/4\big)^{b_j},\qquad
        4^{-b_j}\le c_j\le a^{b_j}\le c.
\]
Condition on the frontier of outgoing pairs at level \(L\ge j\), and set \(e_{j,L}=1-\mathbb E|y_{j,L}|\) for the entering parity at level \(j\). Observing all pairs on and beyond this frontier gives the same posterior: conditional on the frontier, its descendants have a common law for every entering assignment. The finite-cylinder argument above proves the identity also for that infinite remainder. As \(L\) increases those outside sigma algebras decrease, so conditional Jensen's inequality gives \(e_{j,L}\uparrow e_j\le1\). Also \(\mathbb E|d_{j,L}|\to0\) at each fixed \(j\), since the bound \(D'\le(b/2)a^{b-1}D\le aD\) in (1) and (2) did not use the smallness of \(T_h\). The first frontier gives \(e_j\ge2c_j/(1+c_j)\).

**If the free tail is nontrivial, \(e_j\to0\).** Otherwise some \(\eta>0\) satisfies \(e_j>\eta\) at arbitrarily large \(j\). For each of those \(j\), choose \(L\ge j\) with \(e_{j,L}>\eta/2\). All parts on level \(j\) have the same value. Going toward any fixed prefix, finitely many iterations of \(f\), depending only on \(\eta\), give \(T\le1/6\). The remaining levels contract the centered full-word comparison by (2). Along the chosen arbitrarily distant frontiers this gives independence of every tail event from each prefix, a contradiction.

Two estimates quantify what \(e_j\to0\) permits. First, (1) gives
\[
 e_j\ge\frac{1-(1-e_{j+1})^{b_j}}{1+c_j}
     \ge\kappa\min\{1,b_j e_{j+1}\},\qquad
 \kappa=\frac{1-\exp(-1)}{1+c}>\frac12 .
\]
The last inequality uses \(1-\exp(-x)\ge(1-\exp(-1))\min(1,x)\). Eventually \(x_j=b_j e_{j+1}\le e_j/\kappa\to0\) and \(e_{j+1}\le e_j/(2\kappa)\). In particular \(e_j,x_j,c_j\) are all summable.

Second, retain the cancellation in the absolute value in (1). At a finite frontier let \(Y_+=\max(Y,0)\). The exact identity is
\[
 (1+c_j)e_{j,L}
   =1-(1-e_{j+1,L})^{b_j}+2\mathbb E\min(Y_+,C),\qquad L>j .
\]
Put \(C_0=4^{-b_j}\prod_i(1+y_i)\), which has mean \(c_j\). Replacing each \(p_{i,\pm}\) by \((1+y_i)/4\) in its product costs at most \((b_j/2)a^{b_j-1}\mathbb E|d_{j+1,L}|\) in absolute mean, by telescoping. Thus \(C\) can be replaced by \(C_0\) in the last minimum at a cost tending to zero for fixed \(j\). Under the product law tilted by \(C_0/c_j\), each child has \(y_i<1/2\) with probability at most \(3e_{j+1,L}\). Indeed \((1+y_i){\bf1}_{y_i<1/2}\le3(1-|y_i|)\) and the child's tilt denominator is \(1+\bar y_{j+1}\ge1\). If every \(y_i\ge1/2\), then \(Y\ge 2^{-b_j}\ge C_0\). The union bound gives \(\mathbb E\min(Y_+,C_0)\ge c_j(1-3b_j e_{j+1,L})\). Taking \(L\to\infty\) and using \(1-(1-e)^b\ge be-\binom b2 e^2\) now yields, for all large \(j\),
\[
 (1+c_j)e_j\ge x_j(1-x_j/2)+c_j .
\]
Here \(x_j\le1/6\) eventually, so at least \(c_j\) survives from the doubled minimum.

Let \(\lambda_j=(1-x_j/2)/(1+c_j)\). The sum of \(1-\lambda_j\) over these late levels is finite, so products of successive \(\lambda_j\) starting at one sufficiently late fixed level \(J\) are bounded away from zero. Multiply the last inequality by \(N_j/(1+c_j)\) and iterate, using \(N_jx_j=N_{j+1}e_{j+1}\). This bounds all partial sums of \(\sum_{j\ge J}N_j c_j\) by a finite multiple of \(N_J e_J\). Since \(c_j\ge4^{-b_j}\), divergence of the series in (4) rules out \(e_j\to0\). The arbitrarily large levels with \(e_j>\eta\) then give merging in total variation on the whole outside for every two prefix assignments by the earlier argument. This proves the first implication.

For the other implication, (1) gives \(\bar y_{j+1}\le a^{b_{j+1}}\). Convergence of the series implies \(N_{j+1}4^{-b_{j+1}}\le1\) eventually. When \(b_j\le N_j\), this gives \(b_j a^{b_{j+1}}\le b_j/\sqrt{N_{j+1}}\le1\), since \(a<1/2\). Therefore \(c_j\le \exp(1)4^{-b_j}\) at these levels. When \(b_j>N_j\), use \(N_j c_j\le N_j a^{N_j}\), summable because \(N_j\) grows at least geometrically. In both cases \(\sum_jN_j c_j<\infty\).

For a specified equal entering pair, the conditional probability that its knot is constant is \(c_j/[(1-\bar y_{j+1}^{\,b_j})/2+c_j]\le3c_j\). At a mixed pair it is zero. This bound remains valid in the whole history given the entering pair, by the subtree factorization. Consequently the expected total number of constant knots is finite and there are almost surely only finitely many.

To see what survives, multiply the pair signs \((-1)^{x+y}\) in a descendant frontier of any pair \(P\), correcting by \((-1)\) once for every intervening knot. Intermediate pair signs cancel in pairs. The result equals the sign at \(P\), times \((-1)\) for each intervening constant. Thus its limit superior is tail measurable and stabilizes almost surely. Choose one fixed fresh pair at every birth. After the last constant, its limiting sign agrees with its actual sign. Given any physical past, either actual sign has probability at least \((2/9)^2\). Under the independent free outgoing-pair weights, prescribe one orientation in the designated pair and one in a second pair so the whole knot is odd, for any values of the remaining pairs. Every prescribed pair word has probability at least \(2/9\), and restricting to allowed words preserves the joint-event lower bound. Hence the probability of agreement with any prescribed sequence on \(k\) consecutive births is at most \((1-4/81)^k\). Even eventual agreement with any fixed infinite sequence has probability zero. The sequence of limiting signs therefore has no atoms, which proves the second implication. This argument uses that each pair has a child, so the descendant frontiers eventually avoid every finite list of physical names.

Under divergence there are almost surely infinitely many constants. Indeed finiteness of their total number is a tail event: ignoring any finite set of names affects the test at only finitely many knots. If this event had positive probability, triviality of the tail would give it probability one. The preceding sign construction would then give an atomless tail reading, a contradiction.

For example take natural logarithms. If \(b_j\sim\alpha j\log j\), the tail is trivial for \(\alpha<1/\log4\) and atomless for \(\alpha>1/\log4\). At this leading boundary the lower-order terms can change the answer. With
\[
 b_j=\frac{j\log j+\gamma j\log\log j}{\log4}+O(1)
\]
the free tail is trivial for \(\gamma<1\) and atomless for \(\gamma\ge1\), with arbitrary permitted choices at the finitely many small levels. Indeed \(\log b_i=\log i+\log\log i-\log\log4+o(1)\). Summing by integral comparison gives
\[
 \log N_j=j\log j+j\log\log j-(1+\log\log4)j+o(j).
\]
For the second sum, the indices below \(j/(\log j)^2\) cost \(o(j)\) even if each term is replaced by \(\log\log j\), while on the remaining indices the replacement changes each term by \(o(1)\). At \(\gamma=1\) the summands \(N_j4^{-b_j}\) decay exponentially in \(j\), because \(1+\log\log4>0\). Equation (4) itself also decides profiles with larger oscillations.

## The fully paired six-place count and a comparison with prescribed ends

In the homogeneous six-place example each pair has a child, and each child has two outgoing pairs. The free ratio beyond a depth frontier tends to \(z=(1+\sqrt{65})/8\), where \(4z^2-z-4=0\). This can be seen from \(u\mapsto (u^2+8u)/(4(1+u^2))\) starting at one, or from the two multiplicative linear forms in the [free-count comparison](../../LIMIT-WEIGHT-20261211-001/comparisons.md). Exhausting by complete generations gives the same limiting law. At each fixed frontier its exact observed-pair count is tilted by \(z\) for equal and by one for mixed, with a common factor omitted.

For this regular case one can retain the sharper signed second-moment estimate of the [four-part counting proof](../../HIDDEN-PAIRS-20261211-001/lower/proof.md#uniform-bounds-through-many-common-levels). In that proof's notation \(Q=E+M/z,\ t=(E-zM)/Q,\ d=D/Q\). These letters in this paragraph refer to that normalization. At a revealed frontier pair the total \(Q\)-mass on equal pairs is \(z^2/(1+z^2)\), and it is \(1/(1+z^2)\) on mixed pairs. Thus \(\mathbb E d^2=\mathbb E|d|=z^2/(1+z^2)<0.57\), \(\mathbb E|t|=2z^2/(1+z^2)\le z\), and \(\mathbb Et=0\). This corrects the starting distribution for the present observation. The subsequent moment argument uses the same count recursion. In detail its first-step bound is \(T_1\le1+\epsilon(0.57)^2<1.08\), where \(\epsilon=1/(4z)\) and now \(T_h=\mathbb E|t|\). Thereafter \(T_{h+1}\le z^{-2}T_h^2+\epsilon8^{-h}\), with \(1.08z^{-2}<0.85\), giving a summable \(T_h\). The cited second-moment inequalities then give \(\mathbb E d^2=O((2/65)^h)\) and \(\mathbb E t^2=O((2/65)^{2h})\). The equal-orientation conditional likelihoods relative to \(Q\) are proportional to \(E/Q\pm d\), and the mixed likelihood is proportional to \(M/Q\). These two ratios \(E/Q,M/Q\) are affine in \(t\) with positive means. Consequently the whole-observation variation between two specified entering assignments is \(O((2/65)^{h/2})\). Comparing an equally weighted mixture of the two equal orientations with a mixed input cancels \(d\) and gives \(O((2/65)^h)\).

Prescribing all terminal pairs mixed in the same six-place example gives a different answer. Two mixed outgoing pairs force a mixed input. Repeating inward forces all seed pairs mixed, whereas their joint probability in the free limit is \(8/(8+24z^2+2z^3)<1\). The conditioning estimate in this proof averages over the actual distant observations under the free law. It does not give uniform control over prescribed distant words. [Free and forced comparisons](../../LIMIT-WEIGHT-20261211-001/comparisons.md)

## Finite check against the individual letters

Use pair states \(00,01,10,11\) and number the entering pair zero. For the asymmetric example the three knots use pair lists \((0,1,2),(1,3,4),(2,5,6,7)\). For the terminal example use just the first two lists, leaving pair 2 permanently unused. Enumerate all assignments to the listed pairs and retain an assignment whenever every knot is odd or constant. At the first depth observe pairs 1 and 2. At the second observe all pairs made at the next knots, integrating pair 2 in the terminal example.

| Finite part | Depth | Complete assignments | \(\mathbb E_\nu\lvert y\rvert\) | \(\mathbb E_\nu\lvert d\rvert\) | Variation between inputs \(00,11\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Six-place knot with six- and eight-place children | 1 | 9434 | \(4123/4717\) | \(297/4717\) | \(99/835\) |
| Same part | 2 | 9434 | \(3563/4717\) | \(41/4717\) | \(41/2505\) |
| Six-place knot with one six-place child | 1 | 290 | \(127/145\) | \(9/145\) | \(9/77\) |
| Same part | 2 | 290 | \(9/145\) | \(1/145\) | \(1/77\) |

The first depth agrees exactly with the tilted formula using child ratios \(9/8,33/32\) and \(9/8,1\), respectively. For the asymmetric second depth, independently combining the \(16\) and \(64\) child rows gives \(\mathbb E\min(Y_+,C)=257/4420\) and \(e=1154/4717\), checking the cancellation used for (4). The single-knot pilot tested 64 assignments in under a millisecond. Both full enumerations together took less than a second under a 192 MiB address-space cap.
