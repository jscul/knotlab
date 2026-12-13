# What one released six can pay through the second loss

**Standard statement.** Fix an actual finite history with a separate, intact mixed-even six $Q$ and an unused receipt $H$ outside it from an earlier loss $h$. Draw a uniform eligible first name and a uniform legal partner. Count every distinct paid loss $e$ in the family of $Q$ for which $h\to e$, then every distinct paid loss $f$ for which $e\to f$ for at least one such $e$. Each arrow omits just its own source on the full physical tape. A later use of $H$ is retained when testing $e\to f$. Uniformly in the starting history, the first count has mean at most $44807/62400$. Its subset whose members actually go on to affect another loss has mean at most $105583003/158558400<2/3$. The **whole second count**, including second losses after the use of $H$, has finite mean. It has a uniform effective truncation error $O((1+\log(L+2))/(L+1)^{1/6})$ after $L$ services of this family's entire physical future. Using the new receipt-isolation result improves the first two means to less than $0.287$ and $1/4$, respectively, and the truncation error to $O((1+\log^2(L+2))/(L+1))$. The sharper tail also holds from any fixed finite physical loss. Whether the second-generation mean is below one remains open. [Stronger estimates](strong.md)

**Nearest known result.** Previously all divisions before the first use of $H$ together had mean at most $4/5$. Some children already have arbitrarily large expected numbers of further losses at their own births. The estimate below charges the work giving them that opportunity, including when the choice of child is retrospective. [One receipt and the rank count](../../FIRST-DEPARTURE-20261213-001/restart/proof.md) · [Unbounded conditional mean at the child](../../RENEW-CAUSES-20261213-001/renewal/move.md)

## The family and its two deadlines

