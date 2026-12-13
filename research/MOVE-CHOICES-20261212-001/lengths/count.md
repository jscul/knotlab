# Reading two lengths on one separated sender

**Standard statement.** Double slots 3,4 and 5,6 of a sending six $D$ to make $X,Y$. On the newest six descending from $X$ take $d$ successive doubles in slots 3,4, and on the newest six descending from $Y$ take $e$, with $d,e\ge0$. Suppose the report makes $D$ a separate mixed-even six in the old missing table. After any $h\ge0$ complete turns of its descendants, their width is $(14+4(d+e))3^h$. At fixed $h$ and $d+e$, the number of distinct missing words on this part is **strictly increasing in $|d-e|$**. Its width and count therefore recover the unordered pair $\{d,e\}$ at known $h$. The part stays whole throughout every partial internal turn.

**Nearest known result.** The [one-length sender](../../COMBINE-CHOICES-20261212-001/direct/delivery.md#exact-missing-words-after-internal-doubles) uses one succession of doubles, and its width already determines that length. Here the first two doubles retain two separate successors of $D$. Their interaction distinguishes different divisions of exactly the same total length, even after all old names have been spent. The count on a current part $P$ is $|\pi_P H|$, the size of the projection of the **missing** table $H$. Independence of this part from its exterior makes that the local count. Both the parts and these counts are functions of the full present relation up to a single renaming. Its complement gives $H$, its two-letter flips give the permission components, and projection commutes with every permutation of names. [Physical birth and separation rules](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

## The local word count

Write $c_1,c_2$ for the surviving slots 1,2 of $D$. Let $x,y$ be the original effective parities of $X,Y$, measured through their subsequent doubles. The old constraint is exactly

$$
 c_1+c_2=x+y\pmod2,\qquad (x,y)\ne(1,1). \tag{1}
$$

Indeed, the two old pairs of $D$ have parities $1+x,1+y$. If either new parity is zero, its old pair is opposite and guarantees mixing in both orientations. If both are one, (1)'s parity equation makes $c_1,c_2$ equal. An orientation can make all six old bits equal, which fails. Before any turn, each surviving case has two fillings of $c_1,c_2$. The two arms have $6+4d$ and $6+4e$ names. Each complete turn pairs every available name internally and so triples the width.

Let $w_\ell$ have entries for original parity zero and one of an arm of length $\ell$. In every formula below $w_\ell=L^\ell v$. At $h=0$ use

$$
 L=\begin{pmatrix}8&6\\8&8\end{pmatrix},\qquad
 v=\binom{30}{32},\qquad
 B=2\begin{pmatrix}1&1\\1&0\end{pmatrix}. \tag{2}
$$

Here $v$ counts mixed terminal sixes. At a double with earlier parity $q$ and later parity $q'$, the four old survivors have parity $q+1+q'$ and must be mixed if $q'=1$. This gives $L$. Equation (1) gives $B$. The desired local count is

$$                         w_d^{\mathsf T} B w_e .                 \tag{3}$$

For $h\ge1$, let $E,O$ count the current fillings of an even or odd mixed six after $h-1$ full turns. Start at $(30,32)$ and for each such turn replace $(E,O)$ by $(3E^2O,E^3+3EO^2)$. A mixed six after three doubles has effective parity one plus its three child parities and forbids all three odd. [Complete replacement identity](../replacement/proof.md#complete-successive-generations)

Now use (3) with

$$
 L=\begin{pmatrix}2EO&E^2\\ E^2+O^2&2EO\end{pmatrix},\qquad
 v=\binom{3E^2O}{E^3+3EO^2},\qquad
 B=\begin{pmatrix}O&E\\E&0\end{pmatrix}. \tag{4}
$$

In the first turn, each four is represented by two children. Its old parity equals the number of even children modulo two. Guaranteed mixing requires at least one even. For $(q,q')=(0,1)$ both children must be even. At $(1,0)$ both can be even or both odd. At equal parities exactly one is even. The terminal gives the same three-child count as above. Doubling $c_1,c_2$ gives its child parity $1+x+y$, explaining $B$. All effective parities here are fixed by the final word. The products count distinct visible words even when many earlier orientations give the same one.

## Strictness

In both cases write $L=\left(\begin{smallmatrix}a&b\\c&a\end{smallmatrix}\right)$, $s=\sqrt{c/b}$ and $\lambda_\pm=a\pm\sqrt{bc}$. Its eigenvectors are $u_\pm=(1,\pm s)^{\mathsf T}$. Write $v=k_+u_++k_-u_-$, so $k_\pm=(v_0\pm v_1/s)/2$. All four quantities $\lambda_+,\lambda_-,k_+,k_-$ are positive. In (2) this follows from $8>\sqrt{48}$ and $32/30<\sqrt{8/6}$. In (4) put $z=O/E$. Its initial value is $16/15$ and each iteration sends it to $z+1/(3z)$. Hence $3z^2>1$ throughout. This gives both $2z>\sqrt{1+z^2}$ and

$$ \frac{v_1}{v_0}=z+\frac1{3z}<\sqrt{1+z^2}=s .$$

The symmetric $B$ has negative determinant. The sign needed here is instead $u_+^{\mathsf T}Bu_-=B_{00}>0$, since its off-diagonal terms cancel and $B_{11}=0$. In (3) the two unmixed eigenvalue terms depend only on $n=d+e$. The other contribution is

$$ k_+ k_- B_{00}
       \big(\lambda_+^d\lambda_-^e+\lambda_-^d\lambda_+^e\big). $$

For $e\ge d\ge1$ changing $(d,e)$ to $(d-1,e+1)$ increases the expression in parentheses by

$$
(\lambda_+-\lambda_-)(\lambda_+\lambda_-)^{d-1}
  \big(\lambda_+^{\,e-d+1}-\lambda_-^{\,e-d+1}\big)>0 .
$$

This proves strictness on all available divisions, including the last one with a zero arm. At $h=0$ the first two different divisions, $(1,1)$ and $(0,2)$, have the same 22 names and respectively 1,230,336 and 1,243,008 missing words.

## The part never splits during internal replacement

At age zero any name of the $X$ arm can flip with $c_1$. Hold $y=0$ and keep the four-place remainders and the terminal six of $X$ mixed through the flip, using their unmarked places. The flip changes $x$ and $c_1$ together, preserving (1). The same argument works on $Y$. The two central names themselves may flip together. Thus these names all belong to one permission component. The fixed total of the whole list excludes an outside flip. [Complete physical permission components](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

After the first whole turn, use any central-child name instead of $c_1$. In each paired four or six on the marked arm keep an unmarked child even. That is possible even in the old group containing the mark, since every such group has at least two children. All its old mixing requirements are met and the marked child's parity can change. The other arm can attain effective parity zero while keeping an even child in each of its groups, by using a different terminal child to fit its parity. The central child is mixed in both orientations and changes parity according to $1+x+y$. This connects every new arm name to a central one. The central six is itself connected.

At all subsequent endpoints the local group conditions are mixing on each six and conditions on their parities. To lift a meeting between different parent sixes, take the designated child in each and keep its siblings at parities zero and one. The child now transmits its parent's parity in both orientations at the same sibling settings. For marks in two children of one parent, choose their parities opposite and fit the fixed parent parity with the third. Two marks in the same child can exchange opposite letters at fixed parity. This proves connectivity at each completed turn. A split part cannot rejoin and each piece always has surviving descendants, since a legal internal birth consumes two names and makes six. Therefore there was no intermediate split. The same argument covers any finite dependency-respecting partial order of these internal births that can be extended to a complete turn of sufficient depth. Formula (3) counts the full turns.

## Use at a raw choice

If these doubles are prepared on an ordinary $B$ sending six before the raw choice, its own old receiver still tests whether its remainder is mixed or the effective parity of $D$ is zero. Both root parities occur before selection: one can keep $x=y=0$ and choose $c_1+c_2$ freely. Thus the raw choice keeps its two opposed alternatives on the original input triple. Shortening the chosen old receiver to a singleton forces the corresponding $D$ even and immediately gives exactly the separate part counted above. On the sender that actually delivers, the two outside uses of $D_1,D_2$ require both old bit orientations independently. They leave exactly $x=0$ or $y=0$ on the arms, besides their intrinsic guards and the continuing total. An even arm makes the old $D$ mixed throughout. If both arms were odd, the two old sending bits and the two old pairs could all have the same value in a backward orientation. With one arm even, a marked bit of the other can therefore still meet an ordinary outside name. The two immediate deliveries do not require either new tip. If an outside use is subsequently made from one of those tips, it can force the *other* arm even. That extra use changes what parts are recorded. [Raw receivers and deliveries](../../COMBINE-CHOICES-20261212-001/parity/recipe.md#one-round-33-births)

For the [specified length assignment](question.md), let $m=\lceil\sqrt i\rceil$, $k=i-(m-1)^2-1$, and $s=d+e=12m+12$. The disabled sender is on side $v=1-x_i$. Its initial width $14+4s=62+48m$ is prime to three, so the exponent of three in its completely turned width gives $h$, and the remaining factor gives $m$. We have $0\le k\le2m-2$, so $d=2k+1+v\le4m-2<s/2$. The shorter length recovered by (3) is therefore $d$. Its parity gives $v=(d-1)\bmod2$, and $i=(m-1)^2+1+\lfloor(d-1)/2\rfloor$. Thus the width and count of this part at any complete age recover its input position and the raw bit with both lengths of order $O(\sqrt i)$. Raw senders in the prescribed computation retire after their two immediate deliveries, so no use from a tip of the flexible sender intervenes.

The general count is symmetric under exchanging $d,e$. It does not locate individual terminal names or prescribe which pair must be chosen. Distinguishing these parts from *other* families or reading a partially turned roster requires the additional checks in the question.
