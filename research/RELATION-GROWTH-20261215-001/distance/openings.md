# The earliest distinction an anonymous later reading can detect

**Result.** A single reading of the living pair disagreement counts after the third payment carries about 0.368 bits about how the second payment happened. Every pair bond distance is identical at the same opening rank. An observer who instead sees only anonymous payments needs a different test. Rank four is the first opening where the immediately following two-payment record has different probabilities at different reached states. An opening as early as rank two can also affect this record after a gap of complete replacement. The gap result was proved in the [earlier finite comparison](../../WHY-EIGHT-20261215-001/replay/README.md).

## The variables being read

Start with the fixed eight-name rule. A uniform name chooses a uniform partner in its part. Let rank count payments after the seed. At rank $n$ there are $N=8+4n$ living names. Forget every spent input by existential quantification. Write $R$ for the resulting allowed words. Every legal step leaves a knot on the whole living list. Every proper projection is therefore free. A bond is a subset whose own projection is a knot. Consequently the whole list is the only bond in this reading, and every pair of distinct names has bond distance $N-1$. This is true even when the names have different lists of partners. Retaining spent names would change the variable list. [Glossary](../../../publication/knotlab/INTUITIONS.md#glossary) · [Logical growth rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

For living names $i,j$ the disagreement count $d_{ij}$ is the number of words in $R$ with unequal letters there. Its rate is $d_{ij}/|R|$, giving each allowed word equal weight. This describes the relation. The draw of the next pair has its own weighting. Sorting the multiset of counts forgets the names entirely. Differences between these sorted readings suffice to preclude equality under any renaming. A separate change of letters at one of a pair's names replaces its rate $p$ by $1-p$. For a control invariant under any such changes, sort the values $\min(p,1-p)$ instead. The earlier recovery result for disagreement counts has hypotheses on the arity and kind of the primitive constraints. It gives no recovery theorem here. [Distance reading and corrected scope](../../DISTANCE-ORDER-20261117-001/distance_order.md) · [First study and referee](../../DISTANCE-INFO-20261117-001/distance_info.md)

## Exact opening readings

At rank two the second payment was either within one living issue or crossed the two. The seed survivors form an issue for this comparison. At rank four use the paper's reached openings A and B. A has mixed groups of sizes 3,3,6,6,6 in its missing words. B has mixed groups of sizes 4,4,5,5,6. Both require even total parity. A pair count followed by a multiplier gives the number of unordered pairs with that count. Divide the count by its row's number of allowed words for the exact rate. [Rank-four paths and observations](../../../publication/knotlab/notes/what-survives-complete-replacement/what_survives_complete_replacement.tex) · [Exact readings](results.json)

| Opening | Allowed words | Bond distance, all pairs | Disagreement counts and multiplicities |
| --- | ---: | ---: | --- |
| Rank two, within | 36,832 | 15 | 17,392 × 6, 17,920 × 30, 18,416 × 84 |
| Rank two, cross | 37,636 | 15 | 17,888 × 20, 18,368 × 15, 18,816 × 25, 18,818 × 60 |
| Rank four, A | 12,487,312 | 23 | 5,528,672 × 6, 6,174,464 × 45, 6,243,648 × 9, 6,243,656 × 216 |
| Rank four, B | 11,308,816 | 23 | 5,263,808 × 12, 5,472,128 × 20, 5,566,208 × 15, 5,654,400 × 25, 5,654,408 × 204 |

The pair supports also agree. Every pair permits 00, 01, 10 and 11 in every row. The rates still distinguish the openings after the state counts are divided out. At rank two, 84 versus 60 pairs have rate one half. At rank four, 216 versus 204 do. The number of pairs at exactly one half itself survives independent letter flips.

One check on the counts uses the polynomial $P_s(z)=(1+z)^s-1-z^s$ for a mixed group of size $s$. For a product of such groups, half the sum of the product at $1$ and at $-1$ counts missing words of even total parity. This gives 4,289,904 and 5,468,400 missing words in A and B. For a specified pair inside one group, replace its factor by $2z(1+z)^{s-2}$ to require disagreement. For a pair within a triple of A this gives 2,859,936 missing words, leaving $2^{23}-2,859,936=5,528,672$ allowed words that distinguish the pair.

## One subsequent state observation

The first payment has only one outcome up to renaming. At rank two the within and cross alternatives first appear, with probabilities $5/11$ and $6/11$. Each then permits all 120 possible next pairs at equal price. Observe one sorted disagreement-count table after that next payment. It has six possible values. Its maximum count happens to distinguish all six at this rank. The full table was chosen before checking this. [Design](../memory-design.md) · [All six tables and probabilities](results.json)

| Maximum count at rank three | Pairs yielding it after within, out of 120 | Pairs yielding it after cross, out of 120 |
| ---: | ---: | ---: |
| 310,016 | 30 | 0 |
| 315,488 | 0 | 15 |
| 318,728 | 6 | 0 |
| 323,408 | 48 | 20 |
| 328,988 | 36 | 60 |
| 335,936 | 0 | 25 |

The total variation between the two distributions is $8/15$. Only the fourth and fifth rows leave both origins possible. Together their probability is $15/22$. Their posterior within probabilities are $2/3$ and $1/3$. With $h$ the binary entropy, the information about the actual second payment is exactly $h(5/11)-(15/22)h(1/3)$, about 0.367919 bits. The full sorted rates, including their version invariant under separate flips, give the same six outcome classes. The maximum *raw* count is also half the number of allowed words in every row. Thus counting allowed words alone would give the same finite signal. A simpler yes/no observation selected from the results is whether any pair has count 285,968. Its chances are $1/20$ after within and zero after cross.

These are distributions of a freshly computed statistic of one later relation. Names are unlinked between the two readings. No fixed pair, unchanged numerical value, private label or physical clock is needed.

## One subsequent payment record

An anonymous payment tape hides every payer from before its window and recognizes each newly issued slot only within that window. Its first payment alone always looks the same. Let $D$ mean that the second payment uses two slots issued by the first. If those six belong to a part of size $s$ after the first payment, its conditional probability is $30/[(N+4)(s-1)]$.

* **Rank two, no gap.** Every first payment from either opening leaves all 20 names together. Thus $P(D)=3/38$ at both. The entire two-payment tape has the same law, since the second pair is uniform among all pairs of 20. The probabilities of using zero, one or two issued slots are $91/190,84/190,15/190$, with the possible slot identities equiprobable within each case. This is compatible with the 0.368 bits visible in the next disagreement reading.
* **Rank three, no gap.** The twelve representative third payments exhaust the two earlier openings, six classes in each. All 190 fourth pairs after each representative leave the full 24 together. Consequently $P(D)=5/92$ throughout. The tape is again identical in law across these openings. Waiting one unobserved payment after rank two then using the two-payment test likewise gives $5/92$ for both earlier alternatives. [Scoped follow-up chosen before checking](tape-design.md) · [Exact prices](tape.json)
* **Rank four, no gap.** For A and B the paper gives $4993/111090$ and $5/126$. The difference is $877/166635$. Both opening states have positive probability and the same part-size list. A yes/no answer from a single realized tape therefore has positive information about the earlier state even given that list. Ranks zero and one have constant anonymous openings, and ranks two and three have identical immediate tape laws within each rank. Thus four is the earliest opening for this particular immediate two-payment observation. [Published example](../../../publication/knotlab/notes/what-survives-complete-replacement/what_survives_complete_replacement.tex)
* **Rank two, after complete replacement.** Sixteen opening names require at least eight further payments to spend, making rank ten the first possible end of a replacement gap. Given actual complete replacement by ten, both opening alternatives retain positive conditional probability. The earlier exact calculation gives $P(D)$ about 0.034503969 and 0.034498987 for within and cross. That single bit of observation carries about $1.29786\times10^{-10}$ bits about the earlier choice under this conditioning. Since the opening disagreement reading identifies which of the two alternatives occurred, it carries precisely the same predictive information here. The bond-distance table is constant. This finite comparison supplies neither a bound at growing rank for disagreement readings nor a claim about retention of a particular pair. [Exact fractions and prior independent check](../../WHY-EIGHT-20261215-001/replay/README.md)

## Exact checks and cost

The checker assigns both letters to every spent physical name. For each living word grouped by the number of ones among surviving names of each issue, it intersects the allowed hidden fillings of every written rule. A word is missing precisely when that intersection is empty. If one weight tuple has multiplicity $L$, a fixed pair in a group of size $s$ and weight $u$ contributes $2Lu(s-u)/[s(s-1)]$ disagreements. For a pair in different groups of sizes $s,t$ and weights $u,v$ the contribution is $L[u(t-v)+v(s-u)]/(st)$. Summing these over missing words and subtracting from $2^{N-1}$ gives the allowed counts.

Every missing word at each stage has the same total parity, and there is at least one. We also covered each living name by a three-name section, fixing all other letters in every possible weight class. The canonical command found 22 knots and one free table among the distinct sections. Its negative control with two adjacent missing words failed erasure. A separate one-name flip in the seed changed the seven incident counts from 64 to 66 out of 130 allowed words and preserved their folded rates.

To price a fourth payment, count the living names that can meet one specified member of its fresh six. The six can all meet one another. Another member can meet the specified one exactly when flipping both in some missing word gives another missing word. Within each older issue the names are interchangeable, so one test at each possible weight pair suffices. The partner theorem makes the six plus all these older partners the whole part. This calculation uses only the projected physical relation.

The 16-name pilot took under 0.003 seconds for projection, counts and section generation and about 0.033 seconds for one canonical check. At most twelve rank-three representatives, two rank-four openings and 256 possible three-name section masks put the main run below half a minute at the pilot rate. It took about one second. The payment pilot took 0.002 seconds for a fourth payment, giving under three seconds for up to 120 representatives and the splitting control. The full run took about 0.23 seconds. One cross from A puts the new six in a part of 24 among 28, rejecting the always-single-part control. These are exact finite checks using a separate calculation within the task. [Opening pilot](pilot.json) · [Payment pilot](tape-pilot.json)

```sh
prlimit --as=536870912 python3 -B research/RELATION-GROWTH-20261215-001/distance/openings.py
prlimit --as=536870912 python3 -B research/RELATION-GROWTH-20261215-001/distance/tape.py
```
