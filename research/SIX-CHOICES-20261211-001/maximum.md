# Largest number of names that have continued choosing together

Take the family in the [classification](proof/proof.md) and the uniform weighting of [the probability argument](probability/proof.md). Count its available names, not the number of physical knots or the width of the full binding. Write $M_N$ for the largest such count seen through the first $N$ draws **in that family**, including the seed. Draws elsewhere cannot change the count or the family menu. At its next draw the conditional choice inside the family is uniform as shown in the probability argument.

We prove the following asymptotic statement, with natural logarithms and probability one:

$$
M_N \sim \frac{2\log N}{\log\log N}.
$$

This concerns the running maximum. It does not say the current family tends to infinity. The following proof uses the partition carried by the calculation. Once it exceeds six names this family is the unique largest complete set of mutually eligible partners since every outside set has size at most six.

### Upper bound

The size $s$ is even. It can increase by at most two per family draw. After choosing in different sets within the family, the size is at most ten. At size $s\ge12$ the probability of taking both names from the same set is at most $5/(s-1)$, since a set has at most six names. Split the draws at choices between different sets. Starting from at most ten, to reach an even $m>12$ before such a choice, each size $12,14,\ldots,m-2$ must be visited. At its first visit the next family draw must be within one set. By successive conditional bounds the chance is at most

$$
\prod_{s=12,14,\ldots,m-2} \frac{5}{s-1}
=\exp\bigl(-\tfrac12m\log m+O(m)\bigr).
$$

The logarithm estimate follows by bounding the sum of increasing logarithms by adjacent integrals. The possibility of a step that stays at a size or returns to it does not help at the first visit. There are at most $N+1$ starting points by draw $N$, each with this same upper bound, conditional on its past.

### Lower bound

After the first meeting, the family always has at least two sets. At size at least eight, a draw between two sets has probability at least $1-5/(s-1)\ge 2/7$. At size six with at least two sets it is at least $8/15$ by their minimum size two. On this event we have two odd groups and a new quartet. Taking one name in each of the odd groups has conditional probability at least $1/45$ and produces two active quartets, with both old remainders outside. The same choice works when the odd groups are singletons. This preparation is possible from every post-seed state in two family draws.

From two quartets, keep choosing two names in the same even set. All family sets stay even, and each such draw gains two names. The conditional chance at size $s$ is at least $1/(s-1)$, since each name has at least one partner in its own set. Thus a block of at most $m$ family draws, from any post-seed state, reaches $m$ or higher with conditional probability at least

$$
q_m=\frac{2}{7\cdot45}\prod_{s=8,10,\ldots,m-2}\frac{1}{s-1}
=\exp\bigl(-\tfrac12m\log m+O(m)\bigr).
$$

The chance of missing it throughout the next $N-1$ draws is at most $(1-q_m)^{\lfloor(N-1)/m\rfloor}$. This uses no independence assumption about consecutive blocks.

### Both scales

Use $N=2^j$. For each fixed $0<\epsilon<1$ take the nearest even integers above and below $(2\pm\epsilon)\log N/\log\log N$ respectively. The upper failure probability is bounded by $N^{-\epsilon/2+o(1)}$ and the lower by $\exp(-N^{\epsilon/2+o(1)})$. Both sums over $j$ converge. The probability of any failure past a large index is bounded by the corresponding tail sum. Monotonicity of the maximum and the ratio of the scales at adjacent indices tending to one extend the bounds to all $N$. Take a countable sequence of positive $\epsilon$ tending to zero.

By the [physical count theorem](probability/proof.md), after $t$ actual births the number of family draws is of order $\log t$ almost surely. Substitution gives the maximum through that many physical births as

$$
(2+o(1))\frac{\log\log t}{\log\log\log t}
$$

almost surely. This limit offers no small-size estimate. In particular it is compatible with repeated actual decisions outside each fixed nearby range as well as with the whole binding gaining two available names at every birth.
