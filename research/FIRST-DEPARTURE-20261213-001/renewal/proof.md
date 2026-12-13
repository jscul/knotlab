# A decreasing count through repeated changes of part

**Claim.** Use the unrestricted uniform eligible first name and then uniform legal partner. Begin just after any specified actual loss of the kind below. Even allowing arbitrarily many intervening actual births, the conditional expected number of subsequent loss births directly needing this payment, counted along the stated parts, is at most

$$\rho=552/721<1.$$

The count is of **births**, once each however many meetings they remove. A direct link uses [the literal omission test](../instrument.md). A line can change the payment it tests at every link. Distinct first departures, even after any number of such changes within a part, have conditional expected count at most $\rho$. The probability of a line taking at least $j$ successive departures of this kind is at most $\rho^j$. In fact even a line staying in these descriptions without ever departing has probability zero of continuing forever. The argument allows selection after seeing the history.

The scope matters. Arbitrarily many separate doubles are allowed. While a residual list and its new six still obey one joint condition, a further payment taking **both** inputs inside that same condition ends the estimate for the affected part. It is always drawn if selected. There is no renormalization of the law and no conditioning on avoiding such a draw. A condition prepared by many interrelated payments need not have a bounded cost of this kind.

## Which parts are covered

Write $M$ for mixed, $p$ for parity, and describe **missing** words. Use the [completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md) and [complete pair menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md). A meeting requires a two-letter flip at fixed other letters. Payment requires both old orientations of sum $1+p(D)$ at the same settings and a mixed new six $D$. In a part with fixed total parity, that total changes by one. Names in distinct factors of fixed parity cannot meet.

Consider one part with one fixed total and otherwise independent conditions on at least two nonempty lists. The lists can be single unconstrained letters, ordinary mixed groups of size three to six, and the following groups, with $|S|=r\in\{2,3,4\}$ and $|U|=6$,

$$ H_r(S,U)=M(U)\,[M(S)\ \text{or}\ p(U)=0]. $$

Require at least one ordinary six or one $H$. Also allow separate parts which are opposite pairs or mixed even sixes. Each listed part offers every pair within it. Indeed, with the total temporarily removed, each list allows a single flip anywhere and any two-letter flip within the list. For $S$ use even mixed $U$, for $U$ use mixed $S$, and across $S,U$ take $S$ with one exceptional bit at the watched place when $U$ is odd, flipping to constant when it becomes even. A mixed six can flip a bit between parities while remaining mixed. Within one list, another list supplies either parity. Across lists, reverse the orientation of one single flip to fit the total. The two separate kinds have their full menus directly.

Start for example at the first payment from the seed, giving two mixed sixes with one total. Follow the branch of actual parts containing the next loss being tested. Each step keeps all resulting parts in scope by the following rules. When a part divides the rules apply separately to each descendant, without limiting activity elsewhere.

* A double on one ordinary mixed group of size $s$ leaves $H_{s-2}$ on its survivors and the new six when $s\ge4$. For $s=3$ it leaves one unconstrained letter and puts aside a mixed even six. Indeed the two orientations of equal letters can both be mixed with the remaining list exactly when that list is mixed. No meeting of old survivors is lost.
* Across different lists, impose the one-letter requirement on each separately and add an ordinary mixed six. An ordinary group shrinks by one. At size three this separates an opposite pair. A singleton disappears. Hitting $S$ in $H_r$ leaves $H_{r-1}$ if $r>2$. At $r=2$ it leaves a free singleton and separates a mixed even six. Hitting $U$ requires its five survivors mixed and $S$ mixed, separating an opposite pair if $r=2$. These follow by varying the old letter through both values. The total is adjusted by the fixed parity of each separated part. These crosses are the only possible loss births under consideration.
* Redeeming an opposite pair gives a separate mixed even six. The first double on a mixed even six gives an ordinary mixed four and mixed six of odd total. A constant residual four would force odd new parity by the total and even by the double, so it is excluded. These steps lose no old meeting.
* End the estimate in the affected part at a payment internal to one $H$. Already separate branches can continue. No tests beyond this boundary in that part are used.

The size condition persists. A cross adds a six and leaves at least one flexible list from the previous six or $H$, even if that list is hit. A double on the only ordinary six replaces it by an $H$. A triple double still leaves its singleton. Thus a last list never acquires an extra parity restriction in these transitions. For contrast, two mixed triples alone at one total would release two opposite pairs on crossing and fix the new six's parity. This is why the condition on the starting part is checked.

