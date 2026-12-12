# The first birth descended from both fresh releases

For the two registered clocks, let \(m=16j\) and \(n=24k\), with \(j,k\ge2\). Take every phase of each packet at its own first release. The first birth with an actual ancestor in each packet has size **\(m+n-13\)** and age **\(m+n-14\)**. Put \(M=(j-1)(k-1)+1\). There are exactly \(2M\) straight births at that size and exactly \(M(m-12)(n-12)\) births of all shapes. These counts are of distinct physical births. Each birth is counted once however many parent steps lead to it.

## What the source supplies

In the ordinary 21-knot source the nine live original roles are physically distinguishable from the full holdings. In the source's tree of nonretracing walks on the original meeting pairs, a size-\(h\) birth is a finite connected set of \(h\) points, modulo changes of lift preserving the original roles. Its actual immediate parents are the connected deletions of one point. Thus a connected set in a chosen lift of a birth is an ancestor exactly when it can be reached by pruning outside points. This always works for a connected subset of a finite tree. Conversely, an ancestry chain can be lifted inside the chosen representative one deletion at a time. These statements apply to every shape and under both ordinary laws. [Physical source, reader and identification](../../GENERATORS-20261120-001/meeting.md#one-physical-source-one-reader-arbitrarily-many-releases)

Write \(A=(v,r_1,r_2,r_3)\) and \(P_c=(v,s,b_c,t)\), with the returning \(v\) written at the start of the next circuit. For spacing \(S=4(h+1)\), \(h\ge1\), set \(U_c=A^hP_c\). The shorter-spacing packet repeats \((U_0)^{j-1}U_1\), with period \(Sj\) and first release at size \(m=2Sj\). Its fresh members are all length-\(m\) windows of the forward word, identified with their reversals. The longer spacing \(R>S\) uses the corresponding longer neutral run, \(k-1\) ordinary marks and one exceptional mark per period, and \(n=2Rk\). The registered spacings are \(S=8,R=12\), and both exceptional marks are \(b_1\). Every meeting traversed forward in either word has a distinguishable ordered pair of original roles, whose reverse never occurs forward. This refers to the traversal of the displayed words. The original witness multiplicities distinguish the roles. [Fresh packets and their true parents](../../GENERATORS-20261120-001/nested.md) · [The original two clocks](../../FREEDOM-CLOCKS-AND-BIRTHS-20261120-001B/clock_proof.md)

## First size and actual parents

The longest shared consecutive word has length

\[
L=2S-3.
\]

A match without a mark has length at most \(S-1\). A longer match has a marked point, hence a common \(b_c\), with the two traversals aligned by the ordered original roles. From this point the two words agree for \(S-2\) steps in each direction. At step \(S-1\) forward the shorter spacing next reads \(s\) and the longer reads \(r_1\). At that step backward they read \(t\) and \(r_3\). The full matching word is \(A^hP_cA^h v\). It has one marked point and starts and ends at copies of \(v\). There is a common ordinary mark for every \(j,k\ge2\), and the two windows can be positioned to include the whole match.

Consider any common descendant \(C\). Choose a lift and, inside it, lifts \(X,Y\) of its two packet ancestors, of sizes \(m,n\). The intersection of two straight intervals in a tree is empty or a single interval. Its word occurs in both, so it has at most \(L\) points. Thus

\[
|C|\ \ge\ |X\cup Y|\ =\ m+n-|X\cap Y|\ \ge\ m+n-L.
\]

This argument allows arbitrary intermediate births and unequal ancestor ages. To attain the bound, choose the last \(L\) points of \(X\) to be the maximizing word and the first \(L\) of \(Y\) to be that same word. Lift them together there. Their union is a nonretracing straight word, hence a birth. Its only two immediate parents are its end deletions. Deleting the outer end of \(X\) leaves all of \(Y\), and deleting the outer end of \(Y\) leaves all of \(X\). Neither parent can still have both ancestries by the size bound. They are distinct physical parents. The other straight construction interchanges the two extensions.

## All births at equality

Equality forces \(C=X\cup Y\) and \(X\cap Y\) to be one full maximizing word \(I\). Choose its central occurrence in each periodic word, modulo that word's period. An ordinary mark gives \((j-1)(k-1)\) choices, an exceptional mark shared by both gives one more. For the alternative in which the longer-spacing word uses the third mark \(b_2\) as its exception, only the ordinary choices remain. This alternative uses the corresponding \(b_2\) packet reading on the same physical source.

For fixed central occurrences put \(a=m-L,\ b=n-L\). Choose \(u\in\{0,\ldots,a\}\) points of \(X\) before \(I\), leaving \(a-u\) after it. Independently choose \(w\in\{0,\ldots,b\}\) before \(I\) in \(Y\). These choices fix both windows. Fixing a lift of the common marked point gives one union, and changing its lift gives the same birth. At either end of \(I\) where both words extend, their next original roles differ. Once separated they cannot meet again in the tree. Every choice therefore attains equality.

