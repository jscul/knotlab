# A sharp threshold for choosing names with many partners

**Theorem.** Fix any finite positive nondecreasing weights $f(1),f(2),\ldots$. Choose the first eligible name with weight $f(d)$ when it has $d$ permitted partners. Choose uniformly among those partners. Use the [same eight-name rule](instrument.md) throughout. Then

$$\sum_{j\ge1}\frac{1}{j f(j)}$$

decides whether ongoing production can coexist in separate parts of the missing words.

* If the sum diverges, almost surely one continuing family releases infinitely many others that themselves continue producing, at every finite depth on the same history.
* If the sum converges, almost surely exactly one part in any finite division into independent factors of the missing words acts infinitely often, counting all of a part's descendants with it. This does not exclude many finite histories in the other parts.

This [extension](extension.md) was proposed after the separate arguments for [uniform names](names/proof.md) and [uniform pairs](clock/proof.md). The proof uses their estimates. All these weightings give positive probability to *every* offered pair.

## What the weighting changes

A particular unordered pair $x,y$ has unnormalized weight $f(d_x)/d_x+f(d_y)/d_y$. In a product of missing words each eligible name has exactly its own factor's partners. Consequently every local sequence has the stated rule when sampled internally. For the physical process the total weight of first names in each part determines which part acts. No factorization or tracking information is supplied to the choice.

The [exact group calculation](proof/identities.md) is unchanged. Check three conditional bounds.

1. In the preparation using four names $R$ and six names $U$, each name of $U$ has $9+m$ partners where $m$ other names can change singly under the remaining predicate. Indeed every pair within $U$ acts by opposite inputs, taking $R$ mixed and fitting the total parity on the remaining four places of $U$. All other partners are as in the calculation. Each name of $R$ has at most $9+m$. Thus at least $6/10$ of the first-name weight on these ten belongs to $U$. Given a first name there, at least $4/9$ of its partners are favorable. If the first is outside, a touch of the ten has favorable conditional fraction at least $6/10$. Hence a touch is favorable with conditional probability at least $4/15$.
2. With $g$ tracked names, a hit inside a single group must begin with one of the tracked names. Given any such first name at most five of at least $g-1$ partners are in its own group. Thus among hits the unfavorable fraction is at most $5/(g-1)$. The same bound holds for touches of a designated group, because an unfavorable touch has to start in that group.
3. These bounds compare probabilities of two events on each draw before the first hit. Multiplying by the chance of reaching the draw and summing gives the same bounds at the first hit when it occurs. They require no regularity of $f$ other than the comparison in the first calculation.

## Divergence

With $N=8+4n$ names after $n$ further writes, any persistently eligible name has conditional chance at least
$$\frac{f(1)}{N f(N-1)}$$
of being first on the coming draw. These lower bounds sum to infinity. Indeed $1/(j f(j))$ decreases and its sum diverges also on every fixed residue class modulo four, by comparison in consecutive blocks of four. The product bound for the event of avoiding any such name forever is zero. This proves the waiting assertion for all finite trials in the name-first proof. It does not assert that every name remains eligible.

The three estimates above give the very same positive restart probability, survival estimate and four-touch release bound as in the [name-first proof](names/proof.md). Every released pair is eventually spent. A selected part with offers acts again almost surely, since one of its eligible names stays eligible until it acts. As before, use fresh random draws within each separated part and select the acting part with its current total first-name weight. At every finite launch the local sequence is realized, and the countable collection of finite launches inherits the conclusion. This proves the first case.

## Convergence

Give each eligible name its own exponential waiting time of rate $f(d)$, marking it by a uniform partner if it acts. The chance that all waits exceed $t$ is $e^{-At}$, where $A=\sum_x f(d_x)$. The joint density for name $x$ being first at time $t$ is $f(d_x)e^{-At}$. Thus the draw has the declared law, independently of the minimum time, and the [first-hit estimate](clock/proof.md) applies with total **rate**, replacing the earlier count of pairs.

The attempts of the pair proof now have preparation probability bounded below by $4/15$ in place of $8/15$. An infinite sequence before any requested touch is charged as a finished estimate, exactly as there. The initial write and every specified preparatory wait cost at most $1/f(1)$ in conditional expectation, since at least one eligible name is guaranteed to hit when chosen first. During the continuing part, with $W\ge64+j$ after $j$ hits, $g\ge64+j$ and every tracked name has at least $g-1$ partners. Their total rate is at least $(64+j) f(63+j)$. Thus the expected duration up to a failed bound or of the entire continuing part is at most
$$\sum_{j\ge0}\frac1{(64+j) f(63+j)}<\infty.$$
The comparison uses the previous index of the given series. No estimate on ratios of neighboring values of $f$ is needed. The probability estimate for the moving lower bound uses only the bad-hit fraction in item 2. We still have a uniformly positive chance to finish an attempt without restarting. Summing expected durations over the geometric tail bounds the expected time of infinitely many local draws. The independent comparison of limiting times for any finite division now applies verbatim. In particular the conclusion holds even if the division is chosen afterwards.

As checks, constant $f$ gives the first case. For $f(d)=d$ every pair has the same weight and the second case holds. For $f(d)=(\log(d+1))^a$, $a\ge0$, grouping the series at powers of two compares it to $\sum_{k\ge1} k^{-a}$ up to positive constant factors. Coexistence holds through $a=1$ inclusive and fails above one. The boundary comes from how much attention a name with many partners receives. It does not choose a preferred weighting for growth.
