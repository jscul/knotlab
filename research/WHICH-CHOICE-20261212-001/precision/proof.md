# Opposite permissions with arbitrarily close whole named tables

**Standard statement.** For each integer $t\ge3$ there are two nonisomorphic reachable stages, each after $20t-11$ births, and one bijection of all their available names for which the maximum difference of any corresponding entry of either $d$ or $u$ is at most $1/(2t)$. After the corresponding birth on names 4 and 79, a specified pair consisting of one surviving name and one fresh name is permitted in exactly one stage. For every fixed uniform rounding grid the two complete tables eventually round identically. In one of the stages alone a permutation fixing 4 and 79 also reverses a survivor's permission, with discrepancy at most $1/(4t)$. All comparisons weight each missing word once.

**Nearest known result.** The [49-birth physical replay](../../TWO-COUNTS-20261212-001/reduced/control.md#two-physical-replays) gives equal products on four names with opposite triple permissions. The [exact reader](../../OLD-MEETS-NEW-20261212-001/tie/proof.md) distinguishes the sites from the full named tables. We exhibit the loss from finite precision on those full tables, preserving the original example's exact product tie throughout one family. The histories use different preparations followed by one common birth and one named test.

## Two different stages with one matching

Use three sites requiring exactly one zero apiece, joined to one central parity equation. Write $A,B,C$ for the numbers of arms at the three sites after excluding their central connections. An arm is a loose pair, two mixed fives, or two mixed fives and a mixed six. All three arm types have equally many free fillings of either port value. A site may be inactive with all outward arms one, or active with exactly one outward arm zero. The number of active sites is even. Removing the common product of the single-arm filling counts gives

$$Z=1+AB+AC+BC.$$

Consider the two size lists

$$ (A,B,C)=(t,2t-1,2t+1),\qquad (A',B',C')=(t+1,2t-1,2t). \tag{1}$$

For reachability take the first thirteen births of the [explicit 49-birth recipe](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#a-quartet-tie-on-an-actual-one-zero-table). With $G_m$ defined there, the final four calls are

| Stage | On supplier $B$ | On $I$ | On $J$ | On $X$ |
|---|---|---|---|---|
| First | $G_{t-1}$ | $G_2$ | $G_{2t-3}$ | $G_{2t+1}$ |
| Second | $G_t$ | $G_2$ | $G_{2t-3}$ | $G_{2t}$ |

Supplier $B$ in the recipe is a knot label. Its arms belong to the first site. Each $G_m$ contributes one loose pair and $m-1$ sixteen-name arms, and costs $4m-5$ births. The earlier two-fives arm stays at the first site. The second site receives the calls on $I,J$ and the third the call on $X$. This gives (1), $20t-11$ births in each history, and the same detached factor on 26 names. Both port counts of every $G_m$ are positive, and the all-inactive central choice extends. Pulling a final missing word back certifies every birth in its respective history, as in the cited construction. At $t=3$ the first history is the replayed 49-birth stage. For every $t$ it retains the original product tie at the first site because $(1+BC)/(B+C)=t=A$. Its partition sum is $Z=8t^2$ and the second has $Z'=8t^2+t$.

Match the detached names identically. Match the two-fives arm, the four loose pairs and the sixteen-name arms by type within each site, except for one sixteen-name arm at the third site of the first history. Match this arm to the extra sixteen-name arm at the first site of the second history. Within every matched arm use one fixed bijection of the individual names respecting the two fives and the six when present. This defines a single bijection on both matrices and every survivor. For example, the groups and their members can be matched in order of creation within type. Names 4 and 79 are fixed. They are in the two-fives arm at the first site and the loose pair from $G_2(I)$ at the second, respectively. The [exact reader](../../OLD-MEETS-NEW-20261212-001/tie/proof.md#recovering-the-arms-and-their-sites) recovers the unordered lists of arm counts within this family. Their least elements in (1) differ, so even an unrestricted relabelling cannot identify the stages. The acting component, with $80t-62$ names, is the unique largest component.

For one specified fair arm at a site of size $A$ its zero probability is $q_A=(B+C)/Z$ by counting choices at the second active site. Permute the labels for the other formulas. All such probabilities in both stages satisfy $0<q\le1/(2t)$. For names in different arms put $w_i$ equal to the probability that flipping $i$ preserves a free arm's local requirements. It is one for loose names and $(2^s-4)/(2^s-2)$ for a name in a mixed group of size $s$. Complementing an entire arm fixes its port and makes $u_{ij}=1/2$ across arms. The [two-flip identity](../../TWO-COUNTS-20261212-001/transfer/proof.md) gives $d_{ij}=(1-h_{ij})/2$ there. The [arm calculation](../../OLD-MEETS-NEW-20261212-001/tie/proof.md#recovering-the-arms-and-their-sites) specializes to

$$ d_{ij}=\tfrac12-w_iw_jF/Z,\qquad
F=\begin{cases}
B+C & \text{two outward arms at the first site},\\
1+C & \text{one at the first site and one at the second}.
\end{cases} \tag{2}$$

Relabel the sites for the other cases and use primed counts in the second stage. For the first line, a joint flip exchanges the two positions for the zero, with one other active site. For the second, either orientation on the two arms can be completed with the third site inactive or active. The successful free flips balance both tested ports. These give the two factors $2w_iw_jF/Z$ for $h_{ij}$. Every entry in (2) belongs to $[1/2-1/(2t),1/2)$ in both stages.

For two names in the same arm the unequal share is local. The exchange loss is also local, since exchanging their values preserves the arm's parity and hence its port. In fact $d_{ij}$ is the probability that the transposition sends a uniform missing word outside the missing set. Each exterior distinguishing $01$ from $10$ contributes exactly one such word. Given its port bit, a matched arm has the same uniform internal law in the two stages. Therefore an internal entry of either kind has the form $v_1+q(v_0-v_1)$ for the same two conditional values $v_0,v_1\in[0,1]$ in each stage. The difference is at most $1/(2t)$. Both measurements within the detached factor agree exactly, as do the constant $d=u=1/2$ comparisons between it and the acting component. This checks every named pair.

Spend 4 and 79 in both histories. Their simultaneous flip has positive probability by (2), giving a legal birth. The six fresh names match by their new slot. Fix any one of the sixteen individually matched names in the moved arm. In the first history its three marks occupy three sites. In the second they occupy three distinct arms at just two sites. The four required rows occur together in the first case and fail in the second, by the [three-arm permission rule](../../OLD-MEETS-NEW-20261212-001/tie/proof.md#recovering-the-arms-and-their-sites). Thus this survivor can meet any of the fresh names exactly in the first history.

**Fixed precision.** Closeness alone would allow a rounding boundary between corresponding entries. Here every cross-arm $d$ approaches $1/2$ strictly from below. Each internal entry approaches its common $v_1$ from the side given by the sign of $v_0-v_1$, or equals it in both histories. Only finitely many internal templates occur, since an arm has at most sixteen names. On each such side some open interval ending at the limit has a constant rounded value for any fixed uniform grid. This proves eventual equality of both entire rounded matrices for nearest rounding with any fixed tie convention, and also for floor or ceiling quantization. At exact precision the differing partitions remain recoverable.

For an explicit sufficient bound on the usual nearest grid $\{j/N\}$, one can take $t>3N$. A loose pair gives $d=0,u=1-q$. Within a single mixed group the untested five can fit either parity, so the measurements are independent of $q$. A mark in a five and one in the six also have a second five available to fit the parity without affecting either measurement. This leaves one mark in each of the two fives. Write $D=225$ for the two-fives arm and $D=6975=225\cdot31$ if a six is attached. Their sign correlation is $r=(2q-1)/D$, and

$$ u=(1-r)/2,\qquad d=(1-(14/15)^2+3r)/2. \tag{3}$$

Indeed at fixed parity $p$ the mean sign of a mark in a mixed five is $-(-1)^p/15$: one of the sixteen words was constant. Restrict to successful flips of that mark, keeping the same denominator of fifteen. This removes one more word of the same marked sign, doubles the signed mean and gives success probability $14/15$. Hence, conditional on the group parities, the joint success-weighted sign product is four times the original sign product. The arm port is the sum of its two five parities in the ten-name arm, and one plus the sum of all three parities in the sixteen-name arm. In the latter the six retains its free parity bias $-1/31$. This gives $r$ above. Subtracting the probability of a successful flip with opposite marked signs from $u$ proves (3).

At $q=0$ the two quantities in (3) have denominators dividing $D$. For $d$ the respective values are $13/225$ and $448/6975$. At $q>0$ each changes by at most $3/(2tD)$. Any nearest-rounding boundary different from the limit lies at least $1/(2ND)$ away. For $t>3N$ each matched internal entry therefore lies on its common prescribed side before the next boundary. Cross-arm entries and the loose pairs already agree after rounding for $t>N$.

## A near-symmetry in the original tie family

Within the first stage of (1), exchange the entire loose pair at the first site with the entire loose pair at the third site, using a fixed slot bijection. Fix every other individual name, including 4 and 79. For an unmarked arm at the first, second or third site, respectively, the two values of $F$ in (2) differ by $2t,t+1,t-1$ in absolute value. A pair with one member of each exchanged arm is unchanged. Inside either loose pair $d=0$ and $u=1-q$ because its port equals the pair parity. The two zero probabilities differ by $(t+1)/Z$. Consequently the whole-table discrepancy is at most $2t/Z=1/(4t)$. In fact it equals $15/(62t)$, attained by pairing one of the loose names with a name in the mixed six of a sixteen-name arm at the first site. This site contains such an arm for every $t\ge3$. Its largest $w_i$ outside the exchanged pair is $30/31$. The other two sites and the internal comparisons have smaller discrepancies by the bounds just given. The same one-sided argument gives identical rounding on every fixed grid for large $t$. After spending 4 and 79 the survivor in the first site's exchanged pair refuses, while its match in the third site's pair is permitted. The other member of each loose pair remains individually matched throughout.

**Bits versus names.** There are $n=80t-36$ available names. For nearest rounding with spacing $1/N=2^{-b}$, all changed entries of the within-stage permutation round alike whenever $N<t$. If $N\ge5t$ its largest difference exceeds the width of a rounding interval, so the two presentations are distinguishable. For the two distinct histories, compare a name in the six of the moved arm to a name of the loose pair that stays at the first site. By (2) their discrepancy is

$$\Delta=\frac{30}{31}\left(\frac{4t-1}{8t^2+t}-\frac{2t}{8t^2}\right)
=\frac{30}{31}\frac{8t-5}{4t(8t+1)}>\frac1{6t}\qquad(t\ge3).$$

In fact $\Delta$ is the largest change across both matrices. To check it, use the common denominator $L=8t^2(8t+1)$ for the two fractions $F/Z$ in (2). On pairs of arms that stay at their sites the change is at most $12t/L$, by substituting the six unordered site pairs in (2). For the moved arm against sites one, two and three the respective absolute numerators are $16t^2-10t,8t^2-t-1,8t^2-5t-1$. The largest possible $w_i$ in the moved arm is $30/31$ and the loose name achieves $w_j=1$. An internal pair changes by at most $|q-q'|$. This last bound is at most $12t/L$ for an unmoved arm and equals $(8t^2-3t+1)/L$ for the moved arm. All these remaining bounds are smaller than $\Delta$ for $t\ge3$.

The distinct histories therefore agree after rounding for $N<t/3$ and differ for $N\ge6t$. Thus $\log_2 n+O(1)$ fractional bits per entry distinguish these two witnesses. A decoder required to work on every finite reachable stage needs at least logarithmically growing precision along these sizes. Conversely, each exact entry on $n$ names is a fraction with denominator at most $|H|\le2^n$. Two different such fractions are separated by at least $2^{-2n}$. With $2n+1$ fractional bits each rounded interval contains at most one of them, so all entries can be recovered exactly and the [general inverse](../../OLD-MEETS-NEW-20261212-001/general/proof.md) applies. The sharp requirement over all histories between these bounds is open. They bound precision per entry and do not determine reconstruction time.

## Four initial doubles give a second construction

Spend the seed's four disjoint pairs, then split each of the four resulting groups into $t$ mixed sixes by the [eight-birth replacement](../../OLD-MEETS-NEW-20261212-001/decompose/graphs.md). Each replacement allows either no odd child group or exactly one, as determined by the old group's parity, and detaches a fixed independent factor. The resulting stage takes $4+32(t-1)$ births. Its acting parity sets are the empty set and the pairs of groups from different original parts. Write $\omega=32/30=16/15$ and $D=1+6\omega^2t^2$. All groups have the same odd probability $3t\omega^2/D$. Within any group $d=0$ and $u=(1-3t\omega^2/D)8/15+(3t\omega^2/D)/2$. Across groups $u=1/2$, and the [two-flip count](../../OLD-MEETS-NEW-20261212-001/decompose/graphs.md) gives

$$d_{\rm same\ part}=\tfrac12-3\omega t/D,\qquad
d_{\rm different\ parts}=\tfrac12-(1+2\omega t)/D.$$

For $t\ge2$ spend a name in each of parts one and two. Exchange an unused group in part one with a group in part three, matching slots and fixing all other names. Every within-group entry, every $u$, and all detached-factor entries and comparisons match exactly. The whole discrepancy is $(\omega t-1)/D<1/(6\omega t)$, attained on a changed part comparison. Both cross-group values approach $1/2$ from below, giving the same rounded tables eventually on every fixed grid. A survivor from the exchanged group in part three can meet each fresh name because all three pairs of marked groups belong to the allowed parity sets. Its match in part one cannot, since two of the three groups belong to that part. The common spending pair is legal in both presentations.

## Physical controls

The [check](check.py) constructs both physical histories, verifies legality at each write, and compares every named pair, including the 26 detached names, with the single specified matching. It checks all acting entries against the arm formulas through the earlier exact transfer and checks each marked birth independently by conjoining the original relation and forgetting its two inputs. Both checks use exact fractions. The first history at $t=3$ also agrees birth for birth with the earlier replay.

| $t$ | Births | Matched pairs | Largest change, distinct histories | Largest change, within-stage permutation | Coarsest separating tested binary spacing for both |
|---:|---:|---:|---:|---:|---:|
| 3 | 49 | 20,706 | $19/310$ | $5/62$ | $1/4$ |
| 5 | 89 | 66,066 | $105/2542$ | $3/62$ | $1/8$ |

At $t=3$ the two distinct stages agree in every rounded entry at spacing $1/2$. After spending 4 and 79, both have fresh name 303. In the first, survivor 166 may meet it, with loss $12/31$. Its matched survivor 112 in the second refuses, with loss $1/2$. At $t=5$ every rounded entry still agrees at spacing $1/4$. The matched survivors 310 and 160 have losses $79/186$ and $1/2$ with fresh name 543, respectively. The [full results](control.json) include the controls on whole loose-pair exchanges. Nearest rounding in the replay uses ties to even.

From the repository root, `timeout 90s prlimit --as=805306368 -- .venv/bin/python -B research/WHICH-CHOICE-20261212-001/precision/check.py` reproduces the result. The $t=3$ pilot took 2.65 seconds and the complete run took 11.90 seconds, peaking at 89,628 KiB.
