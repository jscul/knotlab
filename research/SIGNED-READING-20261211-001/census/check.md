# Exact signed-table census

The 24 comparisons leave **512 of 4,932,096** signed tables that pass K1–K3 on their support. Of these eligible tables, 18,048 pass all 12 single-place comparisons and 1,280 pass all 12 two-place comparisons. The joint survivors form four classes under affine changes of signs, letter flips and color permutations.

| Representative | Number of supports | Signings per support | Class size |
| --- | ---: | ---: | ---: |
| Even parity, all positive | 2 | 16 | 32 |
| Even parity, phase $(-1)^{x_0x_1}$ | 2 | 96 | 192 |
| Even parity, phase $(-1)^{|x|/2}$ | 2 | 16 | 32 |
| Odd words and both constants, with only `1111` negative | 8 | 32 | 256 |

## Placement equality

Fix the insertion places $I$ of size one or two and a color $c$ outside $I$. First insert on the single color $c$ in the two-knot presentation. The four knots now form two pairs sharing every color except $c$. Two $c$ matches join the pairs. In each remaining comparison insert on the $I$ matches at a common knot, either twice in succession within one pair or once in each pair. The [elementary replacement proof](../../COLOURED-COUNTS-20261211-001/moves/proof.md) applies to both sizes of $I$. Each replacement changes the color-component counts by the same vector for that $I$. The two results therefore represent the same marked space and have the same counts for all 16 subsets of colors. Any normalization in the instrument cancels in their equality.

Flatten the signed table as a matrix $F$ with row index on $I$ and column index $(r,b)$ on its other colors, where $b$ is at $c$. Put $A=FF^{\mathsf T}$ and let $F_r$ collect the two columns at fixed $r$. Each insertion within a pair contributes $A$ on the cut $I$ matches. For a pair followed by $d$ insertions, summing the other exposed matches gives $C_d=\sum_r F_r^{\mathsf T}A^dF_r$. Joining the two pairs gives $\operatorname{tr}(C_2C_0)$ for successive insertions and $\operatorname{tr}(C_1^2)$ for separate insertions. All entries are integers. Expanding the two products also yields

$$
2\bigl(\operatorname{tr}(C_2C_0)-\operatorname{tr}(C_1^2)\bigr)
=\sum_{r,s}\left\|AF_rF_s^{\mathsf T}-F_rF_s^{\mathsf T}A\right\|_F^2 .
$$

The checker computes the traces directly and checks the squared-norm formula independently on the literal matched presentations.

## Completeness of the census and the class sizes

The missing words cannot include both endpoints of a single-letter flip, by K2. Conversely this condition gives every K2 projection, and a nonempty missing set gives K1. All 742 such missing sets have size at most eight and leave K3. The supported word counts from eight through fifteen have frequencies `2,16,56,128,228,208,88,16`. A support of size $k$ allows $2^k$ signings.

Every color is a perfect matching, so every complete assignment has an even number of knots and each sign from a term $a_ix_i$ occurs exactly twice. Multiplication by $(-1)^{b+\sum_i a_ix_i}$ leaves every complete signed product unchanged. Flipping a letter at a specified color bijects the physical assignments. A permutation of the colors permutes the full set of tests. These operations preserve the joint placement verdict.

The checker uses the 384 coordinate permutations with flips to partition the supports. For each support it takes a binary row basis of the restrictions of the 32 affine signs. Setting the pivot bits of its negative mask to zero gives exactly one representative per affine sign coset. The support stabilizer acts on these cosets by transforming and reducing the masks. The size of a full orbit is the number of supports in its orbit times the affine sign rank factor times the number of cosets in that stabilizer orbit. This partitions all signed tables into 811 orbits on 20 support orbits. The checker evaluates all 24 placements on each representative, then expands and rechecks all 512 joint survivors as raw signed tables.

The four sizes can also be read directly. Even parity has two support translates and affine signs of rank four. Using $x_3=x_0+x_1+x_2$, the six pair phases have six distinct quadratic parts in three bits. They consist of the three individual pair monomials and the three sums of two pair monomials. The half-weight phase has all three pair monomials in its quadratic part, since on even words $|x|/2$ equals $\sum_{i<j}x_ix_j$ modulo two. The all-positive phase has zero quadratic part. For the odd-plus-constants class, the eight support translates are determined by an antipodal pair. The affine signs have rank five on each support. The support symmetries retain the specified sign coset. Permutations fix the representative, and complementing all bits exchanges the constants in the same coset via the phase $(-1)^{1+\sum_i x_i}$.

## What the four classes read

