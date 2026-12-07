# Paying twice for a closing still gives at least exponential step balls

Start with one written ternary knot. Each singly held pair has one slot for a fresh write. Each permitted closing across two singly held pairs has two slots for its one written triple. The center must hold an odd number of knots at least three. The outer pair must be new and its endpoints must have only the center as a common co-knotted name. Write $B_r(o)$ for the names reachable from $o$ by at most $r$ successive co-knotted pairs in the union of all writes. [Registered local rule and payment weighting](../ROUGH-JOINS-AND-CLOSINGS-20261206-001/instrument.md)

**Theorem.** With probability one under these choices, every distinction $o$ in the union satisfies

$$
 \liminf_{r\to\infty}\frac{\log |B_r(o)|}{r}\ \geq\ \frac{1}{13\mathrm e}.
$$

In particular a fourth-power upper bound fails. The coefficient is a proved lower bound. The proof gives neither the exact rate nor a matching upper bound.

## The singly held pairs and the available slots

The set of permitted writes is the same as in the one-slot study. At every stage the singly held pairs form one simple cycle, the selvage. Fresh growth replaces $uv$ by $up,pv$ with $p$ new. A closing at $x$ replaces $ax,xb$ by $ab$, which was absent. Every three pairwise co-knotted names already form a written knot. A fresh $p$ has only $u,v$ as neighbors, and a closing creates the pair $ab$ with only $x$ as an old common neighbor. This establishes the assertion inductively and rules out any final write on three already present pairs. Thus the cycle and the fresh menu persist. The written states and their finite local incidence properties are independent of their assigned probabilities. [Finite-state proof](../ROUGH-WEAVE-20261206-001/referee/retirement.md)

Write $N$ for the number of names on this cycle, equally the number of singly held pairs. Write $C$ for the number of distinct currently offered closing centers. A center offers at most one triple, and the absent outer pair determines its center uniquely. The number of slots is $T=N+2C$. For a quantity $f$, let $Lf$ be the sum of its changes over these slots. Its conditional expected change on the next write is $Lf/T$.

## Why a count at each name needs a count of pairs

For a name on the selvage let $q$ be the number of written knots it holds. Call the set of names with odd $q\geq3$ $O$, and write $Q$ for the remaining names on the selvage. Write $J=|O|$ in the finite-stage formulas. The $C$ offered centers all belong to $O$. For a name $x$, let $k(x)$ count the offered centers among its two partners on the selvage. Give each name a number according to its current count,

| Incident knots $q$ | 1 | Even | Odd and at least 3 |
| --- | ---: | ---: | ---: |
| $g(q)$ | 6 | 5 | 4 |

Let $W$ be the sum of these numbers on the selvage. A fresh write creates a name of weight $6$. Every endpoint whose $q$ increases by one gains one unit if it was in $O$ and loses one unit if it was in $Q$. The endpoint is reached by its two fresh writes and by the two slots of each closing centered at a partner. A closing at the name itself removes its weight $4$.

To sum $LW$, distribute the $6N$ contributed by fresh names as six units per current name. Its remaining contributions are the two fresh endpoint changes, the $2k(x)$ changes from neighboring centers, and the removal of a closing center in its two slots. The resulting contribution per name is

| Current name | Contribution to $LW$ |
| --- | ---: |
| $x\in Q$ | $4-2k(x)$ |
| $x\in O$ and its closing is offered | $2k(x)$ |
| $x\in O$ and its closing is refused | $8+2k(x)$ |

Every entry is nonnegative. The sum may be zero, including at the reached state $ABC,ABD,BCE,ACF$. There all three seed names offer a closing, and they alternate on the selvage with three one-knot names.

Let $D$ count singly held pairs whose endpoints both belong to $Q$. The contribution $4-2k(x)$ at a member of $Q$ counts two units for each partner that offers no closing. Each of the $D$ pairs therefore supplies four units to $LW$. The other contributions are nonnegative. Hence

$$
 LW\ \geq\ 4D .
$$

On a fresh write, the new name belongs to $Q$ and each previous endpoint in $O$ changes to $Q$. Each such endpoint thus forms a **new** pair counted by $D$ with the new name. Summing these new pairs over all fresh offers contributes at least $2J$, as each member of $O$ belongs to two fresh pairs. A previously counted pair can be lost only at a fresh write on itself or on either of the two pairs next to it. This subtracts at most $3D$ in the sum. In an old write neither endpoint of a previously counted pair can be its center, since each belongs to $Q$. The pair can be lost only at a closing centered at the other cycle partner of one of its two endpoints. There are at most two such centers and each has two slots. This subtracts at most $4D$ more. Any other newly counted pairs can only increase the sum. Thus

