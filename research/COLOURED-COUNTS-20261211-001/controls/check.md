# Exact controls for counting with matched places

Even and odd parity are the only four-place Boolean tables that pass every matched-placement comparison. The checks enumerate every labeled truth table. They also compare direct physical assignment counts against the matrix formula and match all color-component counts between examples with distinct topology.

## Boolean table census

The census rejects the empty and full tables and tests erasure on every one-letter pair in every other table. For each surviving local table it contracts the two joined pairs with the exact integer Gram matrix. The two allocations of the later insertions are \((2,0)\) and \((1,1)\). All twelve ordered choices of distinct first and later colors are tested independently. Four equal-color choices in arity four give the same colored cycle of paired holders in the two allocations, independent of the table.

| Places | Labeled tables considered | Local K1–K3 tables | Ordered comparisons with distinct colors | Tables agreeing in every comparison |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 16 | 6 | 12 | 6 |
| 3 | 256 | 34 | 204 | 10 |
| 4 | 65,536 | 742 | 8,904 | 2 |

Among the 740 four-place nonparity tables, 16 fail exactly six ordered tests, 60 fail eight, 72 fail ten, and 592 fail all twelve. For any fixed later insertion color, every nonparity table fails with at least one choice of first color. The extra four same-color tests hold for all 742 local tables. The direct replay checks isomorphism respecting the colors for the four same-color pairs and finds distinct incidences in all twelve other pairs. Every matched pair has identical component counts on all sixteen subsets. All three-color residues have Euler characteristic two, and all the matched presentations are bipartite with first Betti number zero. The insertion proof identifies the represented space. [Boolean calculation](../bits.md) · [Preservation and alignment](../moves/proof.md)

The independent literal counter assigns one bit to each physical name and tests each holder as soon as all its letters have been assigned. It gives 202 count comparisons on 52 concrete presentations, covering three and four places and two or three later insertions. For the four-place table allowing every word except \(0000\), with later color \(0\) and first color \(1\), the eight-holder counts are 43,838 and 43,289. Parity gives 512 for either placement. The larger pair with allocations \((3,0)\) and \((2,1)\) has ten holders and the same component vector across the two placements. The respective counts for the nonparity table are 636,423 and 628,188. Literal counting and the matrix contraction agree in each case.

The three-place comparison has a genuine nonparity survivor with allowed words \(000,100,110,101,011\), in color order \(0,1,2\). The literal counter confirms agreement on every ordered choice, including a count of 175 in both placements for later color \(0\) and first color \(1\). Thus the small comparison does not force parity in every arity.

The canonical checker gives K1–K3 for the two parity tables and the nonparity all-except-zero table, both locally and when reading the four actual names at a holder of the closed eight-holder presentation. After omitting that holder, the remaining constraints still project to the same parity table in the parity cases. For all-except-zero, the remaining projection is full and K1 fails.

## Matching components on different spaces

Two distinct eight-holder comparisons can already be made with the component vector
\[
(8,4,4,2,4,2,2,1,4,2,2,1,2,1,1,1).
\]
Here entries are in color-mask order, with color \(i\) represented by bit \(i\). Starting at the two-holder presentation, three insertions with two shared colors \(\{0,1\},\{0,2\},\{0,3\}\) produce this vector. Two other explicit presentations have the same vector and first Betti number one. One is bipartite and the other is nonbipartite. All three have four connected three-color residues, each bipartite with Euler characteristic two.

The replay builds boundary matrices directly by retaining a set of corner colors and identifying its copies along complementary colors. It checks that consecutive boundary matrices compose to zero. The two orientable cases, the expanded seed and the other bipartite presentation, have first Betti numbers zero and one even at identical component counts. A separate replay starts with expansions of those two presentations whose three-color component counts differ. Singleton insertions align those counts and then one two-color insertion aligns the remaining pair counts. Both end at sixteen holders with the same full vector, retaining first Betti numbers zero and one.

## Ternary counts and projections

The literal counter enumerates partial sums for two disjoint sets of physical names and joins complementary sums, independently of rank. Each holder has the same right-hand side \(h\). For \(h=0,1,2\), each bipartite example gives 19,683 assignments and the nonbipartite example gives 6,561. Both orientations have unsigned incidence rank seven over \(\mathbb F_2\) and both binary parities give 512. The two examples with first Betti number one also have the same entire mod-two Betti vector \((1,1,1,1)\). The ternary counts divided by \(3^8\) are three and one for the two orientations.

After omitting one holder, the four exposed letters have exactly 27 allowed words of sum \(h\) in either bipartite example, with 729 extensions per word. In the nonbipartite example every one of the 81 words extends, with multiplicity 243. In the actual closed record, reinstating the held local equation leaves exactly the 27 words of sum \(h\) in every example. Forgetting any one of the four names gives all 27 triples. [Unsigned rank and projection proof](../moves/proof.md)

## Signed comparison

Using the supplied integer bases for the nine-letter rule, a separate literal contraction on four holders verifies the normalized signed sum 81 for each of the four choices of split color. Unweighted counting of supported physical assignments on each same presentation gives 42,345,857. At the two-holder contraction, all 72 off-diagonal boundary pairs have support and cancel exactly. Every one of the 6,529 supported local words has a nonzero physical extension through the four-holder presentation. [Signed witness](../signed/proof.md)

## Replay

```bash
prlimit --as=402653184 python3 -B research/COLOURED-COUNTS-20261211-001/controls/check.py --pilot
prlimit --as=402653184 python3 -B research/COLOURED-COUNTS-20261211-001/controls/check.py --output research/COLOURED-COUNTS-20261211-001/controls/results.json
```

The capped pilot took 0.03 seconds and 15,632 KiB of peak resident memory. The full run took 2.29 seconds and 18,276 KiB. The Boolean truth-table census is exhaustive at the stated arities. The additional physical counts, alignments, and signed tests concern the indicated finite presentations. [Exact results and color matchings](results.json)
