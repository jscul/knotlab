# Exact bounds for a common subtree height

**Standard statement.** Start with a specified vector over $D=\mathbb N\cup\{\infty\}$, with $0\in\mathbb N$. A fixed map may change the number of coordinates. Each of its output coordinates is the minimum of a finite list of forms

$$
 c+\sum_j a_j x_j,\qquad c,a_j\in\mathbb N.
$$

The empty minimum is $\infty$. A zero coefficient ignores its coordinate even when that coordinate is infinite, and positive multiples of $\infty$ are infinite. An identically infinite form may be discarded. Along a given finite sequence of maps, some square maps may be iterated an arbitrary nonnegative integer number of times. Each variable iteration count is independent of the other counts and is shared by **all** coordinates in that phase. A coordinate can be used more than once in a form. The algorithm below computes the exact supremum of a specified final coordinate. It reports separately every class of lengths on which the coordinate is absent, bounded with a computed finite maximum, or finite and unbounded. [Frozen question](../instrument.md)

**Nearest prior result.** The [earlier addressed study](../../DECIDE-SMALL-20261117-001/line_summary.md#what-is-open) distinguished checking one proposed size bound from deciding whether any bound exists. Here the input is the finite recurrence obtained from the marked orbit types. The proof handles its common height directly. It requires neither a restriction to one marked line of descent nor a limitedness theorem from outside this study.

For the requested fixed $k$, put $r=N-k-s\ge0$ and $t=s-1\ge0$. The two variable lengths are independent. In bottom-up order the interface has a bottom vector, ordinary iterations below the far level, the far marking map, $t$ ordinary iterations, the near marking map and the fixed transitions to the top and output. An exceptional far mark at the bottom ($r=0$) uses its own supplied leaf calculation. On $r\ge1$ one can use $r-1$ intervening ordinary levels if the bottom transition is counted separately. An equivalent convention uses a vector carrying the bottom type and an $r$-fold map. Finite alternatives of this kind are processed separately. This argument concerns the cost recurrence. Identifying its entries with minimum bond sizes, including the erasure tests, is the task of the finite-type construction.

## What survives finite precision

Use the usual order on $D$, including $n<\infty$ for every integer $n$. Write $\tau_b(x)=\min(x,b)$ coordinatewise for a finite nonnegative integer $b$. Every specified map $T$ is monotone, and

$$
 \tau_b(T(x))=\tau_b(T(\tau_b(x))).
$$

In a summand that uses a clipped input with positive coefficient, its contribution already reaches $b$. Every other summand is unaffected up to $b$. Taking the minimum preserves the identity, including an empty minimum. The same identity therefore holds for every finite composition, uniformly in its number of iterations. In particular $T$ preserves suprema of increasing sequences. If $x^{(j)}$ increases to $u$, its clipped vectors equal $\tau_b(u)$ from some common index onward because there are finitely many coordinates. Apply the clipping identity at each $b$ to get $T(u)=\sup_j T(x^{(j)})$.

Define the finite support of a vector to be the set of coordinates with value **strictly below** $\infty$. For a subset $S$ of input coordinates let $\sigma_T(S)$ consist of the outputs having a form all of whose positive-coefficient inputs lie in $S$. This computes the finite support of $T(x)$ from the finite support of $x$. It will also track the support of the actual finite-height calculations when a coordinate of their numeric supremum has become infinite.

Composition is effective in the same form. Substitute finite minima into an affine form and distribute the positive integer copies of each minimum over the sum. The resulting finite list has the same minimum since the input arguments are fixed. A term using an empty minimum with positive coefficient vanishes from the list. Thus a power $F^p$ can be written explicitly when needed.

## Computing the limit of one increasing orbit

Suppose $z\in D^d$ and $G$ is a fixed map with $z\le G(z)$. Let $L=\sup_{j\ge0}G^j(z)$ coordinatewise. The clipping argument gives $G(L)=L$. Moreover $L$ is the least vector $y$ satisfying $z\le y$ and $G(y)\le y$. Every such upper bound contains the whole orbit by induction, and $L$ itself satisfies these conditions.

There is a computable bound on *every finite coordinate* of this least upper bound. Let $Z$ be the largest finite entry of $z$, $C$ the largest constant of any form of $G$, and $A$ the largest sum of coefficients in a form, using zero for each empty maximum. Define

$$
 H_0=\max(Z,C),\qquad H_{j+1}=\max(H_j,C+A H_j).
$$

Then $L_i<\infty$ implies $L_i\le H_d$. To prove this, write $V$ for the indices of the finite entries of $L$. At each $i\in V$ select a form attaining the finite minimum $G_i(L)$. Its positive-coefficient dependencies all lie in $V$. For these selected forms draw a dependency from $i$ to each $j$ it uses. In a vector satisfying the selected inequalities $y_i\ge c_i+\sum_j a_{ij}y_j$, a dependency forces $y_i\ge y_j$. The vector $L$ satisfies them on $V$.

Group together coordinates mutually reachable by dependencies. Distinct groups can be processed with all their outside dependencies first, since a cycle of groups would make them one group. We construct smaller values $y_i\le L_i$ that still dominate $z_i$ and satisfy the selected inequalities. In a singleton group with no dependence on itself, set $y_i=\max(z_i,c_i+\sum_j a_{ij}y_j)$ using the values already constructed. This uses at most one new application of $h\mapsto\max(h,C+A h)$.

In a group containing a cycle, all its entries of $L$ have a common value $v$, and each row has at least one dependency inside the group. When $v>0$, the inequality for each row forces its total internal coefficient to be one, its constant to be zero and all outside contributions to be zero. Any extra positive contribution would require $v>v$. When $v=0$ every contribution was already zero. Consequently all rows in the group may be set to the largest $z_i$ there. This is at most $v$. In the positive case the one internal contribution equals the new common value, and all outside contributions remain zero. In the zero case everything remains zero. This group needs no increase beyond $Z$.

Set $y_i=\infty$ outside $V$. On $V$ the selected inequalities imply $G_i(y)\le y_i$, and outside $V$ that inequality is automatic. Thus $y$ is an upper bound of the specified kind. Minimality gives $L\le y$, so all its finite coordinates equal the values just constructed. There are at most $d$ groups. This proves the asserted bound, including when some rows have no forms.

Now put $b=H_d+1$. Start at $\tau_b(z)$ and iterate $u\mapsto\tau_b(G(u))$ until equality. This increasing sequence in $\{0,\ldots,b\}^d$ has at most $db$ strict changes. By the clipping identity its final value is $\tau_b(L)$. An entry equal to $b$ means $L_i=\infty$, and every smaller entry is its exact value. The argument bounds mathematical termination, without a claim of a useful numerical running time. As an alternative, enumerate vectors in $\{0,\ldots,H_d,\infty\}^d$ satisfying $z\le y$, $G(y)\le y$. Their coordinatewise minimum equals $L$, since $L$ is in this finite list and lies below every member.

## Dividing one variable length into finitely many cases

Each current parameter class is a product of singletons and tails of arithmetic progressions. We associate a pair $(S,u)$ to it with three properties.

1. Every actual vector on the class has the same finite support $S$.
2. $u$ is a coordinatewise upper bound for every actual vector.
3. For every finite $b$ there are computable lower thresholds in the unbounded progression indices such that **all** actual vectors on the class beyond those thresholds have clipped vector $\tau_b(u)$. Singleton coordinates stay fixed.

All classes are nonempty, so the third property makes $u$ the exact coordinatewise supremum, with a common parameter tuple attaining each requested precision simultaneously. In particular a coordinate outside $S$ is always absent, while an infinite entry of $u$ *inside* $S$ represents unbounded finite entries. The single starting vector has these properties. A fixed map $T$ replaces the pair by $(\sigma_T(S),T(u))$ and preserves all three properties, using the same thresholds by clipping.

For a variable exponent $q\ge0$ of a single map $F$, compute

$$
 u_q=F^q(u),\qquad S_q=\sigma_F^q(S).
$$

At fixed $q$ these correctly describe the transformed class. Search the sequence in order for $i<j$ with $S_i=S_j$, with equal finite supports of $u_i,u_j$, and with $u_i\le u_j$. This search always terminates. In any infinite sequence an infinite subsequence has both set labels fixed. Ignore the coordinates then identically infinite. Any sequence of natural numbers has an infinite nondecreasing subsequence. A value occurring infinitely often gives a constant one. Otherwise every finite range occurs only finitely often, so one may repeatedly take a larger value. Apply this fact in each of the finitely many remaining coordinates of the subsequence. Its first two resulting vectors are comparable with the required equal labels.

Let $p=j-i$. Keep each $q<i$ separately. For each $a=0,\ldots,p-1$ take the progression

$$
 q=i+a+\ell p,\qquad \ell\ge0.
$$

On it the actual support $S_q$ is constant by deterministic propagation of $S_i=S_j$. Starting from $z=u_{i+a}$ the numeric bounds are the increasing sequence $(F^p)^\ell(z)$, by monotonicity and $u_i\le u_j$. The finite support of these numeric bounds is also constant along the progression by the same propagation rule. Compute their exact limit $L$ by the preceding section, and carry $(S_{i+a},L)$ to the next phase.

To verify the third property uniformly in the new length, fix $b$. The earlier parameter thresholds ensure that the actual input and $u$ have the same clipped vector there. **For every $q$**, the clipped outputs of $F^q$ then agree, with no dependence of the earlier thresholds on $q$. On the present progression $\tau_b((F^p)^\ell(z))$ stabilizes to $\tau_b(L)$ after at most $db$ strict increases and one equality test. Its first equality ends all changes. Since the evolution under the clipped map is deterministic, stabilization occurs by index $db$. Thus requiring $\ell\ge db$ in addition to the earlier thresholds suffices for every old and new index simultaneously. Every point of the class is bounded above by $L$ even before these thresholds, and its actual support is as stated. This proves all three properties for the enlarged class.

The comparable-pair search also admits an a priori computable bound if desired. Finite entries at step $q$ are bounded by iterating $h\mapsto\max(h,C_F+A_F h)$ from the largest initial finite entry and zero, using constants and coefficient sums of $F$. Enumerate all prefixes of typed vectors within these step bounds that contain no earlier qualifying pair. Each node has finite branching, including the finite support labels and the possible infinite entries. If there were nodes at arbitrarily high levels, recursively choosing a child with arbitrarily high descendants would give an infinite branch. The preceding subsequence argument forbids that branch. Breadth-first enumeration therefore reaches an empty level and gives a bound on the search. Direct orbit enumeration generally avoids this extra work.

## Reading the decision

Apply this finite splitting successively through the specified phases, without joining separate length classes before the output. The result is a disjoint finite partition of the length tuples into products of singletons and arithmetic tails. On each final class the scalar outcome is exactly one of the following.

| Stored data | Actual costs on that class |
|---|---|
| Output outside $S$ | Absent at every tuple. |
| Output in $S$, $u=M<\infty$ | Every tuple has a finite cost at most $M$. The maximum is attained and eventually equals $M$ throughout the class when all its unbounded indices are sufficiently large. |
| Output in $S$, $u=\infty$ | Every tuple has a finite cost. For each prescribed bound there is an effective threshold beyond which all tuples, with every unbounded index above threshold, exceed that bound. |

In the finite case use precision $M$ together with the upper bound, including $M=0$. For exceeding a bound $B$ use precision $B+1$. The rectangular eventual statement does not assert anything special about a sequence keeping some unbounded index small. Every such tuple is nevertheless included in the bounds and existence information for its class. The same results hold coordinate by coordinate, with one common tuple for all clipped coordinates of a class.

There is an explicit rate within these classes. For each phase on an unbounded progression let $\ell_h$ be its progression index and $d_h$ its vector dimension. Earlier thresholds never increase at later maps, including powers, by the clipping identity. Thus it suffices in every such phase to have $\ell_h\ge d_h b$ at precision $b$. On a class of unbounded finite costs, **every** tuple has cost at least $\min_h\lfloor\ell_h/d_h\rfloor$. Such a class necessarily has an unbounded progression. With one growing length this gives at least linear growth in that length along its residue. With two growing lengths this statement uses the slower of the two indices. On a class with finite maximum $M$, the inequalities $\ell_h\ge d_h M$ suffice to attain the maximum.

The exact supremum over **attainable finite** costs is the maximum over classes with the output in $S$, with a separate answer if that collection is empty. An infinite value in this maximum means arbitrarily large actual finite costs. The requested upper bound valid at every $s,N$ exists exactly when no class is absent and this maximum is finite. In that case the computed maximum is the least such bound. Any absent class makes the full extended supremum infinite as well, even if all finite costs are small. The procedure reports both reasons if both occur. Replacing $r,t$ by $N-k-s,s-1$ translates the partition back to physical depths.

For a specified finite cutoff $B$, the exact tuples with cost at most $B$ are also effective. Work at precision $B+1$ from the beginning. Equal clipped vectors have identical clipped futures, so each individual phase eventually repeats a clipped vector exactly. Split at its first repeat and pass the exact clipped vectors forward. This gives all qualifying length tuples, including initial exceptions. There is no assumption that the set of finite costs is an interval.

The proof works for any fixed finite sequence of independently variable phases, any specified initial vector, and a finite partition into input cases of the indicated form. Competing alternatives at the same lengths are included together in the coordinates of the calculation. An additional variable $k$ can be included when its transitions have this same form and its ranges leave independent phase lengths after splitting off finite exceptional cases. Several lists of coordinates evolving for one common length may be combined in one vector and iterated together. The theorem uses the stated phase description and makes no assertion for arbitrary length-dependent maps.

## Controls on synchronization and absence

* Start at $(0,1)$ and swap the two coordinates at each ordinary step. At every physical height their sum is one and their minimum is zero. Minimizing the two inputs at separately chosen heights would give sum zero. Replacing the two residue classes by their coordinatewise maximum $(1,1)$ before applying the minimum would give one. Even equal finite supports do not authorize this merger.
* Start at $(0,\infty)$ and iterate $F(a,b)=(b+1,a)$. At heights $2j$ the first coordinate is $j$, at heights $2j+1$ it is absent. Both residue suprema are infinite, but only the even residue has unbounded finite costs. Applying $x\mapsto\min(x,7)$ gives a finite maximum seven on both residues, including those heights where its first alternative is absent.
* Start at $(0,0)$, increment the first coordinate for $r$ steps, increment the second for $t$ steps, then take their minimum. The result is $\min(r,t)$. Each fixed value of either length gives a bounded family as the other varies. The two independent lengths together have unbounded finite costs, and exceeding $B$ requires both to exceed $B$. A bound allowed to depend on one length would miss this case.
* Starting at one and iterating $x\mapsto2x$ gives finite values $2^j$ only. The algorithm returns unbounded finite values. Clipping and class limits answer the supremum question without making a claim that every large integer occurs.
