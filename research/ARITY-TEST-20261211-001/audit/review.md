# Independent review of recovery and observation

**Verdict.** The missing-word split test characterizes the least maximum physical arity with each measured name used once. Every permitted split can be imposed without increasing that optimum. The fixed-cap recovery algorithm, the changed criterion for a twice-measured name, and the sampling bounds pass review. The critical-window calculation below gives the limiting distinguishability for the two translated examples.

## Pins, rectangles and physical reconstruction

I checked the [criterion](../criterion.md) against the [physical certificate](../../ODD-EXCEPTIONS-20261211-001/messages/proof.md). Substituting a fixed shared bit can disconnect the original assembly. Every resulting component must be satisfiable somewhere since the observed relation is nonempty. A constrained product on disjoint nonempty measured lists would have a proper projection that is constrained, so one component must carry all measured names. Any forgotten free end in it would complete every measured word by solving toward that end. Counting original arity, including the pins, gives the claimed bound after these operations.

On the tree of certificates, two locally accepted patterns cannot differ in just one incident bit. When the bit is a port parity, changing any one physical name in that nonempty port would then give adjacent forbidden physical rows. Block parities can be divided into ternary parity equations. Each side of a cut therefore determines at most one possible interface label from its own measured word, by successive one-place determination. This supplies the two-sided disjointness of the nonempty rectangles, even for parallel names, a constant label, or a side that initially had no measured leaves. Pruning and suppressing the latter parts preserves the remaining splits.

In the opposite direction, at a vertex two occurring rows of labels cannot differ in one place. On every other branch their common rectangle label permits replacing the whole branch of one word by that of the other. This would leave the side of the differing link unchanged while claiming two labels for it. The same whole-branch substitution constructs a global missing word from jointly compatible local label rows, without assuming a common prior witness. Taking the complement of each local missing-label table gives a nonempty proper K2 knot. Reversing the label at exactly one end of each internal link is necessary, since the two certificate parities of a bridge add to one. This constructs the actual two-occurrence physical assembly. The result recovers a possible realization of the reading and its optimum; the physical history of the original realization need not be identifiable.

## Why choosing any permitted split is safe

Consider two nonempty rectangles at \(A\mid B\). The [recovery proof](../recovery/proof.md) chooses representatives \(p,q\) in opposite \(A\)-classes at minimum cross-class Hamming distance. Once their equal coordinates are pinned, any third surviving \(A\)-pattern would be strictly closer both to \(p\) and to \(q\) than they are to each other. This excludes a third pattern in either class. The remaining \(A\)-places are copies of the class bit up to flips. A pin preserves a surviving rectangle split because deleting a coordinate fixed to one value is injective on its sliced side. A whole nonempty rectangle may disappear.

Deleting duplicate leaves requires more care. For an explicit five-name example, in order \((x,b_1,u,v,b_2)\) take missing words

\[
                 00000,\quad00110,\quad11001 .
\]

The split \((x,b_1)\mid(u,v,b_2)\) passes, and \(b_1=b_2\) on every missing word. After dropping \(b_2\) at this same position, the surviving row supports on \((u,v)\) are \(\{00,11\}\) and \(\{00\}\). They overlap and are unequal. The rearrangement in the proof resolves exactly this issue.

Along the path joining the copies, each path cut must send their common bit. For each of its values, the words on the off-path groups therefore factor across every prefix of groups, hence as a product of their separate projections. If the remaining measured names distinguish the two bit values, some off-path group has disjoint projections. Moving that entire group to the end opposite the retained copy keeps the two classes disjoint on both sides of every new path cut. Off-path cuts have both copies on the same side, where deletion is injective. Degrees do not increase. Iteration applies because the unchanged \(B\)-classes distinguish the bit throughout. One rectangle needs only pins and one retained constant. Joining the two compressed trees then attains the original optimum with the prescribed split.

A compatible family of prescribed splits can also be imposed simultaneously. After selecting \(A\mid B\), take a remaining compatible split with one side \(C\subsetneq A\). At fixed \(A\setminus C\) and class \(t\), every column word in the represented \(B\)-class has the same \(C\)-row support. Thus the original support on \((A\setminus C,B)\) of any row on \(C\) is the full inverse image of its compressed support on \((A\setminus C,t)\), among the actually used \(B\)-words. Equality and disjointness survive. Such splits can be imposed by induction in their respective compressed pieces. Crossing splits can still require different trees.

