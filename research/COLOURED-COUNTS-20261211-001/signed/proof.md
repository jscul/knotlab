# A different alphabet and signed weights can read a mod-three count

This is a **separate comparison**. Each physical name still occurs twice at matching places. We now supply nine letters per name **and** a signed integer weight per local word. We sum the products of weights. The unsigned support passes the one-place erasure test, including after gluing. That test does not require signed sums to be positive. Counting each supported word once would discard the calculation.

## An exact change of basis

Use the literature's description in terms of tetrahedra, matched faces and flat differences. Color the four positions $0,1,2,3$. First give each tetrahedron a value in $\mathbb F_3$ at each corner, up to adding a common value. There are 27 such choices. The position opposite corner $i$ sees the other three values at $j<k<l$. Encode their two differences $x_k-x_j,x_l-x_j$ by a single number in $0,\ldots,8$ in base three. Use the indicator $T$ of the 27 resulting words. The words are distinct since every pair difference appears.

Like-position gluing equates all three pair differences on the shared face. Conversely any assignment of differences to the edges that sums to zero around each triangle determines these face labels and a unique potential up to a common addition in each tetrahedron. Thus contracting $T$ counts the flat edge assignments. This intermediate table need not pass K2. We now construct the table actually used on the four matching places.

For each $i$ take a nine-by-nine integer matrix $M_i$ from the [replay](check.py), with
$$
 M_i^\top M_i=d_i^2 I,
 \qquad (d_0,d_1,d_2,d_3)=(431034,466500,611964,166290).
$$
Each is the product of three scaled reflections. The first has constant first row and the last two mix just the other eight rows. Use the single table
$$
 U(a)=\sum_{b:T(b)=1}\prod_{i=0}^3 M_i[a_i,b_i].
$$
At a shared physical name the sum over its nine letters contracts two columns of the **same** matrix. It gives $d_i^2$ for identical columns and zero otherwise. Thus on $V$ tetrahedra, dividing the signed sum by $(\prod_i d_i)^V$ returns the original flat count. No observer supplies any equality between three or more occurrences of a physical name. Cancellation in a signed sum performs this recovery.

**Support check.** Of the $9^4$ words precisely the 32 with just one nonzero letter have zero weight. Of the others 3,366 have positive and 3,163 negative weight. This is an exhaustive integer calculation with no tolerance. Forget any one letter. With no nonzero letter left use zero, with one use a nonzero letter, with more use either. Each projection has all 729 triples. This gives the nonbinary versions of K1, K2 and K3. Taking just zero versus nonzero is lossless for this support condition. Its Boolean table also passes the canonical check with erasure by forgetting. In a closed presentation, set all remaining names to zero to extend an all-zero word at one knot. To extend any word with at least two nonzero letters, set all remaining names nonzero. Any other knot sharing at most two positions then has two nonzero letters already. One sharing three retains at least one nonzero from the prescribed word and gains another. A knot sharing all four has the prescribed word. Thus the physical allowed-state projection really is the entire local support. This reasoning is about possible assignments with nonzero products before summation.

[Exact output](results.json). The 81-row pilot took 0.02 seconds. The full calculation took 0.11 seconds with peak resident memory below 16 MiB, including the check that gluing two copies at all four places gives $27(\prod_i d_i)^2$. Replay from the repository root with a 256 MiB address-space limit.

```sh
prlimit --as=268435456 python3 -B research/COLOURED-COUNTS-20261211-001/signed/check.py
```

## What the count reads

If the connected presentation has $v$ distinct corners after gluing, differences of global corner potentials account for exactly $3^{v-1}$ flat assignments. Divide by this number as well. What remains counts flat differences up to adding differences of potentials, the literature's first cohomology with coefficients in $\mathbb F_3$. This is the familiar finite abelian flat-connection count from the [earlier comparison](../../HUB-DIMENSION-20261024-001/scan.md). The change here is the **single table with the erasure property** and a physical label occurring just twice.

For clarity, the count of classes is preserved under subdivision. Sum differences along the subdivisions of each old edge. The sums around each old triangle vanish by cancellation of internal links. Within any subdivided simplex a flat assignment is a potential difference. Indeed, every closed polygonal walk there bounds a fan of triangles obtained by coning to an interior point. Subdivide the fan along its intersections with the finitely many small simplices. On each resulting piece the original flat assignment has a potential on that small simplex. To sum over a subdivided fan, map each new intersection point to a vertex of the smallest small simplex containing it, keeping the original small vertices. Consecutive chosen vertices on each piece belong to that piece's common small simplex. The sums there vanish and internal segments cancel. Along the outside walk each subdivided old segment of the walk retains its sum by telescoping. This proves the potential claim by integration from a fixed vertex.

Conversely choose potentials in each old simplex realizing its flat word. For a new point use the potential at a chosen vertex of its smallest old face. The choices of vertex are shared across occurrences and local potentials differ only by a constant on a common face. The resulting differences on subdivided edges therefore agree. Two such lifts with the same old differences differ by a global potential, by taking a local potential for their difference with its common value on old corners set to zero. The same argument after subtracting a lifted potential covers equality of old classes. This proves the assertion also for colored subdivisions. On piecewise linearly homeomorphic presentations one can work on subdivisions on which the map is simplicial, which is the piecewise linear comparison being used.

## A pair where ordinary binary ranks miss the difference

Take the join of two disjoint nine-cycles. Its points have the description $(\cos t\,z,\sin t\,w)$ in the unit three-sphere in $\mathbb C^2$, where $0\le t\le\pi/2$ and $z,w$ run around the two circles. The unused circle at either endpoint is collapsed. Compare this space with the quotient by simultaneously rotating each circle three steps around its nine-cycle. The action has order three and is free. Each point has a neighborhood disjoint from its two translates, so the quotient is again a closed manifold. Both are orientable, since the rotations preserve orientation. No simplex contains two vertices identified by this rotation. Shared cells are taken with their actual identifications, even when the same endpoints arise more than once. Subdivide by flags of cells colored by dimension to obtain the required like-place presentations.

Every flat assignment upstairs is a difference of potentials. Choose one vertex on each circle as a base. Fix the potential at the first base to zero, and use its cross edges to assign potentials on the second circle. Use the second base to assign potentials on the first circle. Triangles with one base force all differences on the other circle. Triangles with a fixed vertex on the first and adjacent vertices on the second then force all remaining cross edges.

A flat assignment downstairs therefore lifts to differences of a potential $f$. If $g$ is the rotation, $f(gx)-f(x)$ is constant on the connected upstairs complex since the differences are invariant. Write this constant as $c$. Then $3c=0$. Conversely every such $c$ is attained by choosing a value on each orbit representative and adding $c$ successively around that orbit. Two potentials give the same class downstairs precisely when they have the same increment, since their difference then descends. For binary coefficients both spaces thus have one class. For coefficients modulo three they have **one and three** classes respectively. This proof uses no catalogue identification of the quotient.

The gain relies on both changes in the test. Nothing in this calculation says that a signed Boolean table suffices, that an unsigned nine-letter count gives these values, or that the law grows the presentations.
