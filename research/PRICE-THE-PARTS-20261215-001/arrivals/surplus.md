# What the new issue must keep with it

This refines the [part count and price](credit.md) for three whole-family turns. All markings below are on the original history. Use the reduced list only for the part count.

For a reached loss after the opening, let \(b_i\) be its number of output parts from its acting part, and \(p_i\) the number of immediate releases of clean pairs from new groups as defined there. Put
\[
             L_i=b_i-1-p_i-{\bf1}_{i\in B}.
\]
This is nonnegative. The fresh issue still belongs somewhere besides those pairs. For a \(B\), its saved meeting has two surviving endpoints in different parts outside the clean pairs. Summing increases in the number of parts gives
\[
           B+\sum_i L_i\le s_0/2-1+D_4+D_5+D_6.
\]
Indeed \(1+P+B+D_3+\sum_i L_i\le C\) in exactly the same count, the opening paying no surplus here. Give an \(A\) weight \(1+y\min(1,L_i)\) and a \(B\) weight \(y(1+\min(1,L_i))\). Weight increases may be discarded. These are bounded. Comparing the sum with the credits for fourth singles and the three kinds of double leaves the same initial debt \(y(s_0/2-1)\). All weights are known at admission. Thus the prospective upper price argument applies, including its bounded increments, if each new source costs strictly less than its own weight by a uniform fraction.

## Which parts contain the possible future fourth singles?

A source can be responsible for a future fourth on an issue only by paying an earlier single of that issue. Take the \(r=3,4,5\) remaining names \(R\) just after this single and the fresh issue \(U\). Before paying, the older issue of which they are part has had only singles. The [backward rule](../../AFTER-RESET-20261214-001/fourth/proof.md) tests both orientations of the spent letter with its partner. Thus \(R\) must mix and so must \(U\). In the remaining test their values enter only as \(p(R)+p(U)\) modulo two. Indeed using the second payer as the free orientation, the former parity of the older issue is this sum plus one plus that orientation. With two such groups \(R,Q\), change the free orientation by \(p(Q)\). The same calculation leaves only \(p(R)+p(Q)+p(U)\) besides the three separate mixing tests. These identities hold even if the source separates other groups.

In any accepted missing word each mixed group of size at least three has a letter which can change while the group stays mixed. Changing one such letter in two groups together preserves their sum. By exchange within each group all three groups, or both in the single case, belong to the same whole part. A service avoiding all those names preserves their joint-sum form, since the two old tests use them only through the same sum. In particular if only two of the groups are still being followed, avoiding those two preserves their common sum form even while using a third.

At an \(A\) with a remaining candidate, \(p_i=1\). If \(L_i=0\) the fresh part therefore has size \(s+2\) and the other part is the required pair, for source size \(s\). At a \(B\) with two candidates, \(p_i=0\) and \(L_i=0\) leaves the fresh part and just one other part. When more parts are present in either case the extra credit above is available. Within the fresh part the indicated groups and the fresh six occupy disjoint slots. Their exact possible internal doubles can be charged separately before maximizing the number of doubles among the remaining names. There is no double charge on a group still of size three because its double already pays for its own division. [Joint price calculation](../replay/nominees.py)
