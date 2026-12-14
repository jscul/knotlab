# Independent check of counting self-returns before payment

I confirm the [offer theorem](../accumulation/offers.md) for one fixed fresh type $X$, its acting size $a$, and its postpayment family size $v=a+4$. Under uniform eligible first names and uniform legal partners, $\sup_n\mathbb E W_n$ is finite exactly when every fixed-rank unused-copy test for this type has mean at most one. For $\Lambda=\max(0,\lambda_X)$ I obtain $\mathbb E W_n=O_X((1+n)^{\Lambda/4})$ and logarithmic exponent $\Lambda/4$. A single pair with several causal explanations is one offer.

## Coverage before the draw

Choose the small-visit threshold $b\ge a$ and then the acting-width cutoff $M>b$ from the [larger-only estimate](../accumulation/finite.md#a-finite-set-of-sizes-that-every-surviving-line-has-to-use). Extend the observed history by the one proposed payment. Choose any genuine path of earlier payments reaching this payment on that extension. Its last *earlier* issuer of width at most $M$, say $Y$, exists because the source qualifies. The prefix reaches $Y$ from $X$, and the continuation reaches $X$ from $Y$. Both bounded types are in the same finite class of mutual reachability. All later issuers strictly between $Y$ and the offer have width above $M$ on this path.

For each actual reached $Y$ in that class run the larger-only accounting with $Y$ as its sole initial source. Register each whole part of size $a$ at creation if some carried issuer has a possible direct use in its family. Include $Y$'s own newly created daughters. Keep each registration until the first service of that part. Its contribution may continue after the relevant receipt or omission has ceased to work.

To check coverage, let $A$ be the acting part of the proposed payment. The immediate earlier source $p$ on the chosen path had to be paid by the time $A$ was formed. A payment after that cut and before the offer would be in a part already separate from the still-unserved $A$. Omitting that payment alone preserves $A$'s factor, so it cannot restore the meeting there. If $p$ paid the service creating $A$, include it at that very cut. Otherwise the actual subsequent rows through the offer, followed by the proposed payment, witness a possible direct use of $p$ at $A$'s creation. Earlier links on the path had already occurred and their witnesses need not still be live. At every earlier small cut the same prefix-extension argument retains the predecessor for the next required link. Thus the registration covers even an offer whose eligibility changes during exterior work. No exterior service is omitted from the link test.

## Uniform control at one rank

From a fresh $Y$ let $\nu_Y$ be the mean measure of the ages when these registrations are made. It is finite by contraction of the active small-visit charges for larger-only issuers, since each registration costs at least one. The first interval and initial daughters have finite expected cost when $Y$ starts above $b$. The law of these registrations uses the whole family after $Y$ and all work there. The pre-existing exterior factors are independent on its fresh-source comparisons.

Let $\mu_Y$ be the mean measure of actual reached $Y$ payment times from the original $X$, including $X$ itself at time zero. Its mass in any unit interval starting at $t$ is at most $C e^{\Lambda t}$. Indeed, each $Y$ born there has uniformly positive chance to be unused at the interval's end. From each such unused $Y$ a fixed conversion can give an unused $X$ one unit later. Distinct unused families give distinct converted copies. The inclusive mean of unused $X$ at that time is at most $e^{\lambda_X(t+2)}$. [Mean exponent proof](../active/rate.md#all-reached-losses-in-auxiliary-time)

A registration born at age $u$ persists in the upper count for an exponential waiting time of rate $a$. In auxiliary time $T$ the expected total upper count from all the $Y$ payments, counting a registration separately for each source, is therefore

$$
\sum_Y\int_{[0,T]}\nu_Y(du)
        \int_{[0,T-u]}e^{-a(T-u-s)}\,\mu_Y(ds).
$$

Condition individually at each $Y$ payment and at each registration. No independence of the payments or of their future aggregate counts is needed. Summing back over unit intervals bounds the inner integral by $C'e^{\Lambda(T-u)}$. Since each $\nu_Y$ is finite and the class is finite, the total is $O_X(e^{\Lambda T})$.

The rank prefix is independent of its time $\sigma_n$. Put $t_n=\mathbb E\sigma_n+c$, with $c$ fixed large enough that $\Pr(t_n-2c\le\sigma_n\le t_n)\ge1/2$ for all $n$, using the bounded variance. At rank $n$ each covering registration has conditional probability at least $e^{-2ac}$ to remain in the upper count at $t_n$ on this event. Each registration covers at most $\binom a2$ offers. Applying the preceding bound at $t_n=\frac14\log(n+1)+O_X(1)$ gives the asserted rank upper bound. This step uses persistence of the registration. Persistence of the true named omission would require an extra argument and is unnecessary.

## Positive-side and example checks

If $\lambda_X>0$, let $j=\lfloor n/2\rfloor$ and fix $0<q'<\lambda_X/4$. The [unused-copy result](rate.md#lower-bound-and-unused-copies) from fresh $X$ gives $d_j\ge c_{q'}j^{q'}$ for all large $j$. In each of those already reached unused families, request the first $k$ local services of a fixed successful return word, ending just before the proposed self-return. During $(j,n]$ the chance of exactly $k$ services there is bounded below by

$$
\binom{n-j}{k}\left(\frac{v}{v+4n}\right)^k
\left(1-\frac{v+4k}{v+4j}\right)^{n-j-k}.
$$

This has a positive lower limit. The relative pair choices within that family have their fresh law independently of the placement of these services. Its final pair is still offered at rank $n$ on this event. Outside work since this fresh start stays on the tape and leaves these within-family links valid. Distinct old families give distinct pairs, so $\mathbb E W_n\ge c_X d_j$. Choosing $q'$ larger than a specified $q<\lambda_X/4$ gives the eventual $n^q$ bound. This also checks the exact logarithmic exponent and the exclusion by a subpower upper on even one unbounded deterministic rank sequence.

For the fourteen of birth 35, a counted pair has probability $2/(13(18+4n))$ at the next service. I checked the control $W_{30m-16}\ge72m$ on its specified tapes. The [16-service construction](../replay/fork.md) replaces one unused copy by two. After $m-1$ applications, the next fourteen services in each family prepare two fourteens without performing their crosses. Permutations within either untouched six preserve the prior issued constraints on both the actual and the single-omission tape. Both orders of the two final crosses work. The resulting $36$ pairs in each of $2m$ distinct parts give $144$ at rank 44 when $m=2$. This refutes a pathwise ceiling of 117. It does not establish growth of the unrestricted mean for that type.

The first-successor arithmetic bounds that same mean at rank 44 by $69318643646111/1820852134530<38.07$. Indeed, with $K=36\lfloor S_i/14\rfloor$ and $z=2/(13S_i)$, write $B$ for the unconditional contribution before a first successor and $r$ for the probability a first has already occurred. The probability of paying one of the counted pairs on those as-yet-unsuccessful prefixes is $zB\le p-r$. All remaining prefixes contribute at most $Kr$. Since $zK\le36/91$, the total is at most $Kp+(1-zK)B$. The pre-success case requires effective survival through all $i$ past draws, giving $B\le K\prod_{t<i}(1-8/(18+4t))$. I multiplied these factors directly as fractions through 143. The maximum allowance through 142 occurs at 139 and is $260147951392339/2227773529410<117$. The allowance at 143 is $263126585714628209/2200010328199255$, between 119.602 and 119.603.

## Eventual disappearance on the negative side

If $X$ has no successful fixed-rank test, almost surely only finitely many reached $X$ payments occur from fresh $X$. To check this even when another class can survive, take the tree of prefixes of genuine paths ending in a reached $X$. Each payment has only finitely many direct successors almost surely. Infinitely many distinct such endpoints would therefore give an infinite line in this tree. Every bounded issuer on this line is in $X$'s class $C$ of mutual reachability. Apply the [finite-test necessity proof for the class-restricted process](../accumulation/finite.md#positive-survival-would-require-many-independent-new-starts), retaining all physical work and allowing only $C$ at bounded linked endpoints. The larger-only cluster and first-endpoint costs only decrease. Positive probability of such a line would force unbounded unused means for the bounded class, and finite fresh conversions from every member of $C$ back to $X$ would make $f_X$ unbounded. Its supermultiplicativity would then give $\lambda_X>0$, contradicting the hypothesis.

More generally on the event that $X$ occurs only finitely often, almost surely every reached bounded type in $C$ also occurs finitely often. Infinitely many occurrences of any such type force recurrence of $X$ by [conditional convergence at the fresh opportunities](rate.md#lower-bound-and-unused-copies). There are then only finitely many actual $C$ sources. Each produces a finite total number of registrations almost surely, and each registration ends at a finite rank because its first service has rate $a$. Consequently $W_n=0$ for all sufficiently late $n$ on this event. The cutoff depends on the record. This conclusion does not constrain the continuing losses in a downstream class that cannot return to $X$.
