# What the signed Boolean sum counts

Use the supplied colored presentation of a closed connected three-manifold. Write $N=2n$ for the number of knots, $g_{ij}$ for the number of components using just matching colors $i,j$, and $v_i$ for the number of components using all colors except $i$. Give each physical matched name one bit and give a knot the weight
$$
 T(a,b,c,d)=\mathbf 1_{a+b+c+d=0\bmod 2}\,(-1)^{ab}.
$$
Let $b$ be the binary dimension of the space of flat assignments on the presentation's geometric links, modulo changes of corner values. Flatness means that the three link bits of each geometric triangle have even sum. We use the literature's tetrahedra, triangles, edges and vertices below to describe this stipulated presentation. Its geometric edges and the matched names are different sets.

**Theorem.** The sum over physical assignments of the products of their weights is
$$
                 Z=2^{\,n+g_{01}+v_0+v_1-1}\,2^b . \tag{1}
$$
The formula applies to every admitted finite presentation, including the nonorientable ones, with arbitrary parallel matches. Each of the eight even four-bit words occurs at every chosen knot in exactly $2^{N-2}$ physical assignments of nonzero weight. Dividing (1) by the first factor gives precisely the number of flat classes. A normalization by component counts that gives an invariant on the whole family can change this count only by one common nonzero scalar. The same assertion holds within the orientable family.

