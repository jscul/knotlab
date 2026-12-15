# What finer predictions recover

Use the [unmarked entire next-payment forecast](limit.md). Write \(P_n(j)\) for the conditional probability of j old survivors losing a meeting and P for the deterministic limiting distribution. Take \(M_n\) to be the largest current part size. Then almost surely
\[
  \liminf_n n^{1-\alpha}\,\|P_n-P\|_{\rm TV}\ \ge\
              b_* K L_1^{1-p}>0 ,
\]
using the constants in the [tail proof](tail.md) and the largest size limit \(M_n/n^\alpha\to L_1\). Indeed no payment can affect more than \(M_n-2\) surviving old names. The limiting distribution places asymptotically \(b_*K M_n^{1-p}\) above that threshold. The tail here is that of P, so substitution of the varying threshold in this fixed numerical sequence is valid. It gives a lower bound, with no claim of a matching convergence speed.

One more effect survives even without adding the tail probabilities. A reader given **only** the forecast, with each entry within a known positive \(e_n=o(n^{\alpha-1})\), can almost surely recover the exact largest part size at all sufficiently late ranks. Use two plus the highest j with reported probability greater than \(2e_n\). By the [ordered-size convergence](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md#follow-one-current-part-and-control-all-later-ones) including the uniform tail over late starts and the absence of ties among limiting sizes, eventually one particular succession supplies the largest part. Its chance of any loss when selected tends to \(b_*>0\). Thus
\[
       n^{1-\alpha}P_n(M_n-2)\longrightarrow b_*L_1/4>0
\]
and every higher coordinate vanishes exactly. This proves the recovery claim. For error zero take the largest positive entry. Small early ranks need not have any positive such entry with \(j>0\).

The normalized answer has a continuous nonconstant limiting law. For example, choose any fixed number of intervals of equal limiting probability with boundaries having no mass. Their indices are recoverable eventually and their probabilities tend to equality. A discrete message delivering this forecast without the current roster therefore has unbounded entropy as the rank increases. With the roster given this particular size costs no message at all. The [earlier lower bound even given that roster](../../WHICH-SEPARATION-20261214-001/free/count.md) asks for much smaller errors. No such reasoning charges this precision to the growing law itself.

## One global step and the next

Consider the earlier test that two old survivors lose their same b partners, \(b>2\), with just those old meetings lost, and the very next birth uses a member of the b. At stationarity the first part of the event has positive probability. At each fixed size s the second payment has probability at most \(2(s+4)/(N_n+4)\) of hitting the whole resulting family. By [total variation convergence](limit.md), summing first through a large fixed s and then letting s increase proves that the full prediction tends to zero almost surely. The same argument covers any need for a second immediately consecutive global payment in the first family.

There is no contradiction with [the earlier rescaled prediction](../../ONE-COMMON-LOSS-20261214-001/renewal/odds.md), whose limit is random. One observation weights each part by its share of the current names. The other asks for two uses at once and reads a vanishing probability with a scale that increases with rank.
