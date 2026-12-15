# Growth and competition under the living-sibling rule

The [registered alternative](../design.md) starts with one group of eight. A uniform first name chooses a uniform other name in its part. The two payers disappear. The new six form one group in this part. A hit leaving two members of any old group separates those two as a new part. A hit leaving one keeps it in the acting part. We prove the estimates for this rule from its transitions. The [earlier growth proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) identifies a four-count matrix that will occur in the calculation. Below the five-count equation accounts for the sibling process’s extra cases.

## One succession

Continue the acting part on the child containing the fresh six. Every other child is a newly detached two and there are at most two of them per birth. Thus the continuation is always the unique largest child. A part of size two waits until both members pay, then has one group of six. At the seed's first service there are two groups of six. The following calculation applies from those entries onwards, also with any reachable ordinary part as a starting state.

Let \(N_j=N_0+4j\) count all living names. In the whole process \(N_0=8\). In a whole family's own count of turns \(N_0\) is its starting size. In one continuing part write \(X=(X_1,X_3,X_4,X_5,X_6)^\top\) for the numbers of living groups. Its size is \(s=\ell^\top X\), where \(\ell=(1,3,4,5,6)^\top\). Write \(e_r\) for the coordinate of size \(r\), and zero for all other subscripts. In particular \(e_2=0\) when following the continuing part. It always keeps the fresh six.

The exact conditional drift in the count of *all* births is
\[
 \mathbb E_j\Delta X=\frac{\widetilde D X+B(X)}{N_j},\qquad
 \widetilde D=\begin{pmatrix}
 -2&0&0&0&0\\
 0&-6&8&0&0\\
 0&0&-8&10&0\\
 0&0&0&-10&12\\
 1&3&4&5&-6
 \end{pmatrix},
\]
\[
 B(X)=\sum_{r} \frac{r(r-1)X_r}{s-1}
            (e_{r-2}-2e_{r-1}+e_r).
\]
Indeed the part acts with probability \(s/N_j\), adding the six. Each of its names pays with probability \(2/N_j\). Temporarily shorten each hit as though it were a single. Only a pair from the same group then needs a correction. Its price at a size-\(r\) group is \(r(r-1)/[N_j(s-1)]\). This gives the formula, including the singleton left by a double at three and the detached pair left by a double at four. Since \(r\le6\), \(B\) has uniformly bounded norm. A service changes boundedly many counts. The conditional second moment of a centered increment is at most \(Cs/N_j\).

The stock \(W=\sum_{r\ge3}(r-2)X_r\) increases by at least two at *every* service of the continuation. A hit removes at most one unit per payer from the old stock. The fresh six contributes four. The actual size increases by zero, two or four. It never falls and is at least six after entry. Every finite number of later services occurs almost surely because, while waiting, the service probability is at least \(2/N_j\) and these probabilities have divergent sum. In particular there is no survival qualification in following this succession.

Let \(\lambda\) be the positive root of
\[
 x^4+30x^3+272x^2+288x-5760=0,
 \qquad \alpha=\lambda/4=0.873822334\ldots .
\]
For the four indices \(r=3,4,5,6\) use \(a_2=0\) and \((\lambda+2r)a_r=r(1+2a_{r-1})\), with \(a_6=1\). Put \(a_1=1/(\lambda+2)\). Directly \(a^\top\widetilde D=\lambda a^\top\). The stock weight \(A=a^\top X\) is comparable to \(s\) by positive constants. The right eigenvector \(v\), normalized by \(a^\top v=1\), has \(v_1=0\) and its other four entries strictly positive. The remaining eigenvalues have negative real part. Indeed they consist of \(-2\) and the three other roots of the four-count block, as verified in the [characteristic polynomial calculation](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size). Write \(d=\ell^\top v>0\).

**Claim.** Every succession satisfies \(X_j/(j+2)^\alpha\to Vv\) almost surely, with \(0<V<\infty\) depending on the succession. Its size thus has a positive finite limit in these units. Its singleton count is \(O_\omega(\log(j+2))\). The statements hold in global births, and in a whole family's own turns with \(N_0\) equal to its starting size.

To see positivity, after \(k\) services \(A\ge cW\ge c(2k+W_0)\). Let \(p_j=s_j/N_j\) be the actual service probability. After an initial fixed number of services,
\[
  \mathbb E\sum_j p_j/A_j^2
   =\mathbb E\sum_j {\bf 1}_{\rm service}/A_j^2
   \le C\sum_{k\ge1} k^{-2}<\infty .
\]
Consequently the centered relative increments \(\Delta A/A_j\) have an almost surely convergent compensated sum. The logarithmic Taylor remainders have absolutely summable expectation since the jumps are bounded. The predictable relative drift is \(\lambda/N_j+O(1/(N_j A_j))\). Its error sum is finite since \(1/(N_jA_j)\le Cp_j/A_j^2\). Thus \(\log A_j-\lambda\sum_{i<j}1/N_i\) converges to a finite real number. This gives the claimed positive scalar limit.

