# Actual parent uses and a continuing chain

**Theorem.** Draw uniformly among the eligible unordered pairs of the [eight-name law](../instrument.md). Number the knots by birth, starting at one. For fixed $0<a<1/\log 12$, use natural logarithms and put $\gamma=a\log12$. Among the first $n$ births, all but $O_\omega(n^\gamma\log(en))$ have two disjoint complete parts of actual ancestors through height $\lfloor a\log n\rfloor$ on each side, with a further collision-free generation. For any fixed height the exceptional count is $O_\omega(\log(en))$. The readings of these parts are separately constrained and jointly independent before the birth. Their actual joining passes the tests below. All heights up to the specified height qualify at the same good births.

There is also an online witness at each birth. With $h(t)=\lfloor a\log t\rfloor$ for the birth following size $t$, the recognizer below almost surely has a finite $N$ such that all but $O_\omega(n^\gamma\log(en))$ of the first $n$ witnesses continue a start at or before $N$. Some one infinite succession of principal-parent uses consequently appends disjoint new complete sides of unbounded size. The constants and $N$ may depend on the trajectory. The witness records never enter the draw.

## Physical conditions on a selected set

An arc to a parent records a single spent name and its actual earlier maker. Retain multiplicity when both parents coincide. A nonseed has two parent arcs and can supply at most six later input names. The seed can supply eight. Let $T_j(x)$ unfold the actual parent arcs of $x$ to depth $j$, including $x$ at depth zero. Call it clean when all its positions exist and have distinct physical holders. Reaching the seed before the last level fails this test. The number of holders within $j$ parent steps is at most $2^{j+1}-1$. The number within $j$ descendant steps of any one holder is at most $C6^j$, even over the entire future, by the bound on names a maker can supply.

A selected connected set here is induced, has one shared name per internal link, and is a tree with at most three internal links per holder. To verify that its local projection is its actual projection in the entire history, we use the following sufficient property. An outside maker has at most two of its originally fresh names consumed by members of the selected set. For any local satisfying assignment, prescribe all names occurring in the set. Process the other holders in birth order. Their two inputs, when present, are already assigned. At most two of their fresh letters have prescribed values, leaving at least one free choice to make the local total odd. This extends the local assignment at every finite stage and along any given infinite continuation. The same argument applies to a union of two disjoint parts with no intervening shared name, giving the exact product of the two allowed readings. An outside holder can take inputs from the selected set with no restriction on their prescribed values.

For $q$ selected holders the boundary list has $8q-2(q-1)=6q+2$ names. Each holder retains at least five boundary names. Pin one zero and one one at each, then use an additional boundary name to make the total required parity on the hidden letters odd. Every internal name would be counted twice, proving a missing word. The all-zero assignment is allowed. If any boundary bit is forgotten, solve up the tree towards the holder of that free bit, using one-place completion at each last choice. These are K1–K3. Omitting any member frees the entire *fixed* resulting list because each remaining component has at least one formerly hidden name to the omitted part that can now be used as its last choice. Splitting either new input identity similarly leaves the two components with free names on the fixed list. In these tests the assignment on the fixed list and on the surviving selected holders extends outside by the same fresh-name argument. Splitting an internal name affects only its two selected occurrences. At the infinite all-zero solution, flipping a single physical bit gives only allowed local weights zero and one, providing a finite-change source for it.

When two such parts are joined by an actual new knot that spends one available name from each, and the resulting set meets those conditions, its projection is exactly the composition obtained by hiding the two spent inputs. Its width exceeds either parent's width. This claims independence on the two lists before their meeting. Both original input identities participate in the joined constraint afterwards. The [physical proof](../physical/proof.md) also treats the closure of finite changes and compares the separate readings with the full menu.

If $T_{h+2}(v)$ is clean at birth $v$, its two parent subtrees through height $h$ satisfy these conditions. Any extra name shared inside or across the two subtrees would repeat a holder within the unfolded extra level. Every outside older maker sending a name into their union occurs at that extra level and sends at most one name. The same reasoning applies to the joined set and to its smaller rooted subtrees at their own births. Later births add no links between existing holders and cannot become their earlier makers. The reading therefore persists even for boundary names subsequently spent outside.

## Counting failed ancestor tests

Let $M_t$ be the number of eligible unordered pairs at size $t$. We use the [quadratic offer theorem](../../RANDOM-WIDTH-20261211-001/rate/proof.md), which gives $M_t\ge ct^2$ eventually almost surely for a trajectory-dependent positive $c$. For the estimates first fix deterministic rational $c>0$ and integer $t_0$. Stop before the first draw at $t\ge t_0$ failing this bound. None of the conditional probabilities below conditions on the future event that no stop occurs.

Suppose two paths from one centre meet a common holder after diverging at $w$, at depth $j$ from the centre. For a horizon $H>j$, the two actual parents of $w$ then have an ancestor in common within $H-j-1$ further levels, allowing the parents themselves. For fixed integer $k\ge1$ call this parent intersection at range $k-1$ a collision at the birth of $w$. At a tested draw the other maker can be reached from a prospective first maker $p$ by going up at most $k-1$ steps and then down at most $k-1$. This gives at most $C12^k$ choices using only the prefix before the birth. Counting the available name pairs, with at most eight names per maker, bounds the conditional collision probability by $C12^k/(ct)$. The count includes a common maker. It uses the probability of the whole unordered pair.

