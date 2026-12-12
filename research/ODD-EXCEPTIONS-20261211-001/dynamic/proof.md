# Reusable polynomial degree for every missing word

Fix a finite connected collection with the binary one-place extension property K2. Each name occurs at one holder or at two distinct holders. Pin every once-used name to a missing word. Use one variable per shared name, the original forbidden-tuple indicators after pinning, and the Boolean axioms. A polynomial calculus proof uses linear combinations and multiplication of a previous line by one variable. Its degree includes the degrees of the input lines it uses. Write $D_{\mathbb F}$ for its minimum refutation degree over a field $\mathbb F$. We treat both ordinary polynomial degree and the convention allowing multilinear reduction after each operation.

Use the finite multigraph $G$ with one vertex per holder and one link per shared name. Parallel names count separately. Put $h=\max_v\deg_G(v)$, the largest hidden arity. Define the following number from $G$ alone. Take any induced set $U$ and choose nonnegative weights on its holders of positive total $m$, with each weight at most $m/3$. Minimize the number of links **within $U$** crossing a partition whose two sides each have weight in $[m/3,2m/3]$. Let $\beta$ be the maximum of these minima over the sets and weights, or zero when there are no admissible weights. A balanced partition exists by accumulating weights until reaching $m/3$. The minimum takes integer values in a fixed finite range, so the maximum is attained whenever the family is nonempty.

**Theorem.** For every such pinning and every field of characteristic different from two, in either degree convention,

$$
 \max\{h,\lceil\beta/2\rceil\}\ \le\ D_{\mathbb F}\ \le\ \max\{2h,4\beta\}.
 \tag{1}
$$