On the complementary invariant subspace \(\ker a^\top\) the products of \(I+\widetilde D/N_j\) from \(k\) to \(j\) have norm \(O(((k+2)/(j+2))^\delta)\) for some \(\delta>0\) and bounded total variation in \(k\), uniformly in the endpoint. This follows by expanding each stable Jordan block, absorbing logarithm factors into a smaller positive exponent. The few initial factors can be bounded separately. Unweighted partial sums of centered increments are \(o(j^\alpha)\) almost surely. Their increments divided by \((j+1)^\alpha\) have summable second moments since \(2\alpha>1\), and summation by parts gives the assertion. Applying summation by parts again to the complementary products makes the corresponding propagated noise \(o(j^\alpha)\). The predictable errors there are \(O(\log(j+2))\). This proves the vector claim. Finally only a same-group double at three can create a singleton, and doubles of all sizes on this succession have total conditional price at most \(6/N_j\). Iterating the exponential moment for their count and using a sufficiently large multiple of \(\log(j+2)\) in Markov's inequality gives the stated almost sure bound. There are only countably many finite launches.

## Supply at a deterministic cut

At large deterministic \(b\) there are at least \(eb\) distinct parts consisting of a single fresh group of six with probability at least a fixed \(p_0>0\), for some fixed \(e>0\). Unavailable drawings get no switches in the information estimate.

Consider the sixes issued at the ranks from \(b/16\) to \(b/8\), rounding endpoints to integers. Mark each issue for the proof only. Require it to stay intact until \(b/8\). Divide the steps from \(b/8\) to \(b/2\) into four intervals of comparable length. In each interval require exactly one touch to the marked living siblings if at least three remain at the start, with no jump from three to one. If already separate at two, require no touch. A marked group in its original part has size \(3\le r\le6\) until reaching two. Its touch probability is between \(r/N_j\) and \(2r/N_j\). At a touch of three the probability of a single is
\[
       \frac{2(s-3)}{2s-4}\ge\frac34 ,
\]
since its part has size \(s\ge6\). Both singles and doubles at larger sizes qualify. When a fresh six is the entire part, its first touch must be a double and leaves four, which this test allows. Requiring one good touch therefore has a fixed positive price on each active interval. In detail sum over the designated step of the sole touch. Its conditional price is at least \(9/(4N_j)\), and on all other steps the chance of no touch is at least \(1-12/N_j\). Under any previous successes the same lower bound on no touch protects an already separate two for an entire block. Four good touches, or earlier arrival, ensure a separate two by \(b/2\). This includes doubles leading straight from four to two.

Require that two to act exactly once between \(b/2\) and \(3b/4\), and make its resulting six stay unserved to \(b\). The conditional service probabilities while waiting are respectively \(2/N_j\) and \(6/N_j\). The same one-touch product gives a fixed positive probability. Over all requirements the success probability of each originally marked issue is uniformly at least \(p>0\), regardless of the rest of the process. Successful issues give distinct parts of the required kind at \(b\). Thus the mean supply is at least \(c b\), and its deterministic upper bound \(O(b)\) alone gives the required fixed probability of at least \(e b\).

## Every competitor, including those born late

Give a pair awaiting its first service provisional weight \(A=1/2\) and the initial seed provisional weight 1. They have bounded size and bounded jumps at first service. For a single continuing part of size \(s\), bounded jumps and the exact first-moment equation give
\[
 \mathbb E_j\Delta(A^2)\le (2\lambda A^2+C s)/N_j .
\]
Increasing \(C\) includes the provisional steps. Start a new succession of size \(z\) at rank \(k\), and let \(T_j\) be the total number of names among all descendants of that particular opening part. The fraction \(T_j/N_j\) is a martingale, since it gains four names with its current fraction as probability. In particular \(s_j\le T_j\). Put \(Q_i=\prod_{r=k}^{i-1}(1+2\lambda/N_r)\), comparable to \(((i+2)/(k+2))^{2\alpha}\) for fixed starting roster \(N_0\). These two estimates make the following nonnegative sum a supermartingale.
\[
  A_j^2/Q_j + C (T_j/N_j)\sum_{i\ge j}1/Q_{i+1}.
\]
Its conditional initial expectation is \(O(z^2+z)\), since the infinite sum is \(O(k+2)\). Stopping at the first crossing gives
\[
 \Pr_k\big(\exists j\ge k:\ s_j>x(j+2)^\alpha\big)
        \le \frac{C(z^2+z)}{x^2(k+2)^{2\alpha}} .
\]
Every new start has \(z=2\), except for the bounded initial seed. There are at most two starts per rank. It follows that the supremum of all normalized sizes from starts after \(K\), over all later ranks, decreases to zero almost surely as \(K\to\infty\). For a fixed threshold \(x>0\) its crossing probability is at most \(C x^{-2}\sum_{k>K}(k+2)^{-2\alpha}\to0\).

