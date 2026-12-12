# The excess under uniform six-name pairs

**Standard statement.** Count the seed in the size $n$. Draw uniformly among the distinct eligible unordered pairs of the [six-name law](../instrument.md). Let $D_n$ be the largest K1–K3 list of original physical names minus the $2n+4$ once-used names. Put $d(n)=\log\log n/\log\log\log n$ for sufficiently large $n$, with natural logarithms. Then almost surely
$$
 \frac23\ \le\ \liminf_{n\to\infty}\frac{\max_{j\le n}D_j}{d(n)}
 \ \le\ \limsup_{n\to\infty}\frac{\max_{j\le n}D_j}{d(n)}
 \ \le\ 4.
$$
There are infinitely many returns to $D_n=0$ on the same history. The coefficient of the maximum remains open.

At prescribed sizes, the excess is uniformly tight. For every $0<\theta<1/4$, there is $C_\theta<\infty$ such that $\Pr(D_n\ge u)\le C_\theta\exp(-\theta u\log u)$ for $u\ge2$, uniformly in $n$. In the other direction, for absolute $C$ sufficiently large, $k\ge1$ and $n\ge C(k+1)$ one has $\Pr(D_n\ge2k)\ge \exp[-3k\log k-Ck]$. The probability of zero is also bounded below by a positive constant at every sufficiently large prescribed size. These statements concern complete projected relations passing K2. A single word whose own one-pin omissions extend can belong to a relation that fails K2. The latter comparison in the [additional instrument](../extension.md) has its own width.

**Nearest known result.** The [family maximum](../../SIX-CHOICES-20261211-001/maximum.md) gives a sharp coefficient for the largest active menu at six. Several sets that leave that menu retain physical names and can still contribute to an earlier reading. Here both the charge for those names and a lower witness for the actual width are needed.

## Charging the excess to live physical names

Use $G$ for the multigraph of written knots and twice-used names, retaining multiplicities. For a connected ordinary side $S$ of a bonding cut, the gain is
$$
 |\partial S|-(2n+4)=2\bigl(e(O)+e(O,S)\bigr)-6|O|,\qquad O=V(G)\setminus S .
