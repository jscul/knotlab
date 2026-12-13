# How often two live causes must really compete

Use the [literal single omission](../instrument.md) and the weighting uniform on eligible first names and then on their partners. Fix one actual loss and one observer in advance. A descendant permission part can inherit up to two of its parent's causes, or acquire the current physical loss if it needs a surviving parent cause. Make each decision when the birth is observed. A spent receipt kills its cause everywhere. A discarded cause cannot be recovered merely because it would now make a favorable comparison. The rule can read the entire physical past and can use an independent random seed.

## Counting the occasions when a choice is necessary

After each actual birth, in each resulting part, match the causes the observer **actually retains** to the surviving parent causes. An old cause is matched only to itself. A new loss can use any parent whose omission physically restores one of its lost meetings. Use distinct parents whenever possible, breaking ties by any fixed prefix rule. If a retained new cause has a choice of parents but is the only label retained, choose one. Repeat the matching separately in each daughter. Copying a cause to several disjoint parts needs no guess.

The only exception to a one-to-one assignment within a daughter is that it keeps an old cause and the new loss, and that old cause alone can supply both. Call this a choice. Match both to the one parent in this case. This definition is considerably narrower than counting every payment the old cause could have passed to. For example, if the two old causes both explain the new loss, keeping either one alongside the new loss costs no choice. In contrast, a choice can be needed even if both old receipts are still live, when the discarded cause cannot explain either retained label.

Write $N_t=8+4t$. Let $m$ be the tracked part size for a particular parent label, let $c$ be the size of the menu of its untouched receipt, and let $I=1$ if this is the tracked part. Set

$$
 \lambda=12-30/(c-1),\qquad d=(1+4I/m)\lambda-4.
$$

Conditional on the complete prefix, the receipt is touched with probability $\lambda/N_t$. Count the two endpoints, subtracting the double count of a pair within the six. Service of the tracked part has probability $m/N_t$. Its descendants have total size $m+4$ at this service and size $m$ otherwise. Consequently the **expected total size on which this one label could continue**, before any observer decisions, is precisely $m(1-d/N_t)$. This includes expiry in a different part. A receipt living in the tracked part gives $d=8+(18m-168)/(m(m-1))\ge6$, and $d\ge8$ at $m\ge10$. In another part the lower bound is $d\ge2$.

Give each initially followed copy of the root unit weight. At each step multiply the weight of each parent label by $1/(1-d/N_t)$. A label whose expected eligible size is zero can have no successor and is simply erased. Within each daughter give the whole resulting weight to a unique matched successor, if present. At a choice split it in fractions $q,1-q$ between keeping the old cause and advancing. These fractions may be fixed by any rule reading the history **through the current birth**, including the actual matching and daughter, before any later draw. The sum over labels of weight times part size has nonincreasing conditional mean. Indeed, in each daughter the fractions charged to one parent sum to at most one, and the preceding exact calculation cancels the multiplier. No independence of different parts or omitting histories is assumed.

For a matched path to time $n$ let $p_u$ be the share given to its actual decision at each choice. With probability one, simultaneously along all these paths,

$$
 \sum_{u\text{ a choice}}-\log p_u
 \ \ge\ \log m_n+\sum_{t=s}^{n-1}-\log(1-d_t/N_t)-O_\omega(1). \tag{1}
$$

Here the sum over $t$ includes the draws in every other part. The initial total is finite. Stopping the nonnegative total at its first crossing of $K$ up to a finite horizon bounds that crossing probability by the initial total divided by $K$. Taking the horizon and then $K$ to infinity gives a finite random supremum. The contribution of the final label along its matched ancestry is exactly its size times the rescaled surviving weight, proving (1) by taking logarithms. Zero shares impose no assertion on a path that would have needed such a share. This argument also holds simultaneously for a specified countable list of rules.

With equal shares each choice costs one bit. The sum involving $d_t$ is at least $\tfrac12\log((n+2)/(s+2))$ and one adds $\log m_n$. On a path whose receipt remains in the tracked part at all but finitely many cuts the coefficient is at least $3/2$, or at least $2$ when these parts also eventually have at least ten names. More precisely one can use the actual $d_t$'s even when receipt menus change at every draw. Thus no infinite matched path can have a deficit tending to infinity in (1). For example, a bounded total of such choices on each infinite path implies extinction. If marks persist to all finite depths, finite branching yields an infinite matched path by choosing at each cut a child of unbounded depth. The selected matching need not contain every possible true ancestry of a retained label.

There is an additional qualitative conclusion. Starting after any fixed finite prefix, put all the choice weight on keeping, or all on advancing. Apply (1) to these countably many rules and starting prefixes. Every infinite matched path must take each alternative infinitely often. At a choice where it advances, the accepted loss must itself acquire an actual causal successor eventually, since its receipt is touched in finite time almost surely. At a choice where it keeps, this old cause must later pass to a different actual loss. These statements concern the selected path. They do not assert that both options at every discarded fork continue forever. They sharpen the [bound charging all possibilities](../../REMEMBER-CAUSES-20261213-001/union/observe.md) for a specified observer with at most two causes.

