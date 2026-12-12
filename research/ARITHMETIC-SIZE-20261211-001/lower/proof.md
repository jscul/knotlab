# Expanded monomials outside characteristic two

**Statement.** Let $n$ count the physical knots, including the seed. Pin any missing word on the entire available list of an eight-place odd-or-constant history. Write $\alpha=0.87382233467\ldots$ for the exponent of the [uniform first-name growth law](../../MANY-MAKERS-WIDTH-20261211-001/rates.md). For each of the following two weightings, with probability one, at all sufficiently large $n$, every such pinning has the indicated lower bound on the number of **distinct expanded monomials** in any refutation over a field of characteristic different from two.

| Weighting | Lower bound |
| --- | --- |
| Uniform eligible first name, then uniform legal partner | $\exp(\Omega_\omega(n^\alpha))$ |
| Uniform legal unordered pair | $\exp(\Omega_\omega(n))$ |

This holds for ordinary Boolean polynomial calculus and for polynomial calculus with formal complementary variables and explicit complement equations. A monomial appearing on many lines need only be counted once in the entire proof. For a single identity it suffices to count distinct expanded multiplier monomials. It also suffices, separately, to count distinct monomials in the expanded axiom products before summing those products. Multiplicities of positive powers in a monomial can be forgotten in these lower bounds. The identities charge all Boolean and complement corrections used in the chosen convention. We cover both ordinary degree, where powers count, and degree after Boolean multilinear reduction, including deletion of products of incompatible literals. A raw factor $1-x$ is a polynomial in ordinary syntax and an explicitly written complementary letter is a variable in the second syntax.

The same conclusions hold on the **same drawn histories and original pins** if each physical table is replaced by boundedly many Boolean constraints on its eight places and boundedly many private Boolean auxiliary names. The existential projection of their conjunction onto the eight places must contain every odd tuple and be contained in the original odd-or-constant table. Each constraint is given by its forbidden-tuple indicators. Private names for distinct knots are disjoint. Quantification is simultaneous over missing words, fields of the stated characteristics and replacement tables with any fixed bounds. The incidence event depends only on the histories. The constants and first applicable stage can depend on the bounds and on the realized history. A solution to a replacement would give a solution to the original pinning by forgetting the private names, so each refuted pinning is still missing.

