# Fewer than one further payment in expectation, including every competitor

**Theorem.** Condition on any actual prefix ending at the [advanced loss](../structure/proof.md), with exactly the stated prepayment comparison. One eligible name is drawn uniformly and then one of its legal partners uniformly. Count each later physical loss once if withholding that advanced loss restores at least one of its lost surviving meetings on the [same tape](../instrument.md). Count one even if it releases only a pair. The conditional mean of **the whole count**, including both the twelve and the 24, lies between $9/23$ and **0.854427**. There is no restriction on outside work, service order, physical waits, depth, or when the successful payments are *recognized*. The upper bound does not assume different successful payments are independent.

The [destination calculation](../price/proof.md) gave a pair less weight in view of the race to use it again. Here the question is how many payments actually depend on the original loss. Dropping the discount throughout that calculation is too costly. We use what a physical omission could change. In particular, the count along an individual legal tape [has no finite maximum](../structure/three.md).

## Inside the 24 after the first division

Use $s,U,V,B,W$ from the [two physical sections](../structure/proof.md). $W$ is the unused receipt of the original loss $h$. Consider the [108 immediate divisions](../price/proof.md#the-first-service). Count each as one. In the part containing $W$, set aside the fixed total. The actual predicate is now an ordinary mixed list of $r$ surviving $B$ names, called red here, times disjoint other predicates. There are four red names in 60 cases, five in 48. The other daughter is an independent mixed-even six in 72 cases, a sixteen in 36.

In a comparison with $h$ omitted, **all actual requirements in the receipt part away from the red list and the total are still necessary**, with $W$ absent. Indeed a cross on $U,V$ leaves only the free $s$ besides $B,W$ in this part. A cross on $U,B$ or $U,s$ leaves the shortened $U$ and the new receipt mixed in either comparison. The two orientations force the shortened $U$ mixed. The $V$ cases exchange the roles. Further restrictions tying the daughters in the omitted table can only lower the count. At the actual twelve total, $M(B_r)$ can be weakened to $M(\alpha,B_r)$ with $\alpha$ restored. The opposite-total section cannot enlarge the actual principal permission set.

Retain the entire family of the receipt part including any later separations. Pay two reds and mark all six outputs red. Pay just one red and remove that mark, leaving the six unmarked. A payment without red leaves all its outputs unmarked. The actual predicate off $W$ continues to factor as a red predicate times an unmarked predicate at one total. A mixed payment requires both values of the spent red in its own predicate, both values of the other name in the other predicate, and mixing on its receipt. The omitted predicate continues to imply the entire actual unmarked predicate. This follows by the same two-completion update applied to the implication at each payment.

A payment counted here must therefore remove an actual two-name flip in the red predicate, or remove the ability to flip one red letter alone there. For a watch entirely unmarked any two omitted witnesses lift to the paid table by fixing the red word and fitting the total on $W$. For a watch with one unmarked letter the unmarked flip likewise survives, so the red flip must have disappeared. A watch using $W$ itself is unavailable in the omission. These arguments apply even when the two names no longer belong to the same actual part. A loss of the stated kind requires a red touch.

## Count those changes without charging for the rest of the work

Use a comparison calculation on a [virtual twelve](../../REBUILD-SPLITS-20261213-001/mix/proof.md#which-tables-admit-that-calculation) with one free singleton, mixed five and untouched mixed six. For $r=5$ start with the five. For $r=4$ use the singleton and the first of the five together once, leaving a mixed four and an intact spare six. Retain red doubles literally. For a red single use the singleton if still available, otherwise one name of the latest spare six, and use its new six as the next spare. Skip wholly unmarked payments. No spare is shortened below five. Keep the untouched six permanently for parity. This is a proof of an inequality on the paid history, with no change of its physical inputs or drawing.

The red predicate evolves exactly as it did in the history. Every red double is legal by the same two-letter flip, and every single is legal because a one-letter flip in red can be paired with the spare. The untouched six fits either total. A one-letter flip is equivalent to the ability to meet a fixed member of that untouched six. Every counted payment therefore strictly increases the number of separate parts in this calculation. The [supplier bound on this increase](../../REBUILD-SPLITS-20261213-001/mix/proof.md#a-stronger-charge-when-more-than-a-pair-separates) can charge only red suppliers with at most two names left. This includes all changes on all branches at one final cut.

For a red supplier with $r$ letters left, the [one-receipt bound](../price/proof.md#the-price-at-the-stopping-point) with pair price one gives
$$
 v_0,\ldots,v_6=1,1,1,3/7,1/3,5/27,1/7 .
$$
The same calculation applies to the red lists since their physical names have their actual touches. With $y$ red names now the expected number of future red doubles before the common expiry is at most $y/4$. In units of the first-name rate, red doubles have rate at most $y$ and increase $y$ by four. Singles can only decrease it. Expiry has rate at least eight and discards the remaining allowance. Thus the expected change of the number of counted doubles plus $y/4$ is nonpositive, also if a terminating event spends red names. Truncate at any finite horizon and increase it. If $W$ becomes isolated count the arrival service and use the [same extended expiry](../../PAY-RETURNS-20261213-001/accounting/universal.md#two-deadlines) as in the destination proof. A supplier first issued by a red double costs $v_6$ conditionally at its issue.

Before a first red double there is just a shortening mixed list. If it reaches two, allow $G_2=1+2v_6/4=15/14$ for the entire charge, including getting there. For $j=3,4,5$, at a first double the full remaining rank allowance is
$$
 L_j=v_{j-2}+v_6[1+(j+4)/4].
$$
All $j$ names are together with $W$ until then or the next single. With $z$ others in that menu there are $d=\binom j2$ doubles, $jz$ safe singles, and $15+6j+6z$ payments spending $W$. A single leaves the next mixed list and has caused no charge before reaching two. The ratio of the conditional bill to the share of these draws is bounded at $z=0$ or $z\to\infty$. Sum through all other draws while waiting. Thus
$$
 G_j=\max\left\{\frac{d L_j}{d+15+6j},\frac j{j+6}G_{j-1}\right\},
 \qquad (G_3,G_4,G_5)=(5/14,4/21,25/154).
$$
This prices every permissible location of a red effect without choosing one of its descendants.

## Total on the same physical history

| Contribution | Why counted | Upper bound rounded up |
|---|---|---:|
| 108 immediate divisions | Each actually needs $h$ | 0.391305 |
| 45 other surviving first services | [Three-list calculation](../price/proof.md#when-another-exact-draw-is-available), six further services then rank, pair price one | 0.274550 |
| Red effects after immediate divisions | $(60G_4+48G_5)/276$ | 0.069641 |
| Other daughter of size six | [All its losses before an outside rate-eight expiry](../price/sixteen.md), weighted by $72/276$ | 0.072343 |
| Other daughter of size sixteen | [Opposite total required](../price/sixteen.md), even with only rate eight, weighted by $36/276$ | 0.013875 |
| Original twelve | [Last ordinary group and the actual exterior deadline](../structure/last.md) | 0.038385 |

For the sixteen its entrance parity is the only possible change in its local predicate. The omitted test still requires both shortened fives and the receipt to be mixed. It does not fix their individual parities. For both daughters their physical evolution is independent of the exterior in the first-name drawing, and any extra conditions in the omission can only disqualify a watch. The other 123 first services spend $W$. Work in already independent parts cannot acquire the old cause. A qualifying payment belongs to exactly one actual family even if its omission explanation is shared.

The table uses rate eight on the sixteen. The [exact sum before rounding](raw.py) is at most $197035503635873461684327463/229085718369769800000000000$. The script took 0.25 seconds and 14,216 KiB with a 256 MiB cap.

    timeout 12s prlimit --as=268435456 -- python3 -B research/COMPETING-RETURNS-20261213-001/accounting/raw.py

Use also the first-principles check that the omitted odd section of the sixteen is impossible once $s$ is used. Replacing only the term for the sixteen by the [actual deadline mixture](../price/sixteen.md) gives the [reviewed bound](../review/raw.md)
$$
 \mathbb E[\#\text{ distinct direct payments}\mid\text{prefix}]
 \le 978684105884191417193956147/1145428591848849000000000000<0.854427.
$$

This is conditional at a paid occurrence. For repetition the next actual payment need not reproduce these two parts. [Replacement and entry](iteration.md) give the separate tests required to iterate.
