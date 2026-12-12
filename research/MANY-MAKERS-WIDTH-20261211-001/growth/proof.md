# The size of a continuing collection in physical births

**Standard statement.** At each eight-place birth choose a uniform eligible first name and then a uniform legal partner, as in the [instrument](../instrument.md). Start one of the mixed-group tracking phases of the [production proof](../../EIGHT-MAKERS-20261211-001/names/proof.md) at a finite, observed stage. Stop it at its specified exit. On the event of no exit, almost surely the numbers of tracked groups of each of the four sizes satisfy
$$
 n^{-\alpha}(X_3(n),X_4(n),X_5(n),X_6(n))\ \longrightarrow\ L(v_3,v_4,v_5,v_6),
 \qquad 0<L<\infty .
$$
Here $n$ counts **all** births after the seed, the $v_s$ are positive deterministic constants normalized below, and
$$
 \alpha=\lambda/4=0.87382233467\ldots,\qquad
 \lambda^4+30\lambda^3+272\lambda^2+288\lambda-5760=0,\quad 3<\lambda<4.
$$
All but $O_\omega(\log(n+2))$ names in this collection's current complete menu are tracked. The assertion holds simultaneously for the countably many actual finite launches. Their constants and the onset of the estimates can differ. Almost surely the repeated-production construction supplies a surviving launch.

