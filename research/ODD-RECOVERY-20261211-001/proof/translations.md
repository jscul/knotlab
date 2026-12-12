# A common addition after the ordering is forgotten

**Claim.** On the finite sets of compatible words in the [three archived examples](../../ODD-FAMILY-20261112-001/odd_family.md), identify a word and its complement. Forget the column order and word order. Retain one yes-or-no comparison for every two different alternatives. At periods $p=61,73,193$ take the smaller disagreement count to be at most $11,18,19$, respectively. The comparison determines the cyclic group of simultaneous translations on the alternatives. The numbers are the first successful thresholds. At 73 the comparison also canonically aligns all five classes. [Tests and exact ranges](../symmetry/check.md)

Here “determines” means the designated group of permutations survives every renaming preserving the supplied comparison, and can be specified from that comparison alone. We give a finite construction. We need not reconstruct the original names. Nothing in the claim derives cyclic growth without a cyclic starting law.

## The general calculation

Assume the following properties of a symmetric comparison on a finite set.

* A subset $C$ of odd prime size $p$ is invariant under every symmetry of the comparison. Every symmetry fixing all of $C$ pointwise is the identity.
* There is a simultaneous shift of order $p$ preserving the comparison and cycling all of $C$. Inside $C$ the comparison holds on some, but not all, distinct pairs.

Then there is exactly one subgroup of symmetries of order $p$. It can be recovered as the identity together with all symmetries fixing **no** member of $C$.

Here is a direct argument for this case of [Burnside's prime-degree theorem in the literature](https://arxiv.org/abs/math/0310200). Use the supplied shift and an arbitrary member to label $C$ temporarily by $\mathbb F_p$. The comparison within $C$ is given by a nonempty proper set $S$ of nonzero differences. Its matrix is a sum of commuting shift matrices $T_s$ over $s\in S$. For a prime $q<p$, raising that matrix to the $q$th power and reducing entries modulo $q$ gives the matrix for $qS$. The mixed terms vanish by the binomial theorem, and the $qs$ are distinct modulo $p$. Iterating along the prime factors of each integer in $1,\ldots,p-1$ obtains the comparisons defined by **every** $aS$, all preserved by any initial symmetry.

Let $K$ be the multiplicative subgroup preserving $S$ and $k=|K|$. Two nonzero differences $u,v$ have the same membership in all $aS$ precisely when $u/S=v/S$, or $v/u\in K$. If $f$ is a permutation of $C$ preserving the comparison, every slope $(f(x)-f(y))/(x-y)$ for distinct $x,y$ belongs to $K$. Its $k$th power is one by multiplying the elements of $K$ before and after the permutation given by this slope. Therefore
$$
(f(x)-f(y))^k=(x-y)^k
$$
even on the diagonal. Since $K$ is proper its size is at most $(p-1)/2$.

Viewed as a matrix in $x,y$, the left side has column span exactly the span of $1,f,\ldots,f^k$. All binomial coefficients are nonzero modulo $p$, and the evaluations on $k+1$ different values of $f(y)$ give independent coefficient vectors, since a degree-at-most-$k$ polynomial with those roots vanishes. The same argument on the right gives the span of $1,x,\ldots,x^k$. In particular $f$ agrees with a polynomial of degree $d\le k$. If $d\ge2$, put $j=\lfloor k/d\rfloor+1\le k$. Then $k<jd\le 2k<p$. The polynomial $f^j$ cannot agree at all $p$ points with one of degree at most $k$, contrary to the span equality. Thus $f$ has degree one.

Every symmetry consequently acts on $C$ as $x\mapsto ax+b$, with no more than one extension to the entire roster by the pointwise hypothesis. When $a\ne1$ there is a fixed member in $C$. The other maps are the supplied translations, each with its unique extension. Any nonidentity permutation of prime order $p$ on $p$ members is a full cycle. This proves uniqueness and the stated reconstruction. One could simply enumerate the symmetries to apply it. The [finite certificate](../symmetry/check.md#independent-finite-symmetry-certificate) gives a cheaper check at the first thresholds.

## Applying the calculation

For 61 and 193 take all alternatives for $C$. At 73 the original 365 alternatives come with **no** class labels. At threshold 18 exactly 73 have twenty neighbors and the rest have twelve. Take the former for $C$. Within it the degree is twelve. If a symmetry fixes each member of $C$, every other alternative keeps its vector of counts of common neighbors with the individually fixed members. Those 292 vectors are all distinct. The simpler vectors of yes-or-no comparisons with $C$ alone coincide in pairs, so merely retaining those links would not prove this. The supplied simultaneous cyclic shift preserves the comparison and is transitive on $C$. Thus the hypotheses hold. In each case at this first threshold the prime can itself be recovered from the greatest common divisor of the sizes of the invariant classes in the [finite recognition procedure](../symmetry/results.json).

The same proof works at each threshold where the certificate gives an invariant class, a nonconstant comparison there, and unique labels after fixing it pointwise and repeatedly counting neighbors of each kind. Each refinement is preserved by every symmetry fixing that class pointwise. For the full disagreement counts each of these threshold comparisons is available. At each failed threshold the [explicit counter-symmetry](../symmetry/check.md) preserves the observed comparisons but carries the group to a different group. A construction invariant under renaming could not prefer one of those groups.

## What is recovered

Let $T$ be this group, with composition as addition. Each of its classes has size $p$. For members $u,v$ of a common class and any other member $z$, apply to $z$ the unique $g\in T$ taking $u$ to $v$. This is the intrinsic operation corresponding to $z+v-u$. It works even if $z$ belongs to another class. It selects neither a zero member nor a preferred generator. At each first threshold, the independently verified permutations include the four choices of multiplier generated by a square root of minus one. Translations move every proposed origin. Reversal exchanges any proposed nonzero generator and its inverse.

At 73 and threshold 18 every outside alternative has exactly two compared neighbors $u,v$ in $C$. Its corresponding member of $C$ is $g^{37}(u)$ for the $g$ just defined. Exchanging the two neighbors gives the same answer because $2\cdot37=1$ modulo 73. This construction respects every comparison symmetry. On each outside class it commutes with the transitive action of $T$, hence is a bijection to $C$. This matches the five classes without choosing a first member or ordering the outside classes. This rule gives one definite matching. Symmetry alone would permit 73. Indeed the group of order 292 acts transitively on the 292 outside alternatives, since the multiplier 27 cycles their four classes and translations reach all members of each. A symmetry fixing one outside alternative is therefore the identity. Sending that alternative to any of the 73 core alternatives extends uniquely by symmetry, giving a bijection from each outside class to the core. We do not infer this particular midpoint choice for every other threshold.

There is also a distinguished opposite for each outside class. Every symmetry taking each translation to its 27th power induces the same cycle on the four classes, since two such symmetries differ by a translation. Its square pairs opposite classes. This gives no first outside class or linear ordering of all four.

One can also state a familiar algebraic consequence without choosing a unit **translation**. The maps $T\to T$ preserving addition can themselves be added pointwise and composed. Each is exactly $g\mapsto g^a$ for a unique residue $a$ modulo $p$, as is seen by evaluating at any generator. These operations give addition and multiplication of residues with the identity map as unit. This last step is ordinary arithmetic applied to the recovered finite group. It is not a new physical growth operation.

The evidence concerns finite alternatives and a chosen observation. Distinct periodic solutions on an infinite history differ at infinitely many positions. Neither a finite-change source at one such solution nor an endless order of the integers follows from the comparison.
