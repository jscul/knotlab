# Matching rates for the width and the logarithm of the number of lines

With a uniform eligible first name and then a uniform legal partner, start at the eight-place knot allowing odd totals and both constants. Let $n$ count births after the seed. For the direct clauses after pinning any missing word, let $W$ be the least refutation width and $S$ the least number of lines of ordinary resolution with weakening. With probability one, **simultaneously for every missing word at every sufficiently late stage**,
$$
                 W=\Theta_\omega(n^\alpha),\qquad
                 \log S=\Theta_\omega(n^\alpha),
                 \qquad \alpha=0.87382233467\ldots .
$$
Here $\alpha=\lambda/4$ with the positive root defined in the [collection calculation](growth/proof.md). The constants can depend on the order. The upper and lower bounds apply separately to the two minima.

## All complete menus together

By the [factorization argument](growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus), every name in the growth list is eligible. The maximal sets within which every two names may meet partition that list. Call these sets menus here. The missing words factor exactly over them and a birth replaces one menu by one or more children. No two menus ever merge. Given the chosen menu of size $c$, the ordered pair is uniform among its $c(c-1)$ choices.

Keep all mixed groups of sizes three through six simultaneously using the [group identities](../RANDOM-WIDTH-20261211-001/tracking/proof.md). In that bookkeeping a collection is a subset of one complete menu. Two collections can combine **within** a menu. For this calculation it is enough to recall the updates. A fresh six becomes a group at every birth. Using one member of a group shortens it by one. Reaching size two releases a separate mixed pair with no outside partners. Using two members of the same group instead returns its remaining names to the untracked list. Untracked names used as inputs simply disappear. These statements also follow by requiring both completions of the input parity to be missing, since a single consumed member has to work with either letter. No change is made to groups of any other menu.

To each menu assign weight $V=\sum_G a_{|G|}+m/4$, where $m$ counts its names outside those groups, including both members if the menu is a separated pair. The initial eight can all be untracked. The recurrence for the weights gives $c/10\le V\le c/4$ (for example evaluate the decreasing coefficients at 4 for the lower bound). Let $F_n$ be the sum of the squared weights over all menus at stage $n$.

Condition on the menu chosen. First compute the change $D$ in total weight of its children **without** counting newly released pairs. Provisionally use
$$
 D=1-\delta(x)-\delta(y),\quad
 \delta(x)=a_s-a_{s-1}\ \text{in a group of size }s,\qquad
 \delta(x)=1/4\ \text{otherwise}.
$$
This handles two different groups, one or two untracked inputs, and a group becoming a separate pair because $a_2=0$. It also handles drawing a previously released pair. By $s(1-2\delta_s)=\lambda a_s$, the provisional conditional mean is
$$
             [\lambda(V-m/4)+m/2]/c\le\lambda V/c .
$$
If both names come from one group of size $s$, add $2\delta_s-a_s+(s-2)/4$. This bounded correction applies with probability at most $5/(c-1)$. Hence $\mathbb E[D\mid C]\le(\lambda V+C_0)/c$ for an absolute $C_0$, and $|D|$ is bounded. At most two newly released pairs contribute their own squares, at most $1/2$ in total. Every other child contributes to a sum of squares at most $(V+D)^2$. Thus the conditional expected increment of $F$ given this menu is at most $2\lambda V^2/c+C_1$. Averaging with menu probabilities $c/N_n$, $N_n=8+4n$, gives
$$
             \mathbb E_n F_{n+1}\le (1+2\lambda/N_n)F_n+C_1.
$$

Put $P_0=1$ and $P_{n+1}=P_n(1+2\lambda/N_n)$. Summing logarithms gives $P_n=\Theta((n+1)^{2\alpha})$. Since $2\alpha>1$,
$$
          F_n/P_n+\sum_{j\ge n} C_1/P_{j+1}
$$
is a nonnegative supermartingale with finite initial value. Stopping at the first crossing of any threshold up to a finite horizon bounds the crossing probability by that initial value divided by the threshold. Take the increasing horizons and then thresholds tending to infinity. Almost surely the supremum is finite. Thus **every menu at every past stage through $n$** has size $O_\omega((n+1)^\alpha)$. This step is needed because a bound for each fixed launch with a different constant would not control all the newer launches together.

### Turning menus into proofs

Take one bag for the seed, with its eight names. At each birth make a bag with the chosen menu's old names and the six fresh names. Connect it to the bag that created the chosen menu. The seed creates the initial menu. Each child menu, including a released pair, keeps the new bag as its parent until it acts. An unspent name passes to just one child menu, so bags containing that name form a connected set. On its second use the name goes no further. Each physical clause is covered in its birth bag. Delete the pinned variables from every bag. The tree has $n+1$ bags of size at most $b=O_\omega((n+1)^\alpha)$.