The cap algorithm only needs a set of two through \(r-1\) leaves from a terminal internal vertex at cap \(r\). Its compressed side then fits a single physical table after adding its class bit. This gives polynomial work on the sparse missing list for each fixed cap. The unrestricted subset algorithm may take exponential work in the number of names. The product-factor calculation also handles constant columns: pinning a coordinate in one independent factor leaves every other prime projection intact, and testing the projection-cardinality identity on the unsliced list rejects newly independent pieces created solely by that pin.

## The observation models and repeated names

The [observation proof](../observation/proof.md) correctly distinguishes several experiments. For the two specified, unshifted supports, samples from the larger allowed list conditioned on missing its two extra words have the exact smaller-list sample law. One membership query at a known extra word decides the case. With unknown uniform translations the all-allowed-transcript coupling instead charges at most \(8q/2^n\) for \(q\) adaptive queries. Under independent samples, values may recur; each draw weights allowed *words* equally. Sampling distinct words without replacement gives a different threshold.

Duplicating a measured place in the missing list is achievable by a ternary attachment whose forbidden rows are \(001,110\). Distinct values at the new measured pair leave the old place free, where old K2 guarantees success. For the minimum-four example, projection of any two rectangles in a proposed ternary tree is still a cover by at most two rectangles; disjointness need not survive projection and is not needed. Every two-against-two partition of the four-bit weight-two list requires three rectangles because its three types of nonempty rows are supported on three disjoint column weights.

Under the twice-measured convention, separate the occurrences, then take the components joined only by hidden shared names after pins. Each component that can fail on the measured diagonal must contain every original measured name. Otherwise one could change an absent measured bit and still fail, violating observed K2. Hence there is one contributing component with possible duplicated measurements, or two contributing components having one copy each. Their respective operations are diagonal restriction and union of missing lists. In particular this argument would fail if a single measured name could occur at three components. The ternary equality transfer with a pinned zero moves a duplicated occurrence away from the same local holder at cap three.

## Critical window for uniform words with a hidden translation

