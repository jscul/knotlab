# One search for a violated knot suffices at the exact power

**Claim.** At size $n$ past the seed, draw a uniform available first name and then a uniform legal partner as in [the question](instrument.md). Pin *any* missing word on the available list. Give an observer an unknown assignment of all remaining physical names and ask it to exhibit the full local tuple at a violated knot, querying one letter at a time. The least worst-case number of queries has order $n^\alpha$ almost surely, simultaneously at every sufficiently late size and for all such words. Here $\alpha=0.87382233467\ldots$ is the [earlier uniform-name exponent](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md). The reader can preprocess the record and the pins without a time bound. Only queried letters count.

This removes the logarithm in the general halving estimate at the end of the [degree proof](algebra/proof.md). Both static and reusable degree in every characteristic different from two and the logarithm of minimum tree-like resolution length both have the **same sharp order** $n^\alpha$. The constructive upper bound works over any field. In characteristic two the lower static cost established separately is possible because identities can combine many contributions without following a single query path.

## How much can one menu add while the history doubles?

Use the [exact menu decomposition and size bound](../MANY-MAKERS-WIDTH-20261211-001/rates.md). The available names partition into complete menus. Every name is eligible. No birth combines menus. With probability one every menu at every stage $m$ has size $O_\omega((m+1)^\alpha)$ with one history-dependent constant.

At $m\ge1$ follow *all* descendants of one current menu of $c$ names, including every subdivision. Through the next $m$ births, let $H$ count the draws among those descendants. Conditional on the prefix and on $j$ intervening draws including $i$ hits, the next draw hits with probability
$$
                   (c/4+i)/(m+2+j).
$$
Indeed the whole list has $8+4(m+j)$ names. Every hit adds four names to the descendants, and every miss adds four elsewhere. Thus any prescribed sequence of hits and misses has probability depending only on their counts, by multiplying the successive factors. With $(a)_j$ the rising product, every specified set of $j$ draws all hit with probability $(c/4)_j/(m+2)_j$. Consequently
$$
 \mathbb E[(3/2)^H\mid\mathcal F_m]
   =\sum_{j=0}^m {m\choose j}2^{-j}\frac{(c/4)_j}{(m+2)_j}
   \le\sum_{j\ge0}\frac{(c/4)_j}{2^j j!}=2^{c/4}.
$$
The final identity is the Taylor series of $(1-z)^{-c/4}$ at $z=1/2$. By Markov's inequality the chance that $H>c+20\log(m+1)$ is at most $(m+1)^{-20\log(3/2)}$, since $2^{1/4}<3/2$. Summing over at most $8+4m$ menus and all $m$ gives a finite sum. Almost surely, uniformly for all these menus and for **every** end size from $m$ through $2m$, the number of descendant births is $O_\omega((m+1)^\alpha)$. This uses no independence between distinct menus or overlapping windows.

## Query only the part whose promised completion failed

Allow a stronger problem. Add an arbitrary allowed table on the entire list of each current menu, with no link between these added tables. Suppose the combined problem is impossible. Seek either a fully exposed violated physical knot or a fully exposed violated menu table. Take the worst over all impossible choices of tables on the *given* history at size $n$. The claimed upper bound still holds.

Set $m=\lceil n/2\rceil$ for $n\ge2$. For each menu at $m$, group together its descendants through $n$, all the physical births there after $m$, and their final menu tables at $n$. Calculate the allowed projection of this part on **all** its $m$ names. All parts beyond $m$ use disjoint names, including these input lists. Together with the earlier physical record these projected tables give an impossible instance at $m$. Any satisfying assignment there would admit independent completions.

Apply the earlier query strategy to this instance. If it returns a failed earlier knot, stop. Otherwise it has read all letters at a particular failed projected table. Query the as yet unknown letters in that one part only. It contains at most $c+6H$ distinct letters, counting both its initial menu of size $c$ and every new letter introduced there. It must reveal a failed physical knot or a failed final table, since the reported menu assignment has no completion there. No later query relies on a hidden witness or on the order of computation as a logical input. The history is known for building the search.

This adds $O_\omega((m+1)^\alpha)$ queries at that halving, with one constant valid at every stage. Starting from the fixed sizes zero and one, the costs form a geometric sum of order $n^\alpha$. For pinned final letters choose singleton tables and answer queries of pinned letters for free. Those final tables cannot be violated. This gives precisely the physical search posed above.

## Translating the cost

Skip any repeated query. At a leaf the branch indicator, a product of literals for the queried bits, is the failed local indicator times the extra literals. Summing the branch indicators gives the polynomial one exactly by successive binary summation. This is a static certificate of degree at most the depth, even before Boolean reduction. It is also a reusable proof within that degree, by multiplying and adding. Over characteristics other than two the [physical separation lower bound](algebra/proof.md) gives the matching static lower bound. For reusable proofs, apply the [weighted splitting lower bound](../ODD-EXCEPTIONS-20261211-001/dynamic/proof.md) to the entire physical graph, with weight one on each of the [earlier marks](../MANY-MAKERS-WIDTH-20261211-001/rates.md#a-small-part-witnessing-the-whole-difficulty) and zero elsewhere. Their number tends to infinity so the one-third constraint on individual weights holds eventually. Every balanced coloring of the whole history restricts to one of the reduced graph. Each crossing retained there forces a distinct original crossing along its physical path. Thus the maximum minimum splitting count is at least a constant times $n^\alpha$ and the reusable degree at least half that count, in both conventions. This invokes a separate reusable lower bound. A static-degree obstruction by itself would be insufficient.

Alternatively weaken the violated direct clause to exclude the entire path, and resolve on the queried letters back to the root. A tree of depth $d$ costs at most $O((d+1)2^d)$ lines, including single-letter weakenings. The [earlier lower bound](../MANY-MAKERS-WIDTH-20261211-001/rates.md) already requires $\exp(\Omega_\omega(n^\alpha))$ lines even with reuse. This proves the matching lower bound on depth and on the logarithm of the tree-like length, for every missing word. Constructing the projected tables for this argument has no asserted efficient running time.
