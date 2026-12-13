# Even actual continuations at any fixed depth have no uniform mean at this cut

**Claim.** Fix a positive finite number of links after $f$ and any $\epsilon>0$. With the first-name drawing, already at the second single $h$ of the [two-four preparation](stock.md) there are reachable conditioning prefixes on which the expected number of **distinct later losses** reached by that many links after $f$ is arbitrarily large. Count only the successful cases below. The probability of even one such counted case can be made less than $\epsilon$ on the same prefixes. No other successes are needed for the lower bound. This concerns the specified observation, with no general upper bound on other chances of survival.

## From a released ten to the next actual loss

Take the prepared tens version, $w=10$. Use only the stopping events in the [conditional expectation calculation](stock.md#conditional-expectation). The first directly affected loss $f$ in these events separates $m_i-1$ prepared tens on one physical history. Its occurrence and each of their names are known at $f$. For **each** such ten observe its next two local payments. Ask for the second double and then the cross $g$ on the two intact sixes on the [specified slots](../../REBUILD-SPLITS-20261213-001/inside/proof.md#the-two-later-losses-on-one-history). Stop this particular test if, before those two payments, any name is used from the following list of seventeen.

* The six issued by $f$.
* The two other members of its old triple $T$.
* The nine survivors of the particular ten that met $T$.

The target's complete independent menus have sizes $s=10,14$. At a draw with $N$ names the chance of the desired pair is $2/[N(s-1)]$. The chance of **any** service of the target or touch of one of the seventeen is at most $(s+34)/N$, by the two endpoint marginals. The first such draw occurs almost surely since the target alone has first-name hazard $s/N$ and $N$ increases by four. Summing the pointwise comparison until that draw and then doing it again gives the uniform lower bound
$$
 p_*=\prod_{s=10,14}\frac{2}{(s-1)(s+34)}>0.
$$
This estimate is conditional on the entire history to $f$. No assumption about independence between the observed tens is necessary.

Here is why omitting $f$ genuinely restores the meeting at $g$. On the actual history the target has effective parity zero. The cross loses an original survivor's meeting with a surviving member of the first issued six. Its new receipt can meet that member. The cited calculation supplies the positive precondition and shows that at effective parity one the old meeting remains possible after the same two payments. It remains to check the **exterior**, which may include a very large number of smaller lists working in the meantime.

Take a supporting missing word at the final comparison and lift its exterior backwards to just after $f$, through every retained exterior payment. In all lifts the seventeen letters are fixed. At $f$ the two old orientations differ on the spent member of the touched ten, hence exactly one makes this touched ten even. Use that same orientation on every exterior lift. Other targets in its list keep their actual even sectors. The two fixed survivors of $T$ are opposite. With $f$ absent, change only the restored spent member of $T$ to compensate the tested target's change to odd. This leaves $T$ mixed and preserves the exterior total with **one** odd target in the list. Both restored names are fixed throughout the exterior lifts. Every other predicate is the same and every intervening exterior input is retained. The two target payments use only target names and preserve their effective entrance in both backward orientations. Thus the restored pair at $g$ has a witness with a single fixed exterior and the earlier precondition holds too. In contrast omission of $h$ with $f$ retained still requires both terminal orientations at $f$ and pins the unspent target even. If testing this last control, require $h$'s six untouched as well, replacing 34 by 46 above. The two older members restored at $h$ can lift every retained actual row through $g$ by the ordinary insertion argument, choosing an orientation at the fixed untouched receipt. No additional physical draw is prescribed by observation.

## A further fixed number of losses

For any fixed $n\ge0$, after each successful $g$ take one specific finite continuation of $n$ further actual links from the [rebuilding history](../../REBUILD-SPLITS-20261213-001/inside/proof.md#repetition-arbitrary-width-and-eventual-spending). Include **all** payments required on that finite prefix, including preparations and work in its other descendants. From the actual $g$ onwards follow the whole independent family of eighteen names including its opposite pair. Each specified local pair on a finite tape of $t_n$ payments has conditional probability at least $2/[(18+4a)(17+4a)]$ at local time $0\le a<t_n$. Every such service arrives almost surely. Denote the positive product by $q_n$, with $q_0=1$. For omission of $g$ the parent fourteen was already separate before $g$, and all intervening payments in the other parts are retained in both histories. Every later comparison begins after that separation. The verified local omissions therefore remain valid. There is no requirement that the first receipt survive until the final test.

The different targets have disjoint descendants, so terminal physical losses from distinct targets are different, including on a history where several succeed. Sum the indicators, regardless of the dependence among them. Conditional at $h$, the observed expected number of such endpoints is at least
$$
 p_* q_n \sum_{i=1}^k\left(\prod_{j<i} d_j\right)e_i(m_i-1)
 \ \ge\ \frac{9k}{40}p_* q_n.
$$
In choosing the list sizes backwards one can also impose $e_i<\epsilon/k$ for every $i$, since each $e_i\to0$ while $(m_i-1)e_i\to3/5$. The chance of any counted route is then at most $\sum_i e_i<\epsilon$. Taking $k$ large makes the expected count as large as desired for that fixed $n$. The finite waiting argument used only observations of unrestricted draws.

## The obstruction

Even after identifying repeated reports of the same physical entry and checking that the released parts actually carry later effects, a uniform bound starting at $h$ which depends only on the initial width, the two supplier sizes and a fixed number of further links cannot work. It would have to cover the preceding conditional means. A price that always assigns a positive minimum weight to each different successful endpoint encounters the same obstruction. This does **not** bound the probability of long survival from below. The construction has already spent an increasing number of births before the conditioning cut. The [decreasing estimate starting before that work](bound.md) includes this very family.

## Moving the observation back by one link

The size of this effect can be bounded in the other direction if we start before the required work. Take **any** fixed choice of one earlier four at $G$, even at the tip. Count all the qualifying next entries at all later $f$ through its two-single $h$, including the broad watches of [the return estimate](bound.md). For an integer $K\ge0$, count only the contribution with $h$ strictly after the first $K$ family services from $G$. The conditional expected weight of those entries, given the actual prefix through $G$, is at most
$$
 \frac{9693}{50000}\,M(1+4K/M)^{-3/2},\qquad M=16+4L.
$$
Here the first draw through the protected six $D$ or a double of the followed group ends the test. After its second single it has no further opportunity to start $h$.

Indeed, during the first stage, with four followed names and $D$ in a menu of even size $c\ge10$, the rate of stopping unsuccessfully in units $1/m$ is $t-s=12-18/(c-1)\ge10$, using [the same rates](bound.md#charging-earlier-preparations-while-waiting). During the second stage with three names, either failure or completion ends the wait, at rate $t=18-72/(c-1)\ge10$. Thus the probability of still waiting after $K$ services is at most
$$
 \prod_{a<K}\left(1-\frac{10}{M+4a}\right)\le(1+4K/M)^{-5/2}.
$$
At that cut the entire family has size $M+4K$. The expected value of $m_h-4$ on later successes, zero otherwise, is no greater than the current size minus four. The process with value $m-4$ killed on any use of $D$ already has nonpositive drift, since its next expectation is at most $(1-6/m)m$. Apply the [whole-family supplier price](../wait/proof.md#cost-after-a-change-of-receipt) at the actual $h$; that price uses no restriction on which watch restored. Multiplication proves the bound. In particular the arbitrarily large conditional means at $h$ do not give an arbitrarily large contribution from long preparations at this fixed earlier start. All possible preparations of that duration have been included, not only the particular lists.

For comparison, without identifying a four at all, a single receipt still bounds *direct* divisions. In its complete family of initial size $M$ let the first use of any of its six names end the test. The corresponding tail after $K$ services is at most $(1+4K/M)^{-3/2}$. From the surviving cut of size $m$ the expected number of safe services remaining is at most $(m-6)/2$. All distinct nonreceipt parts newly separated in these services are bounded by the final part count, at most half the final size. Adding at most one receipt part per actual division at most doubles this bound. Consequently the expected total number of these new entries from services after $K$ and before expiry is at most $3M(1+4K/M)^{-1/2}$. Each new physical part is counted once. The estimate grows with $M$. It cannot simply be multiplied at successive losses as if it were a uniform contraction.