$$
 LD\ \geq\ 2J-7D .
$$

This is the part a count of individual names misses. On a perfectly alternating cycle the contribution from $W$ can vanish. The fresh moves there create consecutive $Q$ names.

## Positive drift per write

Take $Z=W+D/2$. The two estimates give

$$
 LZ\ \geq\ J+D/2 .
$$

Of the $N$ pairs on the cycle, the $N-D$ pairs outside the count $D$ each touch at least one member of $O$. There are at most $2J$ such pairs. Also $C\leq J$, so $T=N+2C\leq4J+D$. This gives the uniform, conditional bound

$$
 \mathbb E[Z_{n+1}-Z_n\mid\mathcal F_n]
       = LZ/T\ \geq\ 1/4 .
$$

Counting pairs whose two ends lie in $O$ strengthens this to $1/2$. Let $X$ count such pairs, and let $E$ count pairs with one end in $Q$ and one in $O$. An $O$–$O$ pair with two offered centers contributes four units to $LW$, two from each endpoint's $2k(x)$. Every remaining $O$–$O$ pair touches a blocked odd name. Each blocked name touches at most two such pairs, and its contribution to $LW$ is at least eight. These contributions and the four units already counted for each $Q$–$Q$ pair come from disjoint terms. Thus $LW\geq4(D+X)$.

For each of the $E$ mixed pairs, choose the other fresh pair at its $O$ endpoint. On that write the $O$ endpoint changes to $Q$, and the $Q$ endpoint is untouched. The original mixed pair survives and now contributes to $D$. These gains come from previously existing pairs and are additional to the $2J$ new pairs involving fresh names. Consequently $LD\geq2J+E-7D=2N-9D$, since $2J=2X+E$ and $N=X+E+D$. Combining the two bounds gives

$$
 LZ\ \geq\ N-D/2+4X,\qquad
 T=N+2C\ \leq\ N+2J=2N-D+X .
$$

In particular $LZ/T\geq1/2$. On a length-six cyclic word alternating offered odd names and even names, $LW=0$ and each fresh write creates two $Q$–$Q$ pairs. No closing creates one. This attains $1/2$ for this one-step inequality on the abstract words. No reachability or sharp ball exponent is asserted for that example.

Here $n$ counts writes after the seed. There are at most $N$ pairs contributing to $D$, and every weight contributing to $W$ is at most six. Thus $Z\leq13N/2$. On a single write $W$ gains at most eight or loses at most six. For $D$ at most four old pairs or four resulting pairs can be involved, by examining the changed portion of the selvage and one pair on either side. In particular the increments are bounded.

Subtract their conditional means from the successive increments of $Z$. The sum $M_n$ has second moment $O(n)$ because its bounded increments are orthogonal in mean square. Chebyshev's inequality makes $\Pr(|M_{j^2}|>\epsilon j^2)$ summable in $j$ for each fixed $\epsilon>0$. Taking positive rational $\epsilon$ and using the bounded increments between successive squares proves $M_n/n\to 0$ almost surely. Therefore

$$
 \liminf_n Z_n/n\ \geq\ 1/2,\qquad
 \liminf_n N_n/n\ \geq\ 1/13
 \quad\text{almost surely}.
$$

## Co-knotted steps from the seed

Give each seed name route length zero. On a fresh write at $uv$, assign the new $p$ route length $h(p)=1+\min(h(u),h(v))$. Following the minimizing endpoint gives a route to a seed name which every subsequent write preserves. Closings add no names. Use $S_n=\sum_v \exp(h(v))$ over all names then present. Summed over the fresh slots, the increase is at most

$$
 \sum_{uv\text{ singly held}}\frac{\mathrm e}{2}
       \big(\exp(h(u))+\exp(h(v))\big)\ \leq\ \mathrm e S_n.
$$

Each name on the selvage occurs twice in that sum. An old closing contributes zero per slot. It follows that $S_n/P_n$ is a nonnegative supermartingale for $P_n=\prod_{j<n}(1+\mathrm e/T_j)$. To see that its supremum is finite almost surely, stop at its first value at least $K$ or at deterministic write $m$. The conditional mean inequalities bound the chance of exceeding $K$ by write $m$ by $S_0/K$. Send $m$ and then $K$ to infinity.

