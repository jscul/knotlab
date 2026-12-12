# Independent review of the first common birth

**Finding.** For the fresh size-\(m=16j\) and size-\(n=24k\) packets, \(j,k\ge2\), the first common inclusive descendant has **size \(m+n-13\) and age \(m+n-14\)**. At that size there are \(2D\) straight births and \(D(m-12)(n-12)\) births in total, where \(D=(j-1)(k-1)+1\). These count distinct knots in the stipulated complete ordinary growth, with the roles of the original marks retained. I checked the equality cases, including the branched ones.

## Unequal release ages

In the [21-knot source](../../GENERATORS-20261120-001/meeting.md) the actual knots of size \(d\) are classes of connected \(d\)-point subsets in the unrolled tree of the fixed original meeting graph. The equivalence is by the covering transformations preserving the projection to the originals. Immediate parents are classes of connected one-point deletions. The original meeting graph has minimum degree two, and the ordinary identification has no additional unary continuation here. These facts concern both ordinary laws registered for this source. [Identification theorem](../../../proofs/DOUBLE-IDENT-20261119-001A/DOUBLE-IDENT-20261119-001A-P001_doubles/proof.md)

A representative of a later class contains a representative of each of its inclusive ancestors. Follow the deletions, moving representatives by a covering transformation when needed. Conversely a connected subpiece can be retained while deleting leaves outside it until it alone remains. Two claimed ancestors, even of different ages, can therefore be represented inside **one** representative of the alleged common descendant. No comparison of neighborhoods at two different cuts is needed. Their sizes are the numbers of points in their respective pieces.

The two earlier pieces here are simple paths. Their intersection in a tree is empty or a common consecutive path. Use \(S=8,R=12\) for the two mark spacings, or \(S=12,R=16\) for the second control. All forward steps in either return sequence lie in a set of original directed steps disjoint from its reverse. Hence an overlap of length at least two uses agreeing forward directions. A marker-free part in the shorter-spacing word has length at most \(S-1\). A common mark must match its own physically distinguished type. About it the words agree through \(S-2\) positions in each direction. At offset \(S-1\) the shorter-spacing word reaches the original \(s\) of the next marked excursion, where the other traverses the first neutral role. At offset \(-(S-1)\) the shorter-spacing word takes the original \(t\) of the preceding marked excursion, where the other traverses the last neutral role. The greatest overlap is exactly \(L=2S-3\), with the mark centered and both endpoints of the overlap projected to the common return vertex \(v\). This gives 13 and 21 points, respectively. There is at least a common ordinary mark at both releases. [Packet words and ordinary roles](../../FREEDOM-CLOCKS-AND-BIRTHS-20261120-001B/clock_proof.md)

A common descendant contains the union of the two earlier paths and has at least \(m+n-L\) points. Equality requires that the two lifted paths meet in exactly such a maximal overlap and exhaust the descendant. Conversely, align two forward occurrences on the same lifted overlap. Each arm is uniquely lifted from its mark and successive original roles. When both packets continue at an end of the overlap, the two next original roles differ, and their arms cannot reconnect in the tree. The union is connected and gives an actual class attaining equality by the deletion criterion. This proves the lower bound against every shape and attains it without synchronizing releases.

## Why counting alignments gives distinct knots

