# One remaining distinction used without bound

This counts actual occurrences, separately from the cost of deciding on an offer. Fix a single interpretation of the history, justified by the [reading proof](reading/proof.md). At each address there is at most one completed signal. The same pair cannot write twice after the initial common knots.

Except for a, every name occurs in **at most 13 knots**. This is a loose bound. The name b occurs in the initial five or six. Each private d occurs at most twice. E in the comparison occurs initially and on at most five seed advances. For any ordinary signal count the following possible occurrences.

* Its own introduction and the claim for its own advance contribute at most two.
* The meeting list uses a given kind in at most four input positions. Each position fixes the other kind and its two counts. Count one use as an input and one possible use as the helper for that meeting's output, at most eight altogether.
* Allow one use as the predecessor helping its own advanced signal, one as a cyclic seed partner and one as a special H partner. A given special partner fixes the only possible H by its first count.

Together these give 2 + 8 + 3. The count includes claims waiting to finish. The repeated a is needed by this writing instruction for **every** finish. An infinite history must finish infinitely many claims, since finitely many completed inputs permit only finitely many claims. The result bounds occurrences away from a. It says nothing about the amount of the pattern the rule has to examine.

## Conditional uniform draws

Give equal weight to every distinct actual pair on offer at each birth conditional on the entire past. This is one choice of weighting. The resulting order is fair with probability one.

With n knots, let s count claims and f finishes. After the initial l knots, where l is five or six, n = l + s + f. Under a consistent reading there are C = 5 + f signals. Each signal permits at most one advance, including H by [uniqueness of its partner](supply/proof.md). For meetings use the [earlier count](../DEFERRED-INPUT-20261211-001/random.md). Charge each V and A or B meeting to the A or B, G and V to G, X and P to P, Q and G to Q, and R and H to R. Each charged kind determines its partner, and H and V are never charged. There are at most C − 2 meetings. Including the s − f unfinished claims gives at most 8 + s + f offers in that reading.

Taking the union over assignments therefore gives at most 240(n+3) distinct pairs for five and 1,440(n+2) for six. For any fixed pair identified by its two introduction indices after the initial knots, and any starting stage N when both are present, the conditional probability of staying offered and unchosen through M is at most

$$
\prod_{n=N}^{M}\left(1-\frac{1}{1440(n+3)}\right).
$$

Index initial names arbitrarily for this argument. At each step either availability has failed or the bound on the menu applies. The product goes to zero by divergence of the harmonic sum. Taking the countable union over pairs and N gives fairness in a single infinite history. Hence all finite returns and the [readings across them](width/proof.md) occur in that history almost surely. There is no waiting-time or frequency estimate here.