$$
The [physical-binding theorem](../../BOND-WIDTH-20261211-001/bonds.md#allowed-assignments-first) gives these and only these lists when the side containing the outside is connected. In particular $S=V(G)$ gives gain zero. By the [interface bound](../extreme/proof.md#charging-the-names-incident-to-omitted-holders), at most four names at a holder $v$ lead into any one component of $G-v$. The connected missing-word certificate, including the two constant exceptions, is needed for this bound.

Let $Z$ be the holders with four shared names and connected $G-v$. For any omitted articulation $v$, package $v$ with all components of $G-v$ away from $S$. Packages are nested or disjoint. Indeed every path from the package of $v$ to $S$ passes through $v$. If a vertex belongs to two packages, the earlier of their two roots on a simple path from that vertex to $S$ must itself reach $S$ through the other. Otherwise concatenation gives a path avoiding the second root. This puts the entire first package inside the second. Take maximal packages. A package of $j$ holders has $j\ge2$, at most $2(j-1)$ internal names by birth order, and at most four attachments, all through its root to the component containing $S$. Charging to it every internal name and every outgoing name gives a contribution of at most
$$
       2[2(j-1)+4]-6j=4-2j\le0 .
$$
Each remaining omitted holder is a nonarticulation. Its degree is at most four; it contributes at most zero on this same charge unless it belongs to $Z$, when it contributes two. Names between packages or between remaining omitted holders may have been charged twice, which only increases this upper estimate. Consequently $D_n\le2|Z|$. This bound alone need not be attained because deleting several individually eligible holders may disconnect the retained side.

Mark the seed and every maker born on a draw in the continuing family of the [six-name classification](../../SIX-CHOICES-20261211-001/proof/proof.md#every-update). Let $L$ count **all currently once-used names of marked makers**, including names now outside that family. A maker born on an outside draw has its four fresh names in a separate outside plain quartet. If it has degree four now, exactly two of those names were used. Their first use took both to a single child, giving that child a separate outside quartet. All further descendants of this child can use only names in their own resulting outside sets. The child has no route to the older history when its maker is removed. Thus every member of $Z$ is marked. Its two loose names are distinct from the two at every other member, so
$$
                         0\le D_n\le 2|Z|\le L .
$$

## A uniform tail for the live names

Write $F$ for the current size of the continuing family and $Q$ for the total number of offered pairs. Every continuing name is marked. The [exact menu and draw bounds](../../SIX-CHOICES-20261211-001/probability/proof.md#the-menu-used-in-the-probability-calculation) give
$$
   6\le F\le L,\qquad n+2\le Q\le \binom F2+\tfrac52(2n+4-F).
$$
A family draw consumes two marked names and introduces four, so $L$ increases by exactly two. The size $F$ increases by at most two. A draw between different constituent sets resets $F$ to at most ten. At most $5F/2$ within-set pairs can avoid that reset, because every constituent set has size at most six. On an outside draw no marked name is born and $F$ stays fixed. At least $(L-F)/2$ outside offers consume a marked name, since every outside name has a partner and each offer accounts for at most two names.

Fix $\theta<1/4$, $\theta>0$, and choose $\delta>0$ with $\nu=\theta(2+2\delta)<1/2$. Put $H=L+\delta F$ and $V(H)=\exp(\theta H\log H)$. An increase at one draw is at most $2+2\delta$, giving $V(H')/V(H)\le C H^\nu$. A decrease of at least one gives ratio at most $1/2$ for sufficiently large $H$. At a cross-set reset $H'-H\le 2+\delta(10-F)$, so a reset decreases $H$ by at least one whenever $F$ exceeds a fixed $f_\delta\ge12$. When $F\le f_\delta$ all family offers together number at most a constant. Otherwise at most $5F/2$ of them can increase $H$, while at least $F(F-6)/2$ reset it. For large $H$, summing over the equally weighted offers therefore gives
$$
 Q\left(\frac{\mathbb E[V(H')\mid{\cal F}_n]}{V(H)}-1\right)
 \le C_\delta(1+F)H^\nu
     -c\bigl(F^2{\bf1}_{F>f_\delta}+L-F\bigr)
 \le -c'(H+F^2).
$$
For the last step use $H=(L-F)+(1+\delta)F$, absorb bounded $F$, and use $F\sqrt H\le(F^2+H)/2$ and $\nu<1/2$. No independence of the two counters is used. At bounded $H$ the expected positive increment in $V$ is at most $C/Q$, since only a bounded number of offers can increase it. Adjusting the constants gives, at every size,
$$
 \mathbb E[V(H_{n+1})\mid{\cal F}_n]
 \le (1-c_0/(n+1))V(H_n)+C_0/(n+1).
 \tag{1}
$$
At sufficiently large $H$ the additive term can be omitted. Induction gives $\sup_n\mathbb E V(H_n)<\infty$ and hence the claimed tail for $D_n$.

Stopping (1) on first reaching $H\ge u$ and discarding its negative term gives
$$
 \Pr(\max_{j\le n}D_j\ge u)
 \le \Pr(\max_{j\le n}H_j\ge u)
 \le [V(H_1)+C_0\log(en)]e^{-\theta u\log u}.
$$
At $n_j=\lceil\exp(2^j)\rceil$ use $u=(1+\epsilon)d(n_j)/\theta$. The failures are summable over $j$, and $d(n_{j+1})/d(n_j)\to1$. Monotonicity of the maximum and a countable choice of $\epsilon\downarrow0$, $\theta\uparrow1/4$ give the coefficient four above.

There is a deterministic level $B$ reached from above infinitely often in the sense $H_n\le B$ at arbitrarily late sizes. Outside the sublevel the additive term in (1) is unnecessary. Starting at any fixed time $s$, the expected value on paths staying above $B$ through $t$ is therefore at most $V(H_s)\prod_{j=s}^{t-1}(1-c_0/(j+1))$, conditionally on the prefix. Its limit is zero and $V\ge1$. Take all integer starts. Enlarge $B$ so that also $\Pr(H_n\le B)\ge1/2$ for every $n$, using the uniform moment bound.

## An actual protected increase

Start at a continuing plain quartet made by $A$. The following three required draws are all offered.

1. Use two of $A$'s quartet to make $B_1$. The remainder at $A$ is a continuing pair and $B_1$ supplies a continuing quartet.
2. Use one from that pair and one from $B_1$ to make $C_1$. The two old residual groups have sizes one and three in one paired set, with $C_1$'s fresh quartet alongside.
3. Use the last name of the singleton at $A$ and one more name of $B_1$'s triple to make $E_1$. The last two names at $B_1$ are now a separate ordinary pair, while $C_1,E_1$ have untouched continuing quartets.

Protect the ordinary pair by requiring no use of it until the test is read. Continue from $E_1$'s quartet with the same three draws and protect each new residual pair. Mark just the new $B_i$ for omission. Its four shared names go twice to its retained anchor and once each to $C_i,E_i$. Both later holders also meet that retained anchor directly. All other intervening draws are outside the family and avoid the protected pairs. Thus the graph with all $B_i$ removed stays connected by birth order, the $B_i$ have no mutually shared names, and each is joined to the outside by its two loose names. The remaining ordinary side is a bonding cut of gain exactly $2k$ after $k$ repetitions. This conclusion permits every earlier physical history at the launch.

We bound the probability in numbers of family draws. The next draw in the family or in the currently protected pairs is uniform over the offers there. Until it occurs, other draws preserve all these offers and give them equal individual probability. Such a draw occurs almost surely because the next family draw does. In a postseed state first require one cross between different continuing sets to obtain $F\le10$ and a fresh quartet. Its conditional chance at the next family draw is at least an absolute $p>0$ by the [bounded reset argument](../../SIX-CHOICES-20261211-001/maximum.md#lower-bound). In the three-draw repetitions there are at most $\binom{12}{2}+k$ watched pairs at every requested draw. A particular choice of the required two named inputs at each step suffices. Therefore, from any postseed state, in the next $3k+1$ family draws the probability of a time with $D\ge2k$ is at least
$$
                  q_k=p\,(66+k)^{-3k}.
$$
This uses only a witnessing event under the original draw and permits arbitrarily many untracked outside births.

By the $m$th family draw, disjoint trials of $3k+1$ family draws fail collectively with probability at most $(1-q_k)^{\lfloor(m-1)/(3k+1)\rfloor}$. For $m=2^j$ take $k=\lfloor b\log m/\log\log m\rfloor$ with $b<1/3$. Then $q_k=m^{-3b+o(1)}$ and the failure probabilities are summable. Monotonicity interpolates between these values. The [physical count](../../SIX-CHOICES-20261211-001/probability/proof.md#returning-to-a-bounded-family-and-counting-in-physical-time) is $\Theta(\log n)$ family draws through physical size $n$, almost surely. Taking $b\uparrow1/3$ proves the lower running coefficient $2/3$.

For a prescribed terminal size $n$, start instead at $\lfloor n/2\rfloor$ on $H\le B$. There is already a continuing plain quartet. Divide the rest of the interval into $3k$ windows of lengths differing by at most one. Require exactly one watched draw in each window, the next specified motif draw, with the protection in force through size $n$. While these conditions hold, the family has bounded size at most $\max(B+2,12)$ and the watched ordinary pairs number at most $k$. Thus $cn\le Q\le C_B n$, with at most $C_B+k$ watched offers. For $n\ge C'_B(k+1)$, a window of length $\ell$ has conditional success probability at least
$$
 \ell (C_B n)^{-1}\bigl(1-(C_B+k)/(cn)\bigr)^{\ell-1}\ge c_B/k .
$$
Sum the disjoint events specifying the unique draw position. The same bounds apply after its state update. Multiplying over the windows and including the probability at least $1/2$ of the initial condition proves the fixed-size lower tail.

## Clearing every possible contributor

From any state $H\le B$ after the seed, require a draw between different continuing sets and then a draw between the two odd groups of the resulting paired set. All its old remainders leave the family. The family now consists of the two untouched plain quartets of these two new makers. No earlier marked name is in it. Until clearing is complete forbid any further family draw. Each time an old marked name is still available, require an offered outside pair spending such a name. The new outside maker is unmarked. At most $B$ such draws suffice. Watch the family and all outside components currently containing any old marked name. Their total number of offers is bounded in terms of $B$ throughout, since each such outside component has at most six names. A draw outside them does not disturb a required choice. Uniformity up to the next watched draw therefore gives a common positive conditional probability of completing the clearing.

At the end the only marked makers with loose names are the two untouched quartet makers, both of degree two. Hence $Z$ is empty and $D=0$. From the infinitely many visits to $H\le B$ run successive attempts, resuming at the next such visit after success or first failure. Every attempt ends at a finite physical time almost surely. The conditional probability of avoiding success on $j$ attempts is at most $(1-p_B)^j$ with $p_B>0$, including when started after any fixed attempt number. This gives infinitely many distinct returns. For a prescribed final size use the same last-half windows as above, now with two setup windows and $\lceil B\rceil$ clearing windows. Once all old marks have been spent require no family draw for the rest. All watched counts stay bounded, so this event has a positive probability depending only on $B$ for every sufficiently large $n$.

## Finite physical check

As a check on simultaneous omissions, begin with the seed $A$, use two names to make $B_1$, then cross $A,B_1$ twice as above. The seed starts with six names, so it too leaves a separate ordinary pair after the second cross. Repeat from the newest quartet. I independently enumerated every connected ordinary side with its omitted components connected to the outside. With $k=1,2,3,4$ repetitions, the exact gains were $2,4,6,8$, while $|Z|$ was $2,3,4,5$. Spending the protected pair of the seed and those of all the $B_i$ then gave $D=|Z|=0$ in each case. The one-repeat pilot took 0.0001 seconds and the four sizes with their clearing controls took 0.1303 seconds under a 192 MiB cap. These finite calculations test the cut and the degree count. The tail and recurrence assertions use the stated uniform weighting.
