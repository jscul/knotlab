# A decreasing bound for any released six, including a change of cause

**Theorem.** Draw an eligible name uniformly and a legal partner uniformly. Start at **any** observed release of an intact, independent mixed-even six $Q$ with an outside, still unused receipt of one actual earlier loss $h$. All the preparations from here on are paid. Follow every part descended from $Q$. At any direct loss $f$ requiring $h$, and at **every** further loss $g$ requiring such an $f$, take the new parts left by that payment, except the one containing its own receipt. A nonpair costs one, a pair costs $1/5$. Pool the targets under the [named test](../instrument.md). The expected bill for **all** these parts is less than $24/25$. This is a weighted count of destinations. It includes replacements that work after the original receipt expires. It does not count every payment as one.

In particular, almost surely no infinite line keeps returning in this way to independently released sixes or pairs every one or two causal links, even chosen in hindsight. An observed extension to larger destinations and the exact limits follow below. The number of intervening physical births is unlimited. No part is chosen for service.

**Nearest result.** Earlier bounds covered [one receipt](../../FIRST-DEPARTURE-20261213-001/restart/proof.md) or [specific kinds of simultaneous outputs](../../REBUILD-SPLITS-20261213-001/mix/proof.md). A [separate calculation for a specified outside part](price.md) counts actual second payments. Here the extra information is the [all-history ending rate](../review/isolation.md) and a price for waiting on the actual payments still in use.

## Two deadlines

A rate means probability per physical draw times total population. An intact receipt of a still effective comparison has an ending event of rate at least eight. The event can be chosen to exclude a direct successor on its own draw. Use first touch, or any service of its eight-name menu. If a service leaves a six-name menu for the first time, **allow** that service. The comparison cannot matter later, but for counting only, retain its record until a later service picks one of those six first or one of two additional family names first. With an internal record there are at least eighteen names by the first possible loss. Choose the two extra names from the observed family at each step. Killing an already sterile record need bear no relation to the service it is charged on. This convention gives rate at least eight even there. It never skips a true link. For an outside receipt we can instead leave a rate-eight independent waiting time for the sterile case.