Let $X_{n,k}$ count such collisions on tested births through $n$, using zero increments after the stop. For indicators $I_i$ with conditional chances $p_i$, the expectation of $\exp(\sum I_i-(e-1)\sum p_i)$ is at most one, by multiplying the conditional inequalities $1+(e-1)p_i\le\exp((e-1)p_i)$. Thus for fixed $n,k$ and $z>0$,

$$
 \Pr\big[X_{n,k}>(e-1)C c^{-1}12^k\log(en)+z\big]\le e^{-z}.
$$

At dyadic $n$ use $z=4\log(en)$ for all $1\le k\le n$. The summed failure probabilities are finite. Consequently, almost surely $X_{n,k}\le C_c 12^k\log(en)$ simultaneously in these ranges at all sufficiently late dyadic stages.

For a finite prefix through the stop, count dirty centres as follows. A centre encountering an early birth through depth $H$ is one of at most $Ct_0 6^H$ descendants. Otherwise missing ancestry would have to encounter the seed, and any repeated holder admits two paths diverging first at some depth $j<H$. For each such $j$ each collision at range $H-j-1$ is charged by at most $C6^j$ possible centres. The resulting finite bound is

$$
 \#\{\text{dirty centres through }n\}
 \ \le Ct_0 6^H+C\sum_{j=0}^{H-1}6^j X_{n,H-j}.
$$

Since $\sum_{j<H}6^j12^{H-j}\le2\cdot12^H$, this is $O_\omega(12^H\log(en))$. The bound for arbitrary $n$ follows by using the next dyadic stage at the same $H$. For $H>n$ the same bound follows from at most $n$ centres. Intersect the estimates over the countably many $c,t_0$ and use a pair with no stop. Taking $H=\lfloor a\log n\rfloor+2$ proves the density assertion, including both ends of the finite prefix and the extra generation. The same event works simultaneously for all these heights and all fixed $a<1/\log12$.

## Online choices and the sizes of their parts

Start the seed's witness at its singleton. A stored witness $S(x)$ has latest holder $x$ and the birth label of its start. At the next birth, test both orientations of its actual parent pair. With $x$ principal and $y$ on the side, require $T_{h(t)+1}(y)$ clean and disjoint from $S(x)$ and every physical neighbour of $S(x)$ just before this draw. If accepted, take the union of $S(x)$, $T_{h(t)}(y)$ and the new holder, and inherit $S(x)$'s start. Among accepted orientations choose the earliest start, breaking ties by the older principal parent. If neither passes, store just the new singleton with its own label.

These tests imply the physical conditions above inductively. A singleton's outside maker can supply two input names. The complete side has at most one incoming name from any outside maker, and the extra-level test prevents any maker from supplying both parts. It also prevents a shared name between the parts. The new holder takes its two actual inputs at their roots and adds no outside input. Both roots had at most two selected neighbours and gain one. The joined witness is induced, its latest holder has two selected neighbours, and every outside maker supplies at most two names to the joined set. Thus both the component projections and the new joint projection apply at every accepted use, irrespective of the probability argument.

For the size estimate, first bound the longest actual parent path through size $t$. Give the seed weight one. On a birth with actual parents $p,q$ give its holder weight $e(W_p+W_q)$, counting two occurrences if necessary. This sums exponential weights of parent paths to the seed. Put $Q_t=\sum_{v\le t}W_v$. At a tested step a specified maker contributes at most $64/(ct)$ in expected parent occurrences, because its at most eight available names can meet at most $4t+4$ available names. Thus the conditional mean of the next weight is at most $64eQ_t/(ct)$. Freezing $Q$ at the stop gives $\mathbb E Q_{n\wedge\mathrm{stop}}\le C_{t_0,c} n^{64e/c}$ by multiplying the successive bounds. The initial finite weights have a deterministic bound. Markov's inequality and summation on dyadic stages show $\log Q_t=O_\omega(\log(et))$ without a stop. Every path length is bounded by this logarithm. In particular, uniformly for $x\le t$,

$$
 |S(x)|\le O_\omega\big(2^{h(t)}\log(et)\big).
$$

Indeed each principal continuation follows one actual parent link and adds at most $1+|T_{h(t)}|$ holders. For any proposed principal maker $x$, the makers $y$ with $T_{h(t)+1}(y)$ meeting $S(x)$ or its present neighbours are among at most $C|S(x)|6^{h(t)+1}$ descendants of that neighbourhood. Its size is at most $9|S(x)|$ by the physical eight-name bound. Together with all dirty side makers, at most $O_\omega(t^\gamma\log(et))$ choices of $y$ fail for any one $x$, simultaneously. This count allows older dirty makers to be chosen at later stages.

## Why the starts do not keep moving later