**Nearest known result.** The [mixed-group equations](../../EIGHT-MAKERS-20261211-001/proof/identities.md) and the [survival estimate](../../EIGHT-MAKERS-20261211-001/names/proof.md#persistence-and-actual-releases) give growth without a rate in physical births. We first determine which names can actually serve as partners. This is needed for the upper bound.

## Why the physical menus are disjoint complete menus

Take the finite multigraph with a vertex per physical knot and a separate edge for each twice-used name. A once-used name is exterior. Fix an exterior word. The odd-only requirement at $v$ prescribes parity $q_v=1+\sum_{x\text{ exterior at }v}x$ on its shared names, with sums in this paragraph modulo two. The parity equations are soluble exactly when $\sum_v q_v=0$, by fixing nontree names and solving up a spanning tree. If $\sum_v q_v=1$, a solution allowing the constant exceptions exists exactly when some $v$ can take a constant $b$ on all its letters and each component $C$ after deleting $v$ has $\sum_{w\in C}q_w$ equal to the parity of its attachment bits from that constant. Indeed these tests suffice by the same parity solution in each component. Conversely, any solution uses an odd number of exceptional knots. Pick a leaf of the smallest subtree of a spanning tree containing all exceptions, or the sole exception itself. It is exceptional and all other exceptions lie together in one component after its deletion. There are an even number there, so the actual constant at this leaf passes every component test.

Use the maximal blocks under deletion of a single vertex, counting bridges and keeping parallel names. Their incidences with all physical vertices form a tree. This follows by splitting at a separating vertex, retaining it in each piece, and joining the component trees there. The nonsplit case has a single block. Distinct branches at $v$ in this tree are precisely the components of the physical graph minus $v$. For its incidence with block $B$ let $I_{vB}$ be the nonempty group of physical names there. When the total charge is odd, assign an auxiliary bit $y_{vB}$ equal to the total charge of the component on the $B$ side after deleting $v$. Then
$$
 \sum_{x\text{ exterior at }v}x+\sum_{B\ni v}y_{vB}=0,\qquad
 \sum_{v\in B}y_{vB}=|V(B)|-1\pmod 2.
$$
For the second equality, removing the block node partitions the holders into one branch per $v\in B$. Each $y_{vB}$ is the total charge outside that branch. Conversely, summing the displayed equations on the tree forces odd total charge, since its number of incidences is the number of holders plus the number of blocks minus one. For fixed exterior letters the incidence bits are then unique by leaf elimination.

The missing exterior words are therefore the projection of these tree equations after excluding at each holder at most two local rows. For each $b=0,1$ exclude the row in which all its exterior letters are $b$ and every $y_{vB}=|I_{vB}|b$ modulo two. Exactly these rows permit the one exceptional knot in the preceding test. For the singleton seed this simply gives the even words other than the constants. A row of the tree presentation has no physical role in a birth.

Propagate a value fixed by a nonempty local table, substitute it at both occurrences when shared, and delete the fixed variable. A deleted internal variable separates the tree. Repeat until each remaining place can take either value in its own table. Each remaining table is still a parity class with at most two rows removed. Nonemptiness follows from the original legal history having a missing word. No physical exterior letter is fixed, since global complementation preserves the nonempty missing set.

In such a remaining table any two specified places admit a two-letter flip with all other places fixed. At arity $j\ge4$, the parity class contains $2^{j-2}$ disjoint candidate pairs for those two places. Two exclusions cannot hit each one. At arity three, deleting two rows would leave two words with a place fixed, and at most one exclusion leaves a flip for each pair. At arity two both rows must survive. A remaining one-place parity table would have a fixed place. For two physical exterior names in a common residual tree component, connect them by its unique sequence of local tables. Choose one such two-word witness in each table, flipping the two places on this sequence. Either orientation can be used, so successive witnesses agree on the shared bit in both rows. Off the sequence, any one prescribed attachment bit extends by choosing rows successively away from it, since each table permits both values there. Use the same outward fillings in the two rows. This produces two missing exterior words differing exactly at the proposed names.

Different residual components give a product of missing sets. Each has fixed exterior parity by summing its parity equations, so a two-flip cannot use names from different components. A component with exactly one physical exterior name would fix that name and is impossible. Thus the [two-flip test](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) gives complete menus on these components and **every** exterior name is eligible. Thus the missing set is exactly a Cartesian product over the complete menus. A component cannot split further as a nontrivial product, since both hypothetical parts would have fixed parity and no pair across them could flip. Both old completions in the update leave every untouched factor unchanged, so the fresh names belong on the acting side and distinct parts can never rejoin. In particular the first-name denominator at physical birth $n+1$ is $N_n=8+4n$. Every introduced name is eventually spent almost surely under the stated draw, since it keeps first-name chance $1/N_n$ until use and the sum of these chances diverges.

## Drift at a surviving launch

Track groups precisely as in the production proof. Put $g=\sum_s sX_s$, $W=\sum_s(s-2)X_s$ and $A=\sum_s a_sX_s$. Use $a_2=0$ and $(\lambda+2s)a_s=s(1+2a_{s-1})$ for $3\le s\le6$, with $a_6=1$. At positive $\lambda$ the recursion gives positive coefficients decreasing strictly with $\lambda$. At $\lambda=3,4$ the resulting $a_6$ is respectively $2318/2145,13/14$. Clearing the denominators gives the polynomial above. At its unique positive root the four coefficients are approximately $(0.315946,0.567847,0.791274,1)$. Write $\delta_s=a_s-a_{s-1}=(s-\lambda a_{s-1})/(\lambda+2s)$. The recursion and its bounds at $3,4$ give $0<\delta_s<1/2$ and $a_s/s\le1/6$ for all four sizes. For the ratio bound, the polynomial is negative at $17/5$, and the first three weights evaluated there are $15/47$, $1540/2679$ and $143975/179493$, each smaller than its size divided by six. Thus $g/A\ge6$, and $A,g,W$ are comparable above and below by positive fixed constants.

The $g$ tracked names lie in one complete menu. Write $m$ for its untracked names and $c=g+m$. The menu acts with probability $c/N_n$ and, when it acts, the unordered pair is uniform within it. A hit on distinct groups $s,t$ adds $1-\delta_s-\delta_t$ to $A$. A tracked-to-untracked hit adds $1-\delta_s$. A same-group hit removes that group's $a_s$ from the tracking. A hit elsewhere leaves $A$ unchanged. In particular a group of size three shortened to two in a cross releases an independent mixed pair of zero tracking weight.

For a same-group draw temporarily use $1-2\delta_s$ in the calculation. The correction to subtract is $a_s+1-2\delta_s$. Summing the contributions of ordered first and second endpoints gives the exact physical drift
$$
 \mathbb E_n\Delta A=
 \frac{1}{N_n}\left(\lambda A+\frac{g m}{c-1}-b_n\right),\qquad
 b_n=\frac{\sum_s X_s s(s-1)(a_s+1-2\delta_s)}{c-1}.
$$
Indeed there are $g(g-1)$ ordered tracked–tracked pairs and $2gm$ ordered tracked–untracked pairs. Their artificial increments have the common decrement per tracked endpoint $\sum_s sX_s\delta_s/g$. Substitution of $\lambda a_s=s(1-2\delta_s)$ gives the displayed formula. The $b_n$ are nonnegative and uniformly bounded since $s\le6$ and $c\ge g\ge2$ during the phase. This includes an untracked first name choosing a tracked partner.

Here and below apply estimates from a finite observed entry with $W\ge41$ and stop upon $W<32$. Do not condition the next birth on a successful future. After $j$ hits the earlier proof bounds the expectation of $2^{-W_j/2}$ on continued survival by $(15/16)^j 2^{-W_0/2}$. Hence the probabilities of survival to $j$ with $W_j\le \epsilon j$ are summable for a sufficiently small fixed $\epsilon>0$. More precisely the expected sum of $1/A_j^2$ over active hit starts is finite. Use the exponential bound below $\epsilon j$ and $O(1/j^2)$ above it, with $W_j\ge32$ before exit. Intervening births do not change $A$. With $p_n$ the conditional chance of a hit at an active physical step, replacing the hit indicator by $p_n$ shows that $\mathbb E\sum_{\rm active}p_n/A_n^2<\infty$. There are infinitely many hits on survival by the waiting estimate.

The centered sum of $\Delta A/A$ converges almost surely on this stopped experiment, because its sum of expected conditional variances is bounded by a constant times the preceding sum. This follows, for example, by the squared maximum bound for martingale tails. The logarithmic Taylor errors are summable because $|\Delta A|\le1$, $A>2$ during the phase (each group weighs more than $3/10$ and contributes at most four to $W$), and the error is $O(1/A^2)$ per actual hit. Since $p_n\ge g/N_n$ and $A\le g$, the sum of $b_n/(N_n A_n)$ is finite as well. On no exit this proves
$$
 \log A_n=\lambda\sum_{i<n}\frac1{N_i}
       +\sum_{i<n}\frac{g_i m_i}{N_i A_i(c_i-1)}
       +\text{a term converging to a finite real number},
 \tag{1}
$$
where sums start at the observed entry. In particular $A_n\ge c_\omega n^\alpha$ eventually, with a strictly positive coefficient.

## The outside contribution to that menu

The second sum of (1) cannot be dropped solely because the tracked group names can meet one another. Since $g/A\ge6$ and $A\le N_n$, (1) implies on survival
$$
 \liminf_n m_n/c_n\le(4-\lambda)/6<1/9.
$$
Otherwise the coefficient of $\sum 1/N_i$ would eventually exceed four, contradicting $\log A_n\le\log N_n$. Thus there are arbitrarily late visits to $m/g\le1/8$.

A different-group hit cannot increase $m$. A tracked-to-untracked hit consumes at least one of the $m$ names. A same-group hit can add at most ten, counting its six fresh names and at most four surviving names from the old group. For a size-three group hit internally, its one-letter remainder cannot be mixed. Both that remainder and the fresh six go under the exact untracked condition. A draw in two untracked names of the same menu can add at most four. A different complete menu cannot supply names. Further separations can only reduce the resulting $m$ in these upper bounds.

Choose a fixed $\theta>0$ small enough that $(e^{4\theta}-1)/3<2(1-e^{-\theta})$. While $m/g\le1/3$ and the phase is active, the conditional expected multiplier of $e^{\theta m}$ is at most
$$
 1+\frac{m(m-1)(e^{4\theta}-1)+2gm(e^{-\theta}-1)+5g(e^{10\theta}-1)}
         {N_n(c-1)}
 \ \le\ 1+C/N_n .
$$
Start at any deterministic index $s$ in this region and freeze at its first exit, including the crossing draw, or at phase exit. Iteration bounds the conditional expectation of $\exp(\theta(m_{\rm stopped}-m_s))$ through $n$ by $(n+2)^{C'}$. For every $n$ take the union over the at most $n+1$ starting indices, using zero tests on inactive starts. Markov's inequality with threshold $K\log(n+2)$ for the increment, $K$ sufficiently large, gives summable failure probabilities. Thus almost surely every such stopped increase is at most $K\log(n+2)$ at all sufficiently large $n$.

Only a same-group draw can decrease $g$, by at most six. Its conditional probability at any active step is at most $5g/[N_n(c-1)]\le10/N_n$. By iterating the conditional exponential moment for these indicators and applying Markov's inequality, their total through step $n$ is $O_\omega(\log(n+2))$. Suppose a visit at $s$ to $m_s/g_s\le1/8$ were followed by a first crossing $m_n/g_n>1/3$. Then $g_s\le g_n+O_\omega(\log(n+2))$. The stopped increase in $m$ would be at least $(1/3-1/8)g_n-O_\omega(\log(n+2))$. The clean lower power from (1) excludes every sufficiently late such crossing. Arbitrarily late low visits therefore give one finite start from which $m/g\le1/3$ forever. The same simultaneous stopped estimate now yields $m_n=O_\omega(\log(n+2))$. In (1) the second summand is consequently $O_\omega(\log(n+2)/(n+1)^{1+\alpha})$. Since $\sum_{i<n}1/N_i-(\log n)/4$ has a finite limit, $A_n/n^\alpha$ converges to some finite $L>0$ on survival.

## Numbers of physical groups of each size

Let $X=(X_3,X_4,X_5,X_6)^\top$. At a draw with two distinct tracked endpoints of sizes $s,t$, add a fresh size six and shorten each old group by one, dropping a size two. The ordered-pair count above gives
$$
 \mathbb E_n\Delta X=\frac{B X+O(m+1)}{N_n},\qquad
 B=\begin{pmatrix}-6&8&0&0\\0&-8&10&0\\0&0&-10&12\\3&4&5&-6\end{pmatrix}.
$$
In detail, each tracked name is selected as either endpoint with probability $2/N_n$. The artificial count of one fresh six per step touching the tracks has numerator $g+gm/(c-1)$ instead of $g$. Each same-group correction changes boundedly many group counts, with expected cost $O(1/N_n)$. These observations also give the formula for a one-sided hit.

The row $a^\top$ is a left eigenvector for $\lambda$. There is a positive right eigenvector $v$, obtained successively from $v_6>0$ using the first three rows. Normalize it by $a^\top v=1$. The characteristic polynomial is the quartic above. Its remaining cubic has coefficients $1,P,Q,T$ with
$$
 P=30+\lambda,\quad Q=272+30\lambda+\lambda^2,\quad
 T=288+272\lambda+30\lambda^2+\lambda^3 .
$$
They are positive and $PQ>T$. The cubic is negative at $-P$ and positive at zero. Dividing out a root $-b$, $0<b<P$, leaves a quadratic with positive coefficients $1,P-b,T/b$. Thus the other three roots all have negative real parts.

For clarity, on the complementary invariant subspace $\ker a^\top$, the products $\prod_{j=k}^{n-1}(I+B/N_j)$ have norm at most $C((k+2)/(n+2))^\delta$ for some $\delta>0$. In Jordan form a block with eigenvalue of negative real part gives this bound by summing $\log|1+\mu/N_j|=\mathrm{Re}(\mu)/N_j+O(1/N_j^2)$. Its strictly triangular part costs at most a fixed power of $1+\log((n+2)/(k+2))$, absorbed by decreasing $\delta$. Finitely many initial factors change only $C$. The total variation of these products as $k$ runs to $n$ is bounded uniformly, since successive differences cost at most the same norm bound times $O(1/(k+1))$. The centered increments of $X$ are bounded, so their stopped partial sums are $o(n^\alpha)$ almost surely. Indeed their increments divided by $(n+1)^\alpha$ have summable expected squares as $\alpha>1/2$. Summation by parts after convergence gives the claim. Applying summation by parts again to the matrix products bounds the propagated centered sum by $o(n^\alpha)$. The accumulated predictable error is $O_\omega(\log^2(n+2))$ on no exit. Projecting $X$ by $I-va^\top$ therefore leaves $o(n^\alpha)$. Together with $a^\top X=A$ this proves the stated limit for every size.

The estimates are made from each finite launch before learning whether it survives. Intersecting their probability-one implications over actual finite launches includes the continuing parent and each continuing descendant from the production proof. The rates concern one such collection at a time and count physical names or groups. A maximum over an increasing number of younger collections, a bound on their combined contributions, and an upper bound on proof width require additional arguments.

As a finite check, I compared direct physical feasibility with the interface calculation on a three-holder chain having two shared names at each meeting. Across all 65,536 exterior words, the physical assignments and the interface tests agreed, with 28,704 missing words. Separately, exact enumeration of ordered endpoint choices agreed with the unspecialized drift formula, using rational weights $(0.30,0.55,0.79,1)$ before the eigenvalue substitution, for all 15 nonempty subsets of the four group sizes, one group of each selected size, and $m=0,1,2,8,21$. This checks 75 conditional drifts including one-sided hits and same-group threes. These bounded checks supplement the proofs.
