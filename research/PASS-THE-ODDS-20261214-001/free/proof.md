# How many earlier payments can one actual loss need?

**Theorem.** Start at the single eight-name knot. Draw an eligible name uniformly and then a legal partner uniformly. Fix a bound $B\ge14$. At any actual payment $f$, look at **one** meeting of surviving names possible just before $f$ and impossible just after. Count distinct earlier payments in parts of size at most $B$ whose individual omission restores that meeting after $f$. Replay every other payment through $f$ on the same inputs, in the same order, identifying outputs by their actual birth and slot. The remaining payments must all be legal. Take the largest count $K_n(B)$ over all such observations through physical birth $n$, with zero for no observations. Almost surely, for all sufficiently large $n$,

$$
  c\,\frac{\log n}{\log\log n}
  \ \le\ K_n(B)\ \le\ (1+o(1))\,\frac{\log n}{\log\log n}
$$

for some deterministic $c>0$. The lower bound already holds when each counted payment is itself a loss and **each** is needed for the corresponding watch at **every** later listed loss. Its legal rival gives the same restoration as omission. Between those losses all six names carrying the parity test are spent and replaced. The upper bound allows different meetings lost at the same $f$, counts any earlier payment at most once, and puts no bound on the part at $f$, intervening births, or other earlier causes. The two constants need not agree.

The [design](../rounds/three.md) measures the largest number of individual interventions that matter. It does not count independent bits. Earlier work gives [arbitrary finite dependence](../../FREE-CAUSE-20261212-001/cost/proof.md) and a [scale for large divisions](../../RENEW-CAUSES-20261213-001/escape/sharp.md). The new measurement bounds the accumulation of causes of a common loss, over all choices in hindsight. We give the waiting and counting arguments below.

## Why all the earlier payments compete

We use the [part theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) and [product rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices). Parts are independent factors of the missing words. All names are eligible. Every pair in a part may meet. A payment replaces only its own part by one or more parts on four more names in total. A family here means the descendants of an entire part, including every piece separated from it.

1. If omitting $e$ matters at $f$, the acting part at $f$ must be in the family of the prepayment part of $e$. Indeed the partition **before** $e$ is still available on omitting $e$. The actual remaining history uses no payment between that family and the outside. The exterior missing factor therefore evolves identically. Every meeting newly lost at $f$ was possible before $f$, so lies in its acting part. A change confined to another factor could not restore it.
2. List any $k$ such payments in chronological order. The part of each next one is in the family of the preceding one. Otherwise their two families stay disjoint and cannot both contain the acting part of $f$. No consecutive causal link is required for this argument.
3. Every one of their $6k$ issued names is untouched through $f$. Otherwise the actual later payment spending such a name has a missing input on the corresponding omission. This requirement concerns the output of each **omitted** payment. The six that transmit the parity in the lower bound come from a different payment.

## Paying for every possible next choice

After a prefix of $j\ge1$ marked earlier payments start with the whole family of the latest one. Let $m$ be its current size. End the count at the first touch of any of the $6j$ issued names, including those now outside that family. Before this stop use value

$$ V=\frac{m}{6j-4}, $$

and use zero at and after the stop. Count one for each actual birth inside the family which does **not** end the count. At any live stage of total size $N$ its conditional probability $p$ is at most $m/N$. The conditional probability $d$ of ending the count is at least $6j/N$ by the first name alone. The events are disjoint even when an issued name is in this family. Hence

$$
  \mathbb E[\Delta V+\text{count at this birth}\mid\text{past}]
       =\frac{6j\,p-m d}{6j-4}\le0.
$$

A safe exterior birth changes neither term. Sum to a finite horizon, drop the nonnegative final value, and increase the horizon. The expected number of all potential next marked births from this prefix is at most $(b_j+4)/(6j-4)$, where $b_j$ was the size just before the latest marked payment. We charged even the births that will never qualify.

To avoid conditioning on a future loss, count **all** finite prefixes obeying just nesting and non-use up to their last mark. Every prefix through a specified birth is observable then. Start at any one of the first $n$ physical births. Sum the conditional estimate separately at every such prefix, once per possible next birth. For bounded paid sizes this gives

