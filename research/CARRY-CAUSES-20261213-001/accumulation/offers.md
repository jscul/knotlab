# A test at the moment before the draw

**Statement.** Take a fresh loss of type $X$ with acting size $a$ and whole daughter size $v=a+4$. Use the [eligible-name drawing](../instrument.md). At rank $n$ of the **whole** family, count the distinct legal unordered pairs which, if paid next, would produce another loss of type $X$ reached from the opening. Call the count $W_n$. Test the actual named omission for each link. Several explanations, or several renamings of the same paid pair, cost one. The observer never takes a proposed payment to steer the drawing.

There is a dichotomy for each such type.

* If no [fixed-rank test](finite.md) gives mean above one for this type returning to itself, then $\sup_n \mathbb E W_n<\infty$.
* Otherwise, with the [own rate](rate.md) $\lambda_X>0$, for every $0<q<\lambda_X/4$ we have
$$
                 n^q\le\mathbb E W_n\le C_X n^{\lambda_X/4}
$$
at every sufficiently large rank. In particular even a subpower bound on an unbounded deterministic subsequence suffices to exclude this type as a witness.

Hence survival from the specified source has positive probability **if and only if some type genuinely reachable from it has unbounded mean numbers of these offered returns starting from that type**. No common bound over types is required on the negative side. The theorem changes what one has to count. It does not assert which side occurs.

## When the mean for a type can grow