## A sufficient extinction test on the physical rate of refilling the second place

One need not match the two retained labels for a second estimate. Let a part with one mark have value $m$, and one with two have value $tm$, where $1<t\le2$. Write $B(P)$ for $N/m$ times the conditional expected total size of this part's daughters in which **exactly one** old cause survives the physical draw but the observer retains two labels. Thus a contribution requires a causal test which actually passes at the proposed physical payment. For a two-label parent it also requires touching exactly one incumbent receipt **at that payment**, inside the acting part. Merely keeping the same two live receipts costs zero here. Using all the daughters that could pass this test gives an observer-independent upper bound at that cut. In a menu of size $m$, sum the eligible daughter sizes over the corresponding unordered pairs and divide by $\binom m2$ to calculate $B(P)$. These are rates at a single cut, not eventual chances of any later use.

For one label the bound on $N$ times expected change per old name is

$$
               4-(1+4I_1/m)\lambda_1+(t-1)B(P). \tag{2}
$$

For two put $\eta=72/(c-1)$ when the receipts share a menu of size $c$, and zero otherwise. Let $I_{12}=1$ when both are in the tracked part. The corresponding bound is

$$
  4t-(t-1)\sum_{i=1}^2(1+4I_i/m)\lambda_i
       -(2-t)(1+4I_{12}/m)\eta+(t-1)B(P). \tag{3}
$$

Before updating, a single expiry in the two-label state loses $t-1$ per potential daughter name. If both receipts are spent, the two single charges plus $2-t$ pay the full value $t$. The extra four names are charged on expiry exactly when the tracked part is serviced. Replacing two surviving old labels by two labels changes no size credit. A part with no surviving ancestor cannot revive. These observations give (2) and (3) even when an outside expiry hits the same label in many tracked parts.

**A threshold using where rearming can really take place.** A uniform bound $B(P)\le b<4$ at all live parts of all accessible cuts implies extinction, through arbitrarily many other payments, changes of cause and divisions. To see this choose $x=t-1$ with $1/2<x\le1$ and $bx<2$. For one label (2) is at most $-2+bx<0$. For two labels with both receipts outside the tracked part, $B(P)=0$. Paying one of those receipts could not both service this part and introduce a new causal mark here. Equation (3) is then at most $4-8x<0$. If a receipt is in the part, $(1+4/m)\lambda\ge10$ as calculated above, and the corresponding cost of the other is at least six. Now (3) is at most $4-(12-b)x<0$. Put $\delta=\min(2-bx,8x-4,(12-b)x-4)/(1+x)$. If $V$ is the total value, $E[V'\mid\mathrm{past}]\le(1-\delta/N)V$. Thus the probability of retaining a cause at physical birth $n$ is at most $(V_s/2)((s+2)/(n+2))^{\delta/4}$. Kill the stopped value at first violation to obtain the corresponding exclusion on paths which eventually obey this sufficient bound, by restarting from each finite prefix. The fraction of eligible pairs alone is insufficient here. A fraction $f$ of pairs that can contribute, with all daughters charged, costs $(m+4)f$.

No uniform hypothesis is needed for a necessary condition. On a live cut put $S=\sum_P m$, $\bar B=\sum_P mB(P)/S$, and use $t=7/4$. On the event of survival the sum

$$
           \sum_{s\le u<n}\frac{S_u}{N_u V_u}
                        (\bar B_u-8/3) \tag{4}
$$

is bounded below uniformly in $n$, almost surely. Divide $V$ successively by $1+(3/4)(S/(NV))(\bar B-8/3)$, whose conditional-mean inequality follows from (2) and (3) using only $\lambda_i\ge6$. These predictable factors are positive because $N\ge8$. The resulting process has finite supremum as in (1), while on survival $V_n\ge2$. Taking logs and using $\log(1+x)\le x$ proves (4). The sum of its time weights diverges since $S/V\ge4/7$. The lower limiting average required of actual refill rates is consequently at least $8/3$ in this weighting.

One can instead use $t=3/2$ and sum $m(B(P)-4)/(NV)$ only over parts with one cause or with at least one receipt inside the tracked part. The resulting sum again stays bounded below on survival: the corresponding drift before the division is at most $(B(P)-4)/2$ on these parts and at most zero on the others. If rates are uniformly bounded, (4) implies divergence of the indicated parts' time weights as well, since all positive rates are there. In this case their lower limiting weighted average must be at least four. The exact versions (2) and (3) can give larger requirements. These conclusions do not show that all growth histories satisfy the sufficient bound. The [opposed paid tests](opposed.md) exhibit both genuine refills and competition between two different explanations.
