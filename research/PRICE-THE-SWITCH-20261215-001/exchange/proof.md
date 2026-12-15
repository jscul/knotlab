# Exchange of minimum missing words

**Statement.** In every reachable whole finite state from the eight-name seed, let a basis be the support of a missing word with the fewest ones. For any two bases \(A,B\) there is a bijection from \(A\setminus B\) to \(B\setminus A\) under which exchanging *any subset* leaves both supports bases. Each permission part is one connected component of this matroid. Its bases have a description by a tree of uniform matroids. The description uses a particular past only to construct a presentation. The basis family and its connected components are properties of the complete present. The [exact reconstruction from minimum words](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md) previously gave the pairs which could meet and the complete future law. It required no exchange axiom.

## Quotas on reverse cells

Let \(n\) be the number of births, \(E\) the current roster of \(N=8+4n\) original indices for this calculation, and \(k=n+2\). A proposed minimum support \(A\) has size \(k\). Reverse the *physical history* from singleton cells. Each current cell \(C\) carries a set \(I_C\subseteq E\); its original indices are kept even as its physical names change under reversal. Write \(h_C\) for the number of earlier reverse operations that formed it. Both are initialized at a singleton with \(h_C=0\). In reversing six names \(W\), merge every cell meeting \(W\), retaining their outside names and restoring the two payers. Their index sets unite and their \(h\)'s add, with one extra for the present operation. Write \(T\) for those touched cells and \(A_0\subseteq T\) for those wholly contained in \(W\). A cell's size for the test below is its current physical size. Its parity is also \(|I_C|\bmod2\) since each earlier reversed birth removes four names. [Whole-cube reversal](../../KEEP-THE-BLOCK-20261215-001/futures/count.md)

For notational clarity put \(t_C=|A\cap I_C|-h_C\). At a passed minimum each \(t_C\) is zero or one and is the cell's binary sum. At each reverse birth the number of positive labels falls by at least one and at the seed at least two are needed. Starting with \(n+2\), every decrease is exactly one. Thus the number of positives in \(T\) is one or two, and the new cell bit is their number minus one. Equivalently impose the quota

\[
 h_{\rm new}\ \le |A\cap I_{\rm new}|\ \le h_{\rm new}+1.
\]

Mixing of the six imposes further quotas. Write \(O\) for the odd-sized cells in \(A_0\) and \(D\) for the even-sized ones. A whole even cell with bit one rules out both constant fillings. Otherwise the whole cells must include odd cells of both bits. Partial cells allow either constant on their inside portion because they have exterior names. As there are at most two positive bits over all of \(T\), the exact additional tests are as follows.

| Number of whole odd cells | Restriction |
| --- | --- |
| Zero or one | The total of the bits on \(D\) lies in \([1,2]\). |
| Two | The total on \(A_0\) lies in \([1,2]\), and the total on \(O\) lies in \([0,1]\). |
| At least three | The total on \(A_0\) lies in \([1,2]\). |

For instance, in the two-odd case both odd bits being one would use all positive bits and admit the all-one filling. With at least three odd cells at most two can be positive, so a positive without an even witness already has an opposite odd witness. For any group \(H\) in the table the total equals \(|A\cap\bigcup_{C\in H}I_C|-\sum_{C\in H}h_C\). At the seed require exactly two positive cell bits and the same additional table with all seed cells whole. These checks require the seed's parity and exclude both constants. Conversely the quotas inductively compute the genuine reverse bits, check every six and reach a nonconstant even seed cube. The proposed \(A\) is then a physical minimum. Every minimum passes. This argument also handles a reversal involving only one cell or repeated quotas on the very same index set.

The quota sets are laminar, meaning that each two are nested or disjoint. Within a reverse birth the only two auxiliary sets that may both occur are the two-odd union inside the whole-cell union. Both lie inside the new cell, while each old cell lies wholly inside or wholly outside each union. Subsequent additions group complete current cells. Intersect coincident intervals and discard empty index sets after checking their constant quotas. Add singleton quotas \([0,1]\) and the fixed total on \(E\). **Every interval has width at most one.** Known attainability of the minimum implies these inequalities have a common binary solution. The number of index sets in the laminar presentation is at most \(2N-1\) after repeated copies are merged, although the represented basis list may be much larger.

## A simultaneous exchange

Given feasible \(A,B\), label each leaf of the containment tree by its membership in \(A\setminus B\) or \(B\setminus A\), leaving other leaves unlabelled. Going up from the leaves, match unmatched opposite labels in each node until the remainder at that node has only one sign. The root has zero imbalance. This gives a bijection of the two differences. Across any quota set \(X\), only \(\big||A\cap X|-|B\cap X|\big|\) matches cross its boundary and all have the same orientation. After swapping any selected matches, both new counts on \(X\) are between its two original counts. Every integer quota therefore still holds, proving the assertion. It includes the usual basis exchange axiom and its symmetric version. The earlier meeting theorem identifies a legal pair with a single exchange between two bases. Hence the exchange-connected components agree with the actual complete permission parts.

## A presentation by uniform local requirements

At a nonroot node \(X\) choose a lower bound \(l_X\). Its excess \(t_X=|A\cap X|-l_X\) is zero or one, or fixed if its interval is a singleton. At its parent it contributes \(t_X\), and at its own local requirement its incidence contributes \(1-t_X\). For children \(Y\) of \(X\) the local equation is

\[
             \sum_Y t_Y+(1-t_X)=1+l_X-\sum_Y l_Y .
\]

At the root omit the parent incidence and use \(k-\sum_Y l_Y\). A singleton leaf represents its physical name. Thus a node with \(d\) variable incidences selects a fixed number \(q\) of them. These are bases of the uniform matroid \(U_{q,d}\). Opposite ends of a shared incidence select complementary bits, exactly the basis rule of a two-sum. This derives the presentation directly from the quotas.

One can first tighten every interval to its min and max over the feasible bases. A fixed incidence then separates two independent families, since each side has no other condition connecting to the other. Substitute the fixed bits before taking any variable components. Connected portions have only flexible incidences and \(0<q<d\) at a local node with at least two ports. Indeed each side of a flexible incidence admits both boundary settings independently of the other side conditional on that setting. Any two leaves in this reduced tree can exchange in one pair of bases: along their connecting path assign the two path ports opposite local bits at every node, fill the other ports with \(q-1\) ones, and complete every hanging branch at its prescribed bit. Reversing the path ports exchanges just the two leaves. This also proves directly that pruning all fixed incidences gives the correct permission parts. No uniqueness of the chosen presentation is assumed.

[How one actual payment changes these parts](split.md)