$$
 \Pr\{K_n(B)\ge k\}\le
 \min\left\{1,\ n\prod_{j=1}^{k-1}\frac{B+4}{6j-4}\right\}.
$$

There is no multiplier for which final watch was used or when it was lost. A single prefix suffices for existence. Even without a size cutoff the sum over length-$k$ prefixes of the weights $\prod_{j<k}(6j-4)/(b_j+4)$ has expectation at most $n$. Thus the same probability bound applies if just the geometric mean of the first $k-1$ values $b_j+4$ is at most $B+4$.

The log of the untruncated right side is $\log n-k\log k+O_B(k)$ by summing logarithms. Take $n=2^i$ and round $k=(1+\epsilon)\log n/\log\log n$ up. The probabilities have finite sum over $i$. Their tails tend to zero, so almost surely only finitely many bounds are exceeded. Use monotonicity between successive powers of two and send positive rational $\epsilon$ down to zero. This proves the upper statement.

## One fully priced trial

Take a newly separate mixed even six, whose missing words have weights two and four. The [four-payment calculation](../switch/proof.md) uses two old pairs to issue U and V, pays one U with one V, then pays the last old pair to issue the next mixed even six. On the third payment the old pair separates from the other survivors. All four steps use only that six and its descendants. The acting parts have sizes 6, 10, 14 and 2. Repeat $k$ times followed by the first three steps again. Mark the $k$ earlier crossings and watch a survivor of the final old pair with a survivor of the final U. Omitting any marked crossing restores **that same** meeting. The crossed inputs and its six are never requested again. Changing that payment to the specified legal rival does the same. The [independent checks](../repeat/check.md) give finite examples.

Choose fixed slots for this sufficient event. Require these $4k+3$ births to be the entire next sequence **in the original trial family**, including all newly separated parts. Only other families already separate at entry may intervene. This protects the replays. A part which separates midway on the actual history need not have separated on the omitted one. Every outside payment before the end remains legal in each comparison by the initial factorization. There is no deadline on the actual physical birth number within this trial.

The trial's $i$th local birth, counting from zero, has $6+4i$ first-name possibilities. Its designated unordered pair has probability at least $2/[13(6+4i)]$. Hence for a constant $C$ the probability of the whole specified word is at least

$$
   \prod_{i=0}^{4k+2}\frac{2}{13(6+4i)}
       \ \ge\ \exp[-4k\log k-Ck]\quad(k\ge2).
$$

No favorable redraw is used. This lower bound concerns one trial. We next show why the number available by a physical birth count is large enough.

## How many trials happen on one drawn history

Give each eligible first name a rate-one exponential clock and use a separate uniform partner draw. This is a proof device. It leaves the order law unchanged. The minimum of $N$ independent such waits has tail $\exp(-Nt)$ and the winner is uniform, independently of this wait. The residual waits after a different name wins again have the same independent exponential law. In particular disjoint autonomous parts can be run on independent clocks. All times below are auxiliary.

The time to the first $n$ physical births has mean $\sum_{i<n}1/(8+4i)=(\log n)/4+O(1)$ and bounded variance by summing $1/(8+4i)^2$. The chance of a deviation greater than $\epsilon j$ at $n=2^j$ is therefore summable in $j$. Monotonicity gives $(1/4+o(1))\log n$ almost surely at every large $n$. This also excludes infinitely many physical births in finite auxiliary time. Inside any family the same argument starts from its own size, since a local birth adds four there. Birth order inside the family is independent of its waiting times.

