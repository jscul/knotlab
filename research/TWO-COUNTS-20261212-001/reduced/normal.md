# Two further simplifications that preserve all labelled words

These are mathematical changes of description **after** [the finite enumeration](proof.md). They are unnecessary for its coverage. Each preserves the entire missing list and therefore every future outcome under the unchanged law. There is no hypothesis that either description can already be recovered from measurements.

## Exactly two changing places

A surviving $C$ with just two changing places has two or three other, nonchanging places. One alone would be forced to one. There cannot be more than three since each nonchanging incidence uses at least two original places. Call their bits $z_1,\ldots,z_s$ and the changing bits $a,b$. Its entire restriction is

$$a+b=\sum z_i\pmod 2,\qquad (z_1,\ldots,z_s)\ne0.$$

Indeed when all $z_i$ vanish, the two equal settings of $a,b$ are just the two exclusions. Replace the table by an all-invariant $C$ on $(z_1,\ldots,z_s,t)$ and an ordinary equation $a+b=t$, where $t$ transmits the sum. The new $C$ has three or four places. There is one and only one $t$ for any admitted old assignment.

Use opposite bits on links from one $C$ directly to another. When the ordinary equation replaces an end of such a changing link, reverse that end to use equality there. Each reversal adds one to the equation's target modulo two. Merge any old $P$ tables now adjacent to this equation. If $a_0$ of its two changing places led directly to $C$ and each adjacent old $P$ had $c_j$ other $C$ neighbors, the merged target is $a_0+\sum c_j$. This is again the number of $C$ neighbors minus one, since the new $C$ carrying $t$ contributes one more neighbor. An available letter in a changing place remains an individual letter. The new link is invariant by the sum equation. Repeat at every two-changing $C$. The remaining restrictive sites either have no changing places or at least four.

## Several three-place restrictions in succession

A three-place $C$ now admits exactly the rows with one zero. On a link to another such $C$ the two bits are opposite, consuming exactly one of the two required zeros. In a connected group of $b$ such sites there are $b-1$ internal links, so exactly **one** of the $b+2$ outside entries is zero. Conversely, given its position, every site has to put its zero toward that position. This gives a unique filling with opposite link values. Contract the group to a single table $Q$ requiring one zero. Keep the former conventions at external ports. Unlike the original eight-place knot, this table has no fixed arity bound.

For example the [two disjoint proposals](../review/permission.md#a-physical-disjoint-path-refusal) require opposite ends of an internal link both to be one. In this description each proposed pair of arms would have to contain the unique zero at its own pair of ports. That is impossible simultaneously. The single-site test makes clear why knowing the individual pair permissions alone could miss a joint refusal.

## What a three-name failure now means

Take three distinct letters in one component. In the tree their three routes meet at a unique site using three distinct places. To have all four rows of one parity on these letters at a common exterior, each arm must support its letter flip with a flip of its incident bit. Either base orientation can be chosen, by the [arm calculation](../review/permission.md#a-fresh-and-an-old-name). A $P$ always allows the four rows. At a $Q$ the fixed unused places and the one-zero restriction allow at most three rows. An all-invariant $C$ of arity four can use one in the spare place. With at least five places some setting of the unused places always avoids the at most two excluded settings. At a four-place $C$ with four changing places neither spare bit works. Thus **the only failures are a meeting at $Q$ or at a four-place $C$ with four changing places**. These are tests with the description supplied. How to infer the relevant meeting from the counts alone is a further inverse problem.
