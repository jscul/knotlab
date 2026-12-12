# An exponential cost at every sufficiently late stage

**Claim.** For the eight-place law that allows odd totals and both constants, draw uniformly among all eligible unordered pairs before each new birth. Start with one copy. With probability one, from a finite stage on, **every** missing word at size $n$ takes width $\Theta(n)$ and $\exp(\Theta(n))$ lines to refute in ordinary resolution with weakening on the pinned direct encoding. The constants in the lower bounds can depend on the history. We count the seed in $n$.

At size $i$ let $m_i$ count the available unordered pairs. Thus $m_i=M_{i-1}$ in the [probability argument](rate/proof.md). Almost surely $m_i\ge a i^2$ eventually for some $a>0$. Intersect that event with the probability-one event of equation (1) of the [counting argument](count/proof.md). Neither is a conditioning rule for a subsequent draw. The actual product of conditional chances along the first $n$ copies satisfies
$$
 L_n=\prod_{i=1}^{n-1}m_i^{-1}\le C^n/((n-1)!)^2
$$
for a finite history-dependent $C$, by enlarging it for the finitely many initial terms. Consequently the least width, maximized with one, is eventually at least
$$
 \frac{1}{C_8 C}\left(\frac{n!}{n^6}\right)^{1/n}=\Omega(n).
$$
Here $C_8$ is the counting constant. Use $n!\ge(n/e)^n$. The minimum is taken over the complete list of missing words. The estimate does not require a separate probability bound for each word.

Each birth after the first hides two old names. After fixing the word, the direct clauses involve $N=2n-2$ hidden names and have width at most eight. Choose an integer lower bound $w=\lfloor c n\rfloor$ on the least width, decreasing $c$ if necessary. For $h=\lfloor w/2\rfloor\ge8$ and $d=w-h-1$, the [width-to-size argument](../HARD-BINDING-20261211-001/size.md) forces at least $\exp(hd/(2N))$ lines. Conversely for every full assignment a violated clause can be weakened to exclude just that assignment. Resolve the assignments in successive pairs that differ on the last remaining name. This takes width at most $N$ and $O(2^N)$ lines with unrestricted weakening, still exponential with one-literal weakening. Both estimates hold simultaneously for every missing word.

**What differs between the draws.** A uniform first eligible name and then a uniform partner gives repeated production by different parts and [diverging least width](../HARD-BINDING-20261211-001/random/proof.md). With uniform unordered pairs, just one side of each finite separation keeps acting infinitely often, including descendants, yet even the easiest exclusion eventually has exponential proof cost. The evidence establishes no ordering of the two rates. The proof does not restrict other encodings, other proof systems or arbitrary algorithms.