This is a refinement of the [sampling bounds](../observation/proof.md#uniform-samples-with-the-offset-hidden). Write \(N=2^n\), \(K=N/8\). The missing eight-word list is a subgroup \(H\) of the Boolean cube. Put equal probability on every translation of either specified list, with repeated translations of the same support included with their natural multiplicity. Denote these two sample laws by \(P_8,P_6\). Take as reference \(Q\) uniform draws from the entire cube, with or without replacement to match the chosen experiment. Let \(Z\) count completely unseen cosets of \(H\), and let \(p_h\) be the reference probability of avoiding a fixed set of \(h\) distinct words. The likelihoods satisfy

\[
  \frac{dP_8}{dQ}=\frac{Z}{Kp_8},\qquad
  \mathbb E_Q Z=Kp_8,\qquad
  \mathbb E_Q\left(\frac{dP_6}{dQ}-1\right)^2\le\frac{p_6^{-1}-1}{K}.
\]

For eight holes there is exactly one missing coset. For six, two independently chosen translates lie in different cosets with probability \(1-1/K\). Then the joint avoidance probability is at most \(p_6^2\). In the same coset it is at most \(p_6\). These inequalities give the last display. The ordinary reference allows every value, including the planted holes.

* With replacement, take \(q=K(\log K+c+o(1))\) independent draws, with \(c\) fixed. Here \(p_h=(1-h/N)^q\), \(Kp_8\to\lambda=e^{-c}\), and \(p_6^{-1}=O(K^{3/4})\).
* Without replacement, take a uniform ordered list of \(q=N-r\) distinct cube words, where \(r/N^{7/8}\to c\) for a fixed \(c>0\). Here \(p_h=(r)_h/(N)_h\), \(Kp_8\to\lambda=c^8/8\), and \(p_6^{-1}=O(K^{3/4})\). Parenthesized subscripts denote falling factorials.

In both windows \(P_6\) approaches \(Q\) in total variation. For every fixed \(j\), the factorial moments of \(Z\) under \(Q\) are respectively

\[
  (K)_j(1-j/K)^q \quad\hbox{and}\quad
  (K)_j\frac{(r)_{8j}}{(N)_{8j}} .
\]

Both tend to \(\lambda^j\) and both are bounded by \((Kp_8)^j\). The bound follows by successive avoidance of disjoint cosets, or directly from the formulas. To see that this identifies the limiting probabilities, for each \(k\) use

\[
 \Pr(Z=k)=\sum_{j\ge k}(-1)^{j-k}\binom jk\,\frac{\mathbb E (Z)_j}{j!}.
\]

It follows by expanding \((1-1)^{Z-k}\) after choosing \(k\) unseen cosets. The moment bound dominates the series by the summable terms \(\binom jk B^j/j!\) for a fixed \(B\) above all the means. The limit is \(e^{-\lambda}\lambda^k/k!\). The second moments also stay bounded, so the expectation of \(|Z/\mathbb E Z-1|\) converges to its Poisson value. For \(Y\) of Poisson mean \(\lambda\),

\[
 \lim\|P_8-P_6\|_{\rm TV}
   =\tfrac12\mathbb E\lvert Y/\lambda-1\rvert
   = e^{-\lambda}\frac{\lambda^{\lfloor\lambda\rfloor}}{\lfloor\lambda\rfloor!}.
\]

Indeed \(k\Pr(Y=k)/\lambda=\Pr(Y=k-1)\); summing the absolute successive differences of the Poisson masses gives twice their maximum. With equal prior probabilities for the two translated alternatives the limiting best success is half of one plus the displayed number. At \(q=K\log K+o(K)\) independent draws it is \((1+e^{-1})/2\). This exact expression concerns the equal-prior comparison. The leading sample orders for a worst-case guarantee are those of the observation theorem.

The limit also gives the optimal randomized test when confidence must hold separately for **both** alternatives at every offset. Write \(p_k=\Pr(Y=k)\), \(F(k)=\Pr(Y\le k)\), and take both as zero at negative indices. Choose the smallest \(j\) with \(F(j-1)+F(j)\ge1\). Report eight holes at \(Z>j\), and at \(Z=j\) report eight with probability

\[
 \theta=\frac{F(j-1)+F(j)-1}{p_{j-1}+p_j}.
\]

The choice of \(j\) gives \(0\le\theta\le1\). Under six holes the limiting law of \(Z\) is \(Y\); under eight it is \(1+Y\), by the likelihood above. The rule equalizes the two limiting errors at \(1-F(j)+\theta p_j=F(j-1)-\theta p_{j-1}\). It has the same error at every offset within each alternative by translation symmetry. To check optimality, average any candidate over offsets. Replacing its decision by its conditional decision probability given \(Z\) under \(Q\) leaves its eight-hole risk unchanged and changes its six-hole risk by \(o(1)\). A subsequence of the conditional probabilities converges at every integer, and bounded second moments control both tails. Thus no rule beats the limiting test of \(Y\) versus \(1+Y\). Among decisions with the same six-hole false-positive probability, moving that probability to the largest counts maximizes eight-hole detection since their likelihood ratio is \(Z/\lambda\). The threshold above balances the two errors. At \(\lambda=1\) this also gives the success \((1+e^{-1})/2\) for a common guarantee.

## Independent finite checks

I compared the tree optimum with the maximum of the two compressed optima at **every** permitted nontrivial split of 1,008 lists. The independent procedure enumerated set partitions of an anchored leaf set, minimizing the largest degree among recursively admissible partitions. The inputs were all 560 three-word subsets of the five-bit even words and 448 further lists on five, six and seven bits, chosen with seed 84617 by alternating even-word subsets and lists accepting only words with no one-bit neighbor already chosen. All 5,256 tested splits preserved the optimum, including 446 constant-interface splits. The five-name example above directly rejected the cut after unadjusted duplicate deletion. A 12-list pilot took 0.005 seconds and the full test took 0.471 seconds under a 128 MiB address-space cap.

The [physical control replay](../controls/check.md) matched both stored outputs byte for byte. The pilot took 0.33 seconds and the full replay took 2.13 seconds, using 27,444 KiB peak resident memory under the same cap. Of all 742 nontrivial four-name K2 readings, 430 have a ternary realization and 312 require four places when measured once. These checks distinguish the physical endpoint reversal, pinning, and the repeated-measurement convention. The proof supports larger inputs and the sampling limits.
