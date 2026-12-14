# The last ordinary group in the twelve

**Standard statement.** For the advanced loss which separates a twelve and a 24, the conditional mean number of later **physical loss payments** in all descendants of the twelve that its omission can restore is below **0.038385**. The weighting is uniform eligible first name, then uniform legal partner, from the actual opening. Each payment counts once, however many old permissions it loses. Any ordinary mixed list of at least three names, or a free singleton, anywhere in the whole twelve's unrestricted missing predicate after that payment rules out restoration. The last double on the tracked ordinary lists itself preserves every old surviving permission.

**Nearest known result.** Counting all separations without the restoration test gave 0.314318 for the same twelve. The two entrance totals and the exterior deadline make it possible to charge only histories on which the last ordinary list was lost first. [Earlier raw price](../accounting/twelve.md) · [Exact test and deadline](proof.md#the-exact-deadline-for-the-twelve)

## Which flips can see the entrance total?

Let $H$ initially be $M(B_5)M(U_6)$ with an additional free singleton, where $M$ requires both bit values to occur. Evolve $H$ on each retained twelve-family payment without selecting its total. At every cut the actual twelve missing relation is $H$ restricted to one total. On the switched entrance use the same $H$ at the opposite total. Each of the two compulsory old completions of a payment has the same old total, equal to the present total plus one. This gives the representation by induction, including operations in parts already separate. The exterior test can remove the opposite entrance entirely. [Two entrance sections](proof.md#both-sections-of-the-physical-omission)

Suppose $H=M(G)H_0$ on disjoint names with $|G|\ge3$. Consider two words witnessing a two-name flip in either total. Retain all their entries outside $G$. If neither marked name belongs to $G$, choose a common mixed filling of the required parity. With one marked name in $G$, keep two other names there opposite and choose the marked bit's starting value to fit parity. With both marked names in $G$, make them opposite and use a third bit to fit parity. In each case both words remain in $H$, the two marked names flip at a single exterior, and either total can be obtained. A free singleton gives the same conclusion by toggling it in both words, even if it is itself marked. This applies anywhere in the entire family. An already fixed opposite pair supplies just one parity and does not meet the hypothesis. A group found only after selecting the actual parity must be checked for independence in $H$.

Start tracking the free singleton and both mixed groups. On two inputs from different factors, each touched factor must accept both values of its own removed name. Shorten any touched tracked list by one, discard remainders of length two and the spent singleton, and track the new mixed six, which is independent in $H$. On a double within a tracked list remove that list from tracking. On a payment avoiding every tracked name keep the collection. Truncating a large collection is safe. Here we retain the original free singleton while it is present and otherwise prefer the largest sizes, keeping at most six groups, with ties immaterial to the upper bound. A cross touching the collection always leaves the fresh six or another tracked list. Hence its first empty cut follows a double on its last list.

That double costs zero. Choose its fresh six mixed and even. The two compulsory old fillings on the paid names are opposite bits. Thus every filling of the old list's remaining $|G|-2\ge1$ names is admissible and the other factors are unchanged. Start with the exterior outside $G$ of any actual surviving watch before the double. Keep those values in the two words and fit the new total with a residual free bit, toggling it in both words if necessary. This works even when it belongs to the watch. It gives an actual post-payment witness. Only payments **strictly after** the first empty cut need any charge. Other ordinary groups may in fact still protect that cut, or may subsequently appear. Counting every subsequent division allows both possibilities.

## A bound after the last double

Use first an independent outside stop of rate $b$, either 8 or 24. Let $m=12+4j$ count all names in all descendants after $j$ twelve-family payments. Each family name rings at rate one and chooses a partner from its current complete menu, so the **whole family** has service rate $m$ across every division. Under the actual weighting other families' interspersed draws do not alter this law. At the first empty cut the uncharged initial singleton has been spent. There are $j+2=m/4-1$ charged suppliers, the original five and six and every issued six. Their loose counts $r_i$ sum to $m$.

Use the single-supplier upper prices $v_r$ for a raw division, and $m v_6/(b-4)$ for future suppliers. They apply conditionally at the current cut by the memorylessness of the independent stop. They even overpay for earlier divisions. Put $L=(1-v_6)/4$, $I=1+2L$, and $A=I/4-L+v_6/(b-4)$. The seven prices satisfy $v_r\le I-Lr$. Thus the conditional mean remaining number of losses is bounded by

$$
\sum_i v_{r_i}+\frac{m v_6}{b-4}\ \le\ A m-I.
$$

For $b=8$, $(A,I)=(5/28,10/7)$. For $b=24$, $(A,I)=(13/100,52/35)$. The rank bound counts physical divisions at a final cut and thereby covers every lost permission payment across all later parts. It requires neither a continuing single part nor a single future target. [Supplier ranks and virtual twelve](../../REBUILD-SPLITS-20261213-001/mix/proof.md#which-tables-admit-that-calculation) · [Seven prices and new issues](../accounting/twelve.md#one-computation-for-both-stopping-rates)

## A finite upper recursion before extinction

Write $s$ for the multiset of tracked sizes, $D=\sum s$. All tracked names share one actual menu. Within each list every pair can flip at either required total by the construction above. For two names in different lists, each can flip in its own factor, leaving two other names opposite in any mixed list touched. Varying one starting orientation fits the total. The singleton works with either orientation. Completeness now puts every tracked name in the same menu. Write its size as $D+z$. All actual menus have even size, so $D\bmod2\le z\le m-D$.

For two names in a list of size $x$, the total event rate is $x(x-1)/(D+z-1)$. For two distinct tracked lists of sizes $x,y$, it is $2xy/(D+z-1)$. For a size $x$ and any untracked name in that menu it is $2xz/(D+z-1)$. Apply the tracking rules to obtain each next $s'$. The total hit rate is $D(D-1+2z)/(D+z-1)$. The remaining rate, **including work in other descendant parts**, is $m$ minus this rate, and keeps $s$ unchanged.

For the first 16 family services use these rates and the full family race against $b$. At every empty state insert $Am-I$. At a nonempty state take the sum of each service rate times the next price (now at $m+4$), divided by $m+b$. The result is a ratio of affine functions of $z$ with positive denominator, so the two endpoints bound every allowed menu. At counts $j=0,1$ the menu is complete and $z=m-D$ exactly. Through the first payment no charged supplier can have two or fewer loose names and hence no division has occurred.

For the terminal cut of this finite calculation, $m_0=12+4\cdot16$. At nonempty $s$ it suffices to pay $A m_0$ times the following transformed extinction probability. Write $\tau$ for the number of family services at first extinction and $M_\tau$ for the entire family's size then. Until an ordinary rate-$b$ stop, the chance of each specific next pair is its conditional local pair probability times $m/(m+b)$. Multiply by the size ratio $(m+4)/m$. The resulting coefficient is $(m+4)/(m+b)$, exactly the service probability for an increased whole-family rate $m+4$ competing against a stop of rate $b-4$, with the same distribution of pairs. Products telescope on **each** history ending at extinction. Consequently $\mathbb E[M_\tau\,1_{\{\tau\text{ before stop}\}}]/m_0$ equals the new race's extinction probability. Summing the disjoint finite extinction events suffices. This count includes services in every separated part, and the identity uses no independence between later extinction and earlier divisions.

In that transformed race all service rates have multiplier $1+4/m$. In ordinary rate units, the competing stop is at least

$$
 c_s=(b-4)\frac{\max(m_0,D)}{\max(m_0,D)+4}.
$$

Set $P_0(s)=1$ and $P_k(\varnothing)=1$. For $k\ge1$ and nonempty $s$, bound $P_k(s)$ by taking the maximum, over $z=D\bmod2$ and $z\to\infty$, of

$$
 \frac{\sum_{\text{tracked hits}} \lambda(s\to s') P_{k-1}(s')}
 {c_s+\sum_{\text{tracked hits}}\lambda(s\to s')} .
$$

Here the $\lambda$ are the ordinary hit rates above. The endpoint maximum is valid by the same affine-ratio argument. Untracked services can change $m$ and $z$ before the next hit. At **each** such cut this inequality still holds, with the same bound for $s$ on the untracked service, so iteration through those services proves the bound on the first hit before stopping. Apply this argument $k$ times, allowing every history reaching the limit alive, even with groups still present. There is no infinite-history extrapolation. The script uses $k=240$ and rounds every computed value upward to a multiple of $10^{-9}$, including the 16-service recursion. All calculations establishing the bound use integers and rational numbers.

The rate-8 and rate-24 upper prices are $0.078738682$ and $0.001393298$. The independent observation time that dominates this advanced exterior deadline has survival function $(11e^{-8t}+12e^{-24t})/23$. The counted cumulative qualifying payments are nondecreasing with observation time. Thus the required mean is at most $441422539/11500000000<0.038385$. This prices the descendants of the twelve only. The mean imposes no deterministic cap on a prescribed continuation. [Exterior mixture](../accounting/twelve.md#how-long-can-the-earlier-payment-matter) · [Finite integer calculation](last.py)

```sh
prlimit --as=268435456 -- python3 -B research/COMPETING-RETURNS-20261213-001/structure/last.py
```
