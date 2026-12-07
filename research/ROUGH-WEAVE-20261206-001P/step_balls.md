# Equal local accretion gives at least exponential step balls

Start with the single written knot $ABC$. Count $n$ additional writes. Each distinct legal unordered triple gets one slot. A fresh name at a given singly held pair has one spelling for this count. Distinctions persist, and two distinctions that share a written knot continue to share one. Let $B_r(o)$ be the distinctions reachable from $o$ using at most $r$ successive co-knotted pairs in the union of the finite stages. [Registered local rule and weighting](../ROUGH-WEAVE-20261206-001/instrument.md)

**Theorem.** With probability one under this weighting, for every distinction $o$ of the union,

$$
  \liminf_{r\to\infty}\frac{\log |B_r(o)|}{r}\ \geq\ \frac{1}{10\mathrm e}.
$$

The logarithm is natural. The same bound holds when the starting set consists of all three seed names. This is a lower bound on growth at all sufficiently large radii. The exact rate and any upper exponential bound are separate questions. The proof uses only the order of actual writes.

## 1. The menu at a finite stage

Every three pairwise co-knotted names already form a written knot. This holds at the seed. A fresh $p$ on $uv$ is co-knotted only with $u,v$ at birth. An old closing across $x$, whose two singly held partners are $a,b$, adds the missing pair $ab$. The rule requires that $x$ be the sole old name co-knotted with both $a,b$. Thus the sole newly pairwise co-knotted triple is the written $axb$. The alternative with all three pairs already present cannot be a new write by the induction hypothesis.

The singly held pairs remain a single simple cycle, the selvage. A fresh write replaces $uv$ on the cycle by $up,pv$. An old closing replaces $ax,xb$ by $ab$, with $ab$ previously absent. At length three that outer pair already exists. At length four the fourth name also shares a knot with each of $a,b$. Each allowed change therefore preserves the simple cycle and leaves a nonempty fresh menu. Every name on the cycle has precisely two singly held partners.

Let $N$ count the singly held pairs, equivalently the names on the selvage. Let $U$ count the names holding just one written knot. Every such name is on the selvage. Precisely $N$ fresh triples are offered. The missing outer pair uniquely determines the center of an old closing. Its center holds at least three knots, and each center offers at most one old triple. Writing $C$ for the number of distinct old triples and $T$ for the whole menu size gives

$$
  0\leq C\leq N-U,\qquad T=N+C,\qquad N\leq T\leq 2N.
$$

The counting argument below also applies if some old closings are further refused while every fresh offer is retained.

## 2. The number of singly held pairs grows linearly in writes

Sum the one-write change $\Delta$ over all $T$ slots in the current menu. Each fresh write has $\Delta N=1$, and each old closing has $\Delta N=-1$, so $\sum\Delta N=N-C\geq U$.

Each fresh write creates one name counted by $U$. It removes from that count whichever endpoints previously held just one knot. Each of the $U$ names can be an endpoint at exactly two fresh offers. The fresh offers therefore contribute $N-2U$ in total. An old closing can remove such a name only at one of its two outer positions. For any one-knot name, the closing center would have to be one of its two singly held partners. Across all old slots it can be removed at most twice. Hence

$$
  \sum\Delta U\ \geq\ N-4U.
$$

Weight the two counts together by $W=N+U/4$. Equal weighting of distinct triples gives the conditional drift

$$
  \mathbb{E}[W_{n+1}-W_n\mid\mathcal F_n]
       \ \geq\ \frac{U+(N-4U)/4}{T}
       \ =\ \frac{N}{4T}\ \geq\ \frac18 .
$$

A fresh change in $W$ lies between $3/4$ and $5/4$. An old change lies between $-3/2$ and $-1$. Subtract the successive conditional means of these changes and let $M_n$ be their running sum. Its mean-zero increments have absolute value below $3$ and are pairwise orthogonal in mean square. Thus $\mathbb E M_n^2\leq 9n$. At indices $n=k^2$, Chebyshev's inequality gives $\Pr(|M_{k^2}|>\epsilon k^2)\leq 9/(\epsilon^2 k^2)$, a summable bound. For every positive rational $\epsilon$ there are almost surely only finitely many such exceedances. Between successive squares the changes in $M$ sum to at most $3(2k+1)$ in absolute value. It follows that $M_n/n\to0$ almost surely, and hence that

$$
  \liminf_n\frac{W_n}{n}\geq\frac18,\qquad
  \liminf_n\frac{N_n}{n}\geq\frac1{10}
$$

because $W_n\leq5N_n/4$. The argument applies from the first write, including the seed with $N=U=3$.

