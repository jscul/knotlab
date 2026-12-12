# Learning the whole next interior menu

**Standard statement.** In the [frozen experiment](../instrument.md), two named four-name ends are known. The $2m$ other names form an unknown ordered list of unordered pairs. Recover the whole interior menu after the specified meeting of the ends, using independent complete visible words from one fixed physical history.

**Nearest result.** Before the write every pair is offered. After it, the missing words require opposite letters separately on each interior pair, and their menu is exactly the original matching. Thus predicting the requested menu is equivalent to recovering the named matching. The earlier theorem gave its worst-case storage cost when no examples were supplied. [Common-write proof](../../SIX-CHOICES-20261211-001/memory.md#one-common-write-can-disclose-an-entire-matching)

**Theorem.** As $m\to\infty$, uniform sampling of distinct allowed visible words requires and suffices with $\Theta(2^m\log m)$ samples. Uniform sampling of satisfying physical assignments followed by projection requires and suffices with $\Theta(\log m)$ samples. The success criterion is probability at least $2/3$ of returning the entire matching. Both upper bounds hold for every hidden physical order and matching. Both lower bounds already hold for average success under uniform renaming of the interior columns. The sampling and computational costs are given below.

## The missing words

Fix a matching $P$. Write $H_P$ for the missing set on the $w=2m+8$ visible names. A group is ordinary when exactly half its letters are ones. A group is exceptional when its weight is one above or below ordinary. A word in $H_P$ has exactly one exceptional group, with all remaining groups ordinary.

Here is a direct derivation. Fix the four fresh letters at a write. The new knot forbids total six-letter weights two and four. If the four letters have weight one or three, it excludes precisely the two opposite shared words $01,10$. At weight two it excludes precisely the two equal words $00,11$. At weight zero or four it excludes only one shared word. The old missing set has no two words differing in a single letter, by K2. Consequently a fixed exterior word has no extension exactly when the old and new exclusions are the two complementary pairs of shared words. This test starts at the first meeting with one ordinary end and one exceptional end in each missing word, by applying the same four-letter calculation at both ends.

For the inductive step split the newest end into the next two shared names and a pair that stays visible. If one earlier group is exceptional and all others ordinary, the old end must be ordinary. It excludes a full two-word pair only when the retained pair is ordinary, in which case the shared words are opposite and the new end must also be ordinary. If all earlier groups are ordinary, the old end must be exceptional. With an exceptional retained pair, the old exclusion is the two opposite words and the new end must be ordinary. With an ordinary retained pair, the old exclusion is the two equal words and the new end must be exceptional. No other case can exclude all four shared words. This proves the stated rule for $H_P$ at every length.

For an arbitrary proposed pair, the same calculation gives a missing exterior word precisely if two old missing words differ on exactly those two names. Either two-word exclusion has a complement at the new knot. Every new missing word passes to an allowed word under any one-letter flip, since changing an old exterior letter removes the old exclusion on both formerly missing shared words, and changing a fresh letter never preserves a two-word exclusion. Some word is allowed by the all-zero physical assignment. Thus the test gives the full K1–K3 permission. Before the common meeting it accepts every pair. In a single group one can swap opposite letters of an ordinary word while a different group is exceptional. Between two groups, start with every group ordinary and flip just one of the two named letters, first in one group and then in the other. This gives the required two missing words.

After the meeting between the two ends, any missing word must have every interior pair ordinary. If an interior pair were exceptional, both ends would need to be ordinary in the old word, fixing each shared bit separately once the other end letters were specified. There would be at most one excluded shared word. With all interior pairs ordinary, the remaining exclusion condition involves only the ends and the new names and is nonempty. For example give the remaining three letters of each old end weight one and the fresh quartet weight two. The old exclusion is then exactly the two opposite words. The new missing set therefore factors as $\{01,10\}$ on each interior pair times one nonempty missing set on the remaining names. Two missing words can differ on exactly two interior names precisely when those names are matched. This proves the reduction from the next menu to $P$ directly.

Each ordinary or exceptional interior pair has two possible words. Each ordinary end has six and each exceptional end eight. Consequently

$$
 |H_P|=2^m(96+36m),\qquad q_m=|H_P|/2^w=\frac{9m+24}{64\,2^m}.
$$

These counts and all the words in $H_P$ are independent of the order of the pairs.

## Uniform sampling on distinct visible words

**Overlap for any two matchings.** Give the edges of $P,Q$ their two different labels. Their union consists of common pairs and disjoint alternating cycles. Suppose $k$ pairs of $P$ are absent from $Q$, and the nontrivial cycles contain $\ell_1,\ldots,\ell_s$ pairs of $P$ each. Thus $\ell_i\ge 2$ and $\sum_i\ell_i=k$. The exact intersection is

$$
 |H_P\cap H_Q|=2^{m-k+s}\left(96+36\left[m-k+\sum_{i=1}^s\ell_i^2\right]\right).
$$

If an end is exceptional in both readings, every interior edge must have opposite letters. Each common pair and each cycle then has two assignments. The two possible end choices give the factor 96. If an interior edge is exceptional, the ends are both ordinary. A common exceptional edge must be the same in both readings. Otherwise the exceptional $P$-edge and exceptional $Q$-edge must lie on the same cycle. Indeed around each cycle the number of prescribed changes of letter must be even. Starting with every edge opposite, each separately specified exceptional edge reverses this parity. Putting one exception of each kind on the same cycle restores it, giving $\ell_i^2$ choices there. Every consistent choice still allows two assignments on each component. The letters identify which group is exceptional, so these counts are disjoint.

For $P\ne Q$ put $d=k-s\ge1$. The ratio of the intersection to either missing set is

$$
 2^{-d}\left(1+\frac{\sum_i\ell_i(\ell_i-1)}{m+8/3}\right).
$$

The sum in the numerator is at most $k\sum_i(\ell_i-1)=kd$. If $d\ge2$ the ratio is bounded by $(1+d)2^{-d}\le3/4$. If $d=1$ there is one cycle with $\ell_1=2$, giving $1/2+1/(m+8/3)\le5/7$ for $m\ge2$. In particular the exact support determines $P$. Its support and the uniform law on it reveal no order of the pairs. The equivalence to matching recovery concerns the subsequent interior menu only.

There are $M=(2m-1)!!=(2m)!/(2^m m!)$ named matchings. A true sample for $P$ rules out $Q$ if it belongs to $H_Q\setminus H_P$. The two sets have equal size, so this happens with probability at least $q_m/[4(1-q_m)]$. With $t$ independent samples the probability *any* wrong matching survives is at most

$$
 (M-1)\exp\!\left(-\frac{tq_m}{4(1-q_m)}\right).
$$

Keep any matching consistent with all the samples. For $m\ge2$, $t\ge 4(1-q_m)\log(3(M-1))/q_m$ suffices. This charges all wrong candidates, including near matches.

For the lower bound take the uniform prior on $P$ induced by uniform renaming. Every consistent ordered data set of $t$ examples has probability $[2^w(1-q_m)]^{-t}$ conditional on its matching. On each data set, the probabilities that a randomized decoder assigns to the different answers sum to at most one. Summing over at most $2^{wt}$ possible data sets bounds average success by $1/[M(1-q_m)^t]$. Thus success at least $2/3$ requires

$$
 t\ge\frac{\log M-\log(3/2)}{-\log(1-q_m)} .
$$

Here $\log M=\Theta(m\log m)$, since each factor is at most $2m$ and at least half the factors are at least $m-1$. Also $q_m=\Theta(m2^{-m})$ and $q_m\le -\log(1-q_m)\le q_m/(1-q_m)$. These elementary bounds prove the first sample order.

## Uniform sampling of complete physical assignments

Number the interior holders from $1$ to $m$ from the named left end. Each pair of shared hidden names can be in state $00,01,10,11$, in that order. Let $J$ be the four-by-four all-ones matrix and put

$$
 E=\operatorname{diag}(1,0,0,1),\quad T=2J+E,\quad
 v=(9,8,8,9)^{\mathsf T},\quad Z=v^{\mathsf T}T^m v.
$$

Given two neighboring hidden states, exactly two assignments to the visible interior pair give an odd six-name word. There is additionally one constant assignment if both hidden states are $00$, or both are $11$. These are exactly the entries of $T$. At an end, a mixed hidden state admits the eight even-parity words on the four visible names. Hidden state $00$ admits weights zero, one and three, giving nine words. Complementation gives the nine words for hidden state $11$. Summing over all actual hidden states now gives the exact physical assignment count $Z$.

**Exact physical moment theorem.** Give each visible letter spin $-1$ at zero and $+1$ at one. Each spin has mean zero by simultaneous complement. Write $T^k v=(e_k,o_k,o_k,e_k)^{\mathsf T}$. For distinct visible names the following table gives $Z$ times the expected product of spins.

| Locations of the two names | Product numerator |
|---|---|
| Both in interior holder $i$ | $2e_{i-1}e_{m-i}-8(e_{i-1}-o_{i-1})(e_{m-i}-o_{m-i})$ |
| Interior holders $i<j$ | $2e_{i-1}e_{m-j}$ |
| One in the left end and one in interior holder $i$ | $2e_{m-i}$ |
| One in the right end and one in interior holder $i$ | $2e_{i-1}$ |
| In distinct ends | $2$ |
| Two names of the same end | $2e_m$ |

To obtain these identities, use $u=(1,-1,-1,1)^{\mathsf T}$ and $a=(-1,0,0,1)^{\mathsf T}$. Weighting one interior name by its spin replaces $T$ by $D=\operatorname{diag}(-1,0,0,1)$. The two odd completions cancel, and the constant completions contribute their signs. Weighting both interior names by their spin product instead replaces $T$ by $E-2uu^{\mathsf T}$. Each odd six-name completion contributes minus the parity sign of the four hidden letters, and a constant contributes $+1$. Weighting a single end name replaces $v$ by $a$ because the four-name words of the required parity cancel in the first moment, leaving the signed constant when present. For two distinct names of one end the parity class again cancels and both constants have product $+1$, giving $(1,0,0,1)^{\mathsf T}$. Finally $Ta=a$ and $D T^k v=e_k a$. Inserting the indicated vectors and matrices in the product for $Z$ gives every entry, including $i=1$, $j=m$ and consecutive interior holders.

The recurrences are $e_{k+1}=5e_k+4o_k$ and $o_{k+1}=4e_k+4o_k$. From $(e_0,o_0)=(9,8)$ we have $1\le e_k/o_k\le5/4$ for every $k$. At one interior holder, write $e_L=e_{i-1}$ and $e_R=e_{m-i}$ and use matching notation for $o$. Then $Z=(T^{i-1}v)^{\mathsf T}T(T^{m-i}v)\le34e_Le_R$, and the numerator is at least $(2-8/25)e_Le_R$. Hence its spin product has expectation at least $21/425$.

For names at different interior holders write $e_L=e_{i-1}$, $e_R=e_{m-j}$. The denominator contains $T^{j-i+1}$ between the two messages. All entries of $T^2$ are at least 16, and this lower bound persists at higher powers. Each message has coordinate sum $2e+2o\ge18e/5$. Hence the spin product has expectation at most $2/[16(18/5)^2]=25/2592$. These finite-chain bounds hold uniformly over the hidden names and their order.

Average the spin products over the samples for each unordered pair of interior columns. Return precisely the pairs whose empirical average exceeds $1/32$, falling back to any matching if they do not form one. Each true mean is at least $1/64$ from this threshold in the correct direction. For completeness, for a spin product $Y\in\{-1,1\}$ the function $\log\mathbb E e^{z(Y-\mathbb EY)}$ and its first derivative vanish at zero. Its second derivative is the variance of $Y$ under the exponentially reweighted probabilities, at most one. Therefore its value is at most $z^2/2$. Applying the exponential Markov inequality to $t$ independent samples with $z$ of the appropriate sign bounds each one-sided error at distance $\delta$ by $\exp(-t\delta^2/2)$. A union bound with $\delta=1/64$ shows that $t\ge8192\log(3\binom{2m}{2})$ suffices. No independence across column pairs within one sample is needed.

For any protocol on $w$ visible bits, not even the physical multiplicity can transmit more than the size of the data alphabet in this elementary counting sense. Under uniform $P$, on any one data set the conditional probabilities of that data set for a given matching are at most one, also after averaging its unknown order. The successful guesses across candidate matchings have total weight at most one there. Average success is consequently at most $2^{wt}/M$. For $2/3$ recovery this gives $t\ge[\log M-\log(3/2)]/(w\log2)=\Omega(\log m)$. This proves the second sample order without assuming uniform probabilities on the projected words.

## Costs and controls

* **Blind prediction.** With zero samples the best average success under uniform interior renaming is $1/M$. A uniform random matching attains the same success for every history. In contrast, always refusing a uniformly chosen individual pair of interior names is correct with probability $1-1/(2m-1)$. For $m=0,1$ the matching problem itself is vacuous or unique and needs no samples. The asymptotic bounds concern growing $m$.
* **Uniform distinct words.** A sampler knowing the actual matching generates $w$ independent fair bits, rejects the explicit missing condition, and repeats. It has expected $1/(1-q_m)$ attempts per sample and expected $O(m)$ work and random bits. The observer receives only the word. A direct version-space decoder tries $M$ candidates, with $O(m)$ work per candidate and row, hence $O(t mM)$ operations. Candidates may be generated one at a time with the rows retained. The statistical upper bound does not prove that this computational cost is necessary.
* **Uniform physical samples.** Precompute suffix messages $T^k v$ for $0\le k\le m$. Their entries and $Z$ have $O(m)$ bits because the entire physical assignment has only $4m+10$ bits. In a fixed enumeration of completions, draw one uniform integer in $[0,Z)$ using fair bits and rejection, costing $O(m)$ random bits in expectation. Unrank at the left end by its hidden state and one of the admissible visible words, then at each interior by its next hidden state and one of its $T_{st}$ visible completions, and finally at the right end by its visible word. The suffix message gives exactly the size of each continuation group. There are only a constant number of alternatives per step. This uses $O(m^2)$ bit operations per row and $O(m^2)$ bits for all messages, with the same bound for preprocessing by the two scalar recurrences. Each complete physical assignment corresponds to exactly one rank. Forget the hidden letters before handing the word to the observer. The empirical decoder uses $O(t m^2)$ signed increments and $O(m^2\log(t+1))$ bits of counters, in addition to column indices. Explicit output of the whole interior yes/no table has $\binom{2m}{2}$ entries. The matching itself can be listed in $m$ pairs.
* **Moments under the first weighting.** On uniform distinct allowed words the correlation of two true interior partners is $q_m[1-2/(m+8/3)]/(1-q_m)$. For two names in the same end it is $q_m(3m+4)/[3(1-q_m)(3m+8)]$. Every pair in distinct groups has zero correlation. To see this, the complete uniform cube has zero product mean. On uniform missing words a specified interior pair is exceptional with probability $1/(m+8/3)$, and opposite otherwise. A specified end is exceptional with probability $4/(3m+8)$. The spin product in that end has mean zero on an exceptional end and $-1/3$ on an ordinary end, by counting the equal and opposite pairs among its four letters. Distinct groups are conditionally independent and their spins are balanced after fixing the identity of the exception. Subtracting the missing contribution gives all three formulas. Thus the exact second moments identify the matching even under this weighting. Their separation decays exponentially. The sample-optimal upper bound uses the support.
* **Parity primitive.** If the physical relation allows exactly one fixed parity of six letters, the entire chain imposes only the corresponding aggregate parity on the visible word. Given an admitted word, the required parities of the successive hidden pairs are forced from the left end. Each of the $m+1$ hidden pairs has two choices, for exactly $2^{m+1}$ physical completions. The protocols coincide, independently of the hidden matching and order. The actual next interior menu is complete in this changed law. Predicting that menu needs no learned pairing.

For a literal check with $m=2$, the four physical knots admit 21,106 assignments and 3,424 distinct visible words. Each matching misses 672 words, with 480 missing in common for two different matchings. Direct counting of the allowed assignments gives every entry of the physical moment table at this size, and all 66 two-name moments under the uniform visible law.

The observer is supplied the chain family, end labels, sampling law and next write. The current complete menu is the same for all histories in this family. All sample statements concern independent words on a fixed instance. Uniform renaming supplies the lower-bound prior and blind comparison only.