**Nearest results.** The previous [restriction estimate for resolution](../../HARD-BINDING-20261211-001/size.md) bounds clause counts. The earlier [reusable polynomial degree estimate](../../ODD-EXCEPTIONS-20261211-001/dynamic/proof.md#a-vector-invariant-for-reusable-lines) constrains a different measure. Here signs on compressed physical paths and private witnesses require two substitutions in a specific order. The restriction proof for polynomial calculus is given below. The general literature comparison is identified in [the prior-work record](../prior_work.md).

## A connected inconsistent parity problem of the required size

Use a finite multigraph as a proof representation. There is a vertex per physical knot and a link per shared name. Distinct parallel links represent distinct names. After the available word is fixed, an odd row at each vertex prescribes one parity of its incident shared bits. The sum of the demands is odd. Indeed, with an even sum one can fix the bits off a spanning tree arbitrarily and solve successive leaf demands on that tree. The last demand then holds. This would complete the missing word using only allowed odd rows.

For uniform first names use the [small connected part and its path restriction](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#a-small-part-witnessing-the-whole-difficulty). At all sufficiently large sizes $n$, take $t=\lfloor n/2\rfloor$ in that result. It gives $m=\Theta_\omega(n^\alpha)$ marked vertices, a connected multigraph $H$ with at most $22m$ links, maximum degree eight, and at least $\epsilon m$ crossing links in every partition placing between $m/3$ and $2m/3$ marks on each side. Its links are represented by paths in the physical history. Their interiors are mutually disjoint and avoid all retained endpoints. Each path has distinct endpoints. One-link paths include the retained temporary links. The retained paths and the split guarantee exist independently of the missing word.

Here are the substitutions at an arbitrary pinning. Fix to constants the extra links between vertices on the retained paths. Every connected component of vertices off the paths has an attachment to them. Keep one attachment per component free, fix other unused links, and solve the component's odd equations up a spanning tree, with the reserved attachment settling its last demand. Each internal vertex of a retained path now has exactly two unfixed incident bits. One determines the other or its complement by the local odd equation. Put one independent bit on each compressed link and transport it along its path with these possible complements. All discarded vertices and all path interiors satisfy their odd equations for **every** assignment of the compressed bits. At each retained vertex the remaining bits correspond to distinct incident links of $H$, with any complement absorbed into its demand. Their adjusted demands still have odd sum. One way to see this is to sum all original residual equations modulo two after the substitution. Every physical shared bit cancels, all discarded equations are identities, and each surviving link bit occurs twice on $H$. Thus the original odd discrepancy survives.

For uniform unordered pairs take $m=n$ and use the whole connected physical graph as $H$, with $2n-2$ links. There is an induced subset $U$ whose every balanced partition crosses at least $c_\omega n$ links inside $U$ eventually almost surely. This is the physical induced splitting number $B_n$ itself in the [quadratic-menu counting consequence](../../RANDOM-WIDTH-20261211-001/consequence.md) and the [parity comparison](../../ODD-EXCEPTIONS-20261211-001/random.md). Mark each member of $U$ once. Every partition of all of $H$ balancing these marks pays at least the same cost. The uniformly bounded degree implies $|U|\to\infty$. This argument does not require that a uniformly weighted split of the whole history be expensive.

In both cases $H$ has $O(m)$ vertices and links. Its connected parity system has odd total charge, and every split balancing its marks costs at least $b=\Omega_\omega(m)$. Each single vertex has strictly less than one third of the total marked weight for all large $n$. Consequently every reusable polynomial-calculus refutation of its direct wrong-parity indicators over the stated fields has degree at least $\lceil b/2\rceil$, even under Boolean multilinear reduction. For precision, the [signed-class proof](../../ODD-EXCEPTIONS-20261211-001/dynamic/proof.md#a-vector-invariant-for-reusable-lines) uses only these conditions on the parity system at this step. For $2d<b$ it identifies degree-at-most-$d$ characters whose name sets differ by the boundary of a vertex set of weight less than one third. Their relative signs are the parity charges of that set. Connectedness gives uniqueness of a small representative, and the balanced-cut inequality gives closure under composition. Each wrong local indicator cancels in pairs related by the singleton vertex. The signed sums within **each** class remain zero under addition and under any variable multiplication staying within degree $d$, since translating the character sets preserves every relative sign. The constant one survives. This applies to the compressed graph without a growth assumption on that graph.

## Keep complementary literals distinct until after restriction

For $N$ underlying bits let $R_N$ have as a vector-space basis the consistent partial assignments, written as monomials in $u_i,\bar u_i$. Each underlying bit occurs in a basis monomial in at most one of its two polarities. The empty assignment is one. Multiply two basis elements by taking their union when consistent and by zero when they conflict. This is a commutative associative algebra. Equivalently, reduce powers of every literal to one occurrence and use $u_i\bar u_i=0$. The width of a basis monomial is its number of assigned underlying bits. The degree of a line in this algebra is its maximum basis width. Permit linear combinations and multiplication by an individual literal, with this reduction free.

Include for every bit the explicit axiom

$$e_i=u_i+\bar u_i-1=0.$$

It is **not** a relation of the basis algebra. For example, evaluating both literals of one bit at zero respects union and conflict but separates $1-u_i$ from $\bar u_i$. The complement equation excludes that evaluation. This distinction enables the proof to count monomials before any negated product is expanded on the compressed bits.

Use the fixed physical substitutions above as a map into $R_N$. Each fixed name becomes zero or one. Each path or retained name becomes the appropriately signed core variable. Its original formal twin, when present, becomes the opposite constant or literal. Each discarded knot has a fixed odd row, so choose a simultaneous satisfying tuple for all its private constraints. Each path-interior knot depends on just one core bit. Choose a simultaneous private witness for each of its two possible odd rows. Every private coordinate there is a constant, the one core bit, or its opposite. Map it and its possible twin accordingly. At a retained knot leave **all its private coordinates as separate underlying bits of $R_N$**. There are $N\le C m$ bits in total.

Apply this map to actual polynomial expressions. In particular an ordinary factor $1-x$ goes to $1-\pi(x)$ as written. A formal complementary variable goes to its assigned literal. A linear inference maps to a linear inference. Multiplication by a variable maps to multiplication by a literal, multiplication by a constant, or zero. Boolean square reductions and explicit conflict deletions commute with this map. Boolean axioms become zero, and complement equations become zero or the corresponding $e_i$. Retain the images of **all** remaining local axioms, even those on a removed vertex. Semantic satisfaction at that vertex need not yet be syntactic zero in $R_N$. Images of the original axioms and the $e_i$ involve at most a fixed number $a\ge1$ of underlying bits apiece. Enlarge $a$ if necessary to cover all permitted local constraints. In normalized form each such polynomial has at most $3^a$ basis terms. There are $O(n)$ named generators counting repetitions, since the arity and replacement bounds are fixed.

Each original monomial, even with large powers, goes to zero or **one** basis element. Its image only depends on the set of its formal variables with positive exponent. Therefore the number of distinct cubes occurring in the mapped proof is at most the number of distinct such sets across original lines. No restriction on reuse is needed.

## A small number of wide cubes gives a low-degree refutation

Let $h$ be an integer with $a\le h\le N$. Suppose a refutation in $R_N$ contains $Q$ distinct basis monomials of width greater than $h$, counted over all its lines. For any integer $d\ge0$,

$$
        Q(1-h/(2N))^d<1
        \quad\Longrightarrow\quad
        \text{there is a refutation of degree at most }h+d.                 \tag{1}
$$

Keep $N$ as a fixed upper bound when restricting to fewer bits. Induct on $(d,\text{number of remaining bits})$ in lexicographic order. For $Q=0$ use the given proof. Otherwise $d\ge1$. Among at most $2N$ literal choices some $u$ occurs in at least $Qh/(2N)$ of the wide cubes, by counting their literal occurrences. Write $\ell$ for its twin. The restriction $u=0,\ell=1$ kills every cube containing $u$. The surviving cubes only shrink or stay the same, so the restricted proof has at most $Q(1-h/(2N))$ distinct wide cubes. For the other restriction $u=1,\ell=0$ there are at most $Q$. Each restricted sequence is a proof from the restricted axioms, allowing zero and repetitions to be dropped. Induction gives proofs of degrees at most $h+d-1$ and $h+d$, respectively.

Lift the first proof with a factor $\ell$ on every line. For any original axiom $F$, the union-or-zero rule gives exactly

$$
                    \ell(F|_{\ell=1,u=0})=\ell F .
$$

Obtain this from $F$ by one multiplication, of degree at most $a+1$. Other axioms of the first proof are the complement equations on the remaining bits and lift in the same way. Each multiplication or linear inference of that proof lifts using its existing lines. The cost is at most one extra degree, including degree $a+1\le h+d$. The last lifted line is $\ell=0$. Subtract it from $u+\ell-1=0$ to derive $u-1=0$.

The other restricted proof can now run without an extra factor. Uniquely write each normalized original axiom as $F=G+uA+\ell B$, with $G,A,B$ independent of this bit and every term of $A,B$ of width at most $a-1$. Its restriction to $u=1$ is $G+A$. Starting from $F$, subtract $(u-1)A+\ell B$, derived term by term from the two just obtained lines, in degree at most $a$. This supplies every required restricted axiom. Replaying the other branch reaches one within degree $h+d$. For $d=0$ the hypothesis already forces $Q=0$. This completes (1), including the case when many original lines share the same monomials.

## Retained private witnesses after size reduction

We show that the minimum degree in this compressed signed-literal algebra is at least $\lambda_\omega m$ for some $\lambda_\omega>0$ at all sufficiently large stages. For each retained knot and each assignment to its at most eight incident core bits satisfying its transported parity, choose one simultaneous witness for its private constraints. Extend this choice arbitrarily on the other assignments. Every private coordinate becomes a Boolean-valued function on at most eight core bits, represented by its unique multilinear polynomial over the field. Send its twin to one minus that polynomial. Send each core literal to $x$ or $1-x$ in ordinary Boolean syntax. The identifications used by union and conflict now hold as identities **on the Boolean cube**.

Pull back any degree-$D$ proof in $R_N$ line by line, using the unique multilinear representative on the core bits. Its line degrees are at most $8D$. Linear operations are preserved. For multiplication by one signed literal, multiply the previous pulled-back line by the literal's representing polynomial, of degree at most eight. Obtain each monomial multiple by individual variable multiplications and then add with the specified coefficients. Intermediate ordinary degree is at most $8(D+1)$. Reduce repeated powers using the Boolean axioms, with no increase in that degree. Explicitly, replacing $x^k M$ by $x^{k-1}M$ uses $x^{k-2}M(x^2-x)$ for $k\ge2$. The result is the multilinear representative of the new line because the products agree pointwise. This argument works even when a multiplication had caused cancellations in $R_N$.

The images of the $e_i$ are zero. The images of discarded and path-interior axioms are zero as multilinear polynomials, by the simultaneous witness choices at those knots. Each retained axiom becomes a function $f$ of its own incident core bits that vanishes on every parity-allowed row. Its multilinear representative is exactly

$$
                  \sum_{z\ \mathrm{of\ wrong\ parity}} f(z) I_z ,
$$

where $I_z$ is the direct indicator of row $z$ on these same bits. Thus every pulled-back local axiom is available from the direct parity axioms in degree at most eight. The result is an ordinary reusable parity refutation of degree at most $8(D+1)$. The balanced-mark lower bound therefore forces $D\ge\lceil b/2\rceil/8-1$. The construction only interpolated private witnesses **after** restricting a putatively small proof. Interpolating them at the outset could have turned one product of many witnesses into exponentially many monomials.

For any integer lower bound $w=\Omega_\omega(m)$ on this minimum degree, decreased if needed so $w\le N$, take $h=\lfloor w/2\rfloor$ and $d=w-h-1$. For large $n$ these satisfy the local-degree threshold. Equation (1) gives

$$
               Q\ge(1-h/(2N))^{-d}
                   \ \ge\ \exp\!\big(hd/(2N)\big)
                   \ =\ \exp(\Omega_\omega(m)).
$$

This proves the claimed reusable lower bounds, including when powers and conflicts have already been reduced after each step.

## A single expanded identity

Let $1=\sum_j P_jF_j$ be a certificate, including the required Boolean and complement axioms in the list of $F_j$. Repeated summands with the same generator may be grouped. This cannot introduce a monomial not already present among their expanded multipliers or among their expanded products, respectively. A Boolean multilinear identity allowing power reductions, or the signed convention allowing conflict deletion, also maps to an identity in $R_N$. Complements still have explicit equations. Denote the early-substitution images by primes.

If $S$ distinct expanded monomials occur across the multipliers, each $P'_j$ has at most $S$ basis cubes. From $F'_j$ derive its product with each such cube by at most $N$ single literal multiplications. At each prefix of these multiplications the product has at most $3^a$ terms. Add the indicated scalars and sum all contributions to one. Partial sums introduce no new basis term. This gives at most $C_a n(S+1)(N+1)$ distinct cubes, including starting axioms. The size bound holds even for positive exponents given in binary, since the image of a monomial depends only on which formal variables occur in it.

There is also a bound if only the supports of the **expanded products** are charged. Suppose $S$ different original monomials occur across those products. Each $H_j=P'_jF'_j$ has at most $S$ basis cubes. Let $V$ be the at most $a$ underlying local bits of $F'_j$. Split cube expansions uniquely by their exterior part $b$ on the bits outside $V$. Writing $P'_j=\sum_b b P_{j,b}$ and $H_j=\sum_b b H_{j,b}$ gives

$$
                       H_{j,b}=P_{j,b}F'_j .
$$

Only the local bits participate in this last multiplication. For each of the at most $S$ nonzero exterior groups of $H_j$, the polynomial $P_{j,b}$ has at most $3^a$ possible local terms regardless of the size of the original multiplier. Derive $H_{j,b}$ by local multiplications and sums from $F'_j$. Then multiply by the exterior cube $b$, one literal at a time. Intermediate local supports have at most $3^a$ elements, including after the prefix of $b$ is attached. An identically zero exterior group requires no lines. Summing these derivations over the $O(n)$ generators again gives at most $C'_a n(S+1)(N+1)$ distinct cubes. There is no charge for the support of the final sum across different generators, which is just the monomial one.

In either accounting the polynomial factor cannot absorb $\exp(\Omega_\omega(m))$, since $N=O(m)$ and $n$ is polynomial in $m$ under both weightings. This proves the static claims. They apply also after erasing positive exponents of the charged formal variables. Opposite PCR literals continue to have separate identities. These lower bounds concern expanded terms in the stated variables. They give no standalone lower bound on the number of polynomial lines, on the time to find one failed local row, or on the term count after a change to the coordinates $1-2x$.