The two sides of (1) differ by at most a factor of eight. In particular the same quantity controls all missing words and all fields of characteristic different from two on a given incidence. The upper bound holds in every characteristic as an ordinary polynomial derivation. In characteristic two the exact answer in both conventions is $h$ by the [affine block proof](../algebra/proof.md). For a single fully pinned missing holder the original indicator is one and all these degrees are zero. For at least two holders (1) also gives $D_{\mathbb F}\ge\lceil B_n/2\rceil$, with the [unweighted induced splitting number](../../RANDOM-WIDTH-20261211-001/count/proof.md#one-proof-splits-any-induced-subset). Equal weights are admissible on at least three holders. A two-holder cut has at most $h$ parallel names, and $h\ge1$ in a connected collection of this size.

The earlier [polynomial calculus result for pure parity](../../PC-DEGREE-20261020-001/pc_degree.md) gives sharper bounds in terms of carving width, the literature's term for a particular tree decomposition. The point here is the reduction for **every** missing pin of arbitrary K2 tables, the weighted comparison on induced subsets, and its application to growth orders. The proof below derives the needed parity lower bound directly, including the closure under reuse.

## A parity restriction at every block

Omitting any one holder makes the remaining constraints simultaneously satisfiable. Each component after its removal has at least one free formerly shared name. Fill nontree names arbitrarily and solve along a spanning tree toward that free name, applying K2 at the last choice for each holder. Thus a proof must use a tuple indicator of every holder. Every such nonzero original indicator at $v$ has degree $\deg_G(v)$, even as a multilinear polynomial. This proves $D_{\mathbb F}\ge h$.

With at least two holders, use the [certificate for a missing word](../messages/proof.md#necessity). In the tree of blocks and holders write $I_{vC}$ for the shared names at $v$ in block $C$. Bridges are included as two-holder blocks. The certificate bit $y_{vC}$ is the parity of precisely the words that the component on that side of $G-v$ can present at $v$. At each holder the product of its indicated parity classes is entirely forbidden. At each block,

$$
                 \bigoplus_{v\in C}(1+y_{vC})=1 .
$$

Fix any block $C$. At each $v\in C$, give each branch off $C$ an actual satisfying assignment at the original visible pins. Such a branch exists with its interface in its indicated class. The branches for different incidences are disjoint. Freeze every shared name outside $C$ to these assignments. Every holder outside $C$ is satisfied. At $v\in C$, every assignment of parity $y_{vC}$ on $I_{vC}$ is forbidden. Every assignment of the opposite parity is allowed, since flipping one name gives a forbidden assignment and K2 allows at least one of the two. The restricted collection on $C$ is therefore **exactly** inconsistent parity, with charge $q_v=1+y_{vC}$ at each holder.

This is a restriction of the original proof system. A local tuple indicator becomes zero or a full tuple indicator on $I_{vC}$. All surviving indicators on $C$ forbid wrong-parity words. Boolean axioms on pinned names vanish. Substituting constants into an entire derivation gives a derivation on the block of no larger degree, in either convention. This reasoning applies to each block separately even when the chosen branch fillings differ from block to block.

## Finding a block carrying the split

It suffices to prove the $\beta/2$ lower bound when $\beta>h$. Choose $U$ and weights attaining $\beta$, put weight zero on all other holders, and put zero weight on block nodes. In the incidence tree choose a centroid, so that deleting it leaves components of weight at most $m/2$. Walking toward a side of weight greater than $m/2$, as long as there is one, finds a centroid in this finite tree.

A holder centroid $v$ would give a balanced cut of $U$ costing at most $h$. Indeed its branches have weight at most $m/2$ and total weight at least $2m/3$. Take a branch of weight at least $m/3$, or accumulate smaller branches to the first total reaching $m/3$. The selected branches have weight at most $2m/3$, and all crossing physical names meet $v$. This contradicts $\beta>h$.

The centroid is therefore a block $C$. On deleting its node, the branch containing each $v\in C$ consists of that holder and the parts attached there. Give $v$ the total weight $w_v$ of this branch. These weights sum to $m$, and each is at most $m/2$. If $w_v\ge m/3$, its branch alone gives a balanced cut using at most $h$ names, again impossible. Thus each $w_v<m/3$, strictly. For any $W\subseteq V(C)$ with $m/3\le w(W)\le2m/3$, take the union of its branches and intersect with $U$. This splits the original weights in the same proportions. Every crossing link of $G[U]$ is an actual crossing link of $C$. Consequently, writing $\partial W$ for the names of $C$ with exactly one holder in $W$,

$$
   |\partial W|\ge\beta\quad
       \text{whenever }m/3\le w(W)\le2m/3 .
 \tag{2}
$$

This argument counts all names in the weighted block while retaining the induced-set restriction in the definition of $\beta$.

## A vector invariant for reusable lines

Work on the restricted block in characteristic different from two. For a set $S$ of its shared names put $\chi_S=\prod_{e\in S}(1-2x_e)$. On the Boolean cube $\chi_S\chi_T=\chi_{S\mathbin\triangle T}$. The characters on sets of size at most $d$ form a basis of all multilinear polynomials of degree at most $d$. Expanding in ordinary squarefree monomials is triangular, with nonzero diagonal $(-2)^{|S|}$.

Assume $2d<\beta$. For $|S|,|T|\le d$ declare $S\sim T$ if

$$
    S\mathbin\triangle T=\partial W
          \quad\text{for some }w(W)<m/3 ,
 \qquad \sigma(W)=(-1)^{\sum_{v\in W}q_v}.
$$

Two holder sets with the same boundary agree or are complements, by connectedness of $C$. The small representative, if it exists, is unique. The empty set proves reflexivity and the definition is symmetric. For transitivity, the symmetric difference of two small witnessing sets has weight strictly less than $2m/3$. Its boundary is the difference of the first and last name sets, of size at most $2d$. By (2) its weight must be strictly less than $m/3$. Its sign is the product of the two signs. In particular these signs are consistent within every equivalence class.

Give each class a distinct basis vector. Map $\chi_S$ to its class vector multiplied by the sign relating $S$ to a chosen representative, extending linearly to a map $L_d$. Thus $S\sim T$ through $W$ gives $L_d(\chi_S)=\sigma(W)L_d(\chi_T)$. The image of one is a nonzero basis vector up to sign.

Every usable axiom has zero image. Boolean axioms vanish after multilinear reduction. For an inconsistent tuple at a holder $v$, write $I=I_{vC}$. If $|I|>d$ its indicator already exceeds the degree budget. Otherwise the character expansion of the tuple indicator at the forbidden word $a$ has coefficient $2^{-|I|}(-1)^{\sum_{e\in S}a_e}$ at each $S\subseteq I$. Pair $S$ with $I\setminus S$. Their difference is $\partial\{v\}$, with $w_v<m/3$. Their vectors thus differ by the factor $(-1)^{q_v}$. The coefficient ratio is $(-1)^{\sum_{e\in I}a_e}=-(-1)^{q_v}$. All terms cancel in pairs. The set $I$ is nonempty because $C$ has at least two holders.

The kernel is closed under the permitted multiplications **whenever the resulting multilinear degree stays at most $d$**. Write $P=\sum_S a_S\chi_S$ in that kernel. Multiplication by $x_e$ on the cube gives

$$
            x_eP=(P-\chi_{\{e\}}P)/2 .
$$

If $a_S\ne0$ and $|S\mathbin\triangle\{e\}|>d$, that translated character cannot cancel in the right side. It is absent from $P$, and translation is injective. Hence every active $S$ translates within the degree budget. Within any old class occupied by $P$, choose a reference term from its actual support. The translates of the other active terms lie in the same class as the translated reference, with exactly their former relative signs, since their pairwise differences are unchanged. The signed coefficient sum in this class was zero. Its translated contribution still has zero image. This holds for every occupied class, so both $\chi_{\{e\}}P$ and $x_eP$ are in the kernel. It also holds when $P$ already had degree $d$ before multiplication.

Linear combinations preserve the kernel. Induction over a proof, permitting unlimited reuse, excludes a last line one. An ordinary degree-$d$ derivation would also give such lines after Boolean reduction, so it too is excluded. The sign test proves $D_{\mathbb F}\ge\lceil\beta/2\rceil$. This goes beyond testing individual multiples in a single static identity.

## A reusable proof from weighted cuts

This upper construction uses only the two occurrences of a shared name and the original tuple tables. For a nonempty part $X$ of holders let $t=|\partial_G X|$. For $v\in X$ set $w_v$ equal to the number of these boundary names incident to $v$; their sum is $t$. Recursively split nonsingleton parts into $A$ and $A'$ as follows. Write $c$ for the number of names from one child to the other.

* If $t>0$ and some $w_v>t/3$, split off that holder. Here $c\le h-w_v$. The singleton boundary is at most $h$ and the other boundary is $t-w_v+c\le t/3+h$. The union of the old boundary and the split names has size $t+c\le 2t/3+h$.
* If $t>0$ and every $w_v\le t/3$, use an optimal balanced split of these weights in $G[X]$. It costs $c\le\beta$. Each child has boundary at most $2t/3+\beta$, and the union has size at most $t+\beta$.
* If $t=0$ and $|X|\ge3$, use uniform weights on $X$, costing at most $\beta$. For two holders with $t=0$, split them directly at cost at most $h$.

All children are proper, even if some weights vanish. Starting at all holders, every part therefore has boundary at most $T=\max(3h/2,3\beta)$. Indeed $T/3+h\le T$ and $2T/3+\beta\le T$. The sets of names used at the split have size at most

$$
 \max\{2T/3+h,T+\beta,h\}=\max\{2h,4\beta\}.
 \tag{3}
$$

To see that these sizes bound the degree of an **ordinary** proof, for each part and every boundary word that cannot be filled inside it, derive the ordinary indicator of that boundary word as a zero equation. At a single holder these are the original pinned forbidden-tuple indicators. At a larger part take such a word $a$ and try all $2^c$ words $b$ on the split names. For each $b$ at least one child has an impossible boundary word under $(a,b)$. Otherwise two independent valid fillings with those fixed shared letters would glue. The indicated child boundary is a subset of the $t+c$ names. Multiply its already derived indicator by the missing literals to obtain the complete indicator for $(a,b)$. Multiplication by $1-x_e$ is obtained as $P-x_eP$; there are no repeated factors in this construction. Summing the indicators over $b$ gives the indicator of $a$ by repeated applications of $x_e+(1-x_e)=1$. At the root the only boundary word is empty and impossible, so the last line is one. This proves (3) with no reduction of powers or additional variables. The argument bounds degree and makes no claim of a small number of lines.

## Controls and the random eight-name comparison

* With two holders sharing $j\ge1$ distinct names, give each a private bit and require its total parity to be even. Opposite private pins are missing. Omission forces degree at least $j$ and the full assignment indicators on the $j$ names sum to one. The reusable degree is exactly $j$ in every field. Here the maximum in the definition of $\beta$ is empty. This witnesses the need for the hidden-arity term.
* Give six holders on each of two lists one shared name per cross-list pair, plus one private bit per holder. Require local even parity and pin an odd total on the private bits. A balanced uniform split of the twelve holders can be read from its smaller side, of size $k=4,5,6$. If it takes $a,b$ from the two lists, the number of crossing names is $6k-2ab$. Its minimum is 16, attained at $a=b=2$. Thus the weighted argument excludes all proofs of degree seven, even though every local axiom has degree six. Characteristic two has degree exactly six. This also exhibits why keeping just the coefficient of the empty class in $L_d$ would fail: a single name $e$ is not a cut, so the scalar sends $\chi_{\{e\}}$ to zero, but $x_e\chi_{\{e\}}=(\chi_{\{e\}}-1)/2$ has nonzero empty-class coefficient.
* For a deterministic fixed-arity example, index holders by $(i,j)\in\{1,\ldots,s\}^2$ with $s\ge3$. Share one name between successive indices in either component, keeping the other fixed. Give each holder a private bit and require even parity of that bit together with its shared names. Pin an odd total of the private bits, giving inconsistent parity. Under uniform weights any balanced split crosses at least $s/3$ names. If at least $s/3$ rows meet both parts, each contributes a distinct crossing. Otherwise one full row and one empty row must exist, since either part without a full row would have fewer than $s^2/3$ holders. Each of the $s$ columns then contributes a crossing. The lower bound grows as $s/6$. Process rows, and positions in each row, in index order. Every initial segment has at most $s+1$ boundary names, and separating one more holder costs at most four additional names. The indicator derivation above on these successive cuts has degree at most $s+5$. Thus the reusable degree is $\Theta(s)$ outside characteristic two and exactly four in characteristic two. The indices specify one chosen incidence for this control.
* On a legal eight-name history after $n$ knots there are $2n-2$ hidden names and $h\le8$. Under **uniform choice among eligible unordered pairs**, the [history count](../../RANDOM-WIDTH-20261211-001/count/proof.md) bounds probabilities in terms of $B_n$ itself. Together with the eventual quadratic menu bound, its [factorial estimate](../../RANDOM-WIDTH-20261211-001/consequence.md) gives $B_n=\Omega_\omega(n)$ at every sufficiently large stage almost surely. This is a fact about the physical incidences, independent of the missing word or field. Our lower bound therefore forces reusable degree $\Omega_\omega(n)$ for **every** missing word simultaneously in **every** characteristic different from two. Over every field a proof of degree at most $2n-2$ follows by taking each full hidden assignment, multiplying one violated local indicator up to its full indicator, and summing over all assignments. The reusable degree is consequently $\Theta_\omega(n)$ outside characteristic two on these stages. For the very same pins it is exactly $h\le8$ in characteristic two, even on orders of probability zero. The random conclusion concerns this discrete pair weighting and proves no lower bound on the number of polynomial calculus lines.