The [unsigned predecessor](../../COLOURED-COUNTS-20261211-001/moves/proof.md#unsigned-addition-and-the-actual-four-place-projection) counted $2^{N+1}$ assignments on this very support. Its [signed comparison](../../COLOURED-COUNTS-20261211-001/signed/proof.md) used nine letters and integer weights to recover a flat count modulo three. Here the only changed resource is the sign on a supported Boolean word.

## Eliminating two colors

Use arithmetic modulo two on bits and ordinary integer arithmetic on signed sums. Apply $H_{s,c}=(-1)^{sc}/\sqrt 2$ at colors 2 and 3 at every knot. A physical link meets two copies of the same matrix. The sum on that link contracts them to the identity by $H^\top H=I$. Thus this change of basis preserves the complete contraction exactly. Its local result is
$$
 \frac12\sum_{c=0}^1(-1)^{ab+sc+t(a+b+c)}
       =\mathbf 1_{s=t}(-1)^{ab+t(a+b)} .
$$
Equality propagates around every component $D$ using colors 2 and 3, so it gets a single bit $t_D$. Write $\tau_u=t_D$ at each knot $u\in D$. Let $a_u$ be the bit on its color-0 link. A color-1 link from $u$ to $w$ now gives two when $a_u+\tau_u=a_w+\tau_w$, and zero otherwise, by summing its bit. The $n$ such sums leave the sign $(-1)^{\sum_u a_u\tau_u}$.

Consider a component $C$ of colors 0 and 1. Each such component is one alternating even cycle, including a pair of parallel links. Write $z_u=a_u+\tau_u$ on its color-1 link. The pair of bits on the successive links incident at $u$ then has sum $\tau_u$. Moving around the cycle determines all link bits from one initial bit. Consistency is exactly $\sum_{u\in C}\tau_u=0$, and when consistent there are two initial choices. Define the binary matrix
$$
                    M_{C,D}=|C\cap D|\pmod2 .
$$
The remaining $t$ therefore range over $\ker M$. There are $2^{g_{01}}$ choices of initial bits for each $t$.

Choose one alternating half of the knots in each $01$ cycle and let $B$ be their union. This choice always exists separately on these cycles. To compute the sign, write $h_e$ for either kind of link bit $a$ or $z$ on $C$. Modulo two,
$\sum_{u\in C}a_u\tau_u=\sum_{u\in C}a_uz_u$, because every color-0 bit occurs twice. As an integer identity on the chosen bits,
$$
 \sum_{u\in C}\tau_u
        =2\sum_{e\in C}h_e-2\sum_{u\in C}a_uz_u .
$$
Moreover $\sum_{e\in C}h_e=\sum_{u\in C\cap B}\tau_u\bmod2$ because each link meets $B$ exactly once. Adding over $C$, and using that each selected $23$ cycle $D$ has even length, gives the exact residual sign
$$
     (-1)^{\sum_D q_Dt_D},\qquad
     q_D=\frac{|D|}{2}+|B\cap D|\pmod2 .                 \tag{2}
$$
The sign is independent of every initial link bit. Changing which half of a cycle $C$ lies in $B$ adds row $C$ of $M$ to $q$, so it also leaves the sign on $\ker M$ unchanged. Up to this point the exact expression $Z=2^{n+g_{01}}\sum_{t\in\ker M}(-1)^{q\cdot t}$ holds for any connected system of the four perfect matchings.

## Extending exactly the allowed $t$ to flat assignments

An actual geometric edge of colors $0,1$ is identified under the face gluings of matching colors 2 and 3, so it is specified by $D$. A geometric edge $E$ of colors 2 and 3 is specified in the same way by a component $C$ of matching colors 0 and 1. Counts and equations below keep distinct edges with the same endpoints separate. A geometric vertex of color $i$ is specified by one of the $v_i$ components. These correspondences follow by checking exactly which glued faces retain the given colors.

Fix a geometric vertex $p$ of color 2 or 3. Its link is a triangulated sphere in the admitted presentations. The argument uses only a connected closed surface with Euler count two, as supplied by the [manifold condition](../../COLOURED-COUNTS-20261211-001/moves/proof.md#agreement-on-every-component-count). In that link retain the vertices with colors 0 and 1 and the edges between them, making a graph $L_p$. A vertex of $L_p$ records a geometric edge from $p$ to a low-colored vertex. An edge of $L_p$ records a triangle on $p,0,1$. Assign that link-graph edge the value $t_D$ of the opposite geometric $01$ edge. The complementary regions of $L_p$ in the sphere are disks, one about each link vertex of the remaining color 3 or 2. Indeed each link triangle has exactly one such vertex. The triangles incident to it in cyclic order form its open star up to the surrounding $01$ graph. The attaching boundary of its disk can repeat vertices or edges. Counting it with these multiplicities, the boundary follows exactly the tetrahedra in the component $C$ of the corresponding geometric $23$ edge. Hence the sum around that boundary is $(Mt)_C$.

Every cycle in $L_p$ is a binary sum of the boundaries of those disks. Here is the rank argument for these possibly repeated attachments. The graph is connected, since attaching disks on connected boundary walks cannot join two components and the sphere is connected. The complementary disks are connected by successive crossings of graph edges, as one can join two interior points on the sphere while avoiding its finitely many graph vertices. A sum of their boundaries vanishes only for the empty selection or the selection of all disks. Across every graph edge its two incident sides must have the same selection, including when both belong to one disk. Thus if the decomposition has $V,E,F$ vertices, edges and disks, the boundaries have rank $F-1$. The cycle space of the connected graph has dimension $E-V+1$ by a spanning tree, which equals $F-1$ by the sphere's Euler count.

Consequently, if $Mt=0$, the assigned bits on $L_p$ are differences of vertex values there. Choose one initial value and sum along a path to each other vertex. All paths agree, by the cycle result. Use this value at each vertex of $L_p$ as the bit on the corresponding geometric edge from $p$ to a color-0 or color-1 vertex. There are two choices per $p$. This fills the geometric edges of types $02,12,03,13$ and satisfies every triangle of types $012,013$. Conversely any flat assignment gives just such values on $L_p$ and therefore sums to zero along every disk boundary. This proves $Mt=0$ is necessary.

For sufficiency it remains to fill the geometric $23$ edges. At an occurrence of $E=p_2p_3$, use the sum of the two known edge bits from its low corner 0 to $p_2,p_3$. Corner 1 in the same tetrahedron gives the same sum, because the $012$ and $013$ triangles each give the same $01$ bit. Successive tetrahedra around $E$ share a triangle containing one low corner, so the proposed bit is independent of the occurrence. This fills $E$ uniquely and satisfies the triangles of types $023,123$. Each choice at a high-colored vertex $p$ changes its incident low edge bits, hence all the choices are distinct. Restriction of a flat assignment to the geometric $01$ edges is therefore onto $\ker M$ with precisely $2^{v_2+v_3}$ extensions for each $t$.

The geometric one-skeleton is connected. Vertex value changes on it give $2^{v_0+v_1+v_2+v_3-1}$ different assignments of differences, since only a constant vertex value gives zero. Comparing the count of all flat assignments in these two ways gives
$$
                  \dim\ker M=v_0+v_1-1+b .                  \tag{3}
$$

## Why the sign is positive, including without an orientation

Write $\beta_u=\mathbf 1_{u\in B}$. In the geometric complex take the binary sum $A$ of those triangles opposite color 2 whose matched knots $u,w$ have $\beta_u=\beta_w$. A triangle's coefficient is $1+\beta_u+\beta_w$ modulo two. At the geometric $01$ edge specified by $D$, the incident triangles opposite 2 correspond exactly to the color-2 matching links around $D$. The sum of their coefficients is $|D|/2+\sum_{u\in D}\beta_u=q_D$.

The other possible edges of a triangle opposite 2 have types $03$ and $13$. At a geometric $03$ edge its dual cycle uses colors 1 and 2. Exactly half its knots lie in $B$, since every color-1 matched pair contains one member of $B$. The same sum of coefficients around this cycle is therefore zero. At a geometric $13$ edge use color 0 in place of color 1. This proves the binary boundary identity
$$
                    \partial A=\sum_D q_D\, e_D^{01}.
$$
For any $t\in\ker M$ choose a flat extension as above. Evaluating it on $\partial A$ gives zero by summing its triangle equations. On the displayed right side this evaluation is exactly $q\cdot t$. Thus **every surviving term in (2) has sign $+1$**, and (3) gives (1). For an orientable presentation one could choose $B$ by a global bipartition and get $q_D=0$ at each $D$. The boundary computation proves the full result without that choice.

The manifold hypothesis has content here. For a control outside that family, take four knots numbered $0,1,2,3$ and the four ordered matchings $(01)(23),(02)(13),(03)(12),(03)(12)$. The sole $01$ cycle meets each of the two $23$ cycles twice. Thus $M=0$, and $B=\{0,3\}$ gives $q=(1,1)$. The four surviving $t$ cancel. The corner of color 2 has a link of Euler count $3-6+4=1$, since its triangles are indexed by the four knots and its vertices by the three pairs of colors in $0,1,3$. This excludes it from the sphere-link hypothesis. A literal sum over all 256 assignments gave 16 positive and 16 negative nonzero products.

## Physical words and normalization

At one knot the support contains precisely the eight even words. It excludes all odd words, contains the zero word, and every assignment to any three places has exactly one completion. This is the local K1–K3 check. To see the physical projection, delete a chosen knot $u$ and its four incident links. In any component $K$ left over, the $i$-matching misses exactly one knot if $u$'s $i$-neighbor lies in $K$, and misses none otherwise. Hence the indicator that this neighbor lies in $K$ equals $|K|\bmod 2$ for each $i$. Original connectivity forces some neighbor in each $K$, so every such $K$ contains all four neighbors. The remaining graph is connected.

Pin an even word at $u$. Its bits induce binary demands of even total on the remaining knots, counting every parallel link separately. Choose the bits off a spanning tree and solve towards its root. The last equation follows by summing the demands. With $2N-4$ remaining matched links and $N-1$ knots this gives $2^{(2N-4)-(N-2)}=2^{N-2}$ extensions. This physical projection counts assignments before their signed products are summed.

The normalization in (1) uses just admitted component counts, including $2n=c(\varnothing)$. If division by another nonzero function $F$ of those counts gives an invariant, then the quotient of $2^{n+g_{01}+v_0+v_1-1}$ by $F$ is unchanged when a presentation is enlarged without changing its space, because $2^b$ is unchanged. Any two admitted presentations can be enlarged in their respective spaces until all their counts match, also within the orientable restriction, by the [matched-enlargement argument](../../COLOURED-COUNTS-20261211-001/moves/proof.md#agreement-on-every-component-count). This forces that quotient to be constant across the chosen family. In particular, two spaces with equally many flat binary classes cannot be distinguished by any invariant normalization of this particular table.

For the topological interpretation, the literature calls these binary flat classes first cohomology with binary coefficients. One can see their invariance directly through the two-sheet covers of the represented space. Given a flat assignment, place two lifts over each vertex, and let an edge of value $x$ take a sheet index $s$ to $s+x$. Every triangle closes. Inside each tetrahedron the edge differences come from four corner values, so two copies of it can be glued across their faces according to these lifts. Near the relative interior of any simplex, choose a vertex of that simplex. Following its lift through each incident tetrahedron labels two sheets consistently on their common faces. This proves the glued result is a cover there as well. Conversely in a two-sheet cover choose a labeling over each vertex and follow its lifts along every edge. The labels return around each triangle, since the two lifts over a disk extend across it. Explicitly, paths lift by dividing them into pieces lying in evenly covered neighborhoods. For a homotopy in a triangle, subdivide its compact parameter square into rectangles mapping into such neighborhoods and compare the lifts around each rectangle. The end label is unchanged, in particular for contraction to a point. This also gives the two trivial sheets over each tetrahedron and recovers the original cover from its edge data. Changing vertex labels adds exactly the differences of a vertex function. Isomorphic covers give the same class after this relabeling. Pullback along a homeomorphism preserves these cover classes, whether or not there is an orientation. This interpretation uses the supplied glued space. The finite identity itself neither constructs that presentation nor requires a classification of spaces.

**Focused checks.** The canonical checker with erasure by forgetting returned the eight even words and passed K1–K3. An exact check of twice the local transform verified all sixteen entries. Independently, on one $01$ cycle of each length $2,4,6,8,10,12$ we enumerated all choices of its two alternating kinds of link bits, derived $\tau$, and compared the literal exponent $\sum_u a_u\tau_u$ to (2)'s pre-summation expression $|\{u:\tau_u=1\}|/2+\sum_{u\in B}\tau_u$. Both choices of $B$ agreed in all 5,460 cases. Omitting the alternating-half term gave the wrong answer in 2,730 cases. The length-four pilot took under a millisecond and the full cycle check took 0.011 seconds under a 128 MiB address-space cap.