The family has $n_j=6+4j$ available names after its $j$th service, including all parts it has put aside. In its local draw the first name is uniform on those $n_j$ and then the partner is uniform in the same complete part. Before a family service, work outside cannot change its actual factors. A use of $H$ has hazard at least $6/N$ and family service has hazard $n_j/N$ at a full cut of size $N$. The former is disjoint from the latter. Consequently one may expose the infinite freely drawn local tape and dominate the number of services before expiry of $H$ by an **independent** random index $K$ with
$$
s_j=\Pr(K\ge j)=\prod_{i=0}^{j-1}\frac{n_i}{n_i+6}.
$$
For example, use independent rate-one first-name clocks. The family clock has rate $n_j$ between its $j$th and $(j+1)$st services. Give each of the six names of $H$ a first-name clock that continues running in the upper comparison even if the name is spent earlier as a partner. Stop the comparison at the first of those six clocks. The resulting upper deadline and all local waiting times are independent of the local pair choices. Actual outside work can expire $H$ sooner or remove odd support sooner. Every finite local service index is reached almost surely under uniform first names. [Coupling and physical omission](../../RENEW-CAUSES-20261213-001/renewal/reduction.md#a-limit-using-the-real-cost-of-waiting)

We use $\sum_{j\ge1}s_j=3$, $s_j=O((j+1)^{-3/2})$ and
$$
T_j=\mathbb E[n_K\,{\bf1}_{K\ge j}]=3n_j s_j .
$$
Starting at any size $b$, the same capped family has an expected $b/2$ more services. This follows by telescoping $n_i s_i-n_{i+1}s_{i+1}=2s_{i+1}$, with $n_i s_i\to0$, and gives the identity for $T_j$. The decay of $s_j$ follows by summing the logarithms of its factors.

At a first loss $e$ in a part of size $m$, only that part's descendants can furnish a loss needing $e$. Starting just after $e$, they have $m-2$ names outside its new receipt. Each safe service increases their number by four, their first-name rate bounds the safe-service rate from above, and expiry has rate at least six. Half their current count pays for each safe service through this new deadline by conditional drift. Thus $(m-2)/2$ bounds the mean number of all further actual losses needing this $e$. The formula also applies when unrelated local or exterior services intervene. [Safe-service proof](../../RENEW-CAUSES-20261213-001/renewal/price.md#what-one-payment-can-cost)

## The first three local services

For a supplier with $a$ still available original names, set
$$
(b_0,\ldots,b_6)=(1,1,1,1/2,2/5,1/4,1/5).
$$
Then $b_a$ bounds the chance of reaching two or fewer before the upper deadline. In the clock units above the killing rate is six. If $i$ is the rate of internal two-name touches, the single-touch rate is $2a-2i$, with $0\le i\le a$. For $a\ge3$, the inequality
$$
i(b_{a-2}-b_a)+(2a-2i)(b_{a-1}-b_a)\le 6b_a
$$
holds at both endpoints and hence throughout. Stop at the first depletion or expiry. At each cut the number of loss payments so far is at most the number of depleted suppliers. Every loss adds a part, and the number of independent part parities can increase by at most one per depleted supplier. [Rank proof](../../FIRST-DEPARTURE-20261213-001/restart/proof.md#one-additional-equation-per-supplier)

No loss occurs at either of the first two services. The first doubles in $Q$. After the second, the three current supplier sizes just before service three have the distributions below. All fourteen names share one complete menu then. Define
$$
B(\mathbf r)=\sum_{u\in\mathbf r}\sum_{a=0}^2
 \frac{\binom ua\binom{14-u}{2-a}}{91}\,b_{u-a}.
$$
Use the same sum with $\mathbf1_{u-a\le2}$ in place of $b_{u-a}$ for $D(\mathbf r)$, the expected number already depleted by service three. The new six of that draw is still intact. The last column uses the even entrance on the physical names. [Exact third-draw alternatives](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws)

| Second payment | Share | $\mathbf r$ | $B$ | $D$ | Third draws losing a meeting |
|---|---:|---|---:|---:|---:|
| Double in the original four | $6/45$ | $(2,6,6)$ | $691/455$ | $1$ | $60/91$ |
| Double in the new six | $15/45$ | $(4,4,6)$ | $558/455$ | $12/91$ | $0$ |
| One from each group | $24/45$ | $(3,5,6)$ | $1191/910$ | $36/91$ | $33/91$ |

Averaging gives $\bar B=8936/6825$, $\bar D=106/273$, and third-loss share $128/455$. On $K\ge3$ use $\bar B$ for the first three suppliers and $1/5$ per supplier born at or after service three. On $K=3$ the rank count overpays by precisely the already depleted count less the actual zero-or-one loss count. The future caps used for $b_a$ are applied at the third cut, before knowing whether $K=3$. Consequently the expected number of **all** physical losses through $K$, even before testing the need for $h$, is at most
$$
s_3\bar B+\frac15\sum_{j\ge3}s_j
 -(s_3-s_4)(\bar D-128/455)=\frac{44807}{62400}.
$$
Here $s_1=1/2,\ s_2=5/16,\ s_3=7/32,\ s_4=3s_3/4$.

For a sharper price on first losses which actually have a child, remove some third-draw losses that cannot do so. In the first row, 36 of the losing pairs cross the two sixes, leaving the receipt in a sixteen, and 24 cross the residual pair to a six, leaving the receipt in a twelve. The total family size is eighteen. The next family service uses that receipt with respective probabilities $5/9$ and $17/33$, since the receipt-touch rate in a menu of size $c$ is $12-30/(c-1)$. Such a draw leaves no later defined test of that third loss. In the last row, 15 losing pairs use an ordinary triple and five, and 18 use an ordinary triple and six. The respective chances of any further actual loss needing that payment are at most $2/15$ and $24/385$, even through unrestricted waits. [The two supplier sizes](../../RENEW-CAUSES-20261213-001/paired/successor.md#probability-from-the-actual-cut) Thus from the last bound we may subtract at least
$$
s_3\left[
 \frac{6}{45\cdot91}\left(36\frac59+24\frac{17}{33}\right)
 +\frac{24}{45\cdot91}\left(15\frac{13}{15}+18\frac{361}{385}\right)
\right]=\frac{7309}{150150}.
$$
The resulting bound is $3216251/4804800$. In the first row there is one further saving. A receipt-preserving next service cannot lose an old meeting. The separate pair consumes both its names when served, and the separate six has its first double. In the main part the old names outside the receipt are two mixed fives, or one free letter and a mixed five. A cross leaves every shortened five with four mixed names. A double in a five leaves three, whose mixing in both watched words permits either parity of the new six. In each case all surviving old pairs in that menu continue to meet. Thus after a safe next service the receipt still has all the surviving old names of its previous menu as companions. Its menu size is at least $12-2=10$. At the following family draw its touch probability is at least $(12-30/9)/22=13/33$. These failures follow an untouched first draw and are disjoint from the previous deduction. They save a further
$$
s_3\,\frac6{45\cdot91}\left(36\frac49+24\frac{16}{33}\right)
 \frac{13}{33}=\frac{19}{5445}.
$$
This proves the stated bound below $2/3$. It counts a child with any further effect once, however many actual targets it has.

A second loss can occur **after** the use of $H$. Take a physical $h$ supplying the odd entrance on omission. In $Q$ first double to issue $A$, then cross an original name with an $A$ name. The resulting groups are an original triple, the $A$ five, and a fresh six $B$. Pay an original triple name with $B_1$ at $e$. This is a positive third-draw loss in the last row. Double two unchanged names of the external $H$, ending just the $h$ comparison. Shorten the five surviving $B$ names three times by singles, using two different $A$ names and then a name of the receipt of the second single as partners. The third single separates an opposite $B$ pair. Before it a member could meet a surviving $A$ name. Omitting just $e$, the restored $B_1$ can be held opposite the untested surviving $B$ name while the tested member flips with that $A$ name. The other restored input of $e$ can fit the total with the first separated pair in its actual opposite section. The intervening double on $H$ stays in its unchanged outside factor. This is a finite positive-probability history for the claimed two deadlines. [Single-omission witnesses](../../RENEW-CAUSES-20261213-001/paired/successor.md#a-comparison-through-arbitrary-later-payments)

## Paying for every service joining different physical blocks

Make the record of holders and shared names starting with the independent six as its root. It gives the exact actual factors of the family. This representation is used for prices. The original history and its actual receipts define each causal comparison. A block here is a maximal physical block under deletion of a single holder, keeping parallel shared names. A pair of names whose distinct holders have no common block has an intermediate holder $v$, distinct from both, whose deletion puts them in different components. The paying birth connects both components away from $v$. We need a size-weighted count of such payments on the **entire** family tape.

For each $v$, follow its components on deleting $v$ from the growing record. The older part, if present when $v$ is born, is connected and has priority. A new component arises only at a payment taking both inputs from $v$. Give that component the identity of this double. At a merger of components for this $v$, retain the one with oldest holder and retire the other component's identity. The retained identity always dates from its oldest holder, except for the older part which keeps priority. Thus every payment with no common block retires at least one previously issued double identity. Charge one of them to it. One double issues an identity only for its own input holder $v$ and pays at most once.

There is also a location bound on each charge. Suppose the retired identity came from a double at local service $i$ in a menu of size $c$. Immediately after $i$, regard its outputs collectively as a permission family of size $c+4$, including all parts into which that menu divided. At all later times the family grows by four per service within it and never joins a part outside it. Each holder born later has one definite family relative to that cut, as do all six names of the holder just issued at $i$. Links between two of these holders keep this family identity, since the earlier holder supplied an actual input to the later one. Every holder of the retiring component was born at or after $i$. That component is connected away from $v$ and contains the holder issued at $i$, so all its holders have this same family identity. The merging payment takes an actual input there. Its acting size is at most the total size of that double's family at the time of charge. This covers later subdivision of the part and mergers involving more than two old blocks.

Given a local service in a part of size $c$, the chance of any same-holder double is at most $\min(1,5/(c-1))$, since a holder has at most six available original names. Hence the conditional expected issuance cost $c+4$ at this service is at most ten. Until the independent upper deadline, the conditional expected terminal size of the family issued by the double is at most $3(c+4)$, using its pure birth rate or its proportional growth below. The sum of the expected issuance costs is at most $10\mathbb E K=30$. It follows that
$$
\mathbb E\sum_{\substack{j\le K\\ \text{inputs have no common block}}}
   m_j\ \le\ 90,                                             \tag{1}
$$
where $m_j$ is the size of the menu acting at service $j$.

## The price of a further loss

At a current complete menu of size $m\ge24$ let $q$ be the conditional probability that its two uniform inputs have distinct holders with no common block. If $q<1/28$, a centroid of its incidence tree, weighted by its $m$ names, is a block. A holder centroid, with at most six direct names, would give $q\ge(m-6)(m/2-6)/(m(m-1))>1/28$. If $o$ names are off the centroid block, their ordered mates on other centroid branches give $o\le 2qm$. Discard these and the direct names on each block holder with such a populated branch, at most six further names per discarded off-block name. Each remaining direct group occurs only through its parity at this block and an optional mixing test. Consequently there are at most $14qm$ exceptional names. The exact menu has one total, the ordinary mixing predicates and free letters on the other names, and a predicate on the exceptional names. Only constant words can be excluded at a direct holder, and complementation exchanges those constants. [Centroid and local tables](../../RENEW-CAUSES-20261213-001/escape/proof.md#finding-a-large-ordinary-collection-using-the-current-history)

When the payment meets two different nonexceptional holders, its new six is mixed and otherwise enters only the joint total. The two inputs are removed by taking both old values in their respective predicates. If neither shortens a mandatory mixed triple, every surviving old pair still meets. Each shortened mixed group keeps at least three names and every old singleton or two-letter flip there works. Unchanged predicates retain their flips, and the new six can fit either total. If a triple shortens with an ordinary mixed group, its conditional mean number of **all** future loss payments needing this payment is at most $8/15$. [Ordinary loss with arbitrary other predicates](../../REBUILD-SPLITS-20261213-001/mark/proof.md) If it shortens with a free letter, the new cause is sterile. Its separated opposite pair cannot redeem to odd with the restored third letter fixed, since that would require both equal old orientations to mix with that same letter. In the remaining family there is no predicate on the free partner to relax by omission. Every other predicate remains necessary and the intact new receipt in the paid history can fit the total. A meeting between the two separate families already lacked the actual precondition. This applies even if the separated pair receives service.

Treat same-holder payments separately for an upper bound. All other potentially expensive payments in the large menu have local probability at most $28q$. For $q<1/28$ this follows from the endpoint marginals for the exceptional names, and for $q\ge1/28$ it follows from probability at most one. At each service its past and its acting menu determine $q$ before the pair is sampled. Hence the expected sum of $m_j$ at these expensive payments through $K$ is at most 28 times (1). The corresponding sum for all same-holder doubles is at most 30. These are bounds on actual preparatory draws without selecting future successful menus. For $m<24$, the whole-family cost $(m-2)/2$ is at most ten. Applying that cost also to the expensive cases and using the ordinary bound for the others gives, for the number $Y$ of distinct second losses,
$$
 \mathbb E Y\ \le\
 10\,\frac{44807}{62400}+\frac{28\cdot90+30}{2}<1283.        \tag{2}
$$
In this upper bound duplicate parents of one $f$ can only increase the sum. The measured $Y$ counts that one physical payment just once. An increase of the local conditional mean along selected histories is compatible with (2).

## Discarding a finite tail

On the free family tape, given a same-holder double at service $i$ with acting size $c$, its whole family's expected size after deterministic service $k\ge i$ is exactly $(c+4)n_k/n_i$. Indeed a family of size $y$ receives the next service with probability $y/n_j$. Independently draw $K$ as above. In (1) count only mergers later than $b$. The expected weighted charge at all such mergers is at most
$$
 10\sum_{i\ge1}\frac{T_{\max(i,b)}}{n_i}
 \ =\ O\!\left(\frac{1+\log(b+2)}{\sqrt{b+1}}\right).
$$
For the first $b$ terms use $T_b=3n_b s_b$. The remaining terms use $T_i/n_i=3s_i$. A double gets paid no more than its family's size at $K$ on $K\ge\max(i,b)$. The other terms in (2) for $j>b$ are bounded by a constant times $\sum_{j>b}s_j$. Therefore the same displayed rate bounds the mean number of all targets of parents born after $b$, irrespective of their later waiting times.

Consider an earlier candidate parent issued at $j\le b$. Conditional on its birth, the probability of its receipt still being intact through local cut $L\ge b$ is at most
$$
 \prod_{a=j}^{L-1}(1-6/n_a)\le(n_j/n_L)^{3/2}.
$$
It then has at most $n_L/2$ expected further safe services in the whole family. The independent grant $\{K\ge j\}$ costs $s_j$. Summing over these $j$, and using $\sup_j s_j n_j^{3/2}<\infty$, costs at most $C b/\sqrt{L+1}$. For $1\le b\le L$, the preceding charges give the explicit bound
$$
15\sum_{j>b}s_j+
140\left(T_b\sum_{i=1}^b\frac1{n_i}+3\sum_{i>b}s_i\right)
+\frac{\sum_{j=1}^b s_j n_j^{3/2}}{2\sqrt{n_L}},
\qquad \sum_{j>b}s_j=\frac{n_b s_b}{2}.
$$
Taking $b=\lfloor(L+1)^{1/3}\rfloor$ proves the truncation estimate. Both this estimate and (2) still cover the larger local calculation that grants the entire odd entrance at every exterior and uses the independent deadline for the first link. Its pooled mean can therefore be approximated in expectation by finite local enumeration with rational weights and this tail bound. The physical exterior can prevent some of the first links counted in that upper calculation. The [equal-present control](../../RENEW-CAUSES-20261213-001/information/check.md) shows why the actual omissions must still be retained to compute the exact count on a specified history.

The same tail bound controls the unweighted physical count itself. Write $Y_L$ for distinct second targets found through local service $L$. Since $Y_L\le L$, Markov's inequality gives
$$
 \Pr(Y>2L)\ \le\ \frac{\mathbb E(Y-Y_L)}{L}
       =O\!\left(\frac{1+\log(L+2)}{(L+1)^{7/6}}\right).
$$
In particular every moment of $Y$ of order strictly below $7/6$ is bounded uniformly over all admitted exterior histories. Moment estimates for counts above order one use the pooling rule here.

For a **specified finite physical history**, the true mean is also effectively approximable, including the actual outside support. For fixed $L$, truncate the full physical enumeration at $G$ more global births and at the $L$th local service, whichever comes first. If global size starts at $N_0$, each draw's family-service probability is at least $6/(N_0+4a)$ after $a$ draws. Independent uniforms for these choices couple the family-service indicators above independent Bernoulli variables of those parameters. The chance of fewer than $L$ family services through $G$ is at most
$$
 \exp(L)\prod_{a=0}^{G-1}\left(1-\frac{6(1-\exp(-1))}{N_0+4a}\right),
$$
by the exponential Markov inequality. For fixed $L$ this tends effectively to zero. Multiplication by $L$ bounds the extra expected error from the global cutoff. The preceding explicit expression bounds the local-cutoff error. The finite calculation groups witnesses for each target only after doing the separate literal omissions. This convergence supplies no assertion about the computational cost of resolving a small numerical gap.

A [separate root calculation](root.md) identifies all but eight potential first losses as payments inside a group whose original parity has already been fixed by the even entrance. Whether the full second generation contracts, or whether its next entrance is again one fresh independent six, requires a sharper estimate. An indefinitely continuing line under this first-name draw remains open. Uniform unordered legal pairs have a different service weighting and their infinite-line exclusion uses the [separate late-draw argument](../../FREE-CAUSE-20261212-001/turnover/pairs.md).
