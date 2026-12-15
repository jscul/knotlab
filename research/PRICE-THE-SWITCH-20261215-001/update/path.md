# Updating the tree without enumerating any words

[Starting point](direct.md) · [Both counts at a position](local.md) · [Scope](../plan/prices.md)

Represent the minimum words as a forest. Each leaf is one available name. An internal node specifies how many incident positions are selected. A leaf is selected when its letter is 1. On every internal link exactly one end is selected. This is an auxiliary description of a relation, imposing no rule of choice. Use internal nodes of quota one or two only. Keep all positions variable and remove redundant degree-two nodes after each update. Initially one node of quota two holds all eight names.

Every tree is one complete permission part. Indeed any selection of the required number at a node extends to its branches, since every position takes either value and the branches have independent constraints when their incoming end is fixed. For two leaves of the same tree, at every node along their path select one of the two path positions and \(q-1\) of the others at that node of quota q. Orient these selections consistently along the path in either direction. The off-path choices can be identical, giving two minimum words that differ only at the leaves. Leaves of different trees cannot do this since each tree has fixed total on all minimum words. Apply [the two minimum witnesses rule](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md#what-it-gives-growth).

## Rule

Accept any two names a,b in a common tree. At each internal node v on their path, call the two positions on it the path positions. All its remaining positions are side positions. Compute the parity of each incident branch's number of leaves **before** changing the tree. This includes the two branches through the path positions.

1. Remove both path positions at every such v. The two paying names go away.
2. In just the following case combine the two surviving odd branches. The old quota is two, exactly four branches at v have odd size, and both path branches have odd size. Put the other two odd branches on a new node of quota one, joined by one position to v. All the even sides stay as they were.
3. Keep each v with its old quota and add one link from it to a single new node of quota one shared by all the v. Also link that new node once to a new node of quota two carrying the six fresh names.
4. Whenever a quota is zero or equals all its positions, fix that node accordingly. On neighbouring nodes remove the linked positions, deducting their fixed selections (opposite to the selections just made). Repeat. A node of degree two and quota one can be suppressed by joining its two other ends directly. When these are leaves one may keep this node to express an opposed pair.

Other permission parts do not change. This is an update for any reachable presentation satisfying the stated conditions. It determines all missing words, in particular the new menus and their prices under the registered drawing. The observer can count the leaves of incident branches or perform the update without recalling the earlier birth order.

## Why the special case is necessary

In the [two-bit test](local.md) the second bit equals the first exactly on an even-size branch. At any old node of quota q the number o of odd branches is even, as the tree has even size. Every choice of q positions is possible in a minimum word. If \(0<o<2q\), choose as many odd positions as possible. The second-bit count becomes
\[
                      q+o-2\min(q,o)<q,
\]
contradicting the test on that minimum. Hence \(o=0\) or \(o\ge 2q\).

A new minimum has one or two ones in its new six. With two, the old payers had to permit both opposite fillings on old minimum words. This is exactly the condition of \(q-1\) selections among the side positions at each visited node, by the path calculation above. The internal selections for a given minimum are determined by the branch counts. Off the path both payer orientations give identical selections.

With one fresh 1, the surviving old ones form an old minimum B with both payers zero. It must also be possible to turn both payers to 1 in the old missing relation. This toggles the two bits on both path positions at each visited node and nowhere else. If t path positions there were selected in B, the new first-bit count is \(q+2-2t\), so \(t\le1\). With h nodes on the path, its internal links contribute \(h-1\) selections and the payer ends contribute zero. Thus exactly one node has \(t=0\), the others \(t=1\). Conversely any choice of this exceptional node uniquely fixes the compatible path selections in B by pointing the internal links away from it in the sense that the end farther from it is selected.

At each node with \(t=1\), the toggled first bits give another q-element selection, so the second-bit inequality holds as well. At the exceptional node \(q+2\) first bits are now positive. If j of them are on odd branches, the second-bit inequality is
\[
                        q+2+o-2j\ge q.
\]
Parity has already been respected. For \(o=0\) the inequality always holds. For \(o\ge2q+2\) even \(j=q+2\) causes no failure. At \(o=2q\) the inequality fails only when all \(q+2\) selected positions are odd, impossible at \(q=1\). At \(q=2\) this is precisely the case of two odd path positions and simultaneous selection of both other odd positions out of four. This also proves sufficiency for every other choice. No rule concerning an unnamed exterior remains to be checked.

## Encoding these requirements

A quota-one node on the two odd sides linked to v prohibits selecting both, and the selection at v on their new link equals their combined count. It never restricts an ordinary side count \(q-1=1\). On the new common node exactly one position must be selected. Selecting its link to the six gives two fresh ones and forces all old side counts to \(q-1\). Selecting its link to v gives one fresh 1 and a side count q just there, exactly the exceptional node above. This proves both inclusions for the minimum table after the proposed payment.

A forced position can be eliminated by substitution. If a node has quota strictly between zero and its degree, either value at any chosen position can be extended at that node. On a tree the extensions compose outward through all other nodes. Thus after elimination there are no hidden forced incidences. No available leaf can be fixed, by eligibility under the unchanged law. Suppression of a degree-two node of quota one preserves the opposite-selection test. Neither elimination nor suppression can increase a quota. This completes the induction from the seed, independently of how a presentation was obtained from the past.

## Work and limits

After suppression, except for trees on two names, each internal node has degree at least three. The sum of degrees then bounds the total number of positions and nodes by a constant times N. All sizes can be read by a traversal and subtraction. A payment, local rewrites and processing a queue of forced or redundant positions take \(O(N)\) operations on counts of \(O(\log N)\) bits, with linear storage in such words. Counting the affected nodes once and splicing links directly avoids repeated whole-tree searches. Generating the full list of next pairs or all minimum words is outside this bound.

The forest is a description of the present. It can be obtained from the history, or in principle by testing candidate forests against M until an exact one is found. The latter search is not claimed efficient. The interpretation concerns this one growth law, with no inference about general problems of constraint solving or about a preferred order of growth.
