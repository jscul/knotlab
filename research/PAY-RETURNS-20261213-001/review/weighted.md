# A bound for all paths using the sizes of the two paid lists

Fix a finite history and one of its losses. Draw uniform eligible first names, then uniform partners. At every cut before drawing any physical pair, choose one factorization for each menu into its one total and predicates on disjoint lists. One whole list always suffices. Use the same choice for all prospective pairs in that menu and all histories of earlier explanations reaching this cut. No upper bound on list width is required.

## Why every direct target has a marked input

In the source's acting menu, write the missing predicate as one total and a product of predicates on disjoint lists. Fix a decomposition **before** choosing which pair is paid. If the source uses two different lists, mark their surviving names. Before any use of the source receipt $H$, the exact physical relation in the source family has the form of one total, a predicate on the current marks, the mixed test on $H$, and a predicate on the remaining unmarked names. The literal omission has the same unmarked predicate. Its own marked predicate and total can also involve the two restored letters.

For a later payment on two marks, attach its six to the marked predicate. For two unmarked inputs apply both backward orientations to the unmarked predicate alone. At a cross, each predicate has to admit both settings of its own input at the same remainder. The fresh six contributes mixing to the unmarked side. These identities hold without requiring either side to remain in a single permission part. Names outside the original acting family were already independent when the source was paid. [Two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Predecessor of the marked-union argument](../../RENEW-CAUSES-20261213-001/renewal/price.md)

Suppose the candidate target spends only unmarked inputs. Any restored watch has both names on the common roster, so it avoids $H$. For a watch entirely on the unmarked side, the omitted post-payment witness already gives the two required words in the common unmarked predicate. For a watch entirely on the marked side, take its two marked words from an actual **pre-payment** witness; that predicate did not change. With one name on each side, take the single marked flip from the actual pre-payment witness and the single unmarked flip from the omitted post-payment witness. The untouched mixed $H$ fits either required parity, and the paired flip preserves the total. In each case the actual post-payment relation still permits the watch. Thus a genuine direct target must touch a mark. For a source acting within one list it suffices to mark its whole acting family, including the receipt, and keep every later child part there.

## Each new source pays for its own marked inputs

For one source with $y$ living marks, only a two-mark payment can add four marks, with chance at most $y/N$ at full population $N$. A same-list source instead marks the whole acting family, whose service probability is $y/N$. The effective ending rate is at least eight while any more links are possible. These estimates bound the mean next living mark count by $(1-4/N)y$, allowing the gain and ending event on the same draw. Keep all qualifying children of a presently active parent on the draw that first leaves the receipt isolated. Use the marks immediately before that draw. A source with zero marks cannot have any later target, since each direct link requires a marked input. [Ending before any further link](isolation.md)

For a child $f$ let $s_f\ge1$ be the greater of its two input-list sizes, using that one size when both inputs lie in the same list. This uses the one decomposition selected at the current menu for **all** prospective pairs. Along a path $\pi$ of depth $d$ weight its living mass by $z^d/\prod_{f\in\pi}s_f$, omitting the fixed root from the product. Let $W_z$ sum this quantity over all live paths. The next weighted child mass per parent, before the factor $z$, is at most $6y/N$, over unrestricted histories.

* At a distinct-list payment, the initial child mass divided by $s_f$ is at most two.
* At a same-list payment it is $(m+4)/s$. Given a specified marked endpoint in a list of size $s$, its average over all partners, including distinct lists, is at most $[2(m-s)+(s-1)(m+4)/s]/(m-1)\le3$. The inequality is $2s+(m+4)/s\ge7$. At $m=2$ the two possible left-hand sides are $8$ and $7$, and a two-name menu cannot actually lose a surviving meeting on redemption. For $m\ge4$ the arithmetic-geometric mean bound gives at least $2\sqrt{2(m+4)}\ge8$.

Counting either endpoint gives the factor six. Hence $\mathbb E[W_z(t+1)\mid\mathcal F_t]\le [1+(6z-4)/N_t]W_z(t)$. Dividing by the product of these positive deterministic factors gives a nonnegative supermartingale. At a finite horizon the chance its maximum exceeds $B$ is at most its starting value divided by $B$, by stopping at the first such crossing. Thus its all-time supremum is finite almost surely. The product has order $(t+1)^{-1+3z/2}$.

For each fixed $0<z<2/3$, every living path at $t$ consequently satisfies

$$
 \sum_{f\in\pi}\log s_f+d\log(1/z)
 \ \ge\ (1-3z/2)\log(t+1)-O_{\omega,z,\mathrm{start}}(1).
$$

A terminal target with no positive living mass has a living parent at the preceding cut, which yields the same lower bound for its nondecreasing cost. The inequality holds simultaneously at a countable sequence of $z$ decreasing to zero. If depth is $o(\log t)$, the cumulative $\log s_f$ must therefore have lower asymptotic ratio at least one to $\log t$. Bounded input-list sizes force depth of order at least $\log t$. When the chosen decompositions have all list sizes at most $O_\omega(\log(t+2))$ through $t$, the lower asymptotic ratio of depth times $\log\log t$ to $\log t$ is at least one. These are necessary conditions for paths reaching arbitrarily late draws. They do not establish that such a path exists from the fixed loss.

There is also a summable price for every new path, including those whose last loss has zero continuing marks. With $t_\pi$ its birth index and fixed $0\le\gamma<1-3z/2$,

$$
 \mathbb E\sum_{\pi:\,d(\pi)>0}(1+t_\pi)^\gamma
       \frac{z^{d(\pi)}}{\prod_{f\in\pi}s_f}<\infty .
$$

Indeed a live parent's next target requires at least one of its marks as an input, with probability at most $2y/N$. The extra weight for that target is at most $z$. The resulting series is bounded by a constant times $\sum_{t\ge0}(1+t)^{\gamma-2+3z/2}$. This argument counts full paths with multiplicity, including alternative ancestries ending at a common loss.