Use the [separate children theorem](../../EIGHT-MAKERS-20261211-001/names/proof.md#passing-production-to-the-next-family). Starting from the seed, and also starting from an independent mixed even six, a continuing observer registers infinitely many separate sibling pairs almost surely. Its choices of which releases to register depend only on what it has already seen on the continuing side. Each pair independently pays to give a separate mixed even six. Never examine a sibling's future in choosing its registration. These statements concern observation and hold with all competing draws left in place.

From one such six use the first three registered pairs in registration order. The time until all three have paid is finite almost surely. Fix a finite deterministic $T$ for which the probability $p$ that all three have paid within $T$ exceeds $1/2$. On this event designate the first two issued sixes in registration order for further multiplication and reserve the third as one trial. Otherwise designate none. This decision uses the continuing side and the three first pair waits. It does not use any of the three sequences **after** the sixes were issued, even if some work there has already occurred in the physical history. No other family is stopped. This yields independent numbers of designated children, two or zero with mean $\mu=2p>1$. All generation-$j$ issuances, including reserves, occur within $jT$ of the first issue.

Here is the elementary growth estimate. Choose $1<\rho<\mu$. Given $z$ designated families, the chance of fewer than $\rho z$ next generation is at most $1/[z(\mu-\rho)^2]$ by the variance bound. There is positive probability all parents have two children for the first $l$ generations. Starting with $2^l$ families, the sum over $i\ge0$ of $1/[2^l\rho^i(\mu-\rho)^2]$ is below one for large $l$. Thus with positive probability there are at least $\rho^j$ designations eventually and half as many reserve trials in each generation. The original seed supplies infinitely many independent sibling attempts at this multiplication, so almost surely one succeeds. This observation concerns only designations. The reserved trials remain independent given the designating histories. Equivalently prove the next statement for each attempt on its own event of growth and then take the countable union of exceptional null sets.

Put $k_j=\lfloor\eta j/\log j\rfloor$ for large $j$, with $0<4\eta<\log\rho$. Inside each reserve the mean time for the trial is $O(\log(k_j+2))$, independently of the choice of payments. The chance the trial succeeds within time $j$ is at least $\exp[-4k_j\log k_j-Ck_j]/2$ for all large $j$. Conditional on the designations, the chance no generation-$j$ trial succeeds by this deadline when at least $\rho^j/2$ are available is at most

$$
  \exp\!\left(-\tfrac14\,\rho^j\exp[-4k_j\log k_j-Ck_j]\right).
$$

These probabilities have finite sum. Almost surely, for every sufficiently large $j$, one physical observation with at least $k_j$ linked earlier causes exists by auxiliary time $t_0+j(T+1)$, where $t_0$ is a finite start time. The time conversion, for example with $j=\lfloor\log n/[8(T+1)]\rfloor$, proves the lower bound by birth $n$. It works simultaneously for all fixed integer $B\ge14$.

## Where influence ends in this construction

The same sample almost surely contains the finite histories in the lower bound at unbounded lengths. The beginnings can differ. There are three distinct limitations.

* Every one specified earlier omission eventually becomes impossible to replay. Its issued six, while untouched, is at risk from at least six of the first-name choices at every physical draw. The sum of these hazards diverges. This does not stop a chain which needs only the immediately preceding loss each time.
* On this four-payment route the six carrying the condition really changes, but the **six issued by the loss** is left behind. The old single-omission comparisons are valid while those receipts are untouched. An earlier payment that has been spent may still matter under a matched rival, a different test.
* Even with arbitrary waits the two routes here cannot continue forever by always taking the output from the last of three internal doubles on each carrier. To check this directly, suppose the first double of an intact six has occurred without an outside use. Until a touch of its remaining four or its first issued six, these ten names stay in one part. Indeed their missing condition is $M(U)[M(R)\lor p(U)=0]H(1+p(R)+p(U),z)$ for the four $R$, six $U$ and exterior $z$. Work elsewhere only changes $H$. At any supported combined parity every pair of the ten can flip while keeping both groups mixed. If the part has $z'$ other names, a touch of the ten has $45+10z'$ possible unordered pairs of equal weight. At least $24+4z'$ spend a member of the four with someone outside that four. This fails the required replacement with conditional probability at least $2/5$, even after summing over arbitrary earlier non-touches. There is almost surely a touch. The next carrier, if obtained, is uniquely determined at the third such double. The chance of $k$ consecutive completions from a given intact issue is at most $(3/5)^k$. A countable union over starting births still gives probability zero for everlasting completion. [Earlier work](../../MOVE-CHOICES-20261212-001/free/overlap.md) considers a wider choice of children.

This leaves open indefinite renewal by moving between groups with different preparations. The theorem measures an increasing number of actual causes under a specified intervention. The repeated examples communicate just one parity possibility. They do not establish that the number of independent bits needed for a later decision increases.