At release size \(m=2Sj\) the first word has primitive period \(Sj\), with \(j-1\) ordinary marks and one exceptional mark in that period. Similarly the second has \(k-1\) ordinary marks and one exceptional mark in its \(Rk\) period, where \(n=2Rk\). The unique exceptional mark per period fixes the cyclic phase. With the same two physical marks in both words there are \(D\) choices of pairs of mark phases of the same type. For each choose the numbers \(u,v'\) of packet points before the common overlap. Their ranges are \(0,\ldots,U=m-L\) and \(0,\ldots,V=n-L\). The matching data determine one union up to a covering transformation, since any two lifts of the same base vertex differ by such a transformation.

To check injectivity, orient the physical occurrences by the forward steps described above. There are at most two branchpoints, at the two ends of the overlap. When both appear, the unique path between them is the overlap. With just one branchpoint, two incoming steps identify the *start* of the overlap, and two outgoing steps identify its *end*. Follow the single trunk for \(L-1\) steps in the appropriate direction to find the other end. At each recovered end the first exclusive letters for the two packet types differ. This assigns every continuing arm to the correct packet, including when both packets stop at one end. There is then just one placement of each complete packet path in the reconstructed union that can give an attaining decomposition. Its unique directed periodic address within one period and its number of points before the overlap recover the counted data.

In a straight union both paths have points outside their overlap. Their extra portions must be on opposite sides. There is precisely one change between consecutive mark gaps of sizes \(S\) and \(R\), at the common mark. There is a complete gap on each side because the release sizes are at least \(4S\) and \(4R\). The directions, switch mark and packet paths can therefore be recovered in this case too. In particular no reversal or alternative overlap collapses two of the counted straight births. Only \((u,v')=(U,0)\) or \((0,V)\) is straight.

Per matched mark-phase pair the numbers of births with two, three and four leaves are respectively
\[
2,\qquad 2U+2V-2,\qquad (U-1)(V-1).
\]
Four leaves require strictly interior choices for both \(u\) and \(v'\). The other counts follow from the two straight choices and the total of \((U+1)(V+1)\). Thus the extra conjecture counts all earliest knots once, including those with three or four deletion parents. It counts neither orders of deletion nor individual shared witnesses multiple times.

## The immediate parents and the controls

Each leaf deletion produces a distinct immediate parent here. If two removed leaves project to different original labels the label multiplicities of their deletions differ. If they have the same label, a covering transformation between the deletions would preserve their common nonempty finite set of points with a different label. The finite tree spanned by that set has an invariant center, found by pruning leaves. The center is a vertex or an adjacent pair. Its endpoints in the latter case have different original labels, so some vertex is fixed. A covering transformation fixing a vertex fixes its incident lifts and then the entire tree. The two distinct deletions therefore cannot be equivalent.

Each packet has some leaf belonging only to it, since neither packet lies in the common overlap. Deleting such a leaf preserves the other packet as an inclusive ancestor. The smaller size forbids both packets from being ancestors of the same deletion. Thus every attaining birth has an immediate parent descended only from each of the two specified packets. For a straight union these are its **exactly two** parents. A branched union also has its other leaf deletions. The parent knots have size \(m+n-L-1\), greater than both original release sizes.

| Spacings | Fresh sizes | First size | First age | Straight births | All earliest births |
| --- | --- | ---: | ---: | ---: | ---: |
| 8, 12 | 96, 96 | 179 | 178 | 32 | 112,896 |
| 8, 12 | 48, 144 | 179 | 178 | 22 | 52,272 |
| 8, 12 | 144, 48 | 179 | 178 | 18 | 42,768 |
| 12, 16 | 96, 96 | 171 | 170 | 14 | 40,432 |

At spacings 12 and 16 the admitted fresh sizes are \(m=24j,n=32k\). Among those with \(m+n=192\) and \(j,k\ge2\), only \(96,96\) is available. Replacing the second exceptional role by the third physical mark makes only the ordinary mark common. In that separate control \(D=(j-1)(k-1)\). Both earliest size and age persist, with the stated smaller multiplicity.

## Counting once per birth at a fixed earliest age

Return to spacings 8 and 12. For \(m+n=96t\) with \(t\ge1\), the admissible sizes are exactly \(m=48(t+r), n=48(t-r)\) for integers \(-t<r<t\). Indeed \(2j+3k=12t\) forces \(j\) to be divisible by three and \(k\) by two. The earliest births for different such pairs are disjoint as actual classes. If a size-\((m+n-13)\) representative also contained a longer fast path \(X'\) of size \(m'>m\), then its intersection with the original slow path \(Y\) would have at least \(m'+n-(m+n-13)>13\) points. The common-word bound holds across all the specified releases. This rules out double counting between different \(r\).

Each pair's number \(T_r\) of distinct earliest births is
\[
T_r=(6t^2-5t+2-6r^2-r)\bigl((48t-12)^2-(48r)^2\bigr).
\]
The factors are positive throughout the admitted range. Both are uniquely largest at \(r=0\), since \(6r^2+r>0\) for any nonzero integer \(r\). Nevertheless, under equal weight per distinct earliest birth of these two clocks at this age, the fraction from equal-age releases is
\[
\frac{T_0}{\sum_{-t<r<t}T_r}=\frac{15}{16t}+O(t^{-2}).
\]
Indeed \(T_r=13824t^4(1-(r/t)^2)^2+O(t^3)\) uniformly, and the integral of the displayed squared profile from \(-1\) to \(1\) is \(16/15\). Summing that polynomial on equally spaced points costs an error \(O(1)\) in the unscaled Riemann sum, since its derivative is bounded. Counting only straight births instead gives the profile \(1-(r/t)^2\) and fraction \(3/(4t)+O(t^{-2})\). These are counts of the specified first common births at age \(96t-14\), with no probabilistic scheduler.

The matched-sum comparison holds both release ages at their actual values in each history. It proves that a common birth can have exclusive immediate contributions descended from two releases of different ages. The registered source and its detector fix both returns, and the pure packets retain their own deletion parents. The result identifies joint ancestry in the complete roster. Selecting an output, steering a later return or changing one clock by an intervention on the other would require a different test. [Scope of the two-clock reader](../../FREEDOM-CLOCKS-AND-BIRTHS-20261120-001B/clock_proof.md)

I also checked the [main proof](../rhythm/proof.md), the [fixed-age comparison](../coincidence.md), and the [recorded controls](../clocks/results.json). The overlap, earliest size and age, straight count and placement formula agree on all six registered rows and the third-mark variant. At sizes \(32,48\) with matched exceptional marks the full small replay finds 1,440 distinct births, partitioned by two, three and four parents as \(4,212,1224\). For the larger comparisons the all-shape count comes from the proof.
