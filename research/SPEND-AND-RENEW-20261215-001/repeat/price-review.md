# Independent check of the mixed return bound

The [mixed theorem](../throughput/mixed.md) passes for the uniform eligible first name and uniform legal partner, with all six source outputs spent strictly before the next loss. Its two classes can be interchanged on successive links. The expected union of direct returns per fixed source is below \(233/250\). Including the proposed discount on every remaining link gives \(119/125\).

## Where a physical fourth can be charged

A change that rescues a lost meeting with one of the two survivors of an issued six's fourth single must change one of its first three singles. Otherwise either an input is stolen or one can backfill the four actual single payers to the common letter of a proposed equal residual pair. The opposite residuals substitute for one another at every viable exterior and cannot meet an outsider. This also covers a changed birth or an earlier source, since the issue still had to mix. Thus a particular loss has at most one candidate per physical payer. A group first issued after that loss cannot become one of its candidates. [Physical necessity](../../AFTER-RESET-20261214-001/fourth/proof.md#locate-every-possible-earlier-cause)

A candidate might have been produced arbitrarily long ago in its own earlier history. Before a single use its current originals \(G\) have the form \(M(G)F(p(G),z)\). This holds at issuance. Payments outside \(G\) preserve it because \(G\) is unchanged in both backward orientations. At a single with another old payer \(b\), replace \(G\) by \(R\) and issue \(W\). In the old tests the spent \(G\) slot equals \(1+p(W)+b\). Requiring its two possibilities forces \(M(R)\), and the remainder of the test is
\[
    M(W)\bigwedge_{b\in\{0,1\}}F(1+p(R)+p(W)+b,\ z',b).
\]
The two groups enter that factor only at their combined sum. Two candidate groups \(G,H\) can be treated simultaneously. Each permits every mixed word at a given parity independently of the other's exact letters, by replacing first \(G\), then \(H\) at their unchanged sums. Hence the prepayment relation is \(M(G)M(H)F(p(G),p(H),z)\). With \(R,Q\) their remainders, the new test after mixing is \(\bigwedge_u F(1+p(W)+p(R)+p(Q)+u,u,z)\). This accounts for distinct original groups even if their two parities were separately constrained before the source.

For each candidate \(r=|R|=3,4,5\). A chosen slot in any such group can be flipped while reserving an opposite pair on the other slots. Make the simultaneous flip in the fresh six, keeping another pair opposite and fitting the starting aggregate on one of its spare slots. This realizes a meeting in the actual source daughter. The same reasoning applies to both candidates. A loss among old survivors also separated two names in its original complete part, so at least two names lie in a different daughter. The post-source family size \(v\) therefore satisfies \(6+\sum r\le v-2\). This bound is specific to genuine single-use candidates. An apparent present mixed group with an earlier internal double can have other causes.

## A separate finite calculation

Track one candidate while \(k\) source names and \(r\) candidate names survive. A double on the candidate fails the test. A single reducing \(r\) to two before or at the last \(k\) use also fails. Give unit credit to every state reaching \(k=0,\ r\ge3\). This can include a fourth that will never occur. Multiplying pair probabilities by the current total, call the two within-roster masses \(d,e\) and the cross-roster mass \(b\). The even part sizes give \(d\le 2\lfloor r/2\rfloor,\ e\le2\lfloor k/2\rfloor\), even if the two rosters come to occupy different parts. Counting both paying positions gives \(2d+b\le2r,\ 2e+b\le2k\). The total mass of any hit is \(2r+2k-d-e-b>0\). The distinct nonfatal outcomes are a candidate single alone, an issue single alone, one of each and an issue double. This gives the four terms of the proposed recursion. A no-hit turn leaves the bound unchanged, so the one-step inequality proves the win bound at every finite stopping rank and hence at arbitrary delay.

I independently intersected every triple of bounding planes of this three-variable polytope, retained the feasible vertices and evaluated the continuation ratio using rational arithmetic. A positive denominator makes the value at every convex combination a weighted average of its vertex ratios. This calculation did not assume that physically feasible rates attain any extremum.

| Remaining \(k\) | \(r=3\) | \(r=4\) | \(r=5\) |
|---:|---:|---:|---:|
| 1 | \(1/3\) | \(1/2\) | \(3/5\) |
| 2 | \(1/3\) | \(7/15\) | \(5/9\) |
| 3 | \(1/5\) | \(11/35\) | \(71/175\) |
| 4 | \(1/6\) | \(4/15\) | \(22/63\) |
| 5 | \(5/42\) | \(38/189\) | \(52/189\) |
| 6 | \(1/10\) | \(6/35\) | \(5/21\) |

For the short bill I separately counted the number of distinct fictitious marks seen at each turn. From \(u\) observed marks this count increases with probability \(2(3-u)/(v+4i)\) at turn \(i+1\). Sum the probability of having all three *before* each target. At \(v=10,12\) I instead used the physical first-pair probabilities for each possible even initial part \(6\le c\le v-2\). The probability of a first double is \(30/[v(c-1)]\). After this double all four remaining originals share the size-\(c+4\) part with the new six. The two groups can coflip at either supported original sum by keeping their other letters mixed, and this also lifts all the previous outside partners. Split the second turn into its internal pair, one hit, in-part no hit, and a service of an outside daughter. The last case has probability \((v-c)/(v+4)\) and leaves the same part of size \(c+4\) for the third turn. Thus the appropriate exact internal-pair chances on those respective next turns are \(12/[(c+3)(v+4)]\) and \(12/[(c+3)(v+8)]\). On all unspecified turns maximize the remaining bill over the two generic endpoints for a double. This reproduces the following prices. [First-turn calculation and hypotheses](../audit/family.md) · [Published arithmetic for the mixed estimate](../throughput/mixed.py)

| \(v\) | Short upper bill through twelve | Fourth-use addition allowed by the size constraint |
|---:|---:|---:|
| 10 | \(5861715586/6506875375\) | \(0\) |
| 12 | \(7115947549/10121379840\) | \(6/35\) |
| 14 | \(13270694/19684665\) | \(5/21\) |
| 16 | \(2883505441/5248122880\) | \(12/35\) |
| 18 | \(3156406622/6931814175\) | \(10/21\) |

At twelve turns the largest combined bill is \(45200893604/48522699225\), below \(233/250\). The short three-mark bill decreases beyond size 18. Where the cap increases above twelve, the bound \(48\binom{J(v)}4/v^3\le2/5\) gives a combined bill at most \(92/105\). The independent one-state-layer pilot took 0.002 seconds and the entire rational check took 0.015 seconds with a 256 MiB limit.

## Why concurrence and later selection fit the estimate

The number of distinct qualifying targets from a source is bounded above by the count of its fully spent family turns through the cap plus the sum of its candidate win indicators. A simultaneous fourth can win both indicators, and a prompt fourth can enter both bills. This only increases the unconditional upper estimate on the union. In the path sum keep the actual target once per source and once per distinct path prefix, irrespective of the number of restoring alternatives. Each comparison is decided by its target rank, so conditioning there and summing nonnegative contributions gives the iterated bound without any independence between branches.

Finally \(b_j(v)\le8(j-1)^3/v^3\) on the remaining exceptional links. With \(R=v^{3/4}\), in the \(j\)-th interval of length \(1/R\) the numerator \(8x^3\) is at least its value at the left endpoint and \((1+x)^5\) is at most its value at the right. The proposed sum is bounded by \(\int_0^\infty8x^3(1+x)^{-5}\,dx=2\), by substituting \(u=x/(1+x)\). The extra factor \(1/100\) therefore raises the bill by at most \(1/50\). The resulting \(233/250+1/50=119/125\) gives, for every \(\epsilon>0\), probability at most \(e^{-\epsilon d}\) that any length-\(d\) path pays total charge at most \(d[\log(125/119)-\epsilon]\). Summing proves the asserted lower limit on simultaneous hindsight paths. The unpriced routes that remain are full-spending transfers at large family delays with no qualifying physical fourth-use witness.
