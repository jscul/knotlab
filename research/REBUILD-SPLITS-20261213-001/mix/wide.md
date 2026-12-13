# Allowing arbitrarily many earlier doubles before the split

**Claim.** The [two-sided price](partner.md) still contracts if growth can also prepare parts of sizes $14+4L$ for arbitrarily large $L$ before the common loss, then continue by the following tests. The values of $L$ can differ in different parts on one tape. The [physical construction](../short/wide.md) shows how to renew at these widths under the unchanged law. This proof includes the late alternative to the two intact sixes, under a stated restriction on where the next loss is sought.

## Exact observations

In addition to the existing entries, count every qualifying newly separated part of size $14+4L$ **outside** the latest receipt, at weight one. Require a physical partition into the remaining original pair, two intact sixes and $L$ groups of four, each a different supplier's remaining original names. Use the actual physical suppliers for this recognition. For an ordering needed by a further test fix one presentation at the entry, without seeing the future. The part must be a single complete menu. At the very next local service before expiry allow either of the following if this is a real causal loss.

* A payment between the two intact sixes releases an opposite pair and a complete independent part of size $16+4L$. Require the table of that part to be two mixed fives, $L$ mixed fours and the mixed new receipt with only the common total. Call this the larger return. Its weight for $L\ge1$ is $3+11L/10+21L(L+3)/200$. At $L=0$ use the original sixteen price $19/20$. The local table and the two known fives suffice for the outgoing calculation.
* For $L\ge1$, allow any one of the $4L$ surviving names of the fours with one name in **one** intact six designated at entry, $B$ in the construction, subject to the following price check. Require an opposite pair and a single remaining part. Permit a successor in this latter part's descendants via at most two whole mixed-even sixes selected at observed cuts before use of this payment's receipt. This latter entry costs one. The designated sixes must be disjoint from the protected receipt. The count applies to a fixed rule that identifies them when observed. It may wait and adapt to earlier outcomes. It may not look back to choose successful candidates from a larger list. Count all possible later losses there, at any time before that same expiry, including every qualifying outgoing entry at them.

The pair counts too, at $1/8$ in either case. Other choices end this description. There is no extra grant for a new part because more than one earlier assignment of roles would be consistent with it. No observation delays or changes a physical payment.

## From the enlarged part to its successors

For the ordinary larger return, use the direct charge of the earlier proof. Start the virtual history with an independent even six, double it twice into $A_0,B$, and pay $L$ successive doubles on the newest six on the $A$ side before crossing the two tips. The [physical calculation](../short/wide.md) gives exactly the required total and groups. In this description it is the *cross's* six that is protected. Require this actual table, including its parity $L\bmod 2$. Freeze the original pair as in the ordinary sixteen proof.

