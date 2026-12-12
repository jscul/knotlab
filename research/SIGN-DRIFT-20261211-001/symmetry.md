# A shuffle measures agreement even without a search

## The same finite calculation for every held word

Write each literal as its name's bit plus its sign, modulo two. Reversing an entire row leaves its not-all-equal verdict unchanged. The four shortest cyclic sequences each touch two positions per participating row, so row reversal also leaves their sums, the eligible sites and the grade unchanged. Subtract the first literal from all three in each row. Keeping the remaining two bits gives exactly $4^8$ states. For fixed held letters, any two representatives differ only by these row reversals and by simultaneous flips of a free name and all its signs. Thus the full physical proposals descend to these states. A state flip toggles all the incidences of one free name. A sign flip toggles one incidence. Reversing a row alters neither transformation.

The four held names occur in every row collectively. The earlier C phase already attends to all rows. Its proposals and rejections give [one common matrix](transition/check.md), regardless of the values held. For a new example toggle all incidences of the held names whose values change, with no rejection even if the resulting grade is high. This is a permutation on the same finite state space. The signs of the law have not changed at this switch. The [direct check](controls/check.md) verifies the reduction against the earlier physical engine. The solver's first satisfying assignment in the former search is replaced by a uniform one for each initial law, so this is a deliberately symmetric start.

## Why even two examples collapse to the number of mistakes

Fix a table of taught answers on the eight inputs, and let $e(x)$ be zero for a correct parity answer and one for an incorrect one. Let $w$ be the number of mistakes. Compare an endpoint, a change from start, or the expected change at the next sign attempt. First use either the nearest-set or untaught-feasibility score, raw or centered as in the [design](instrument.md).

Translating every input by the same three bits and adding their parity to each answer preserves the counting relation. It permutes the random starts with their probabilities, the moves including rejection, and the ungiven inputs used for scoring. Changing only the answer bit everywhere exchanges the target and opposite, negating both scores. The matched classes transform too, since this interchanges the two counts or the two feasibility flags in every member. Subtracting the uniform class average therefore preserves each symmetry.

It follows that the response at any one example equals $(-1)^{e(x)}A$ for a common correct-teaching response $A$. The mean over inputs is $(1-w/4)A$. The balanced shuffles have $w=0,2,4,6,8$ with multiplicities $1,16,36,16,1$ by exchanging equal numbers of the four zeros and four ones.

For two inputs fix any allowed nonzero, noncomplementary difference $d$ and average over the eight starting inputs $x$. The response depends only on $d,e(x),e(x+d)$. Write $B_d$ for its value for errors $(0,0)$ and $C_d$ for $(0,1)$. The other two values follow by negation. Explicitly the response is
$$
 \frac{B_d+C_d}{2}(-1)^{e(x)}
 +\frac{B_d-C_d}{2}(-1)^{e(x+d)}.
$$
Since $x\mapsto x+d$ is a permutation, the average equals $(1-w/4)B_d$. Averaging over the six permitted differences gives the same factor. This identity holds for each length and each of the two preparations. It need not persist with three examples, where a product of three signs is also odd under simultaneous reversal.

For a **particular** target presentation paired with its answer-reversed law, input translations may move the chosen target. Use the average over input translations only for correct teaching or for the grand mean under all 70 balanced shuffles. In the latter average each relative error pattern has the same distribution at every translated input for a fixed difference. Equivalently answer reversal pairs the shuffles, giving mean zero. Do not apply the formula for a single shuffle to this fixed-presentation score. The [review](audit/review.md) tests that distinction directly.

## What a growing contrast can establish

At any fixed example, consider a law sampled uniformly within its class under interface flips. Multiply the probabilities by any function of the two completion counts at the taught input, then renormalize. Within each group matched on those counts this leaves a uniform distribution. Every score centered by the matched mean has exactly zero expectation. The same argument works with feasibility alone if the multiplier depends on feasibility alone. It applies to changes in the endpoint mean. It does not force zero drift after a subsequent move switches classes.

[Exact reweighting](transition/check.md) gives increasing raw contrasts without any sign moves at all. That counterexample is why a shuffle comparison alone cannot separate steering from preferential retention of compatible laws. A surviving centered response would reject the particular matching model only. It would give no bound on the time to find or hold the desired law.