For any $c<1/13$ with $c>0$, almost surely $T_j\geq N_j\geq cj$ eventually. Hence $\log P_n\leq O_c(1)+(\mathrm e/c)\log n$. Since $\max h\leq\log S_n$, letting $c\uparrow1/13$ bounds the route length to every name present by write $n$ by $(13\mathrm e+o(1))\log n$. There are $3+(n+N_n-3)/2\geq n/2$ names at that stage because each fresh write adds one name and one singly held pair while each closing removes one singly held pair. For each $\eta>0$, take $n=\lfloor\exp(r/(13\mathrm e+\eta))\rfloor$ at every sufficiently large integer $r$. These $n/2$ or more names all lie in the radius-$r$ ball of the seed set. Sending $\eta$ to zero gives the theorem. Any fixed name lies a finite number of steps from all three seed names, which only changes the radius by an additive constant. Using only the first bound $LZ/T\geq1/4$ gives $\liminf N_n/n\geq1/26$ and a ball growth bound of $1/(26\mathrm e)$. [Earlier discrete route calculation](../ROUGH-WEAVE-20261206-001P/step_balls.md)

## Endless growth and one end under this weighting

The finite-stage argument gives endless growth in every permitted order. For the almost-sure local finiteness conclusion, one can repeat the earlier finite sequence that closes any specified $x$. If $q(x)$ is even, require one fresh write incident to it. Then require a fresh $p$ on one of its two current singly held pairs and a fresh $s$ on the other, followed by the old closing $pxs$. The two new names have only $x$ as a common neighbor. At the last write the count at $x$ is odd and at least three.

For each required write, protect $x$ and whichever of $p,s$ have been installed, at most three names. Until one is touched the designated write stays available. At most eight slots touch each protected name, two fresh and up to six for old closings at the name or its two partners. At least one slot is designated. Hence at each step its probability is at least $1/24$ times the probability of any protected touch. A touch occurs almost surely, since at write $n$ its conditional probability before it occurs is at least $1/T_n\geq1/(3(n+3))$. Summing over the first such touch gives conditional probability at least $1/24$ for the designated write to win. Retrying after an undesired touch gives probability at most $(1-24^{-4})^j$ of failing in $j$ trials. Thus every name eventually closes almost surely, by applying the argument at each successive birth. Its incident knots then form one finite cycle and it is never used again. All finite-radius balls are consequently finite. After every member of a finite deletion set has closed, the current selvage misses that set, and all subsequent new names attach within the connected continuation of this selvage. Only finitely many names can lie outside that component. This yields one end. [Details of the protected writes and link induction](../ROUGH-WEAVE-20261206-001/referee/retirement.md)

## Controls and finite checks

On $ABC,ABD,BCE,ACF$ the six fresh triples get six slots. The three old triples also get six slots. Let $U_1$ count names incident to a single knot and $H=\sum(3-q)_+$ on the selvage. Every action of a given kind has the change shown below. The last column is the arithmetic mean of the two preceding columns for this roster. [Original four-knot example](../ROUGH-WEAVE-20261206-001P/step_ball_checks.json)

| Quantity | Each fresh write | Each old closing | Conditional mean under two closing slots |
| --- | ---: | ---: | ---: |
| Earlier $N+U_1/4$ | $1$ | $-3/2$ | $-1/4$ |
| Earlier $N+H/4$ | $5/4$ | $-3/2$ | $-1/8$ |
| $W$ | $6$ | $-6$ | $0$ |
| $D$ | $3$ | $1$ | $2$ |
| $Z=W+D/2$ | $15/2$ | $-11/2$ | $1$ |

The checker recounted both inequalities on all 1,649 reachable unlabelled rosters with one through ten written knots and all their 27,283 paid slots. The smallest mean change of $Z$ on these rosters was $11/18$. A second enumeration retained all physical birth orders through six written knots, giving 4,648 histories and 49,239 slots. An abstract check used all 87,148 ordered cyclic type words of lengths three through eight, marking arbitrary subsets of eligible odd names as offered from length five onward. Recounting their 1,003,413 paid slots gave a minimum mean change of $1/2$. These calculations verify the local identities and the finite cases. The all-radius result follows from the symbolic argument. [Checker](check_double_closing.py) · [Counts and matched control](drift_checks.json)

**Control on the quantifier.** The history $\{i,i+1,i+2\}$ for all successive $i\geq0$ remains legal, and its radius-$r$ ball at $0$ has $2r+1$ names. Every finite initial segment has positive probability. The probability of following the whole specified infinite sequence is zero, since every prescribed fresh write has conditional probability at most $1/3$. This history supplies no positive-mass exception to the theorem.