With the [partner prices](partner.md#one-count-for-all-the-alternatives) and the protected six excluded, direct exits cost at most
$$
 2v_5+L v_4+(5+2L)(v_6+c_*).
$$
Here $c_*=513/25000$ is the additional trigger charge per expected safe service. The new outside parts of size $14+4j$ always fit the old nonpair allocation of one. At an intervening change after $k$ draws, count the extra $L$ suppliers and their $2L$ already used places. The earlier linear price is now
$$
 a(k+L)+b,\qquad a=9693/12500,\quad b=1293/1000.
$$
Since $m_h=16+4L+4k$ this is at most $a(m_h-4)/4$. Start the two directions at the two fives and use the global linear row, which gives $\mathbb E\sum_h(m_h-4)\le (3/4)(12+4L)$. This prices simultaneous continuations and all intervening changes, irrespective of the other preparations.

Consequently the direct and five-origin prices add to at most
$$
   (135767+53931L)/50000 .
$$
On the other first service, through a four and $B$, each nominated independent mixed-even six has at most probability $1/2$ of acting before expiry. Its first service gives the usual ten without losing a meeting. From there the entire ten row applies. Even with both opportunities the total stays below $0.957$ in expectation. See the [separate calculation](../late/partner.md#an-interior-position-at-the-first-cross). The number of slots available for a physical payment on this service grows with $L$. The number of these sixes that we agree to follow stays two.

## An older four can matter

After a tip cross $g$, keep its receipt untouched. In any one older four $R$, pay $(R_1,B_2)$ for $C$, then $(R_2,C_1)$ at $h$. As the mixed four becomes a mixed triple and then an opposite pair, the meeting $(R_3,B_3)$ is lost on the second payment. It was possible before that payment. Without $g$, set the original pair opposite. The effective first parities of both sides must be opposite. Take the effective parity immediately after $R$ even, so its guard allows either constant completion of $R$. Earlier fours can stay mixed. The two uses then leave $R_3$ and $R_4$ unrestricted except for the total. The surviving $B$ names can stay mixed, and the new receipt fits the total. Flipping $R_3,B_3$ together changes the first two parities together, still opposite. Thus omission restores the watch. This supplies a case missed by only following the fives.

The [physical replay](../short/check_wide.py) checks the named loss and the other first service at every position for $L=1,2,3$. The latter check compares the full projection of the new six after three more payments, with and without the cross. It changes from all mixed even words to all mixed words. The pilot on $L=1$ took 0.24 seconds. All twelve cases took 0.69 seconds with peak memory below 45 MiB.

    prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/REBUILD-SPLITS-20261213-001/short/check_wide.py

## A price with one later time per four

Allow every one of the $L$ fours to be used twice by single hits at the expense of the protected six's waiting time. The last hit must be a loss $h$ needing $g$. From each such $h$ count a single prospectively chosen later loss $f$ needing $h$ before use of its receipt. Allow all newly separate tens and outside entries $E_j$ there. A discarded nomination cannot be replaced after seeing its outcome. The [stopped calculation](../late/partner.md#following-all-the-residual-fours) gives the additional price
$$
 \frac{24}{245}L(L+3).
$$
This and the earlier row fit strictly below $0.99$ times the stated weight of the larger return. For $E_L$ the chance per specified first pair is at most $2/D_L$ with $D_L=(13+4L)(20+4L)$, using the first-name hazard of the six outside. There are 36 tip pairs and $24L$ other candidates. Adding the opposite pair in each case, the slack below $0.99D_L$ after clearing the denominator is at least
$$
 32.4-25.2L+8.28L^2>0 .
$$
At zero use the ordinary sixteen price, below the extrapolated upper bound. This version also combines with the [large monitored collections](../late/partner.md#following-all-the-residual-fours), including the restrictions on entering them there.

## A price with every later time per four

We can remove that single-time condition without reducing the two nominations on the other first service. Use the same observations but **replace** the one-time rule by the following. After each successful $h$ on an earlier four include every later directly dependent loss $f$ before its receipt is used and all its usual entries, including every $E_j$. The allowed changes through the two initial fives still apply. This version makes no additional nominations of large monitored collections.

Use $w(G_L)=2.75+1.41L+0.168L^2$ at $L\ge1$, retaining $19/20$ at zero. All terminating decimals here are exact. With $m$ the size of the entire family and the local menu size $c\le m$, take the [single-hit rates](extended.md#the-age-at-the-changes) $s/m,t/m$. Bound the expected reward $m_h-4$ at success, zero otherwise, by
$$
 V_r(m)=\alpha_r(m-4)-b_r,\quad
 (\alpha_2,\alpha_3,\alpha_4)=(1,3/7,3/14),\quad
 (b_2,b_3,b_4)=(0,0.94,0.95).
$$
For $r=3,4$ we require
$$
 mV_r(m)\ \ge\ sV_{r-1}(m+4)+(m-t)V_r(m+4).
$$
Multiply the difference by $c-1$. This leaves
$$
 \alpha_r(r+5)(r+2)m + 2r(c-r-6)b_{r-1}
      -(r+6)(2c-r-7)b_r.
$$
Setting $m=c$ gives a lower bound. Both slopes are positive and both values are positive at $c=r+6$. The bounds are nonnegative on the allowed sizes, so induction up to a finite horizon and increasing that horizon proves the estimate. A double of two names still in the followed four ends this option.

At each such $h$ the same whole-family charge $a(m_h-4)/4$ applies as at a change through a five. The count uses all suppliers at the actual cut and all subsequent suppliers up to use of the new receipt. It has no dependence on which supplier lost a meeting. Thus the full price at $G_L$ is bounded by
$$
 (135767+53931L)/50000+
 \frac{aL}{4}\left[\frac{3}{14}(12+4L)-0.95\right].
$$
Each coefficient is strictly below the corresponding coefficient of $0.99w(G_L)$. In the $E_L$ row the numerator is at most
$$
 72(w(G_L)+1/8)+48L(1+1/8).
$$
The slack below $0.99D_L$ is $50.4-24.84L+3.744L^2$, strictly positive for every $L$. The [rational checks](wide.py) verify both calculations. These are alternative proofs with different scopes. They do not license adding the same entries from both calculations.

## Consequence and limit

The [iteration](proof.md#check-and-iteration) bounds the probability of reaching passage $j$ from an observed entry of weight $w$ by $\min(1,(200/19)w(0.99)^j)$. Nonnegative sums and conditioning at each observed cut suffice even when two routes count the same future service. An infinite run inside the earlier intermediate changes is separately excluded by the count row. One can look back to choose any of the successful routes counted. All actual draws remain unrestricted. There is no assertion about registering conflicting descriptions after looking ahead.

A payment inside an earlier four instead of a tip can leave a still conditional triple and other conditional groups. They can be used before any independent six is exposed. The two nominations cover the [explicit renewal](../short/wide.md#the-same-named-next-generation) through the new even six. Neither calculation prices every loss inside that remaining part or arbitrarily many changes of the protected receipt through other joint groups. The old larger-return price grows quadratically here. Paying it on all $24L$ of these other pairs would give an outgoing upper estimate growing proportionally to $L$ at the weight-one outside entry. This is a failure of that estimate, with no lower bound on the actual chance of survival.