Let $d_n$ count unused copies in expectation as in the [inventory identity](observe.md#one-late-interval-suffices), with $S_n=v+4n$. Each eligible pair in an $a$-part has probability $2/((a-1) S_n)$. Thus
$$
           d_{n+1}-d_n=
           \frac{2\mathbb E W_n/(a-1)-v d_n}{S_n}.
$$
A uniform bound on $\mathbb E W_n$ immediately bounds $d_n$. A single successful rank test would force unbounded means, even for this type itself.

More precisely, on the positive side, the [fixed-interval growth proof](../qreview/rate.md) from $X$ gives $d_k\ge c k^{q'}$ eventually, for each $q'<\lambda_X/4$. Work at $k=\lfloor n/2\rfloor$ on all unused copies there. In each copy ask for one fixed legal self-return history **short of its last payment**, of length $L$ through the preparation. The chance that the family gets exactly $L$ services between ranks $k$ and $n$ is bounded below uniformly for large $n$. For example, sum over the $\binom{n-k}{L}$ placements. Each required service has probability at least $v/(v+4n)$ and each nonservice at least $1-(v+4L)/(v+4k)$. Their product times the number of placements has positive lower limit. The chosen local pairs have a further fixed positive conditional chance. The last offered pair then qualifies. The other families' actual births stay in the history. The trials can depend on each other. Their resulting pairs are disjoint, so $\mathbb E W_n\ge c_X d_k$. Choose $q'$ strictly between $q$ and $\lambda_X/4$.

## Why a bounded mean cannot hide bursts of arbitrary height

Take the small-visit threshold $b$ in the [all-depth bound](all.md) at least $a$, and take the larger threshold $M$ in the [finite test](finite.md#a-finite-set-of-sizes-that-every-surviving-line-has-to-use) for that $b$. A hypothetical successful payment has an actual chain of earlier reached losses leading to it. The last issuer $Y$ along this chain of acting size at most $M$ exists, since the opening itself qualifies. It can reach $X$ and is reached from $X$. Only the finitely many bounded types in this class matter. Write $\Lambda=\max(0,\lambda_X)$.

For each actual reached $Y$ of this class include a separate upper count. From it follow every possible small visit, carrying $Y$ and allowing only genuinely reached new issuers **larger** than $M$ on the chosen link path. Other payments still occur without restriction. At every observed whole part of size $a$ in this process with a possible direct use of some carried issuer, record one occurrence on entry. Include the initial daughters if applicable, and visits made by services that are not reached losses. Record it until that whole part next acts, even if an outside service meanwhile destroys the opportunity.

This covers the part of every counted offer. After that part was formed, no further service inside it has occurred. An exterior loss paid after separation cannot by its own omission change permission within the part. Every remaining cause on the chosen path to this offer was therefore available by the formation of this part. Its actual intervening work followed by the proposed payment witnesses the required possibility at entry. The same argument keeps the appropriate comparisons through earlier visits. We may overcount even an arrival reached through more than one bounded ancestor.

The expected total number of such recorded visits from a fresh $Y$ is finite. Indeed the larger-only transfer estimate in the finite test contracts the sum of active prices over successive generations of small visits, and each recorded visit costs at least one. The finite first-entry charge also covers $Y$ starting above $b$. The possible-use test on this future concerns only issuers beginning with $Y$. Thus its distribution is the fresh one. Occurrence at entry is observable, defined by existence of a finite extension without assuming that extension will occur.

In auxiliary time, let $g_Y(s)$ be the expected number still recorded at age $s$ from one such $Y$. Each residence has conditional mean $1/a$ at entry. A residence of length $u$ intersects at most $2+u$ unit intervals. Hence
$$
                     \sum_{j\ge0}\sup_{j\le s\le j+1} g_Y(s)<\infty .
$$
The expected number of reached $Y$ arrivals in any unit interval starting at $t$ is at most $C e^{\Lambda t}$ by the [return within a class](../active/rate.md#all-reached-losses-in-auxiliary-time), allowing the initial root too. At each such arrival the future upper count has the given fresh mean. Sum at a fixed auxiliary time $T$, grouping the arrivals by their integer ages at $T$. The last two estimates give a bound $C_X e^{\Lambda T}$ on the mean total still recorded. This sum uses conditional expectation at arrival. It does not select the history's final cause in advance.

At the time $\sigma_n$ of service $n$, the observed total still recorded covers $W_n/\binom a2$. Each covering occurrence has a further conditional expected residence through one more time unit of $(1-e^{-a})/a$. The time $\sigma_n$ is independent of the entire ranked prefix. With probability at least one half it falls within a fixed distance of its mean $\tfrac14\log(n+1)+O_X(1)$ by the bounded variance of the sum of holding times. Integrate the upper count over that fixed window enlarged by one time unit. This bounds $\mathbb E W_n$ by $C'_X (1+n)^{\Lambda/4}$. The argument uses persistence of the **upper count**. A qualifying pair itself could cease to qualify immediately after an exterior draw. [Independent check](../qreview/offers.md)

**On a single history.** If no fixed-rank test for $X$ succeeds, then almost surely eventually there are no offered returns of this type, even if a different type downstream can survive. Indeed infinitely many reached payments of types in its bounded mutual class would give infinitely many endpoints of paths staying within that class at bounded issuers. A bounded issuer on such a path can reach $X$ again. Finite direct offspring almost surely would give an infinite path with this restriction. Positive probability of this event forces a successful test within the class by the [restricted argument](finite.md#positive-survival-would-require-many-independent-new-starts). Finite conversions in both directions would give $X$ positive rate too. So there are only finitely many of the relevant bounded issuers, each recording finitely many visits, each eventually served. This conclusion alone would not imply convergence of the mean to zero.

## The obstacle is the average, even at birth 35

For the fourteen and its 36 possible crosses, the [one-step allowance](observe.md#a-concrete-target-on-the-fourteen-at-birth-35) is 117. A pointwise upper bound of 117 fails. Start at 35, make $m$ unused copies by the [two-copy continuation](../replay/fork.md) on one active copy at a time in $16(m-1)$ services. Use another fourteen services in **each** of the $m$ families. Redeem the pair and take the nine births that divide the resulting six. Take two doubles in each of the two new sixes, stopping before either cross.

Either next cross can come first on the checked tape. The local high explains it with all the other preparation retained. Each of the two new groups of six within one fourteen is intact, so permutations of its slots preserve the actual and omitted tests. All 36 corresponding crossings per fourteen qualify separately. The $2m$ fourteens use disjoint names. In particular
$$
                 W_{30m-16}\ge72m,\qquad W_{44}\ge144\quad(m=2)
$$
on these chosen histories. A specified local order has probability at least $\prod_{i<30m-16}\binom{18+4i}{2}^{-1}$, with $i$ starting at zero. This proves possibility, including the entire cost of that particular preparation. Such histories provide no lower bound growing with $m$ for the unrestricted **mean**. The open step is to bound the mean with the real earlier links retained, or to find a finite test exceeding one.

**Check of the average at that very cut.** Under the requested drawing from fresh 35 the mean at 44 is below **38.07**, despite the tape with 144. Here is a bound with no restriction on any later routes. Write $K=36\lfloor S_i/14\rfloor$, $z=2/(13 S_i)$ and $p=22346422313/283391685720$. Split the offer count in expectation as $A+B$ according as a genuine direct successor of 35 has or has not yet occurred by rank $i$. Let $r$ be that first-event probability by $i$. Then
$$
 A\le Kr,\qquad z B\le p-r,\qquad
 B\le K\,35/[(2i+5)(2i+7)].
$$
Indeed taking a counted offer without a preceding direct successor would itself produce the first one. And such an offer requires 35 still to be effective after $i$ services by the [same tail bound](idle.md#include-the-cost-of-the-first-link), now without the cap on a first success. Hence
$$
 \mathbb E W_i\le K\min\{1,\ p+(1-zK)\,35/[(2i+5)(2i+7)]\}.
$$
[Exact arithmetic](offers.py) keeps this allowance below 117 through rank 142 inclusive. It reaches 119.603 rounded up at 143. This particular bound counts every physically possible offer after one real link. The all-rank question requires a different argument.
