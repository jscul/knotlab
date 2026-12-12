# How many decisions come from the continuing family?

Count births after the six-name seed. At each birth give each distinct legally offered unordered pair the same conditional weight. Almost surely the number of draws in the continuing family through birth $n$ is of order $\log n$. The same bounds hold for meetings of different makers. For every fixed integer $R\ge1$ they also hold for meetings farther than $R$ co-knotted steps. Even the actual choices with a refused alternative at exactly the same separation and with the same radius-$R$ physical views occur this many times. The constants for the latter claims can depend on $R$. Every introduced name is eventually used.

These statements concern the supplied physical weighting in the [study design](../instrument.md). Birth number counts all choices, including the many births among outside sets. The estimates assert two eventual constant bounds almost surely. They do not identify a limiting coefficient.

## The menu used in the probability calculation

Use the [proved description of the missing words](../proof/proof.md). Write $F$ for the number of available names in the continuing family. Any pair of these may meet. Outside it the pair menu is a disjoint union of complete menus on individual sets of size 2, 4 or 6. An outside set may contain two separate odd groups. Treat it as one pair menu until the specified transition splits it. In particular, outside pairs of different makers cannot simply be ignored.

There are always at least six names in the continuing family, and after the first birth there are at least two sets in it. The seed has six. A meeting within an even continuing set replaces its spent pair with four new continuing names. A meeting within a continuing odd group reduces that group from three names to one. The previously existing quartet elsewhere in the family stays there, and the four names made by this particular write form an ordinary **outside** quartet. A meeting between the two odd groups of one set replaces that set by a continuing quartet. A meeting across two different continuing sets makes the new family from their two odd remainders and a fresh quartet, for a total of 6, 8 or 10 names. In this last case all other sets leave the family. Outside choices never change this family. At any family draw its total increases by at most two. These facts follow by the set transition induction. After the seed the last continuing quartet cannot disappear. A write using two of its names produces a replacement quartet, a write inside an odd group leaves it alone, and every cross-set write supplies a new quartet.

At a stage with $t$ births past the seed let $A_t=6+2t$ be the number of available names and $Q_t$ the number of physical choices. Summing the complete menus gives the bounds

$$
A_t/2 \ \le\ Q_t\ \le\ \binom{F}{2}+\tfrac52(A_t-F).
$$

Indeed a set of size at least two offers at least half its size in pairs, and a set of size at most six offers at most five halves of its size. Conditional on taking a family action, the pair is uniform among its $\binom F2$ pairs.

## Returning to a bounded family and counting in physical time

Write $K_n$ for the number of continuing-family draws among the first $n$ physical births. The conditional probability of a family draw at the next birth is at least

$$
\frac{15}{15+(5/2)(6+2t)} \ \ge\ \frac{1}{2(t+1)} .
$$

This gives $K_n\ge c\log n$ eventually almost surely and ensures that every later family epoch is reached. Write $H_n$ for the number of physical draws that both use the family and start with $F\le12$. At every birth its conditional probability is at most $66/(3+t)$, using the lower bound on $Q_t$. Thus $H_n\le C\log n$ eventually almost surely.

For the two bounds just used, if conditional success probabilities are at most deterministic $p_t$, then successive conditioning gives

$$
\mathbb E e^{s\sum X_t}\le\exp((e^s-1)\sum p_t),\qquad s>0.
$$

For lower bounds $p_t$ use the exponential of the negative sum, bounded in expectation by $\exp(-(1-e^{-s})\sum p_t)$. Cap any proposed upper probability at one. Here the sums are positive constant multiples of $\log n$ to within bounded terms. Markov's inequality at $n=2^j$, with thresholds respectively large or small constant multiples of $j$, gives summable error probabilities. Monotonicity supplies the intervening $n$. This reasoning uses conditional bounds, without independent births.

We still need to control the possibly large-family draws missing from $H_n$. Observe the process at successive family draws. While waiting for one, outside draws do not affect the family. At the first such draw its pair is uniform within the family, since the probabilities for its individual pairs remain equal at every physical choice before that draw. If its size exceeds 12, the chance of choosing two names from the same constituent set is at most

$$
\frac{(5/2)F}{\binom F2}=\frac5{F-1}<\frac12 .
$$

With probability at least one half the family therefore resets to size at most ten. Divide consecutive family draws into disjoint pairs. At the beginning of each pair, if the size is at most 12 the first counts toward $H_n$. Otherwise its conditional probability of resetting before the second draw is at least one half. Each such pair has conditional probability at least one half of containing a draw counted by $H_n$. The same lower-tail argument with constant $p_t=1/2$ gives a positive fraction of successful pairs eventually almost surely. Thus $K_n\le C'H_n+O(1)$ eventually, which proves the upper logarithmic bound in physical time.

## Lifetimes and meetings of different makers

Because outside births do not increase $F$, its size at time $t$ is at most $6+2K_t$. The physical menu bound now implies that $Q_t\le C_0(t+1)$ for all sufficiently large $t$, almost surely, with an absolute constant. Each available name has at least one offered partner. At the next physical birth that name has conditional chance at least $1/Q_t$ of being used. For rigor, start at a deterministic $m$ after its birth and stop at the first subsequent violation of the bound on $Q_t$. The chance of still being unused through $n$ while the bound holds is at most

$$
\prod_{t=m}^{n-1}\left(1-\frac1{C_0(t+1)}\right).
$$

The product tends to zero. Taking the union over $m$ and the countably many introduced names proves the lifetime statement. In the completed infinite record, almost surely every name has two occurrences. The continuing family belongs to the succession of finite stages. Each finite-stage projection still persists on its originally measured names by the [old-word extension argument](../../LIVE-READING-20261211-001/proof/proof.md).

Each maker contributes its surviving names to a single group in the bookkeeping. They begin together as a quartet, or the seed's six names, and all updates shorten a group or move its entire residue. An ordinary outside set with two odd groups from different makers can support a different-maker birth. Each such birth uses one name from each group and dissolves their joint set, leaving separate ordinary even remainders and an ordinary quartet. Shortening one of its odd groups instead preserves that same set. The only operation creating a new set of two odd groups is a cross between different continuing sets, at most once per continuing-family draw. An existing set may later leave the family, but no two outside sets combine. Consequently no more than $K_n$ outside different-maker meetings can have occurred by time $n$. Even counting all continuing-family draws, there are at most $2K_n$ different-maker meetings overall. For $R\ge1$, a meeting past $R$ co-knotted steps necessarily uses two makers, so the same upper bound applies.

The lower logarithmic bounds, including the matched refusals, follow from the [finite trial and its repetition](trial.md). Radius zero has a simple convention issue. Distinct names are at least one co-knotted step apart, so the number of meetings at distance *strictly greater than zero* is $n$. Counts requiring a refused partner at equal separation are still logarithmic there. A pair at one step has a common maker, and all surviving names of a common maker may meet. A refused pair cannot have that separation.