## Charging a loss to an earlier omission

Fix a loss $e$. Its fresh six $D$ must stay untouched through any direct successor $f$. Otherwise a retained payment asks for an input which no longer exists. All six names of $D$ remain present and eligible up to this deadline. The two old lists paid by $e$ will be followed separately. No input or label is changed in the actual draw or the omission.

Mark a condition when the argument does not guarantee it in the omission. This deliberately allows extra possibilities there. An unmarked condition is **necessary** in every missing word in the omitted history, regardless of any other constraints there. We impose no independence assumption on omitted words. A retained payment requires both predecessor settings, so necessary conditions on disjoint lists can be propagated separately even when the omitted words couple those lists. Any retained new six is necessarily mixed. In particular a marked $H$ from a retained double still requires $M(U)$. A subsequent hit on $U$ from another list forces $M(U_5)$ even in the omission. Do not assume this of the hit by $e$ itself.

The initial marks are only on residues of the two lists hit by $e$, as given below. The absent $D$ needs no mark since no retained operation may touch it. Untouched conditions remain necessary. A direct successor must separate some surviving names from others. If the released pair or six containing one side of a lost meeting has an unmarked fixed parity also in the omission, that meeting cannot return there. A two-letter flip across it changes its parity. Thus every actual restored loss can be charged to a release from a marked list. In particular a later actual division can be traversed even when withholding that division itself would do nothing. A birth in an unrelated part has the same local tests after omitting $e$ by the product at the start. There is no charge for new names alone leaving the part. We count even charges which might fail for another reason in the exact omission.

Use $A_s$ for a mark on an ordinary mixed group, $B_r$ for a mark on the condition of an $H_r$ with $M(U)$ still necessary, $P$ for a separated opposite pair, and $E$ for a separated mixed even six. A singleton has nothing to mark. $H_4$ is possible unmarked, but the largest marked $H$ is $H_3$.

| Input list at $e$ | Initial charges to follow after $e$ | Separates old names at $e$ |
|---|---|---|
| singleton | none | no |
| ordinary triple | $P$ | yes |
| ordinary $s=4,5,6$ | $A_{s-1}$ | no |
| $S$ in $H_2$ | $E$ | yes |
| $S$ in $H_3,H_4$ | $B_{r-1}$ | no |
| $U$ in $H_2$ | $A_5+P$ | yes |
| $U$ in $H_3,H_4$ | $A_5+A_r$ | no |

At subsequent **retained** payments use the following table. A 1 charges the current birth as a possible direct successor of $e$, followed by the indicated remaining charge for other possible successors of that **same** $e$. A mark can therefore pay for more than one birth. This table does not yet change the payment being withheld.

| Current mark | Use from another list | Double or independent redemption |
|---|---|---|
| $A_3$ | $1+P$ | $E$ |
| $A_s,\ s=4,5$ | $A_{s-1}$ | $B_{s-2}$ |
| $B_2$ | on $S$ give $1+E$, on $U$ give $1+P$ | end on internal use |
| $B_3$ | on $S$ give $B_2$, on $U$ give $A_3$ | end on internal use |
| $P$ | unavailable | $E$ |
| $E$ | unavailable | $A_4$ |

For the last row only the residual four may fail to be mixed in the omission. Its new six must be mixed. For $P$, even if the opposite-pair condition fails, the only possible new charge lies on the resulting six. In every other row apply the two predecessor settings directly. If the lists at a cross both carry marks, charge both using the same draw. Correlations can reduce the number of real restorations. The calculation does not need a factorization after withholding, or a new independent trial after each split.

## Uniform prices under the first-name drawing

At $N$ names a complete menu on $c$ names acts with probability $c/N$, and each unordered pair in it with probability $2/[N(c-1)]$. The untouched $D$ has probability at least $6/N$ of being touched, by the first choice alone. A mark on an ordinary or joint group either shares its actual part with $D$ (row 0) or is in a separate part (row 1). While sharing, the untouched ordinary $D$ stays with the continuing part under all counted operations. A $P$ or $E$ charge is always separate. Draws cannot reunite separate factors. The exact prices below are upper bounds for the expected number of charges still to come.

