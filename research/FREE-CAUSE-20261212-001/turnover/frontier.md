# One earlier loss, followed as far as possible

**Theorem.** Start from the one eight-name knot, with a uniform eligible first name and then a uniform legal partner. For the [individual losses on actual names](proof.md), the following are equivalent.

1. With positive probability some one infinite causal line occurs.
2. Almost surely infinitely many separate families each have such a line.
3. For **some fixed birth number** $t$, the probabilities that the birth is a loss with a line of at least $h$ further links from that loss have a strictly positive limit as $h$ increases.

These conditions concern existence after seeing the history. Even the first does not follow from arbitrarily many occurrences of every finite length. We have not settled which of zero and one is the probability of existence.

## One fixed earlier birth

A payment $e$ has six new names. As soon as one of them is used in the actual history, the later inputs can no longer be held fixed on omitting $e$. Under this draw [a first such use is finite almost surely](proof.md#uniform-first-name), simultaneously for every actual payment. Thus a given $e$ has only finitely many possible actual next losses. This argument needs no uniform bound on their number. A [single earlier payment](../cost/branch.md) can in fact matter at many subsequent losses.

On such a sample, if $e$ starts lines of unbounded length, one of its finitely many possible next losses must itself start lines of unbounded length. Choose the earliest such successor and repeat. The resulting one infinite line exists on that same sample. The selection uses the sample only to read it. Conversely each infinite line has prefixes of every finite length. For a fixed $t$ the length events decrease, so the limit in 3 equals the probability of a line starting there. There are only countably many $t$, proving equivalence of 1 and 3. The same test can ask for a reachable loss after arbitrarily late birth numbers from that **same** earlier loss, since only finitely many losses are reachable within any fixed number of links.

There is also a general limit on how far back one literal intervention can reach. Given the history through birth $t$, the probability that its six are untouched through birth $n\ge t$ is at most
$$
 \prod_{j=t}^{n-1}\left(1-\frac6{8+4j}\right)
 \ \le\ \left(\frac{t+2}{n+2}\right)^{3/2}.
$$
Use just the first choice and sum the reciprocal bounds by integration. Fix $0<\epsilon<3/5$. For any loss at $n$ between $m$ and $2m$, a cause $t\le(2m)^{3/5-\epsilon}$ must still have all six untouched at $m$ for large $m$. The union over such $t$ costs at most a constant times $m^{-5\epsilon/2}$. Summing over powers of two shows that almost surely every sufficiently late such loss has **all** its literal earlier causes later than $n^{3/5-\epsilon}$. This concerns the numbering of a single link. Successive links could carry dependence farther.

## Why positive probability would suffice

By symmetry every first draw gives two mixed sixes of odd joint parity, with the same future law up to renaming. An infinite line may discard its first link, so its existence is a property of the draws **after** this cut. Any earlier input history is irrelevant for all omissions made strictly after the cut. Suppose the probability in 1 is $p>0$.

On one history the [release and service calculation](../../EIGHT-MAKERS-20261211-001/names/proof.md#passing-production-to-the-next-family) produces infinitely many separate sibling families starting with a mixed even six. They are registered from the continuing parent's own choices, without inspecting the siblings' outcomes. Conditional on the parent's local sequence, the siblings have independent entire local sequences. Draws elsewhere only determine physical interleaving. Every finite prefix of every such sequence is served almost surely.

In each sibling the [six preparatory births](../../MOVE-CHOICES-20261212-001/free/occurrences.md#an-exact-restart-under-uniform-first-names) have chance at least
$$
              a=\prod_{i=0}^5\frac{2}{(6+4i)(5+4i)}>0 .
$$
They give an independent factor with **exactly** the full twelve-name relation just after the first seed draw. Follow its entire autonomous continuation, including all its future divisions. Its draw is the required first-name draw, conditional on that preparation. All outside service remains a product in the actual and omitted histories because we only test omissions within the factor after its preparation. Hence every local causal link on it remains an actual physical link with all intervening births held fixed. The clock changes but the observations do not.

Each sibling therefore has probability at least $ap$ to have an infinite line in that factor. The probability of missing it in $j$ specified siblings is at most $(1-ap)^j$ conditional on the parent's local sequence. The same holds on every tail. This proves 2, which implies 1. We have used independent whole local sequences and a **single** event on their respective futures, not a separate choice of sibling for each desired length. Prescribing preparation on the physical history would change the question. Under uniform pairs the required independent service is unavailable and the [direct exclusion](pairs.md) already settles existence with probability zero.

## What the order can do

The [crossing construction](../cross/proof.md) gives a chosen continuing history. Conversely, always pay two names of the six just made. Such a pair is legal by membership of that whole fresh six in one menu. Starting with any legal first pair this can go on forever. Every attempted earlier omission now removes a required input at the very next step, so no link qualifies. Thus the existence of the line is not an every-order fact. The latter example makes no fairness claim. The two random draws give every finite legal prescription positive probability. Neither conclusion about infinite probability follows just from that fact.