**Why two choices cannot give the same birth.** Work in a single lift of the supposed common result \(C\), with one decomposition \(X,Y\). Any other short-spacing window \(X'\) of length \(m\) in \(C\) meets \(Y\) in at most \(L\) points. Therefore it contains all \(m-L\) points of \(C\setminus Y=X\setminus I\). If \(X\) extends on both sides, these include both its outer ends. Their unique joining interval is already \(X\), so \(X'=X\). If \(X\) extends on just one side, its outermost point is a leaf of \(C\). From there \(X'\) must follow the entire extension up to \(I\). Its traversal direction is fixed by the original roles of its first meeting, including when the extension has length one. If the long-spacing word also extends on this side, turning into that extension would reverse the traversal direction. The only remaining continuation runs through \(I\) for exactly \(L\) points, exhausting \(X'\). Thus \(X'=X\) here too. Interchanging the two windows proves the uniqueness of \(Y\).

The union with its original roles, after erasing the two ancestry tags, consequently determines both windows, their common interval, and the number of points on either side in the forward reading. In each window the exceptional mark occurs once per least period, and the window contains two full periods. Its central mark thus determines a unique occurrence modulo that period. The argument survives a change of lift because the original roles are preserved. This proves that the parameter count is also the physical birth count.

The two extensions lie on opposite sides with no forks exactly for \((u,w)=(0,b)\) or \((a,0)\). A fork occurs at the left end of \(I\) precisely when \(u,w>0\), and at the right end precisely when \(a-u,b-w>0\). Per choice of central marks the number of births with two, three and four leaves is respectively

\[
2,\qquad 2a+2b-2,\qquad (a-1)(b-1).
\]

Their sum is \((a+1)(b+1)\). Each union has at least one outer leaf unique to each window, whose deletion gives a parent retaining the other ancestry. A three-leaf union can also have a leaf shared by both windows, whose deletion retains neither.

Distinct leaves here give distinct physical parents. Indeed a nonidentity change of lift cannot permute a nonempty finite set of points. It would preserve their finite connecting tree, hence its central point or its central pair. The two original roles of a central pair differ, so it fixes a point in either case. At each point the neighbors have distinct original roles, so fixing a point fixes the entire lift. Now suppose two different leaf deletions \(D,E\) gave the same parent. A change of lift taking \(D\) to \(E\) would carry just one point outside \(D\). Yet for each original role in \(D\) it must carry at least one point of that role outside \(D\), since it cannot permute the finite set of points of that role. There are multiple roles in \(D\). The contradiction shows that the leaf counts above also count births with exactly two, three or four physical deletion parents.

## Equal and unequal releases

The spacings \(8,12\) give \(L=13\). At fixed total \(m+n=192\) all three pairs of release ages give first joint age 178.

| Fresh release sizes \(m,n\) | Steps from the two releases | Straight first births | All first births |
|---|---|---:|---:|
| \(96,96\) | \(83,83\) | 32 | 112,896 |
| \(48,144\) | \(131,35\) | 22 | 52,272 |
| \(144,48\) | \(35,131\) | 18 | 42,768 |

For fixed \(m+n=96t\) every admissible pair is \(m=48t+48r,\ n=48t-48r\) for an integer \(r\) giving \(j,k\ge2\). The straight count is \(2+2(m-16)(n-24)/384\). Substituting shows the count at equality exceeds the count at offset \(r\) by \(12r^2+2r\), strictly positive for every nonzero integer \(r\). The all-shape count is maximized uniquely there too, since the extra factor \((m-12)(n-12)=(48t-12)^2-(48r)^2\) is positive and strictly smaller off equality. The difference counts available matches of ordinary marks. For example, release sizes \(64,144\) give the same 32 straight first births as \(96,96\) at a different total.

Changing the spacings to \(12,16\) gives \(L=21\), release sizes \(m=24j,\ n=32k\), and the same \(2M\) straight count. At \(96,96\) this means 14 straight births and 40,432 of all shapes at size 171. Keeping the registered spacings but changing the longer packet's exception to \(b_2\) removes exactly two straight births and \((m-12)(n-12)\) births of all shapes at each comparison. It leaves the first size unchanged, since both packets still have \(b_0\). The source, the marked readings and the weighting-free count of complete ordinary births are all specified. Joint ancestry gives no scheduling choice or separate logical knot between the clocks.

**Finite check.** A separate direct enumeration generated all fresh words and searched common substrings from longer to shorter. At the largest matching length it formed every actual interval union, erased the two packet labels, and compared the resulting trees by their original roles and connections. For the comparison it repeatedly removed leaves to find the center or two centers, then sorted the rooted descriptions of the branches recursively and kept the least centered description. Thus the comparison never used the uniqueness assertion above. A pilot on one marked word at \(8,12,\ j=k=2\) took 0.044 seconds. The full comparisons below took 0.48 seconds together and used 12,252 KiB under a 128 MiB address-space cap. No two unions in a row gave the same description.

| Spacings and release indices | Exceptional returns | Longest match | Births with 2, 3, 4 leaves |
|---|---|---:|---|
| \(8,12;\ j=2,k=2\) | \(b_1,b_1\) | 13 | \(4,\ 212,\ 1224\) |
| \(8,12;\ j=2,k=3\) | \(b_1,b_2\) | 13 | \(4,\ 308,\ 2088\) |
| \(12,16;\ j=2,k=2\) | \(b_1,b_1\) | 21 | \(4,\ 276,\ 2184\) |