| Row | $A_3$ | $A_4$ | $A_5$ | $B_2$ | $B_3$ |
|---|---:|---:|---:|---:|---:|
| 0 | 107/309 | 214/1545 | 214/3399 | 440/721 | 2818/10815 |
| 1 | 107/206 | 32/103 | 85/412 | 80/103 | 187/412 |

Take $E=16/103$ and $P=4/103$. For the verification use induction on the number of remaining **global** draws, starting with zero charges at zero draws. On an unrelated draw the induction keeps or reduces the same price. On any disallowed internal operation in the followed part the count for that branch ends. On a hit of $D$ there can be no charge on that draw or later for this omission. Thus at each stage we need only dominate the possible next charges divided by the combined probability of a relevant hit or expiry. The argument allows either probability to change with all other work and gives the infinite-horizon bound by increasing finite counts.

For a marked ordinary group let $z$ be the number of other names in its part besides itself and the co-resident $D$ if present. Let $c_s,d_s$ denote the cross and double prices from the second table for the given row. In common units of one local pair, the expected next charges before division by total relevant weight are $szc_s+\binom s2 d_s$. The total relevant weight in row 0 is $\binom{s+6}2+(s+6)z$. In row 1 it is at least $\binom s2+3(s-1)+(s+3)z$, using the external $6/N$ deadline. These are ratios of linear functions of $z$ bounded by the larger of their two endpoint ratios. With $b=6,3$ respectively they require

$$ A_s\ \ge\ \max\left\{\frac{s c_s}{s+b},\frac{\binom s2 d_s}{L_s}\right\},\qquad L_s=\binom{s+6}2\text{ or }\binom s2+3(s-1). $$

For a marked $H$ count only crosses to the $z$ other names and expiry. The deadline contributes at least $bz$ in local units, and an internal operation cannot continue this branch. The sufficient inequalities are

$$ B_2\ge\frac{2(1+E)+6(1+P)}{8+b},\qquad B_3\ge\frac{3B_2+6A_3}{9+b}. $$

Finally $P\ge(2/8)E$ and $E\ge(6/12)A_4^{(1)}$ by the two separate-menu races. [Exact arithmetic](prices.py) checks all the displayed prices and rejects a smaller $E$ under this certificate. Run python3 -B research/FIRST-DEPARTURE-20261213-001/renewal/prices.py from the project root. It took 0.01 seconds under a 256 MiB cap. The induction, rather than an assumption of independent waiting times, justifies using these mutually supporting bounds.

At least one input of $e$ separated survivors and costs at most $\max(P,E,A_5^{(0)}+P)=16/103$. The most expensive other input costs at most $440/721$, including both residual lists on a hit to $U$. Adding gives $552/721$.

## Changing the omitted payment

At each later loss reached by a successful test, start a new count conditioning on the actual prefix **there**. The new deadline belongs to its own six. The old deadline need no longer be respected. Being a direct successor is known at that later loss. Linearity over all possible times and paths, or finite-horizon induction and then a limit, bounds the expected number of length-$j$ paths by $\rho^j$. It follows that even retrospective selection cannot produce an endless such line with positive probability. The same holds simultaneously over the countably many finite starting prefixes and available descriptions.

For the stronger count of **first departures**, fix the tracked collection at the starting cut. At each direct successor count one if it is already outside, then stop that path. At an inside successor continue the count. With a bound of $t$ links the expected count is at most $\rho$ by induction: a continued branch contributes at most $\rho\le1$ in conditional expectation, a stopped branch at most one. Whether the successor is inside or outside is read from the actual prefix up to that birth. Sum over direct successors and take $t$ to infinity. Repeated paths to the same put-aside part only overcount it. The argument renews at a departure with any collection specified from its prefix. Iterating gives the stated bound for successive departures. Counting paths of fixed length already bounds the probability of that many departures even without fixing the intervening monitoring choices.

This is an exclusion on histories along which the stated descriptions continue. It allows all interleaved legal births elsewhere, including arbitrary activity in previously separated parts. It cannot be applied by conditioning on future compliance, by restarting for free after an uncovered payment, or by treating a prepared joint condition with many latent restrictions as one $H$. It makes no contraction claim under uniform unordered pairs.

For all finite conditional estimates the starting cut and its description use only the observed prefix. Retrospective choice of subsequent links is allowed. A different finite representation chosen later cannot revive a branch stopped earlier. Almost-sure exclusions use the countable union over starting prefixes, which does allow choosing even a starting loss retrospectively.