Process the tree from the leaves. For each assignment of the intersection with the parent that cannot extend through the subtree, derive the clause excluding that assignment. Each full bag assignment extending it violates a local clause or a child exclusion. Otherwise, connected occurrences would let all child extensions fit simultaneously. Weaken the violated clauses and resolve over the remaining bag names. At the root this gives the empty clause. It takes width at most $b$ and at most $(n+1)2^{O(b)}$ lines, also with single-literal weakenings. No one assignment of the later pins had to be anticipated when making the bags.

## A small part witnessing the whole difficulty

Take an actual finite launch from the [growth proof](growth/proof.md) that continues indefinitely. Almost surely one exists. At a prefix of $t$ knots its largest group-size class has $m=\Theta_\omega(t^\alpha)$ groups. Apply the [separation proof](split/proof.md) at that prefix and twice its size. Use the simultaneous summability argument there for all finite launches, with threshold $m\ge t^{\alpha/2}$, before choosing a surviving one. For all sufficiently large $t$ the lower bound applies.

The separation proof gives more than a lower bound in the entire graph. Retain only its tree segments and temporary links. Keep the old root, the marks, all receivers of temporary links and all branching vertices of the retained forest. Suppress the intervening chains. This gives a **connected** multigraph $H$ on kept vertices. Each component other than the old tree has a root receiving two temporary links from old marks. Each temporary link has distinct old and new endpoints and no suppressed segment is a loop, because the forest has none. Paths representing different links have disjoint internal vertices. The forest contributes at most twice the number $m+1+6m$ of distinguished vertices, and at most $6m$ links are temporary. Thus there are at most $22m$ links overall and the maximum degree is at most eight.

Every coloring of $H$ balancing the $m$ marks has at least $\epsilon m$ crossing links for the constant of the separation proof. Indeed its record there consists only of the color at the old root, changes across **these segments** and changes on **these temporary links**. The probability bound rules out any such record of smaller cost. It never charged unretained links for the reconstruction. Taking the induced graph on just the original marks instead would lose this argument.

### From a proof on any later word to one on this small part

Pin any missing exterior word at size at least $2t$. Strengthen every knot to require odd parity. This includes all its original exclusions as clauses. The resulting prescribed shared parities have odd total charge. With even total, solving along a spanning tree would give an odd-only completion of the original word. Every original physical link in the retained paths persists at this later size.

Fix to constants all shared names outside the retained paths and temporary links as follows. First fix all extra links between retained vertices (including the internal path vertices) arbitrarily. Each remaining component of outside vertices has a link to the retained connected part. Use one such attachment as a free last choice, fix all unused links and solve up a spanning tree to meet the required odd totals everywhere outside. The residual demands on the retained subgraph still sum to one modulo two, since a fixed bit was counted at both ends.

For each chain use one fresh formal variable for its first shared name. At each internal vertex transport this bit unchanged or complemented to the next link to satisfy the residual parity there. Use distinct variables for distinct chains and for each temporary link. At the two ends this replaces the chain by a single link with its possible sign absorbed into a demand. The total demand on $H$ is odd, because each internal demand has been added at the ends exactly modulo two. The new direct parity clauses are inconsistent. Every surviving original axiom becomes a direct parity axiom on $H$ or a tautology. Outside and internal vertices are already satisfied, and at each kept vertex the incident variables are distinct even on parallel links. The substituted forbidden row still has wrong parity.

Here is the proof transfer in detail. View an original resolution inference as using $A\vee x$ and $B\vee\neg x$ to obtain $A\vee B$, without earlier tautologies. Ignore any tautological or true image. For a surviving conclusion and a fixed pivot, one surviving premise suffices by weakening. For a pivot mapping to a literal $l$, if a premise becomes tautological, the remaining premises' opposite pivot already occurs in the image of the conclusion, so weaken the other premise. Both cannot disappear with a surviving conclusion. Otherwise resolve on $l$ and weaken if necessary to restore any duplicate pivot occurrence from the remainders. Substitution and removal of repeated literals never increase width. This simulation takes at most two lines per old line with arbitrary weakening, which suffices also to lower-bound lengths under any more restricted weakening.

The inconsistent parity problem on connected $H$ needs width at least $\epsilon m$. Use the [balanced-clause proof](../RANDOM-WIDTH-20261211-001/count/proof.md#one-proof-splits-any-induced-subset), charging only the marked vertices for implication cost but counting **all** links across the resulting split. Every proper subcollection is feasible by solving toward the omitted vertex, and flipping any omitted crossing letter repairs its inside equation. These are exactly the hypotheses of that proof, independent of birth order on $H$. With initial width at most eight and at most $22m$ variables, the [width and size estimate](../HARD-BINDING-20261211-001/size.md) forces $\exp(\Omega(m))$ lines. For example take $w=\lfloor\epsilon m\rfloor$, threshold $\lfloor w/2\rfloor$ and remaining width budget $w-1-\lfloor w/2\rfloor$ for large $m$. Both lower bounds return through the substitution, losing at most a factor two in length.

Finally take $t=\lfloor(n+1)/2\rfloor$. This proves both rates on the original growth. Applying the width and size estimate to the entire history instead would give only a power $2\alpha-1$ in the logarithm of length. Reducing to the smaller part is what closes that gap.