Let $m$ be the number of knots, so there are $2m$ physical names. On a connected presentation the all-positive even rule gives $2^{m+1}$ by the binary even-incidence equations. For the half-weight phase put $z_\pm=(1,\pm i)$. Its table is $\tfrac12(z_+^{\otimes4}+z_-^{\otimes4})$. Under the bilinear matching contraction, equal choices contribute zero and opposite choices contribute two. The sum is $2^{m+1}$ when the matching is bipartite and zero otherwise. Bipartiteness is the orientation test in the admitted setting.

For the odd-plus-constants rule, evaluating the symmetric table on four copies of $(s,t)$ gives $(s^2+t^2)(s^2+4st-t^2)$. An orthogonal change of letters diagonalizes the second factor to $\sqrt5(s^2-t^2)$. Applied at every place, this transforms the table to weight $\sqrt5$ at `0000`, weight $-\sqrt5$ at `1111`, and zero elsewhere. Each matching contracts two copies of the same orthogonal matrix, so the signed count is preserved. Connectivity gives the two constant assignments and the count $2\cdot5^{m/2}$.

For the pair phase, apply the normalized binary Walsh matrix at colors 2 and 3. The new table is zero unless these two places agree on a bit $c$. Writing $a,b$ for the first two bits, the surviving phase is $(-1)^{ab+(a+b)c}$. Summing the physical color-0 names forces $d=b+c$ to agree across each color-0 match and contributes $2^{m/2}$. The remaining phase is $(-1)^{\sum bd}$ because $\sum b=0$ across the color-1 matching.

In the stipulated manifold presentation, split each tetrahedron using the triangle through its corners 0, 1 and the midpoint of its color-2 to color-3 edge. The union $K$ of these triangles sees $b,d$ from that midpoint to corners 0, 1 and $c$ on their joining side. Its flat assignments are exactly the remaining rows. The tetrahedral halves attach cones to $K$ at the original corners of colors 2 and 3. The base of each attached cone is the link sphere of its corner. A flat assignment pulled back to a link sphere is a potential difference. Indeed, the face-boundary relations on that sphere span its full binary cycle space by Euler characteristic two and connectivity of the dual graph. The potential gives an extension over the cone, unique up to changing the apex potential. Thus passing from $K$ to the full presentation preserves classes modulo potential differences.

For the residual phase, order the midpoint between colors 0 and 1. On a triangle with successive sides $uv,vw$, take the product $f(uv)f(vw)$ for an extended flat assignment $f$. Its sum on each subtetrahedral boundary vanishes by the flat equation, which replaces $f(uw)$ by $f(uv)+f(vw)$. The binary sum of the triangles of $K$ is the boundary of all the halves incident to corners of color 2. Other faces cancel by their matching. Consequently $\sum bd=0$ for every allowed row of this calculation, including on nonorientable manifolds. With $v_i$ the number of components omitting color $i$ and $g_{01}$ the count on colors 0 and 1, $K$ has $v_0+v_1+g_{01}$ vertices. It is connected because adjacent knots give triangles sharing a side. The signed sum is $2^{m/2+v_0+v_1+g_{01}-1}$ times the number of flat classes. The [earlier subdivision argument](../../COLOURED-COUNTS-20261211-001/signed/proof.md#what-the-count-reads) for finite flat differences applies over the binary field.

## Literal controls and reproduction

Three matched eight-knot comparisons were checked by summing all 65,536 physical assignments in each presentation. The even representatives each give 512 in both presentations, and the odd-plus-constants representative gives 1,250 in both. Odd parity with only `1000` negative passes all singles but gives 320 versus 288 on $I=\{0,1\},c=2$. A table passing all pairs gives 6,912 versus 6,272 on $I=\{3\},c=0$. Removing the negative constant from the fourth representative yields 2,402 versus 2,330 on $I=\{0\},c=1$. The two support types project to their exact local words at every measured knot, and each passes canonical K1–K3. For any supported local word, assigning its bit at color $i$ to every match of color $i$ extends it to the entire presentation. Thus the physical projection equals the support at every knot throughout the admitted family.

An unrestricted four-knot matching uses the three perfect matchings of four knots in colors 0, 1 and 2 and repeats color 2 as color 3. It has two three-color residues of Euler characteristic one, outside the admitted manifold condition. Its transformed flat table has four rows of each residual sign, giving signed sum zero. This checks the role of the vertex-link hypothesis independently of the trace identities.

The capped 40-orbit pilot took 0.13 s with 16,680 KiB peak RSS. The full run took 0.89 s with 16,948 KiB peak RSS. Run from the repository root. The optional `--pilot` flag runs the small case.

```bash
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools python3 -B research/SIGNED-READING-20261211-001/census/check.py
```

The [pilot](pilot.json) and [complete results](results.json) include the named matchings, exact orbit counts and failing placements. These are finite counts on the stipulated presentations.
