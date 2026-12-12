# Eight holders are necessary and sufficient

**Standard statement.** On the eight even four-bit words give weight \((-1)^{x_0x_1}\). Two connected closed orientable presentations on eight holders have identical component counts for every subset of colors. Their physical signed sums are **128 and 256**, and both unsigned counts are 512. An eight-holder nonorientable presentation with the same counts also has signed sum 256. Eight is the least common size at which matched component counts can give different sums for this rule. The presentations and the matched colors are supplied. [Frozen comparison](../instrument.md)

**Nearest earlier result.** The unsigned Boolean obstruction and the three-color orientation test used the same conventions for physical names, component counts, parity supports and changes of presentation. The signed comparison here keeps a Boolean name at each match. [Earlier study](../../COLOURED-COUNTS-20261211-001/decision.md)

## Three matched presentations

In the literature's colored presentation let \(V=2n\) be the number of tetrahedra, called holders in the count. Each color specifies a perfect matching of holders. Let \(g_{ab}\) count components using colors \(a,b\) in the matching graph and let \(v_i\) count the geometric vertices of color \(i\), equivalently components using all colors except \(i\). Physical bits belong to the matched faces.

1. **Three insertions into the sphere.** Begin with two tetrahedra identified face by face by their colors. These are two balls glued along their entire boundary. At the same original holder do the ball insertion with cut colors \(\{0,1\}\), then \(\{0,2\}\), then \(\{0,3\}\). Each replaces the holder by a ball of three tetrahedra having the same marked boundary. Each raises exactly the count of its cut pair and that of the complementary pair among the six \(g\)'s. The three-color counts stay fixed. Thus \(n=4\), every \(v_i=1\), and all six \(g_{ab}=2\). The space is still the three-sphere. [Local ball and component calculation](../../COLOURED-COUNTS-20261211-001/moves/proof.md#the-presentation-and-two-elementary-changes)
2. **Simultaneous half turn.** Take two square cycles \(A_i,B_j\), with indices modulo four. Color their vertices alternately \(0,1\) and \(2,3\) respectively. The join has sixteen tetrahedra \(A_i A_{i+1}B_j B_{j+1}\). Its points are \((\cos t\,z,\sin t\,w)\) on the unit three-sphere in \(\mathbb C^2\), where \(z,w\) range over the two circles, with the unused circle collapsed at either end. Quotient by \((i,j)\mapsto(i+2,j+2)\), the simultaneous half turn. This is a free orientation-preserving involution and each tetrahedron is disjoint from its translate. The quotient thus gives a closed connected orientable presentation on eight tetrahedra with color-preserving face identifications. There is one geometric vertex of each color. Each pair of geometric colors has exactly two edges. On a single square these are the two orbits of circuit edges. Across the squares they are the two orbits of four choices of endpoints. Each edge counts a component of the two *complementary* colors, so again all \(g_{ab}=2\).
3. **Nonorientable control.** Use the earlier eight-holder example with matchings given in [the exact results](results.json) and originally specified in the [matched ternary controls](../../COLOURED-COUNTS-20261211-001/controls/check.md#matching-components-on-different-spaces). All four three-color residues are connected. Each vertex link is a closed triangular surface: around each link vertex the other two colors alternate in a cycle, including a possible cycle with two matches. Each link has 8 triangles, 12 sides and 6 vertices, hence Euler characteristic two. One can see directly that it is a sphere. First glue triangles only across a spanning tree of their adjacencies, making a disk. All triangle vertices are still on its boundary. In the finished link the five remaining matched sides form a connected graph on six vertices, the image of the boundary circle, hence a tree. A small neighborhood of this tree is a disk, obtained by extending along its branches. The rest is the smaller disk inside the one remaining face. This verifies that all vertex neighborhoods in the three-dimensional presentation are balls. The odd closed walk through holders \(0,1,3,6,7,0\) rules out a consistent orientation, since orientations ordered by vertex colors must reverse across every match. All \(v_i=1\) and all \(g_{ab}=2\) here as well.

For every example the component vector in increasing color-mask order, starting with the empty subset, is

\[
 (8,4,4,2,4,2,2,1,4,2,2,1,2,1,1,1).
\]

To check the number of binary flat classes on the half-turn quotient directly, every flat assignment on the join is a difference of potentials. Fix \(f(A_0)=0\), set all \(f(B_j)\) by the cross edges from \(A_0\), and set the remaining \(f(A_i)\) by the cross edges from \(B_0\). The triangles with either base force both circuits' edge values. The triangles with a fixed \(A_i\) and consecutive \(B_j,B_{j+1}\) then force every cross edge. A flat assignment downstairs lifts to such a potential difference, with \(f(gp)-f(p)\) constant for the involution \(g\). Either increment in \(\mathbb F_2\) is realized by choosing a value on each vertex orbit representative and putting its value plus the increment on the mate. Two increments give the same downstairs class exactly when they agree, since the difference of their potentials then descends. There are two classes.

## The physical sums

| Quantity | Three insertions | Half-turn quotient | Nonorientable control |
| --- | ---: | ---: | ---: |
| Mod-two boundary rank from triangles to edges | 9 | 8 | 8 |
| First Betti number \(b_1\) over \(\mathbb F_2\) | 0 | 1 | 1 |
| All-even assignments with positive product | 320 | 384 | 384 |
| All-even assignments with negative product | 192 | 128 | 128 |
| Signed sum | **128** | **256** | **256** |
| Signed sum divided by the common residue factor 128 | **1** | **2** | **2** |
| Signed sum using the local sign \((-1)^{|x|/2}\) | 512 | 512 | 0 |

The [replay](check.py) constructs the two orientable examples, reads the earlier nonorientable matchings, and visits all \(2^{16}\) assignments per example. Each bit is assigned just once and read at its two occurrences. For each all-even assignment it accumulates both signs and the word seen at every holder. Each of the eight even words has exactly 64 extensions at every holder in every example. The independent cellular calculation retains actual edges having the same two endpoints as separate cells, builds their boundary matrices, and checks consecutive boundaries compose to zero. In each example the boundary from edges to vertices has rank three and there are twelve geometric edges. This gives the displayed Betti numbers independently of signs. The 16-assignment two-holder pilot took 0.02 seconds with 14,156 KiB peak resident memory. The full three-example check took 0.07 seconds with 14,328 KiB peak under the same 128 MiB address-space cap. [Integer results](results.json)

For the last row, \(|x|\) denotes the weight of the local even word. Summing \(|x|/2\) over holders counts each selected physical bit exactly once. On a bipartite graph the number of selected matches is even by summing the even degrees on one class. In the nonbipartite case toggling an odd cycle exchanges the two signs and pairs off every permitted assignment. Thus this choice of signs divided by the unsigned count reads orientability, whereas the first sign gives 256 even on the nonorientable example.

## Why there is no smaller matched difference

Let \(v=\sum_i v_i\). For each split into colors \(ab\) and \(cd\), form the binary matrix with rows the \(ab\) components, columns the \(cd\) components, and entry the parity of their number of common holders. Its kernel dimension is \(v_a+v_b-1+b_1\) by the [flat-class calculation](../binary/proof.md). The column count gives

\[
 b_1\le g_{cd}-v_a-v_b+1 .
\]

The inequality also has a direct check. The geometric subgraph on colors \(a,b\) is connected. Each tetrahedron contains one such edge, and the two edges at adjacent tetrahedra share at least a vertex. Restrict any binary flat class to that subgraph. If its restriction is a potential difference, choose a gauge making all its \(ab\) values zero. At a corner \(z\) of a remaining color, the two incident values to \(a,b\) in each tetrahedron agree by flatness. Tetrahedra around \(z\) connect across faces containing \(z\) and at least one of \(a,b\), so this common value is independent of the incident tetrahedron. Giving \(z\) that potential eliminates all its values to \(a,b\). Flatness of a triangle with a vertex of color \(a\) or \(b\) then eliminates each remaining \(cd\) value. This proves injectivity into the cycle-class space of a connected graph with \(g_{cd}\) edges and \(v_a+v_b\) vertices, of precisely the dimension on the right.

Sum the inequality over the six choices of \(ab\). The six pair counts sum to the geometric edge count. For clarity, summing Euler characteristics of all vertex links gives \(2v=2\sum g_{ab}-3(2V)+4V\): each edge contributes twice, each face three times and each tetrahedron four times. Hence \(\sum g_{ab}=V+v\), and

\[
 V\ge 6b_1+2v-6\ge6b_1+2 .
\]

With fewer than eight holders every such space therefore has \(b_1=0\). The signed count for colors \(0,1\) is \(2^{n+g_{01}+v_0+v_1-1}\,2^{b_1}\), so matching the component vector precludes any smaller difference. At \(V=8\) and \(b_1>0\) equality forces \(b_1=1\), all \(v_i=1\), and all six \(g_{ab}=2\). The simultaneous half turn attains this bound even within the orientable class.

Replay from the repository root.

```sh
prlimit --as=134217728 -- python3 -B research/SIGNED-READING-20261211-001/examples/check.py --pilot
prlimit --as=134217728 -- python3 -B research/SIGNED-READING-20261211-001/examples/check.py
```
