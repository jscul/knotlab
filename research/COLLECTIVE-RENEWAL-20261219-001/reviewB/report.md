# What a continuing part retains

**Independent verdict.** On every surviving ordinary tracking launch, the proposed disjoint description holds after a finite random rank. Its local size and exact missing-word count suffice to recover the whole local table up to renaming. Even the separate total sign can be omitted at these late cuts. The occupation law of the three guard counts on the clock $\sum 1/N$ is a product of Poisson distributions. Ordinary births and first uses give its rates. The limit concerns one continuing part on the free process. [Registration](../preregistration.md)

## Removing the old arbitrary predicate

Write $M(V)$ for requiring both letters on $V$. At a finite launch the table has one fixed total parity, ordinary mixed groups and an arbitrary predicate on the remaining names. The old tracking theorem gives part size $c\sim L n^\alpha$, $L>0$, and at most $m=O_\omega(\log(n+2))$ names outside its tracked groups on survival. The chance of using two such names at one draw in this part is $m(m-1)/[N(c-1)]$, where $N=8+4n$. The sum is finite on survival. Hence there is almost surely a last such payment, by stopping at deterministic bounds and taking their countable union. This last time is used to understand the realized tail, never to condition a transition on survival. [Physical group sizes](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) · [Two-untracked bound](../../../proofs/CHANGING-PARTNERS-20261219-001C/CHANGING-PARTNERS-20261219-001C-P001_reuse/proof.md)

At a cut after that payment write $B(z)$ for the remaining legacy predicate. Beside it keep ordinary groups, free single names and disjoint guards

$$
C_r(R,U)=M(U)[M(R)\ \text{or}\ \pi(U)=0],\qquad |R|=r,\quad |U|=6.
$$

The following updates come from requiring both old fillings at the same surviving word.

- A double inside one ordinary group of size $s$ makes $C_{s-2}$, with $U$ newly born. At $s=3$, $R$ is a singleton and cannot mix. It becomes free and the new $U$ separates as mixed even.
- A crossing of ordinary groups shortens both and issues an ordinary six. A mixed remainder of two separates as an opposed pair.
- A crossing of an ordinary name with $R$ requires the guard for both old values of the used $R$ name. This shortens $R$ by one. At $r=2$ the remaining singleton is free and the *already present* $U$ separates as an even six. A crossing with $U$ requires a mixed five and forces $R$ mixed because both old $U$ signs occur. Thus $R$ becomes ordinary for $r\ge3$ and an independent opposed pair for $r=2$. Both crossings shorten the ordinary partner group and issue an ordinary six.
- With a free name only the ordinary partner group shortens and a new six appears. With a legacy name, replace $B$ by requiring both values of that name at the same remaining $z$. There is no new variable of $B$. Any detached factor of the surviving legacy condition can be fixed at a supporting word and its fixed parity subtracted. All recognized guard variables and free singletons stay in the continuing part until an explicit release: each can change at some fixed setting of the other letters in its local predicate, and an ordinary group supplies the compensating reversal for the total.

These updates need no assumption that legacy names can all be universally eliminated together. Some may leave the part before they pay. Every initial physical name is eventually used, and detached parts never rejoin. Thus the original finite list $z$ disappears from the continuing part. Its residual condition is a nonempty scalar. Ordinary groups exposed by discharging guards add to the old tracked groups. Their names belong to the old untracked inventory, so the refined ordinary counts $A_s$ differ from the old $X_s$ by at most $O_\omega(\log n)$. Any future pair avoiding *all* refined ordinary groups also avoids all the old tracked groups. This justifies the use of the original summability bound with the refined description. The recognition of free and guarded pieces is a statement about the one total and the full missing table, irrespective of an ordering of names in a stored list. [Two restorations](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another)

## Reconstructing a local table

Let $f$ count free names and $G_r$ count $C_r$, $r=2,3,4$. There are eventually many ordinary triples and fives, so an unused odd-sized ordinary group balances the two total parities exactly by complementing its word. At either total, for the local number $H$ of **words** one has

$$
2H=2^f6^{A_3}14^{A_4}30^{A_5}62^{A_6}184^{G_2}432^{G_3}928^{G_4}.
$$

An individual guard contributes $30\,2^r+32(2^r-2)$, since even mixed $U$ admits all $R$ words and odd $U$ requires a mixed $R$. The valuations at $7,5,31,23,29$ give $A_4,A_5,A_6,G_2,G_4$, respectively. Remove these counts from the size and their factors from $2H$. Call the residual size $c'$ and the residual valuations $e_2,e_3$. Then

$$
e_3=A_3+3G_3,\qquad c'-e_2=2A_3+5G_3.
$$