The same account even controls the sum of normalized squares in this tail. Use the denominator \(Q_j\) based at global rank zero for every account. An account born at \(k\) then has initial value \(O((k+2)^{-2\alpha})\). The living sum of all these accounts from starts after \(K\), plus a deterministic reserve of \(C\sum_{k>j}(k+2)^{-2\alpha}\) for not-yet-born accounts, is a nonnegative supermartingale for \(j\ge K\). The reserve pays for at most two starting budgets each rank. No independence among accounts is needed. The maximum inequality bounds crossing \(u>0\) by \(C u^{-1}\sum_{k>K}(k+2)^{-2\alpha}\). The resulting uniform squared tails, followed by convergence of each finite list, give convergence in sum of squares of normalized sizes indexed by successions. Sorting preserves convergence, by matching finite nonnegative lists in descending order to minimize squared difference and taking limits.

There are infinitely many positive limiting sizes. Otherwise finitely many successions would eventually account for the total \(N_j\) although each has size of order \(j^\alpha\) and \(\alpha<1\). The limits of distinct successions are distinct almost surely. At a deterministic cut, separate the future into all descendants of each present part. A family starting with \(s_i\) names gains four each time it is used. Its sequence of turns has the [gamma-share allocation](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md#why-a-finite-list-of-limiting-values-has-a-joint-density) with initial shape \(s_i/4\). This follows by multiplying the proportions \((s_i/4+h_i)/(\sum_j s_j/4+\sum_j h_j)\) for a service order. Its within-family ranked history is independent of the shares. Two successions that have both begun are now in separate parts. Their global limits are their respective strictly positive local limits times positive shares to power \(\alpha\). Conditional on the local histories, the share ratio has a continuous density. Countably many cuts and pairs cover all ties. The uniform tail and distinct limits show that every fixed rank in the descending size list eventually stays on one succession. In particular the local leader in a selected six-family is eventually unique, with a strictly positive limiting gap to its runner-up. If needed, the top finite list has a joint density by selecting at a cut its distinct winning families and leaving at least one more family as a spare. The marginal shares of the selected families have a joint density, and the cut and its finite choices range over a countable set. This uses the density of the local-share products before selecting eventual winners.

Let \(C_t(y)\) count parts of size at least \(y\ge1\) at rank \(t\). Write \(q=(t+2)y^{-1/\alpha}\). If \(q\ge1\), count all starts up to \(k=\max(1,\lfloor q\rfloor)\) at cost \(O(q)\). The crossing bound for the later starts, with \(x=y/[2(t+2)^\alpha]\), sums to \(O(x^{-2}(k+2)^{1-2\alpha})=O(q)\). If \(q<1\), sum the same bound over all starts, including the seed, to obtain \(O(q^{2\alpha})=O(q)\). Hence
\[
   \mathbb E C_t(y)\le C(t+2)y^{-1/\alpha},\qquad
   \mathbb E\sum_{s_i(t)\ge y} s_i(t)\le C'(t+2)y^{1-1/\alpha}.
\]
The second inequality integrates the first above \(y\) and adds \(y\mathbb E C_t(y)\), using \(\alpha<1\). In particular disjoint observed collections of size at least \(c((t+2)/(b+2))^\alpha\) inside parts have expected count \(O_c(b+2)\). One must use the *mass* estimate for this statement since a single part can contain multiple collections. Fatou's inequality gives the analogous count of limiting sizes above \(c/(b+2)^\alpha\).

## Size precision across a gap

Starting from a sibling part of size \(s\) at deterministic rank \(n\), write \(P_{n,j}=\prod_{r=n}^{j-1}(1+\lambda/N_r)\) and \(Q_{n,j}=\prod_{r=n}^{j-1}(I+\widetilde D/N_r)\). For an ordinary starting part, the squared expected maximal error in the *centered martingale* of \(A_j/P_{n,j}\), over all \(j\ge n\), is \(O(s)\). Its summed conditional variances are bounded in mean by
\[
 C\frac{s}{N_n}\sum_{j\ge n}P_{n,j+1}^{-2}=O(s),
\]
since the expected whole-family fraction remains \(s/N_n\) and \(2\alpha>1\). The absolute predictable error is at most \(C\sum_{j\ge n}1/[N_jP_{n,j+1}]=O(1)\). Thus the scalar weight at the limit is within \(O_p(\sqrt s)\) of its starting weight in these product units, uniformly over such openings. The corresponding limiting size follows by multiplying by \(d\) and the deterministic conversion from \(P_{n,j}\) to \((j+2)^\alpha\).

For every fixed \(H>1\) and deterministic \(m\ge n\),
\[
  \sup_{m\le j\le H(m+2)}
    |s_j-\ell^\top Q_{n,j}X_n|=O_p(P_{n,m}\sqrt{s})
\]
uniformly over openings and \(m\). For the complementary coordinates the unweighted partial martingale sums up to \(H(m+2)\) have squared expected maximum \(O(s(m+2)/(n+2))\), using the same family fraction. The bounded total variation in the products' starting index bounds every propagated sum simultaneously by a constant times that maximum in norm. The total predictable error is \(O(1+\log((m+2)/(n+2)))\). Both are within the displayed scale since \(\alpha>1/2\), and the scalar bound already holds on all ranks. No accumulated untracked population is being discarded.

The switch vector in this count is \(\widetilde\Delta=(0,-1,1,1,-1)^\top\). Its response is exactly the response of the old four-count block because its singleton coordinate vanishes and stays zero under the products. Thus \(a^\top\widetilde\Delta>0.04\) by the [weight calculation](../../KEEP-SEVERAL-20261215-001/information/switch.md#why-every-successful-switch-is-fair-after-conditioning-on-all-sizes). For an arbitrarily remote gap \(m/(n+2)^3\to\infty\), \(\ell^\top Q_{n,j}\widetilde\Delta/P_{n,j}\to d a^\top\widetilde\Delta>0\) uniformly for \(j\ge m\), by the stable complement. For the shorter gaps the [positive matrix response](../../COUNT-DOUBLES-20261215-001/remote/precision.md) for that same block applies on the stated measurement interval. This statement of response identifies a coefficient. An information bound still needs actual eligible switches and a reading from payments.

A final precision estimate lets the family compete with anonymous readings from the other families. In a six-family's own turn count let \(z(j)\) be its largest size and \(U>0\) its leading local limit. For any fixed \(0<a_0<d_0<\infty\),
\[
  \sup_{a_0 L\le j\le d_0 L}|z(j)-U(j+2)^\alpha|
       =O_p(L^{\alpha/2}).
\]
Here are details of the localization near this random leader. For any error allowance choose a fixed \(K\) by which the eventually leading succession has started and become the leader, apart from that error. Choose \(D\) so that all the finitely many possible continuations born by \(K\) satisfy \(s_j\le D(j+2)^\alpha\) from \(K\) on apart from another such error. These choices follow from the previously proved almost sure limits and finite-rank stabilization. Apply the following bounds to each of those current parts, numbered in its actual past at \(K\), stopping before the first violation of its bound. A part still waiting as a two at \(K\) can be included by extending its unentered count vector as zero until first service. A bounded startup error then costs \(O(1/N_j)\) conditionally, and its unrepresented size differs by at most two.

Up to the stop, the centered vector increments have conditional variance \(O_D((j+2)^{\alpha-1})\). The maximal second moment for the martingale tail in the scalar product units from \(a_0L\) on is \(O_D(L^{-\alpha})\). Multiplying by \(O(L^\alpha)\) gives \(O_p(L^{\alpha/2})\) in size units. Its predictable tail in those units is \(O(1)\). The unweighted centered sums through \(d_0L\) have squared expected maximum \(O_D(L^\alpha)\), which also bounds the propagated complementary noise by summation by parts. Complementary predictable errors are \(O(\log(L+2))\). The deterministic product for the leading term is a constant times \((j+2)^\alpha(1+O(1/j))\), by summing its log expansion. These stopped estimates imply the claim on the subsequently charged no-stop event. They never sample future increments conditional on being the eventual leader. Together with the exact family allocation this is the local-size hypothesis used in the [three-date comparison](../../PAY-THE-FAMILY-20261215-001/early/linear-matching.md).

## Finite check

An exact check enumerated every unordered pair in every ordinary group-size multiset with one to five groups, at least one six, and allowed sizes \(1,3,4,5,6\). All 22,386 pair choices in 126 multisets agreed, after averaging within each state, with the five drift coordinates above in rational arithmetic. The minimum increase in stock on an individual pair was two. This includes more multisets than those proved reachable. It checks the transitions and algebra. The growth, concentration and supply conclusions use the estimates above.