The number of services in the whole family before the outside comparison ends is dominated by an independent rate-eight stop. Use the [independent name clocks](../../RENEW-CAUSES-20261213-001/renewal/together.md#how-much-a-list-of-causes-buys). The outside process never draws on this family. Couple the comparison stop by retaining eight units of the guaranteed ending rate while alive, and running at rate eight independently after death. This uses no local choices. The upper stop can include excess work even after the physical receipt was spent. Write $K$ for the count of local services at that stop. With $m_i=6+4i$,
$$
 \Pr(K\ge j)=\prod_{i<j}\frac{m_i}{m_i+8}=\frac{15}{(2j+3)(2j+5)},\qquad
 w_j=\Pr(K=j)=\frac{60}{(2j+3)(2j+5)(2j+7)} .
$$
These probabilities are independent of the sequence of local pair choices.

Register **every** physical loss in the family through $K$, once per payment. Use the ending convention above. At $K=j$ keep all $k$ remaining records. If none remain use this cut. Otherwise keep all work up to **just before** the service ending the last of these records. Register no new deadline after $K$. These enlarged histories cover every direct target and every second target. The latest $f$ that can matter was registered by $K$, and its $g$ had to precede its ending service. Several different $f$ can pay for one $g$. The bill below uses one history through one last cut.

## One charge per supplier at that cut

Write $C,U$ for the numbers of parts and of nonpair parts. Initially both equal one. The cumulative price above, even charged to **every** division, is at most
$$
 (U-1)+(C-U)/5 \ \le\ \sum_i R(r_i),\qquad
 R(0)=R(1)=1,\quad R(2)=1/5,\quad R(r)=0\ (r\ge3).
$$
Here $r_i$ counts unspent names of supplier $i$, including the original six. The first comparison overpays by $4/5$ per redeemed pair. The second is the [last-cut rank estimate](../../REBUILD-SPLITS-20261213-001/mix/proof.md#a-stronger-charge-when-more-than-a-pair-separates). In particular the number of losses up to any service $j$ is at most $C-1\le\#\{i:r_i\le2\}\le\lfloor j/2\rfloor$.

For one record, the conditional mean reward of a supplier with $r$ names just before that record ends is at most
$$
 (v_0,\dots,v_6)=(1,1,7/15,11/45,7/45,29/315,1/15).
$$
Indeed take $v_0=v_1=1$ and maximize
$$
 \frac{(2r-2d)v_{r-1}+d v_{r-2}+8R(r)}{2r+8-d},
 \qquad d=0,\ 2\lfloor r/2\rfloor .
$$
The single and double rates on the supplier are $2r-2d,d$. In any even menu with $a$ of these letters among $c$, the double rate $a(a-1)/(c-1)$ is at most $a$, and at most $a-1$ for odd $a$. Sum over menus. The displayed test is linear after clearing the denominator. Count even a decrement at a killing service as a gain of $v$, and subtract at least $8(v_r-R(r))$ in rate for stopping. This proves the upper drift inequality without independent expiry. Stop first at finite horizons and pass to the limit.

With $k>0$ records, the last reward of an existing supplier is at most one and at most the sum of its rewards immediately before the individual expiries. Thus charge
$$
 a_r(k)=\min(1,kv_r),\qquad a_r(0)=R(r).
$$
The $k=0$ case **retains** the divisions already paid. The $j+1$ suppliers present at service $j$ have spent $2j$ original letters in total. Their conditional bill is bounded by
$$
 D_j(k)=\min\left\{j+1,\ (j+1)a_6(k)+2j\max_{0\le r<6}\frac{a_r(k)-a_6(k)}{6-r}\right\}.
$$

For suppliers still to be issued let $G(0)=0$ and
$$
 (8k-4)G(k)=8kG(k-1)+\min(1,k/15).
$$
The remaining bill is at most $(m-4)G(k)$ with $m$ current family names. A further service costs at most $\min(1,k/15)$ for the new supplier by the one-record bound applied after the service to any still-live records. Give the last killing service no actual bill. Each record has chance at least $8/m$ to end. The increments of $G$ are nonincreasing, so losing several at once saves at least their count times the last increment. Thus the expected next allowance is at most $mG(k)-8k(G(k)-G(k-1))$, proving the bound by summation. Indeed $G(k)=k/60$ through 15 and then $G(k)+1/4$ grows by the factor $2k/(2k-1)$, with decreasing increments.

For $k\ge15$, $G(k)+1/4\le\sqrt{k/60}$ since $(2k/(2k-1))^2\le k/(k-1)$. Accordingly at every $k$ and $x\ge1$,
$$G(k)\le k/(60x)+(x-1)/4.$$
Use the tangent to the square root at $15x^2$ above 15 and the linear formula below.

## Average without treating depletion and survival as independent

Use [the rational certificate](universal.py). Let $n=16384$. For $3\le j<n$ take $x=\max(1,\lfloor\sqrt{16j/150}\rfloor/4)$ and $b=7j/100+1/15$ for $j<90$, zero thereafter. The pointwise price for $K=j$ is bounded by $A_j+B_j k$ where
$$
 A_j=\max_{0\le k\le\lfloor j/2\rfloor}(D_j(k)-bk)
          +(m_j-4)(x-1)/4,\qquad B_j=b+(m_j-4)/(60x).
$$
It suffices to check $k\le15$ in this maximum since $D_j$ is constant thereafter. For $b=0$ simply take $j+1$ for the maximum. These slopes and thresholds are choices in an inequality valid for every such slope. No observed frequencies enter.

The destinations cost zero unless there was at least one direct link by $K$. Charge the intercept only on that event. Through the second service there is no loss and at three the share is at most $128/455$. From four on apply the [original-name test](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md). A difference requires at most two original letters left. Use the probability upper bound $p_j$ for that depletion through service 512 and one thereafter. The supplier six must be present in the omission, as it is for all entries on a continuing line with a defined comparison. Hence even sections cannot gain a constant word. Already undefined comparisons have no successors.

Let $L_i$ indicate a physical loss at local service $i$. To price the other term drop the requirement of a direct link. A record started at $i$ lasts to cut $j$ with conditional probability at most $\prod_{a=i}^{j-1}(1-8/m_a)$. Thus, after summing first over $j$, the price is at most $\sum_{i=3}^{n-1} c_i\,\mathbb E L_i$ where
$$c_n=0,\qquad c_i=w_i B_i+(1-8/m_i)c_{i+1}.$$
The entire local sequence used here is independent of $K$. The actual comparisons may depend on exterior work. We have replaced them by **all** physical losses in this calculation. Use $d_i=\max_{\ell\ge i}c_\ell$ through $n$. With $R_i^*$ an upper bound on the expected cumulative number of physical losses by $i$, summation by parts gives
$$\sum_{i=3}^{n-1} (d_i-d_{i+1})R_i^*.$$
One could not difference cumulative estimates directly against the increasing survival probabilities at a fixed $j$.

For completeness, to obtain $R_j^*$ through 512 use the number of suppliers depleted to two or fewer. For any one such computation start with $P_j(r)=[r\le2]$. At cut $i$ set $P_i(r)=1$ if $r\le2$, and otherwise maximize
$$
 \frac{dP_{i+1}(r-2)+(2r-2d)P_{i+1}(r-1)+(m_i-2r+d)P_{i+1}(r)}{m_i}
$$
over the endpoints $\max(0,2r-m_i)$ and $2\lfloor r/2\rfloor$. This permits every double rate and keeps all coefficients nonnegative. Sum $P_i(6)$ for $i=0,\ldots,j$ and take the smaller of this sum and $\lfloor j/2\rfloor$. Use just the latter for larger $j$. At three use the actual loss share. To obtain $p_j$ for $4\le j\le512$, after two services the original supplier has $2,4,3$ remaining names with probabilities $6,15,24$ divided by 45. The third payment is uniform among pairs of fourteen. Average $P_3$ for the original supplier after this payment.

For $j\ge n$, use $D_j(k)\le j+1$ and $G(k)\le\sqrt{j/120}$ since $k\le j/2$. With $w_j\le(15/2)j^{-3}$ integrate the decreasing powers from $n-1=z$ to infinity, obtaining the reserve
$$\frac{15}2\left(\frac1z+\frac1{z^2}+\frac{41}{5\sqrt{120z}}\right).$$
The certificate uses integer floors in the denominator, exact rational arithmetic and upward rounding in units of $10^{-20}$ on the indicated nonnegative summands and recurrences. The computed $d$ is itself an upper bound and is nonincreasing. Its differences are applied only after constructing it. Upper roundings are $0.485816$ for the intercepts, $0.427976$ for the live records and $0.044324$ for the tail. The sum before these final display roundings is at most $0.958115<24/25$. The 512-term pilot with 32 depletion calculations took 0.02 seconds. The full bound took 0.49 seconds and under 12 MiB peak resident memory.

    prlimit --as=268435456 -- python3 -B research/PAY-RETURNS-20261213-001/accounting/universal.py

An [independent certificate](../replay/universal_audit.md) maximizes the earlier supplier charge over the integer deficits and tightens the tail. It gives the smaller upper bound $0.947504$. This improvement leaves enough for the [continuing part in two additional cases](continuing.md).

## Why this excludes a repeated way of continuing

Condition at each actual payment reaching an outgoing part. The following ways of observing new entries can all be used together.

* If a newly separated nonpair is itself an intact independent mixed-even six outside the receipt, start the next test there. More generally a fixed prefix-based instruction can nominate **one** such six at a later observed cut in the descendants of that child, keeping the same incoming payment. Count nothing if the comparison has already ended. This costs at most one expected entry.
* A separated pair outside the receipt has to pay before a later loss can occur in its family. The chance it beats the necessary outside deadline is at most $2/(2+8)=1/5$. It redeems to the required even six because the isolated pair is opposite by the [physical normal description](../../OLD-MEETS-NEW-20261212-001/general/proof.md#what-counts-as-a-recovery). No further link can use an undefined omission.

The actual set of qualifying payments is decided by each payment's own prefix. The auxiliary upper stop is unnecessary to recognize this set. For a physical target reached in several ways, take the same outgoing instructions regardless of the explanation. At each observed six the conditional bound starts afresh. First sum through finite prefixes and then take increasing limits. No independence of overlapping passages is used. Thus the expected number of paths through $p$ repeated passages starting from one entry is at most $(24/25)^p$. Summing paths may count a later shared destination more than once. This only enlarges the upper bound on existence. Countably many finite starts are allowed. In particular one can choose an infinite path retrospectively among **all** the immediate sixes and pairs. The delayed nomination extension holds per fixed instruction. Choosing the best among several later candidates inside one larger part needs a separate estimate.

The price omits the continuing part containing a payment's receipt. It also does not cover unrestricted chains taking three or more links before returning. The [physical continuation beyond two links](../returns/bypass.md) addresses this gap. The [many-entrance construction](../returns/proof.md) conditions on many prior explanations already available at a single six. At the start of this price there is just **one** specified incoming cause, and no preparation within the six. Distinct earlier causes may arrive at one later six. They are charged when they arise.

## Control counting every separated pair at full price

Change only the tested upper bound. Charge one for **every** pair without asking it to win the draw to redeem itself. Now $R(2)=1$ and the supplier calculation gives $v_6=1/7$. Thus use seven instead of fifteen for the saturation of the new-supplier allowance, 28 instead of 60 for its linear and square-root estimates, and 56 instead of 120 under the tail square root. The actual exterior deadline and its distribution are unchanged. With the same form of affine estimates, replacing only the saturation parameter, this gives **1.476089**. Already the finite intercept and live-record allowances together exceed one. This is a failure of that estimate. It supplies no lower bound on the actual number of later losses.

    prlimit --as=268435456 -- python3 -B research/PAY-RETURNS-20261213-001/accounting/universal.py --all-divisions
