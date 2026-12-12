# Only finitely many new differences under uniform pairs

**Standard statement.** Choose a uniform legal unordered pair at each extension of the first Boolean relation in [the comparison](../instrument.md) and apply that pair to both. Almost surely only finitely many successive pairs of disjoint fresh outputs have all six old input pairs available beforehand and zero versus 36 cross pairs afterwards.

**Nearest known result.** The [clock calculation](../../EIGHT-MAKERS-20261211-001/clock/proof.md#comparing-any-two-descendants) gives only one continuing family across any established division. That family could still make new divisions indefinitely. We use the [quadratic offer bound](../../RANDOM-WIDTH-20261211-001/rate/proof.md) and control how fast the supply of pairs between different collections can rise.

## Why the earlier estimates apply

Our first internal missing table starts with the mixed even words of a six, called $E_6$ in the earlier work. To transfer the almost-sure statements, begin in the earlier eight-name seed and follow a fixed legal finite path. Use one initial pair. The two resulting mixed sixes have odd total parity. Cross their survivors four times. Each leaves a released mixed pair. Spend one of these pairs to make a fresh $E_6$. This is [a legal path](../../EIGHT-MAKERS-20261211-001/proof/identities.md#a-finite-and-a-contrasting-history) of positive probability. For exact agreement with the [tracking convention](../../RANDOM-WIDTH-20261211-001/tracking/proof.md), choose the pair left from the **fresh** six of the first birth. Its four single uses released it explicitly, so its child starts as one tracked group in one collection. Its other restrictions are independent of the remainder.

Let $L$ denote an infinite local uniform-pair sequence on this child together with its descendants. With $F_i(L)$ local offers after $i$ births, the [finite reciprocal sum](../../EIGHT-MAKERS-20261211-001/clock/proof.md) gives $\sum_i1/F_i(L)<\infty$ almost surely. If there are $b$ other offers at the split, the probability of drawing only in this child forever, conditional on its pre-generated local sequence, is
$$
 \prod_{i\ge0}\frac{F_i(L)}{F_i(L)+b}>0,
$$
since the sum of the negative logarithms is at most $b\sum_i1/F_i(L)$. This follows also by generating the next part in proportion to its offers and using a separate local draw inside it. Any positive-probability set of local sequences would consequently occur with positive probability on paths of the eight-name law with every later birth in this child. Almost-sure estimates for such a continuation therefore transfer to the ordinary local law, even though conditioning on this choice forever can change the weights of sequences.

Write $M_n$ for the number of first-history internal offers after $n$ local births. On the continued paths the global count is $M_n+b$. Likewise the global counts of within-group doubles and spends of released mixed pairs differ from the local counts by the fixed prefix. Thus [the earlier estimates](../../RANDOM-WIDTH-20261211-001/rate/proof.md#a-consequence-for-the-later-draws) give almost surely
$$
 \liminf_{n\to\infty} M_n/n^2>0,\qquad
 A_n+P_n=O_\omega(\log(n+2)),
$$
where $A_n$ counts such doubles and $P_n$ counts such spends. A subscript $\omega$ permits a finite constant depending on the path. The upper bound $M_n\le\binom{6+4n}{2}$ is deterministic.

There is also a shorter obstruction to certainty. In the actual two preparations the [six-birth separation](../../UNANNOUNCED-BIRTH-20261212-001/return/proof.md#a-calculation-on-an-arbitrary-intact-six) gives an independent identical $E_6$ at either entrance. At the last birth its output and the preceding six cannot meet in **either** history. The same positive product lets this identical part take all later births. This rules out certain recurrence but is weaker than the conclusion below.

## Few draws between sets, and no sudden large supply

Use the [four-input partition](../counts/support.md) for every menu. Keep all explicitly released pairs separate until spent. Let $R_n$ be the total number of between pairs now offered, including every pair touching a $z$ letter, but excluding a spend of an explicit mixed pair. These pairs belong to the first-history menu. The [tracking identities](../../RANDOM-WIDTH-20261211-001/tracking/proof.md) give a pathwise bound $O(1+A_n+P_n)$ on the **number drawn** between sets by stage $n$. Each use touching $z$ consumes at least one of those letters and at most four are created per within-group double. A combination of distinct collections decreases the number of collections by at least one. A new collection costs a double, a spend of an explicit pair or a use of two $z$ letters.

The conditional chance of such a draw is $p_n=R_n/M_n$. For its indicator $X_n$ on the next step,
$$
 \mathbb E(e^{-X_n}\mid\mathcal F_n)=1-(1-e^{-1})p_n.
$$
Hence $\exp\{\sum_{i<n}[(1-e^{-1})p_i-X_i]\}$ has conditional expected next value at most its present value. Stopping at the first crossing of a positive level, initially up to a finite horizon and then letting the horizon increase, bounds the chance of ever reaching level $a>1$ by $1/a$. The supremum is finite almost surely. We obtain
$$
 \sum_{i<n}p_i=O_\omega(\log(n+2)).
$$

There is a useful deterministic restriction $R_{n+1}\le R_n+C(n+1)$. Old names in distinct menus cannot regain an offer. Among old names previously in the same collection, only a within-group double can move surviving members out of it, and at most four such letters move to $z$. A separated pair cannot move into the general supply. Combinations of collections can only remove old between pairs. Thus each new between pair must involve one of at most four moved letters or six fresh names, giving the bound.

Looking backwards from $n$, the preceding $\lfloor R_n/(2C(n+1))\rfloor$ stages and stage $n$ all have counts at least $R_n/2$. Increase $C$ so these stages exist when $n\ge1$. Each offer denominator is at most a constant times $(n+1)^2$. The logarithmic sum then implies
$$
 R_n^2/(n+1)^3=O_\omega(\log(n+2)).
$$
Consequently on $2^j\le n<2^{j+1}$ the maximum of $p_n$ is $O_\omega(\sqrt{j+1}\,2^{-j/2})$. Multiplying by the sum of $p_n$ in that interval and summing over $j$ proves $\sum_n p_n^2<\infty$ almost surely. A logarithmic bound on the sum alone would not suffice.

## The next two draws

Fix a deterministic $c>0$. Count a new difference at $n+1,n+2$ only if both $M_n$ and $M_{n+1}$ are at least $c n^2$, for $n\ge1$. At stage $n$ there are at most $15(6+4n)$ four-name sets contained within single groups, since a group has size at most six. Every other possible four-name support for a new difference can be covered by two of the earlier $R_n$ between pairs, by the [four-input bound](../counts/support.md). This gives at most $R_n^2$ further sets. Each set supports at most six orders of unordered pairs. A specific ordered choice passing the two denominator tests has probability at most $1/(c^2 n^4)$, including the actual menu change after its first birth. Thus the conditional probability is at most
$$
 \frac{6(15(6+4n)+R_n^2)}{c^2 n^4}
    \le C_c(n^{-3}+p_n^2).
$$
The right side is summable almost surely.

For completeness, take even starting indices, then odd, so the event for one start is known before the next start in its list. Keep a trial only when the cumulative conditional probability through that trial does not exceed an integer $b$. This decision is known before the trial. The expected number of retained successes is at most $b$ and is therefore finite. On paths with finite total conditional sum some $b$ retains every trial. Taking the countable union proves almost-sure finiteness for the tested events. Take $c=1,1/2,1/3,\ldots$. Almost surely at least one such $c$ eventually keeps every trial by the lower offer estimate. This proves the assertion without giving a finite expectation or a deterministic last stage.
