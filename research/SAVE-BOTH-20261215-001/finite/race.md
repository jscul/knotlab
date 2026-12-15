# Independent check of the large ordinary renewal race

[Order-statistic calculation](race.py) · [Original recursion](../delays/odds.py) · [Tracked population law](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)

Take an ordinary source that pays one name from a triple $X$ and one from an ordinary group of size $r+1$, $2\le r\le5$. The residual $Y$ starts at size $r$. The newly issued six is $W$. We seek the probability that $Y$'s last single, which leaves its opposite pair at size two, comes after every name of $W$ has been spent. These are the limiting probabilities for large ordinary parts with a vanishing proportion of untracked names, using uniform eligible first name followed by uniform legal partner. All outside work remains in that drawing.

## Where the final waiting rate comes from

Use the auxiliary time in which a part of size $s$ pays at rate $s$. An unordered pair then has rate $2/(s-1)$. While $k$ original names of $W$ are together in the growing part, each pays against an unmarked ordinary partner at rate tending to two. The rate of a simultaneous touch on bounded marked sets is $O(1/s)$. The rate of using an untracked partner is $O(U/s)$ for $U$ untracked names. Thus until one of the two rosters reaches size two, the rates of their single touches tend to $2k$ and $2r'$, where $r'$ is the current size of $Y$. The independent exponential limits apply on any fixed time interval along the controlled large-part regime.

After the fourth single on $W$, its last two members form a separate opposite pair. The part of size two pays at rate two, through its **one** legal unordered pair. Both names disappear at the same payment. The four single waits followed by this one joint wait therefore have rates $12,10,8,6,2$, or $6,5,4,3,1$ if auxiliary time is multiplied by two. Treating the two names as independent clocks after separation would incorrectly charge them in two different payments. The redraw after this independent redemption does not enter the original $W$ roster.

In the rescaled time let $L(m)$ be the Laplace transform of $W$'s full-spending time. The product of the five one-wait transforms is

\[
 L(m)=\frac{360}{(6+m)(5+m)(4+m)(3+m)(1+m)}.
\]

At time $t$, $Y$ has yet to reach two precisely when at least three of $r$ exponential rate-one lifetimes exceed $t$. This is a binomial survival probability with parameter $e^{-t}$. Average it at the full-spending time of $W$. This calculation uses a product of transforms and a binomial expansion, independently of the earlier next-payment recursion.

| Starting remainder $r$ | Transform expression | Limiting probability |
| --- | --- | ---: |
| 2 | The departure already happened | 0 |
| 3 | $L(3)$ | $5/168$ |
| 4 | $4L(3)-3L(4)$ | $8/105$ |
| 5 | $10L(3)-15L(4)+6L(5)$ | $17/132$ |

## What the new partner can carry

On a successful ordinary route the terminal payment crosses the remaining triple of $Y$ with one other mixed group. In the actual history its last two members become independent and lose their meetings with the continuing part. A legal rival for the source is a cross of one name from each of two otherwise untouched old ordinary groups of size at least four. Their residual groups remain mixed and can fit either parity. In the changed tape the original source payer in $Y$ has remained idle, so the same terminal cross leaves a mixed **triple**. A watched surviving $Y$ name can still flip together with a name in a spare residual group by keeping the two other letters in each group opposite. This works before and after the terminal payment on the changed tape, and before it on the actual tape. At the source itself, an analogous watch uses a surviving $X$ name and a spare name. If the actual $X$ pair pays along the way, its matched payment in the still-mixed rival triple issues the same independent even six. Equal reverse fillings at that payment would make the old triple constant when the unused letter is fixed. The corresponding $W$ redemption pays the two original surviving $W$ members on both tapes. These checks use the same named inputs and permit unrelated work through the shared ordinary predicates. A literal omission would remove $W$'s later inputs.

The two reserve groups are chosen only to witness the single-change test after the actual draws. They do not select a birth. Along a surviving large ordinary collection, the number of possible initial reserves of sizes at least four diverges. On any fixed auxiliary interval one can first track finitely many candidate reserves, then take the large-part limit. Their no-hit indicators converge to independent indicators with survival $e^{-2sT}$ for size $s$ over time $T$. Indeed the rate of a joint hit on finitely many monitored names is $O(1/s_{\mathrm{part}})$, and each one's total rate is two before its first hit. Increasing the finite reserve sample size gives two untouched candidates with probability tending to one. One can then increase $T$ to cover the waiting time in the displayed race. A fixed predesignated rival need not survive the same tape. [Checked literal spare-rival replays](../../OLDER-CAUSES-20261215-001/menus/check.md)

The terminal payment is itself a cross from a triple. If its other group has size $s\ge4$, its remainder has size $s-1$, and the terminal payment has a new ordinary six. This is the starting form of another race. A size-three partner also separates, leaving no attached remainder to renew the race. The next partner is uniform among names in the large part at the terminal draw, so the relevant mix of group sizes is by names. Only one physical success is counted when two triples pay together.

Let $v$ be the right population eigenvector, normalized arbitrarily, and $q_s=s v_s/\sum_t t v_t$. The polynomial and first three eigenvector rows give

\[
\begin{split}
 \lambda&=3.495289338686\ldots,\\
 (q_3,q_4,q_5,q_6)&\simeq(0.1261776653,0.1996822401,0.2869256407,0.3872144539).
\end{split}
\]

The chance averaged over the partner of the **already designated triple** at a renewal is

\[
 \rho=\sum_{s=3}^6 q_s p_{s-1}=0.07767245316442806925\ldots.
\]

If the initial source is sampled from two ordinary endpoints **conditional on at least one being in a triple**, the chance is instead $2\rho/(2-q_3)=0.08290268690606055562\ldots$. The conditioning denominator is $2q_3-q_3^2$, and the case of two triples has probability of continuation zero. These two sampling conventions are distinct. The calculations agree with the existing recursion and average. They apply to the large ordinary setting and establish an available renewal form over any fixed number of steps in that limit. A survival or extinction theorem from one arbitrary finite loss would require control of departures from that setting.

The exact transform and a rational bracket for the eigenvalue and averages ran in 0.01 seconds at 11,480 KiB under a 512 MiB address cap. Reproduce with `python3 -B research/SAVE-BOTH-20261215-001/finite/race.py`.
