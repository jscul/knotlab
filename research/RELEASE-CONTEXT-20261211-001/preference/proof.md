# An equal-value preference without a support restriction

Fix the legal order independently of all letter values. For a pair $a,b$ let $r=\mathbb E[(-1)^{a+b}]=2\Pr(a=b)-1$. Complementing every letter preserves each unconditioned weighting, so the individual signs have mean zero. For a four-single release still available at stage $n$, the following are uniform in the order.

| Weighting | Marginal preference $r$ |
| --- | --- |
| Uniform successive completions from a uniform seed | At least $1/66$ |
| Uniform complete physical assignments through $n$ or any later cutoff, projecting back to the pair | Greater than $1/700$ |
| Uniform distinct allowed exterior words **at $n$** | Exactly the probability that the rest of that exterior forces the pair equal |

The last probability is exponentially small in $n$ by the [support bound](../freedom.md#releases). For either physical weighting the positive lower bound persists, up to an exponentially small loss, on pooling just the sampled contexts that allow all four pair values. A specified free context can favor mixed values. A fixed-order history may have correlations between observations at different stages.

## Successive completions

Write $\sigma_x=(-1)^x$. At a nonseed birth every input pair admits 32 odd completions, and matching inputs admit one extra constant completion. A single fresh sign has conditional mean $(\sigma_i+\sigma_j)/66$ given the past. The product of two distinct fresh signs has conditional mean $\mathbf1_{i=j\text{ in value}}/33$. In the 32 odd completions the fresh-letter means and these two-letter products vanish. Any two distinct seed letters have correlation $2/130=1/65$.

All pair correlations, including for letters from different births, are nonnegative. Induct on the latest birth. A pair born together has the displayed nonnegative mean. For a new sign paired with an older sign, the one-letter regression writes their expectation as the sum of two earlier correlations divided by 66, with a repeated sign contributing one. Hence the inputs of any maker agree with probability at least $1/2$. Its fresh pair has $r=\Pr(\text{maker inputs agree})/33\ge1/66$. Later successive draws preserve this marginal. The seed value applies directly if the pair came from the seed.

For the pure odd-parity table the number of completions at every birth is exactly 32, independent of its inputs. Uniform complete sampling to any cutoff and successive sampling then give the same earlier marginal. Any pair in a fresh six is uniform on its four words, since the remaining four fresh letters can supply either parity in eight ways. The two exceptional constant rows in the actual eight-place law change this calculation.

## A quantitative bound for future physical counts

For a finite cutoff, let $z$ be the number of future completions from a specified word on the currently available names, without enforcing any earlier constraints again. Put $\rho=1/6$ and $p=(1-\rho)/2=5/12$. For any subset $D$ of currently free names, pinning all the others arbitrarily,
$$
                \left|\sum_D\chi_D z\right|\le \rho^{|D|}\sum_D z,
             \qquad \chi_D=\prod_{x\in D}\sigma_x .             \tag{1}
$$
Here $\sum_D$ sums all assignments of those bits. This sharpens the constants in the [backward continuation calculation](../../SOURCE-CHOICE-20261211-001/weightings.md#a-bound-that-survives-uniform-weighting-at-a-distant-cutoff). It also holds if a designated birth's local table is removed and its fresh bits are unconstrained.

At the cutoff $z=1$. In one backward step let $k$ of the two consumed inputs be in $D$, let $j=|D|-k$, and call the six fresh names $U$. If $k=0$, sum the bound on the $j$ untouched names over the allowed fresh rows. For $k=1,2$, the ordinary odd rows at fixed $U$ supply $2^{k-1}$ input choices of a prescribed parity. Their signed sum divided by their total mass has absolute value at most $\rho^{j+6}$, by (1) at the next step. The extra constant rows contribute at most $\rho^j$ times their own mass. Relative to the odd-row mass, that extra mass is at most
$$
 d_1=((1+\rho)/2)^6,\qquad
 d_2=\tfrac12\bigl(((1+\rho)/2)^6+((1-\rho)/2)^6\bigr).
$$
For one free input the other fixes the sole possible constant. Each specified fresh bit has conditional probability at most $(1+\rho)/2$ by the one-letter bound. For two free inputs divide the probability of either constant by two, since each odd-row parity has two input choices. The indicator of either constant is $2^{-5}\sum_{T\subseteq U,\ |T|\ {\rm even}}\chi_T$. Applying (1) to each character gives the stated $d_2$, also after averaging any other free letters. Directly $\rho^6+d_1<\rho$ and $\rho^6+d_2<\rho^2$. Dividing by at least the odd-row mass proves the induction. At a removed birth the future total is independent of both consumed bits. A signed sum involving either is zero, and otherwise summing over unrestricted fresh bits preserves the bound. In particular under normalized future counts each specified free bit has conditional probability at least $p$, even given any subset of the other bits.

## Two unspent names of the same maker

First take a horizon at which the pair remains unused. Temporarily drop its maker's constraint and omit the two now-free target bits. Give each remaining compatible physical assignment equal weight. Write $W$ for this auxiliary probability law, and $Z$ for the other six letters of the maker. For fixed $Z$, there are always two ways to fill the pair to give odd total. The sum of their sign products is $-2\chi_Z$. When $Z$ is constant there is one more allowed filling, of sign product one. Restoring the maker thus gives the exact identity
$$
 r=\frac{\Pr_W(Z\text{ constant})-2\,\mathbb E_W\chi_Z}
           {2+\Pr_W(Z\text{ constant})}.                         \tag{2}
$$

For a nonseed maker, $Z$ consists of its two earlier inputs and four other fresh names. Conditional on its entire past under $W$, its fresh letters have exactly the normalized future-count weighting, since this maker imposes no condition. Thus $|\mathbb E_W\chi_Z|\le\rho^4$. If its inputs agree, the probability that the four fresh bits all match their common value is at least $p^4$.

The probability under $W$ that these two inputs agree is at least $p(1-\rho^4)/2$. To see this, go to the birth of the newer input, or their common birth. Fix the history before that birth. Under the normalized future counts *before imposing that birth's local table*, its designated bit matches the given older value with probability at least $p$. At a common birth condition first on one designated bit and match the second. At least four other fresh letters are still free, also in the seed case. Given the designated values, the probability that they complete the required odd total is at least $(1-\rho^4)/2$ by (1). These outcomes all obey the birth's table. Conditioning that table to hold divides their probability by at most one. This reasoning continues to use (1) for a future with the designated later maker omitted.

Combining these estimates in (2) gives the positive lower bound
$$
            r\ \ge\ \frac{p^5(1-\rho^4)/2-2\rho^4}{3}
                 =\frac{3051547}{1934917632}>\frac1{700}.          \tag{3}
$$
For a seed pair all six remaining seed names are available under the unrestricted seed weighting with its future counts. Then $\Pr_W(Z\text{ constant})\ge2p^6$ and $|\mathbb E_W\chi_Z|\le\rho^6$, giving a larger bound by (2). This proof through a cutoff with both names unspent applies to **any** pair from the same birth.

For a qualifying release the bound also survives a later use. Its first use spends the pair together, and its younger side thereafter meets the rest through just those two actual names by [physical separation](../../SHARED-PROOFS-20261211-001/release.md). Drop this younger side first. On the remaining history the old pair is unspent and (3) applies. Reinstating the younger side multiplies the two equal-input masses by one common factor and the two mixed-input masses by another. Complementation gives the equal orientations the same count. The two mixed orientations also have the same count.

Normalize the unrestricted future counts on the younger side's first six fresh bits $U$. With equal inputs $cc$, their accepted mass is $(1-\mathbb E\chi_U)/2+\Pr(U=c^6)$. With mixed inputs it is $(1+\mathbb E\chi_U)/2$. The equal-input factor is larger since $\Pr(U=c^6)\ge p^6>\rho^6\ge|\mathbb E\chi_U|$. Reattaching this side can only increase the pair preference. The estimates are uniform over the horizon and survive passage to subsequential limits on finite lists.

## Support, conditioning and observations

The missing exterior relation at a release has the form $\{01,10\}\times M_C$. Write $D$ for the event that the rest of the sampled exterior belongs to $M_C$. On $D$ the pair is forced equal. Otherwise all four pair values occur. Under uniform distinct allowed words each free context is exactly balanced between equal and mixed values. Consequently $r=\Pr(D)=u/(2-u)$ for $u=|M_C|/2^{|C|}$. Under either physical law the conditional signed mean pooled over the free contexts is exactly
$$
                   \mathbb E[\sigma_a\sigma_b\mid D^c]
                       =\frac{r-\Pr(D)}{1-\Pr(D)}.
$$
The [uniform support estimate](../freedom.md) gives $\Pr(D)\le C e^{-cn}$. Hence at every sufficiently late qualifying stage the pooled free-context preference under the two physical laws is bounded below by half their respective positive constants.

In the [six-knot release control](../controls/results.json) the target names are 12 and 13. The unspent seed names 6 and 7 were fixed to zero, the first three later child sixes to all zero, and the last child six to a particular word of weight one. Enumerating the 1,024 hidden words gave counts $(61,60,60,57)$ on the pair in order $00,01,10,11$. Thus this free context favors mixed values, 120 ways against 118. The successive masses in the same order, after common rescaling, were $(2190698496,2180039168,2180039168,2053335040)$ and also favor mixed. Without the context pins, summing the seed's two leftover places and the four children's $32$ or $33$ completions instead gives uniform physical correlation $1117793/71438437$. Under successive completions the same example gives $1/65$. The two-context pilot and the separate unpinned count each took under 0.002 seconds with a 128 MiB cap.

A constant preference can be detected against fair pair signs with a bounded number of independent restarts at fixed confidence, even after retaining only free contexts. If only pair signs are observed and their true mean is $r\to0$, comparison with fair signs takes order $r^{-2}$ independent samples at fixed confidence. The empirical mean has variance at most the reciprocal of sample size. For the converse the likelihood ratio of $k$ signs against the fair law has second moment $(1+r^2)^k$, so total variation is at most $\frac12\sqrt{(1+r^2)^k-1}$. Thus the uniform distinct-word law has an exponentially small marginal signal and zero signal once restricted to free contexts. These are statements about sampled values on a given order, with actual occurrences of a forcing context counted separately.
