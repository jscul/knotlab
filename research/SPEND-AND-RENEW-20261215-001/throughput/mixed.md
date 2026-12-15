# The two ways around the short limit must occur together

[Family clock](family.md) · [First-turn refinement](../audit/family.md) · [Physical nominations](../../PAY-FOR-A-LOSS-20261215-001/earnings/fourth.md)

**Theorem.** From a fixed loss in any reachable finite history, require the whole six spent before each next loss. Almost surely only finitely many payments are reached if each link satisfies **either** of these conditions, switching as often as desired.

* It arrives by whole-family service \(J(v)=\max\{12,\lfloor(v^3/5)^{1/4}\rfloor\}\), where \(v\) names are present in the entire family immediately after the source.
* A single legal change of that source saves a meeting lost by the fourth single use of an issued group, involving a survivor of the opposite pair it releases. The first four payments on that group must each use one member and one outsider. There is **no limit on the delay** for these links.

The earlier argument for three services imposed no spending requirement. Its conclusion is separate. This theorem bounds a union in which the quick links can use any legal mechanism. To evade both prices on a fully spent line takes infinitely many late links that cannot be witnessed by such a fourth. They require the [extra divisions](upper.md#contributions-kept-at-each-real-payment). We also bound how much waiting they must contribute.

## Price all fourths, including shared ones

An effective change for the second class has to alter a single use of this very roster among its first three. Otherwise all four original singles in the common tape would still force the last two opposite on the changed tape, or a common payment would fail. This is the [backfill obstruction](../../AFTER-RESET-20261214-001/fourth/proof.md#locate-every-possible-earlier-cause). A source can have at most two such nominations, one per payer. Only one actual fourth can follow per nomination.

Each nominated group has \(r=3,4,5\) names left just after the source. It remains in one part with the new six. In fact the two orientations of the payment require its remainder to mix and couple that remainder to the fresh six only through their combined sum. If there are two distinct nominations the same argument uses the sum of all three groups. A mixed group of at least three allows either parity and a single slot change to the other at a suitable setting. Hence a member can meet one in another such group at fixed overall sum. The source lost a meeting, so at least one other part contains at least two names. Thus
\[
                          6+\sum r\le v-2.                              \tag{1}
\]

For one nomination let \(k\) be the number left of the source issue. Count a win as soon as \(k=0\) with the nomination still intact at size at least three, before checking if it actually ever supplies a fourth. A double on the nomination or a single bringing it to two before or on this last hit fails. Use multiplier \(N\) on the true next-draw probabilities. Let \(d,e,b\) be the scaled chances respectively of a pair within the nomination, within the remaining issue, or between them. By the [even part argument](family.md#three-fictitious-pairs-give-an-upper-bound),
\[
     0\le d\le2\lfloor r/2\rfloor,\quad 0\le e\le2\lfloor k/2\rfloor,\quad
     0\le b\le\min(2r-2d,2k-2e).
\]
The other single-hit masses are \(2r-2d-b,2k-2e-b\). Start \(V(0,r)=1\) for \(r\ge3\), set every value with \(r=2\) to zero and for \(k\ge1\) take the maximum over these coefficients of
\[
 { (2r-2d-b)V(k,r-1)+(2k-2e-b)V(k-1,r)+bV(k-1,r-1)+eV(k-2,r)
     \over 2r+2k-d-e-b }.
\]
Omit nonexisting terms with coefficient zero. This upper price applies after any physical history, including a division. On no hit the price is unchanged. Multiplying by the positive denominator gives the one-draw bound, so summing through any finite stopping rank and then increasing that rank suffices. This argument allows simultaneous hits without treating the two rosters as independent.

For fixed \(b\) the ratio takes its maximum at endpoints in \(d,e\). As \(b\) varies each upper endpoint is piecewise affine with possible changes at 2 and the endpoints of the range. Thus it suffices to use even integer \(b\), with both possible endpoints for each of \(d,e\). [Exact calculation](mixed.py) gives
\[
                V(6,3)=1/10,\qquad V(6,4)=6/35,\qquad V(6,5)=5/21.
\]

## Share the full price

The following table adds two upper bounds on the union of genuine successes. Each payment counts only once in that union. There is no inference of independence or of two different payments from double eligibility. At \(v\le12\) use the [first three physical services](../audit/family.md), at discount one through turn twelve. Elsewhere use the decreasing three-mark bound. For fourths add at most two race prices subject to (1).

| \(v\) | Through turn 12, rounded up | Any nominated fourth | Combined, rounded up |
|---:|---:|---:|---:|
| 10 | 0.901 | 0 | 0.901 |
| 12 | 0.704 | \(6/35\) | 0.875 |
| 14 | 0.675 | \(5/21\) | 0.913 |
| 16 | 0.550 | \(12/35\) | 0.893 |
| 18 and above | 0.456 | \(10/21\) | 0.932 |

Only the last row can require a higher turn limit. When \(J(v)>12\) use \(48\binom{J(v)}4/v^3\le2/5\) for the whole first column by the three-mark position bound. The [exact sums](mixed.py) give a uniform price below \(233/250\). The race pilot and complete check took 0.02 seconds each under a 512 MiB cap. The [conditional path argument](family.md#a-single-estimate-that-can-be-used-again) gives expected path count at length \(a\) at most \((233/250)^a\). Sum over \(a\) to conclude.

## With neither restriction

Charge an exceptional link outside this union
\[
           L(v,j)=\log 100+5\log(1+j/v^{3/4})
\]
and give every other link zero charge. The extra expected price for these links with weight \(\exp(-L)\) is at most \(2/100\). Indeed with \(R=v^{3/4}\),
\[
 \sum_{j\ge1}{b_j(v)\over(1+j/R)^5}
 \ \le\ \sum_{j\ge1}{8(j-1)^3/R^4\over(1+j/R)^5}
 \ \le\ \int_0^\infty {8x^3\over(1+x)^5}\,dx=2,
\]
using each interval \([(j-1)/R,j/R]\). Thus the total discounted price is at most \(119/125\). On **every** infinite fully spent path the lower limit of the average charge per link is at least \(\log(125/119)\), almost surely. Otherwise summing the exponential path bound below that threshold would give a convergent probability sum for the offending prefixes. Sparse exceptions must have correspondingly large delays. A frequent late separation outside the fourth-use test remains a possible way around the estimate.