## 3. All names present by write $n$ are within logarithmically many steps of the seed

Use a number $h$ on each name to count a particular route to the seed. Give the three seed names number $0$. When $p$ is first written on $uv$, set $h(p)=1+\min(h(u),h(v))$. Following the endpoint with the smaller number produces a route of $h(p)$ co-knotted steps to the seed. Later writes preserve this route and can shorten the least step count. Old closings add no names. These numbers are proof data. No write reads them.

Put $w(v)=\exp(h(v))$ and let $S_n$ be the sum of $w$ over **every** name present by write $n$, including names off the selvage. A fresh write on $uv$ adds $\mathrm e\min(w(u),w(v))\leq\mathrm e(w(u)+w(v))/2$. Each name on the selvage occurs in two fresh pairs. Consequently the sum of all possible increases in $S_n$ over the whole menu is at most $\mathrm e\sum_{v\text{ on selvage}} w(v)\leq\mathrm e S_n$. On dividing by $T_n$,

$$
  \mathbb E[S_{n+1}\mid\mathcal F_n]\leq S_n(1+\mathrm e/T_n).
$$

Let $P_0=1$ and $P_n=\prod_{j=0}^{n-1}(1+\mathrm e/T_j)$. The nonnegative $Y_n=S_n/P_n$ has conditional mean at the next write at most $Y_n$. For $K>0$, stop this process at the first $Y_n\geq K$, or at write $m$ if that comes first. Summing the conditional-mean inequalities up to this bounded stop gives $\Pr(\max_{n\leq m}Y_n\geq K)\leq S_0/K$. Letting $m$ and then $K$ increase shows $\sup_nY_n<\infty$ almost surely.

Fix a history satisfying this bound and the conclusion of section 2. For any $c<1/10$ with $c>0$, eventually $T_j\geq N_j\geq cj$. Therefore

$$
  \log P_n\leq\sum_{j<n}\mathrm e/T_j
             \leq O_c(1)+(\mathrm e/c)\log n .
$$

The constant can depend on the history. Because $\max_v h(v)\leq\log S_n\leq\log P_n+O(1)$, taking $c\uparrow 1/10$ gives

$$
  \limsup_{n\to\infty}\frac{\max_{v\text{ present by }n}h(v)}{\log n}
     \leq 10\mathrm e .
$$

## 4. Passing from write count to step balls

If $F_n$ is the number of fresh writes, then $N_n=3+2F_n-n$. The number of names is $3+F_n=(n+N_n+3)/2\geq n/2$. Fix any $\eta>0$. By section 3, eventually every one of those names is within $(10\mathrm e+\eta)\log n$ co-knotted steps of the seed. For an integer radius $r$, take $n=\lfloor\exp(r/(10\mathrm e+\eta))\rfloor$. The seed ball contains at least $n/2$ names for every sufficiently large $r$. Taking logarithms, dividing by $r$ and sending $\eta\downarrow0$ proves the bound. Each seed name is at most one step from each other seed name. Each distinction $o$ ever written has a finite route to the seed, so changing the center to $o$ costs only a fixed additive number of steps in the same history.

## Controls

After $ABC,ABD,BCE,ACF$, precisely six fresh triples and three old closings are offered. A fresh write adds one to $W$, and an old closing subtracts $3/2$. The mean change under equal written triples is $1/6$. Giving each old triple two slots for its two paying pairs instead gives $-1/4$. The positive drift inequality in section 2 depends on the registered weighting. The control settles the sign on this state only.

There is also a legal infinite history consisting of the triples $\{i,i+1,i+2\}$ in order, starting at $i=0$. Each next write is fresh on the most recent pair $\{i+1,i+2\}$. In its union two different names share a knot precisely when their numerical labels differ by one or two. The radius-$r$ ball of name $0$ has exactly $2r+1$ names. Every finite prefix of this history has positive probability under the registered weighting. Thus the almost-sure conclusion permits individual legal histories of different growth.

**Finite checks.** A separate literal reader inspected every birth-ordered history through seven written knots, giving 40,912 current menus. Recounting the 404,847 listed child states checked both drift identities through the children with eight knots. The reader also verified the route bound against actual shortest co-knotted paths. At each integer threshold for $h$, the number of fresh pairs with both numbers at or above the threshold was at most the number of such names. Summing these inequalities with consecutive differences of $\exp(h)$ checks the weight bound exactly, without floating-point arithmetic. The four-knot change of weighting gave the two stated signs, and the 61-knot linear control reproduced every complete ball through radius 31. These finite checks exercise the inequalities used in the symbolic argument. [Literal reader](check_step_balls.py) · [Counts and controls](step_ball_checks.json)