For a deterministic cutoff $N$, let $U_N(t)$ count holders through size $t$ whose remembered start exceeds $N$. Thus $U_N(N)=0$. If an orientation with a principal of start at most $N$ is acceptable, the earliest-start priority chooses such a principal. Consequently a new start beyond the cutoff can be inherited or introduced only if both input makers have later starts, or a possible earlier-start orientation fails. When the preceding environmental bounds hold with specified constants, the conditional chance $p_{N,t}$ of increasing $U_N$ satisfies

$$
 p_{N,t}\le A\left((U_N(t)/t)^2+t^{\gamma-1}\log(et)\right).
$$

Indeed at most $8U_N(t)$ available names have a later-start maker, giving at most $32U_N(t)^2$ pairs of the first kind. For the second kind sum the excluded choices of $y$ over all possible earlier-start makers $x$, and allow up to $8^2$ pairs of actual names per maker pair. Divide by $M_t\ge ct^2$. No independence of parent draws or of exclusion events is used.

To justify the random environmental bounds in this step, fix deterministic bounds and starting times on the offer count, the dirty count at the tested height, and the longest path. Test only until the first violation after $N$, with $N$ at least these starting times. The constant $A$ is then deterministic before stopping. Choose $\gamma<\eta<(1+\gamma)/2$. Also stop once $U_N(t)>t^\eta$. The expected sum of the tested increments $\Delta U_N(t+1)/(t+1)^\eta$, including the increment causing a crossing, is at most

$$
 A\sum_{t\ge N}\left(t^{\eta-2}+t^{\gamma-1-\eta}\log(et)\right)
 =O_A\left(N^{\eta-1}+N^{\gamma-\eta}\log(eN)\right).
$$

A crossing before the environmental stop makes that normalized sum greater than one, since all earlier denominators are at most the crossing denominator. The last bounds sum over dyadic $N$. Thus almost surely, for all sufficiently late dyadic cutoffs there is no such crossing before an environmental stop. Intersect over all integer or reciprocal-integer bounding constants and starting times. On the probability-one event already proved, one set of choices has no environmental failure from its start. It follows that some finite $N$ has $U_N(t)\le t^\eta$ at all later times.

For the stated rate, the same conditional exponential inequality for indicators gives, simultaneously for all times and each deterministic $N$,

$$
 U_N(t)\le (e-1)\sum_{s=N}^{t-1}p_{N,s}+O_\omega(1).
$$

Indeed stop the nonnegative exponential at its first crossing of any fixed level. The chance of ever crossing is at most that level's reciprocal, so its supremum is finite almost surely. Intersect these probability-one conclusions over $N$ before taking the successful cutoff. For this $N$, summing $s^{2\eta-2}+s^{\gamma-1}\log(es)$ gives $O_\omega(t^\gamma\log(et))$ since $2\eta-1<\gamma$. This controls the entire prefix, rather than a sequence of selected successful stages.

Infinitely many holders now descend by the chosen principal pointer from finitely many starts. Some start has infinitely many such descendants. A holder can be principal only when one of its fresh names is spent, at most six times after the seed or eight at the seed. One of its finitely many children therefore has infinitely many descendants, and this choice can be repeated indefinitely. Along the resulting chain the actual birth labels tend to infinity, so the clean sides have $2^{h(t)+1}-1$ holders tending to infinity and are disjoint from all previous parts on this chain. The identification of a child with infinitely many descendants uses the future. Each finite recognition, priority decision and stored join used only the prefix at its birth. The density estimate concerns all starts up to $N$ together and makes no frequency claim for any one extracted chain.

## Finite limits and a check of the recognizer

The extra-generation test $T_{h+2}(v)$ requires $2^{h+3}-1$ distinct holders. At earlier sizes it cannot pass regardless of the draw. Arbitrarily long finite prefixes can also keep using two names from the newest maker, giving coincident parents at every birth. Such a prefix is legal. Reserve one zero and one one among each holder's unspent names to suppress the constants and choose a third unspent bit at the last holder to contradict total odd parity. Each such finite prefix has positive probability under the specified draw. The theorem gives an almost-sure density for this weighting and does not establish an optimal logarithmic-height constant.

For a reproducible finite check I kept a chronological list of six available fresh slots at the seed and four per subsequent holder, reserving two private slots at every holder. I used Python's integer seed 418 and sampled two distinct indices uniformly from this list, removed them in decreasing index order, then appended the four new slots. Every prefix produced this way is legal by the same mixed-private-pin argument. This construction samples a restricted set of pairs and serves only to exercise the deterministic tests. With $a=0.39$ the 12-holder pilot took 0.0003 seconds. Through 4,096 holders the recognizer accepted 2,802 joins with maximum appended height three. The complete extra-generation test passed at 1,728 centres. Checking connectivity and recounting all internal links and outside suppliers verified the tree sizes and supply caps for every stored witness and every clean complete centre. The largest stored witness had 73 holders and the longest actual parent path had 52 links. The check with connectivity verification took 0.24 seconds under a 192 MiB limit.