Hence $G_3=2e_3-c'+e_2$, followed by $A_3=e_3-3G_3$ and $f=e_2-A_3-4G_3$. A word count alone admits the formal trade $432=2\cdot6^3$; the two sides use different numbers of names. This factor identity by itself makes no assertion about reachability of every multiplicity vector. Against the reference that retains each $M(U)$, the ordinary groups and the total but frees every $R$, the word fraction is $(23/31)^{G_2}(27/31)^{G_3}(29/31)^{G_4}$.

**The total is also determined.** Put $b=\sum_s A_s+2\sum_rG_r$. Each guard needs at least two ones and can attain two, each ordinary group needs one, and all free names may be zero. If the physical total were $b\bmod2$, every minimum word of this part would have exactly one one in every ordinary group. Choose names in two different ordinary groups. They can pay, yet no two local minimum words could exchange just those letters. This contradicts the reached rule that a permitted pair has two opposite **minimum** witnesses. Independence of the other parts makes whole minimum witnesses local minima. The sign is therefore $1+b=1+\sum A_s\pmod2$, and the actual local minimum is $b+1$. This use of reachability matters: the two abstract choices of total have equal word counts here.

For clarity, the minimum witness rule has a short derivation. At whole rank $n$ a missing word has at least $k=n+2$ ones since reversing a mixed issue using $00$ or an opposite pair loses at least one one per step, and the mixed even seed needs two. For a payable pair form one cell from the payers and singleton cells elsewhere. At least one tuple of cell parities has its full product in the missing table. Reverse the past births through this product, joining cells touching a reversed issue and restoring the payers at charge one plus the sum of the joined charges. Mixing on the issue can be guaranteed by one equation, either an odd charge on a wholly contained even cell or distinct charges on two wholly contained odd cells. Absent both witnesses one constant extends by filling the exterior of every crossing cell. Keep one such equation at each step and a mixing equation and total parity at the seed. All $k$ or fewer affine equations suffice for viability. Every solution has at least $k$ ones, since one one per odd cell gives an old missing word. A column basis therefore has size $k$ and the target uses every basis column. In basis coordinates every column equals a basis column: none is zero by the total row, and a column with at least two ones would save a basis column. The solutions thus have odd sum on each of $k$ column classes. Choose the payer cell as sole one of its column class and use one other representative per remaining class. The two opposite fillings give the required two minimum words. [Previously established minimum witness rule](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md#what-it-gives-growth)

These counts specify a unique table up to permuting names and permuting equal types of guards. In fact the actual interchangeable classes are the ordinary groups, each $U$, each $R$, and one free class when nonempty. For an ordinary group or $U$, choose its marked letter as its only one and a tested external letter zero; transposing destroys mixing. Make a paired $R$ mixed where required. For a guarded $R$ against a free name or another $R$, set its $U$ odd, use its sole one at the marked letter and zero on the other mark. A spare ordinary group adjusts total. Transpositions inside each listed class preserve the table. Knowledge of their sizes is redundant given $c,H$ on the actual late form. Named prediction still needs placement, and a whole-system next-draw price needs the global roster size. Arbitrary reached parts can violate sufficiency: the established four-family comparison has local size 144, the same odd total, local word count and interchangeable sixes, yet only the $10,2,9,3$ allocation can gain 16 parts in one draw. The $11,1,6,6$ allocation cannot. [Reached counterexample](../../../proofs/OPEN-PRODUCTS-20261219-001C/OPEN-PRODUCTS-20261219-001C-P001_renewal/proof.md#match-the-first-three-counts)

## The occupation law and actual releases

Measure elapsed time by $T_n=\sum_{j<n}1/N_j$. Write $g=\sum_s s A_s$ and $p_s=\lim A_s/c=v_s/\sum_j jv_j$ on a surviving launch. For $r=2,3,4$, arrival of a guard from an ordinary double has conditional probability

$$
\frac{(r+2)(r+1)A_{r+2}}{N(c-1)},\qquad \beta_r=(r+2)(r+1)p_{r+2}.
$$

A tracked partner meeting $R$ or $U$ of any existing guard has per-guard probability $2r g/[N(c-1)]$ or $12g/[N(c-1)]$, counting both payer orders. Here “tracked partner” includes every refined ordinary group. The first event moves $r$ to $r-1$ or ends it at $r=2$; the second ends it. Omitted nonordinary-pair probabilities sum to a finite amount on the stated tail. The limiting rates per unit $T$ are therefore immigration $\beta_r$, shortening $2r$ and ending by a $U$ touch at rate 12 in every stage. The balance means are

$$
d_4=\beta_4/20,\qquad d_3=(\beta_3+8d_4)/18,\qquad d_2=(\beta_2+6d_3)/16.
$$

Here is an occupation proof needing only convergence of the ordinary proportions. Apply all conditional estimates on experiments that stop on leaving the normal description or on a forbidden nonordinary pair; use every deterministic finite starting rank and initial description. A surviving tail is covered by one of these countably many experiments. The compensator of exceptional steps is summable there. For an indicator of conditional probability $p_j$ with cumulative compensator $C_n$, the sum of conditional variances of the centered increments divided by $(1+C_{j+1})^2$ is finite, by telescoping. Martingale convergence and summation by parts give count $C_n+o(C_n)$ if $C_n$ diverges and finitely many events otherwise. This comparison is simultaneous for the finitely many event types.

Let $K=G_2+G_3+G_4$. Total arrivals divided by $T$ tend to $\sum\beta_r$. Every $U$ discharge consumes a guard, and its compensator is the sum of $12K g/[N(c-1)]$. Consequently $T^{-1}\sum K/N$ is bounded almost surely, as $g/(c-1)\to1$. This gives tightness of the empirical occupation measures. Also $K_n/T_n\to0$: if $K_n>\epsilon T_n$ arbitrarily late, in a final interval of length $\delta T_n$ there were at most $(\delta\sum\beta_r+o(1))T_n$ arrivals. Choose $\delta$ small. Then $K$ was at least $\epsilon T_n/2$ throughout that interval, contrary to the bounded time average. Balancing actual arrivals, shortenings and discharges stage by stage now gives $T^{-1}\sum G_r/N\to d_r$. This step is needed for unbounded observables. Weak convergence of occupations alone would not justify a release rate.

For each finitely supported function $v$ of the three counts, telescope $v(G)$ along the process. Its compensated martingale divided by $T$ tends to zero, since its conditional variance is bounded by a constant times the jump probability, whose sum is $O_\omega(T)$ by the preceding estimate. Localization or division by its accumulated variance gives the same martingale strong law. Off exceptional steps, the rates just computed converge on the finite set of states from which a one-jump change in $v$ is possible. Every subsequential occupation limit $\mu$ thus annihilates the generator of the stated immigration, shortening and discharge process. Its first moment is finite by the uniform bound.

To see uniqueness, let $F(z)=\mathbb E_\mu\prod_{r=2}^4 z_r^{G_r}$ for $0<z_r<1$ and $z_1=1$. Cut off this bounded test on finite sets and pass to the limit using $O(1+K)$ domination for the generator. The resulting equation is

$$
0=F\sum_r\beta_r(z_r-1)+\sum_r[12(1-z_r)+2r(z_{r-1}-z_r)]\,\partial_rF .
$$

Solve along $z'_r=12(1-z_r)+2r(z_{r-1}-z_r)$, with $z_1=1$. These are the generating functions for one surviving guard which can only shorten or die. They tend exponentially to one. The derivative of $\log F$ along this solution is $\sum\beta_r(1-z_r)$, so its terminal value $\log F(1)=0$ determines $F$ uniquely. Substitution gives $F=\exp(\sum_r d_r(z_r-1))$. Every weak subsequential limit is this same product Poisson law. Every finite triple has strictly positive limiting occupation, including zero and triples with arbitrarily large counts.

The actual rate of releasing an intact *previously present* even six is $4d_2$ per unit $T$. Its qualifying next-draw price is $4G_2g/[N(c-1)]$ if the partner of the size-two remainder must be ordinary. There is also an exact price with **any** outside partner. For one fixed $C_2$, either of its two $R$ names crossing to any of the $c-8$ names outside that guard forces $U$ even: both restorations must mix $R$ if $U$ were odd, which its single remaining letter cannot do. At even $U$ the guard drops and fixed parity separates $U$ completely. A double on $R$ permits odd $U$ at an even fresh issue. A payment using $U$ consumes one of its names. A payment outside the guard leaves odd $U$ possible, since a spare ordinary group can still fit the total. For $r=3,4$ a single outside cross leaves a possibly mixed remainder and an internal $R$ double still permits opposite restored letters and odd $U$. Thus the expected number of these old six releases on the next whole draw is $4G_2(c-8)/[N(c-1)]$. To price *at least one*, subtract $8\binom{G_2}{2}/[N(c-1)]$ for crossing the two remainders of two distinct such guards. The finitely many realized nonordinary pairs do not change the asymptotic rate. A $U$ cross to outside that same stage releases its intact opposed pair instead, at rate $12d_2$. A double inside an ordinary triple releases its *new* six immediately at rate $6p_3$.

The collective counts recur with bounded limiting means while every particular guard is consumed. The exact future of the local table follows the ordinary growth law, including possible histories leaving this form. The Poisson statement is a weighted time occupation along a single surviving launch, with no independence of consecutive readings or of guards in the exact finite-time kernel asserted.

Independent mathematical audit by GPT-6.2 Astra at maximum effort. No simulation was required.
