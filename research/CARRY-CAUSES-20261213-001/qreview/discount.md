# Independent check of the population bound under uniform first names

Fix the finite prefix ending at one loss $h$. Count each later reached loss at its payment, however many literal single-omission paths reach it. I obtain a $\delta>0$ for which the expected count through $n$ further global births is $o_h(n^{1-\delta})$. The same bound holds almost surely. The constants in the subscript may depend on the opening. The exponent can be chosen using the fixed small-part threshold and the uniform estimates alone. This confirms the [population share theorem](../accumulation/share.md) whether or not there is a positive chance of an endless line.

## Where mass is strictly lost

Give each eligible name rate one and choose its partner uniformly. From a whole part of size $a\le b$ use the [strict small visits and exact possible-use lists](../accumulation/all.md). A list of size zero cannot give its first new reached loss. A later cause born in another already separate family cannot first act here. Write $s,k'$ for size and count at a terminal, $L=1+\lfloor b/6\rfloor$, and $k\ge1$ for the entering count. At visit generation $i$, let $U_i,V_i$ sum respectively $s$ and $sk'$ over active visits, each multiplied by $e^{-4t}$ at the time elapsed from entry.

The whole family's size gains four at rate equal to its current size. Freeze each branch at its first visit of generation $i$, banking its discounted size and continuing with the other branches. The remaining discounted size plus the bank has mean at most $a$, first at finite times and then for the terminal bank over all times. This follows directly from cancellation of the drift on the still running mass. Thus $\mathbb E U_i\le a$. Write $\rho=(b+4)/(b+8)<1$. Applying (2) of the linked proof at each individual observed arrival, then summing, gives

$$
\mathbb E V_{i+1}\le \rho\,\mathbb E V_i+C_b\,\mathbb E U_i,\qquad
\mathbb E V_L\le a(\rho^L k+D),\quad D=C_b/(1-\rho).
$$

The constant at a visit has been multiplied by its size as an upper bound. Discount inside one interval can only lower (2). This conditional summation uses the history known at each arrival.

For any fixed integer $K$, there is a uniform strict deficit in $\mathbb E U_L$ when $k\le K$. Each listed cause has its own untouched receipt of six names. An untouched receipt lies wholly inside or wholly outside this family. Keep this family idle for one unit of time. Select one name in each exterior receipt at entry, and give each a latent rate-one alarm. If all the selected alarms ring in that unit, every exterior receipt has been touched by its end. Its selected name either acts at the alarm or has already been spent. The alarm event has probability at least $(1-e^{-1})^K$ and is independent of the entering family's idleness. Exterior receipts may share a menu. Their actual expiry times can be dependent.

There are $r\le L-1$ interior receipts. Prescribe one double on each in turn during the next time unit and no further family service through its end. These are available pairs on disjoint receipts. An untouched six $W$ has section $M(W)F(p(W),x)$. For an old two-name meeting use a fixed mixed even new receipt, which tests the two opposite old input orientations. Both mix $W$. A remaining unwatched letter among its four old survivors fits its initial parity, and the two watched flips then change that parity exactly as in the old witness. Thus the double loses no surviving meeting, for every exterior. This is also the [finite extinction trial](../accumulation/finite.md). Work outside the family can continue. It cannot introduce a new source into this family.

For an explicit positive lower bound set $v=b+4(L-1)$. During the second unit each designated pair has rate at least $2/(v-1)$ while the total family rate is at most $v$. Integrating the prescribed services over their ordered times gives at least $e^{-v}(2/(v-1))^r/r!$. Taking its minimum over the finitely many possible $r$, multiplying by $e^{-b}(1-e^{-1})^K$, gives a common $p>0$.

On this event fewer than $L$ family services have occurred, so there has been no generation-$L$ visit, active or otherwise. At time two the entering list is exhausted and no new local source has been paid. To take the strict deficit in the stopped mass argument, freeze generation-$L$ branches as usual and **retire the remaining family at time two** on the observed event of these exterior touches and prescribed local draws. Its discounted size there is at least $a e^{-8}$. Its retirement preserves every possible future active terminal. It follows that $\mathbb E U_L\le a(1-p e^{-8})$.

## Changing the discount and counting all reached payments

Put $\sigma=\rho^L$, choose $K>2D/(1-\sigma)$, and only then choose $\eta>0$ small enough that $\eta D<p e^{-8}/2$. For $k>K$ the slack in the expected $L$-generation bill relative to $a(1+\eta k)$ is at least $a\eta(1-\sigma)k/2$. For $1\le k\le K$ it is at least $a p e^{-8}/2$. Dividing by the respective opening prices gives a common strict contraction. A superscript $0$ below denotes an undiscounted terminal sum. At active visits $U_i^0\le V_i^0$, and iteration of (2) gives $\mathbb E V_L^0\le(\rho+C_b)^L ak$. For $0<\epsilon<4$,

$$
0\le e^{-(4-\epsilon)t}-e^{-4t}\le
\epsilon t e^{-(4-\epsilon)t}\le {\epsilon\over e(4-\epsilon)}.
$$

The extra bill, using the undiscounted bound, is uniformly a vanishing fraction of $a(1+\eta k)$ as $\epsilon\downarrow0$. Fix a positive $\epsilon$ preserving strict contraction.

The [integrable count of issuing services](../accumulation/finite.md#a-finite-set-of-sizes-that-every-surviving-line-has-to-use) before or at the next strict visits is uniform over bounded openings and all earlier lists. Thus a block of $L$ intervals costs at most a constant times its opening price for discounted reached payments. Use (2) for the finitely many intermediate generations. Summing the contracting block bills pays all later payments. A fixed large opening has finite expected initial service and transfer bills by the same cited result. At a terminal with $k'\ge1$, its new opening price $s(1+\eta k')$ is at most $(1+\eta)sk'$. This covers also chronologies which never reach a small visit and payments where several earlier omissions work.

For the conversion let $I_j$ indicate that the $j$th global birth after $h$ is reached and $T_j$ be its elapsed time. The relative order and all literal tests on it are independent of the global holding times. From global initial size $N$ and $\lambda=4-\epsilon$,

$$
\mathbb E e^{-\lambda T_j}
=\prod_{i=0}^{j-1}{N+4i\over N+4i+\lambda}
\asymp_N (1+j)^{-\lambda/4}.
$$

The bank proves $\mathbb E\sum_j I_j e^{-\lambda T_j}<\infty$, hence $\sum_j(1+j)^{-\lambda/4}\mathbb E I_j<\infty$. The same series with $I_j$ in place of its mean is almost surely finite. In either case, for any fixed cutoff $J$, the count after $J$ through $n$, divided by $(1+n)^{\lambda/4}$, is at most the tail of that series. Taking $n$ large and then $J$ large proves both little-$o$ statements with $\delta=\epsilon/4$. No numerical lower bound on $\delta$ follows from the constants used here. The theorem concerns the whole set reached from the specified loss under the stated drawing. It leaves positive survival with growth at a smaller exponent open.
