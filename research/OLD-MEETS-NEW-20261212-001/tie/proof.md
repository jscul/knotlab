# Recovering the two sides of the 49-birth tie

*Earlier step.* The [general reconstruction](../general/proof.md) uses these intermediate calculations and addresses the remaining physical cases. Limits below refer to this step alone.

**Standard statement.** In the 49-birth control, the two measured matrices on the individual available names recover the entire named missing relation in the acting component. After spending 4 and 79, exactly 108 surviving names may meet any fresh name. The reader works on an unbounded family with any number of one-zero sites, repeated sizes, and both balanced and biased terminal arms.

**Nearest known result.** The [earlier proof](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#a-quartet-tie-on-an-actual-one-zero-table) gives a physical example where all three products on four arms agree, yet two triples have opposite answers. The [direct replay](../../TWO-COUNTS-20261212-001/reduced/control.md#two-physical-replays) verifies that tie. We use the individual entries on all the names. The [two-flip theorem](../../TWO-COUNTS-20261212-001/transfer/proof.md) supplies $h_{ij}$, the fraction of missing words which stay missing when both letters flip, from the specified $d,u$. No further measurement or history is an input.

## Family being compared

Use the [normalized physical tables](../../TWO-COUNTS-20261212-001/reduced/normal.md). One central parity equation meets $k\ge3$ sites, each requiring exactly one zero. Site $t$ has $m_t\ge2$ outward arms in addition to that central connection. No other sites meet the central equation. Each outward arm has one of these forms, in the coordinates of the one-zero site. Here $p$ denotes the sum of the letters modulo two.

| Available letters of an arm | Local requirement | Port bit $q$ |
|---|---|---|
| Two loose letters | Free | $p(\mathrm{arm})$ |
| $b$ groups of five and $c$ groups of six, $b\ge2$ even, $c\ge0$ | Each group is mixed | $b+c+p(\mathrm{arm})$ |
| One group of four or six | The group is mixed | $1+p(\mathrm{arm})$ |

The middle row is one parity table joining the one-zero site to the mixed groups. Its parity target is its number of restrictive neighbours minus one. The last row is a direct connection to a mixed group using opposite port coordinates. These formulas fix the orientation of each reconstructed arm. The promise concerns the acting component only. The supplied pair identifies it using $d<1/2$, and other components can be arbitrary. We compare every physical history satisfying this promise, including every relabelling. A match to this reader has not been proved to exclude other physical descriptions outside the family.

Give an arm its uniform *free* law, weighting each locally admissible word once before attaching it. Let $a_\alpha$ be its odds of port zero versus one. The first two rows have $a_\alpha=1$. Each mixed five has equally many words of both parities. A lone mixed group of even size $s$ has $a_\alpha=2^{s-1}/(2^{s-1}-2)>1$. A name $i$ in the loose pair has free flip probability $w_i=1$. In a mixed group of size $s$ it has

$$w_i=(2^s-4)/(2^s-2),$$

since precisely two of its mixed words become constant. Every successful single flip changes the port. Its involution makes the port balanced conditional on that success even when it was biased before the flip.

## Recovering the arms and their sites

First form the classes under $d_{ij}=0$. These are exactly the individual loose pairs and the individual mixed groups. A permutation within one displayed group preserves every requirement. A name in a different arm has zero sign correlation with every name in this one: complementing just one entire arm keeps its invariant port fixed. In contrast, every name has nonzero correlation with another member of its own displayed group. A loose pair has probability strictly less than $1/2$ to be equal: its zero probability is $1/T_t$, where $T_t$ is the sum of all incoming zero odds at its site. The other outward arms contribute at least one each, and the central port allows both values. A five or six inside a balanced arm has its uniform mixed law, since another five can fit the total parity. Its within-group correlation is $-1/(2^{s-1}-1)$. Within a lone even group the correlation is negative at even entrance parity and zero at odd, and the even slice has positive probability. Thus exchanging names across arms fails to preserve the correlations with a third name in the first group.

Different groups in the same arm also have distinct roles. Across a five and a six, or two sixes, a whole six may be complemented separately, giving zero correlation. Between two fives the correlation has absolute value at most $1/225$, whereas within a five it is $-1/15$. Indeed the mean sign of a particular name conditional on that five's parity has absolute value $1/15$, and at fixed group parities the groups are independent. This separates the groups using a third name. Class sizes now give $w_i$ before any outward arms have been identified.

For two different classes, at least one of size five, put them in the same outward arm exactly when

$$                         h_{ij}=w_iw_j. \tag{1}$$

If the classes belong to one balanced arm their free joint flip has probability $w_iw_j$. The port stays balanced conditional on the joint flip: an untested five has fair parity, and a tested five has fair parity conditional on its successful flip. Thus weighting its bit by the exterior leaves this probability unchanged. Conversely take two different arms with at least one fair port. Condition on all other port bits. The core fixes the parity of the two remaining bits, since every one-zero site has fixed parity as does the central equation. Both orientations of that parity are needed for the flip. When both occur their total prior weight is $1/2$, both before and after conditioning on the separate flip successes. If only one occurs there is positive original weight and the flip fails. Such an exterior exists. For two arms on the same site choose its zero at a different place (which can be its central port). For arms at different sites make the first inactive and the other active at a different arm, fitting the central parity using a third site. These choices have positive weight. Hence the ratio in (1) is strictly below one. Taking the connected sets of these equality tests recovers every arm. In particular an unjoined six is a lone biased group. The use of a five in this test avoids assuming a fair port for two unjoined even groups.

One more comparison recovers which arms share a one-zero site. Write $W_t=\sum_{\alpha\in t}a_\alpha$, $h_0=k-1\pmod 2$, and let $Z^s_{I}$ sum $\prod_{t\in J}W_t$ over subsets $J\subseteq I$ of parity $s$. Let $Z=Z^{h_0}_{\{1,\ldots,k\}}$. Apart from a common multiplier this is the full count: a site is inactive with all its arms one, or active with one outward zero. The active sites must have parity $h_0$.

For names $i,j$ from distinct recovered arms $\alpha,\beta$ use the score

$$              L_{\alpha\beta}=
 \frac{2h_{ij}}{w_i(1+a_\alpha)\,w_j(1+a_\beta)}. \tag{2}$$

If both arms belong to $t$ the score equals $Z^{h_0-1}_{-t}/Z$. If they belong to distinct sites $t,s$ it equals $\prod_{j\ne t,s}(1+W_j)/Z$. To derive the first value, two successful arm flips balance the tested bits independently. Their site must have exactly one zero on this pair, giving two orientations, while the active set outside has parity $h_0-1$. To derive the second, fix any active pattern off $t,s$. Its parity allows exactly two orientations on the tested bits. All unmarked arms of $t,s$ must be one. In both calculations replacing the two arms' free distributions by balanced orientations contributes $(1+a_\alpha)(1+a_\beta)/4$ relative to their two one-weights. This gives the stated normalization.

For a fixed arm the first score exceeds any cross-site score by

$$             (W_s-1)Z^{h_0}_{-t,-s}/Z>0. \tag{3}$$

The omitted roster contains at least one site, so either parity has positive weight. Consequently the maximizers in each row, over *other arms*, are exactly its partners at its own one-zero site. Each site has at least two arms, so all are found. Neither the number of sites nor a distinction between equal-sized sites was used. In the balanced case maximizing $h_{ij}/(w_iw_j)$ gives the same result.

The identified groups, port formulas and central parity now specify the complete named missing table. For the permission alone, a triple works if it occupies **at most two outward arms, or three different one-zero sites**. With three distinct arms and a repeated site its three routes meet at that one-zero table and no orientation of the other letters permits all four rows. With three different sites they meet at the central parity table. When two names share an arm their meeting table is a plain equation or a mixed-group knot of at least five places; none can prevent the four rows. The [physical three-name criterion](../../TWO-COUNTS-20261212-001/transfer/vanishing.md) then gives the same permission for any fresh letter after spending either two of the three names.

## The named control and a branch with no local sign of the bias

In the [49-birth construction](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#a-quartet-tie-on-an-actual-one-zero-table), the three recovered sites have 3, 5 and 7 fair outward arms. The first has sizes $10,16,2$; the second three arms of 16 and two of 2; the last six of 16 and one of 2. Each recursive $G_m$ contributes one more balanced arm by merging its two one-zero sites. At $G_2$ the two arms are the four-use branch and the loose pair. The initial ten letters come from the two mixed fives that send the earlier balanced message. Thus all three sites satisfy the promise. The central patterns $000,011,101,110$ have weights $1,35,21,15$ and $Z=72$.

For a specified fair arm, the zero probabilities at the three sites are $12/72,10/72,8/72$, respectively. The unequal shares on the loose pairs $(25,26)$ and $(79,80)$ are therefore $5/6$ and $31/36$. Take the measured ratio $h_{4s}h_{s,166}/h_{4,166}$: the unmarked probes 4 and 166 belong to sites 3 and 7. For $s=25$ in a different arm of site 3 the ratio is $1/3$. For $s=79$ in site 5 it is $(2/9)(1/9)/(1/6)=4/27$ by (2). These two calculations probe different sides of the tied comparison without changing the record.

Spend 4 and 79. All nine other names in the first name's ten-letter arm and the remaining name of the second name's loose pair may meet a fresh name. So may all 98 names attached to the seven-arm site, including 166. The 18 names in the other arms of the three-arm site, including 25, and the 50 in the other arms of the five-arm site refuse. This gives 108 permissions and 68 refusals within the original 178-name acting component. Each of the 26 names in detached components also refuses. The rule in (1)–(3) applies to every input pair and every survivor in that component.

For a physical biased-arm variation simply omit the three internal births $G_2(B)$ and keep the other supplied pairs with their corresponding fresh names. The untouched $B$ then supplies one mixed six through its original doubled connection to $v$, with zero odds $16/15$. The earlier arm and this six are the two outward arms at $v$'s one-zero site. The later sites and their five and seven outward arms are as before. All free messages are positive, hence the construction is legal. Equations (1)–(3) recover this altered division as well.

A whole outward arm can have internal measurements independent of its boundary bias. Replace a four-use balanced branch at supplier $Y$ by the following six legal births, using unspent names in order: $D=(Y,Y)$, $K_1=(Y,D)$, $K_2=(Y,D)$, $K_3=(D,K_1)$, $K_4=(D,K_2)$, $F=(K_3,K_4)$. Its block has incidence sizes $4,6,3,3,3,3,2$ at $Y,D,K_1,K_2,K_3,K_4,F$. The pair of loose names at $D$ must be opposite and sets its incidence to one, since at zero both equal orientations are the excluded constants. Its independent pair separates. The remaining outward arm has four mixed fives and one mixed six, with port $1+p(\mathrm{arm})$. It still sends balanced counts. Positivity of the two branch counts and the untouched central table certifies the final word list and hence each intermediate write by pullback. No other existing input is needed. Replacing the branch at two different sites if desired gives two such arms with distinct boundary biases in one record.

Any comparison internal to this arm involves at most two of the four mixed fives. An untouched five can complement all its letters to change the port without affecting the queried letters, the exchange test, or either of the two complete rows it compares. Counts for the measurement and its denominator therefore balance at the two port values. All internal $(d,u)$ entries are identical at either fixed port and at every exterior weighting of it. Cross-arm comparisons in (1)–(3) nevertheless place the entire arm at its correct site.

## Positive ties at more than one site

The calibration in (2) requires only the corrected leaf weights $w_i(1+a_\alpha)$, up to a single common factor for the row comparisons. In the displayed family they were recovered from the available names. Supplying them, or a division into terminal subtrees, is a stronger observation outside that family.

There is a useful restriction on ties even on larger trees. At a one-zero site the incoming zero odds on a tied connection equal the sum of the other positive incoming odds, so this connection is unique there. At a plain site all invariant incident branch odds $S_g$ are taken in the one-to-zero direction from their adjoining restrictive sites. If any of the other incoming branches balances, its outgoing odds toward the proposed tie are one and cannot tie a one-zero sum of at least two. Otherwise $S_g>1$ on those branches by the [physical direction of the counts](../../TWO-COUNTS-20261212-001/transfer/proof.md#the-isolated-pair-at-r-13). Put $t(x)=(x-1)/(x+1)$. The plain parity equation gives $t(a_f)=\prod_{g\ne f}t(S_g)$ for its outgoing zero odds $a_f$. This follows by multiplying the signed differences of the free counts, with the sign fixed by degree minus one. Thus a positive tie $a_f=S_f$ is strictly smaller than every other $S_g$ at this plain site. Tied incidences share no endpoint.

If two such ties are contracted in a tree of plain and one-zero sites and the contracted sites are adjacent, their tie values tell which side supplies the joining connection. Let its free odds be $S$ from its one-zero end and $a$ from its plain end. At the first contracted site the tie value is $s_1=(S+a)/2$ by the sum rule at that one-zero site. At the second, $t(s_2)^2=t(S)t(a)$ by the product rule at its plain site. Here $S\ne a$, since the connecting incidence is not another tie. Strict concavity and monotonicity of $\log t(x)$ for $x>1$ give $s_1>s_2$. This orients adjacent ties when their sites and values have been identified; it does not supply arbitrary terminal calibration. The inverse above needs no tie orientations as inputs.
