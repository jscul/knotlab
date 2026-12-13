# No observer can keep just one current cause per part

**Theorem.** Draw an eligible name uniformly and then a legal partner uniformly. Begin with one fixed observed loss. Any fixed rule which follows **one current cause in each part**, as specified below, loses them all after finitely many births almost surely. There is no restriction on size, tables, intervening work, or how a part splits. This includes rules given the **entire history so far**, the actual physical inputs, and every omission answer already available. It also includes independent randomization. The rule reads the draws and cannot steer them.

This is about keeping a line as it happens. It is a statement for each rule, and simultaneously for any fixed countable list of them. It does not interchange “for each rule” with “on each history”. A successful line identifiable in hindsight might require preserving alternatives that disagree on **which earlier loss to keep for the same part**.

## Which choices the observer has

At a finite cut mark all the separate parts resulting from the fixed loss with that loss. Each part is one complete menu, henceforth called active if still carrying a mark. All six new names of its marked loss, its receipt, must be untouched. Track each part's descendants. A birth takes place within one part. A split gives disjoint new parts that will never meet across the split. A payment in a part already separate before a loss cannot owe its internal refusal to that loss. In the omission its independent missing-word factor and all its inputs remain unchanged. [Parts and service](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part) · [Physical interventions](../instrument.md)

* If the draw touches the marked receipt, drop that mark everywhere it occurs. The new payment could not be kept in a replay withholding that cause. The earlier receipt can be **outside** the marked part.
* In a serviced active part, pass the mark on to **all** resulting parts, including the one with the fresh receipt. At an actual loss needing the marked one, the observer may change the mark to the new loss separately for each child, keep the old one, or drop it. All other active parts retain their own live marks unless dropped. No copying an alternative mark back into a part where it was discarded. No retrospective change to a previous choice.
* The rule decides each handover from the observed prefix through this payment, before seeing later draws. A child can carry a different decision from a sibling. Each is still allowed only one current cause. There is no limit on computation or other stored evidence. The restriction concerns the continuing comparisons, not how they are chosen.

Thus all placements of the next actual link are covered by **some** such choices. An endless line determines a nested succession of parts. At each split follow the child where its next link will occur. While other losses occur there, skip them or use one to update the current comparison. Every preceding receipt on this succession remains untouched until that link. A spent one makes the comparison undefined.

## The count

After $t$ births there are $N_t=8+4t$ available names. Every name is eligible. Let $S_t$ be the total number in active parts. Conditional on the current history, acting in an active part has probability $S_t/N_t$. It adds at most four active names in total, regardless of how many children result. For any active part $P$ the chance that the first name belongs to its own marked receipt is $6/N_t$. This kills that part's entire previous count. These losses can be summed even when the very same receipt is marked more than once. If the acting part itself is killed there is no handover there on that payment. Therefore
$$
 \mathbb E[S_{t+1}\mid\text{past}]\le S_t+(4-6)S_t/N_t.
$$
Starting at birth $s$, the chance of retaining any mark at birth $n$ is at most
$$
 \min\left(1,\frac{S_s}{2}\prod_{t=s}^{n-1}(1-2/N_t)\right)
 \le \min\left(1,\frac{S_s}{2}\left(\frac{s+2}{n+2}\right)^{1/2}\right).
$$
Every part has at least two names. The exponent follows from the harmonic sum using $1-x\le\exp(-x)$. Every update is charged **once** to the previous part. Neither the amount of preparation nor the number of possible witnesses at the same draw affects the count.

For an observer following just one last loss for the **entire** history, the chance of remaining live at $n$ is at most
$$
 \prod_{t=s}^{n-1}(1-6/N_t)\ \le\ \left(\frac{s+2}{n+2}\right)^{3/2}.
$$
Switching to a new loss renews its six protected names. It cannot undo the hazard already faced at this draw. Taking the countable union over possible finite starts permits choosing the start after examining any finite prefix.

## What any surviving line would have to resolve

For the observer following all parts put $\alpha=1/2$. For a single overall choice put $\alpha=3/2$. Almost surely, **simultaneously on every still live route** through birth $n$, the number $b$ of decisions whether to take or skip an eligible loss satisfies
$$
                       b\ \ge\ \alpha\log_2(n+2)-O(1).
$$
The constant may depend on the start and the realized history. In the first version count only decisions encountered along the selected succession of parts. A qualifying payment gives one choice at that part even if several different meetings attest it. In the second version count all qualifying losses encountered for that one current cause, including choices outside the eventual succession of parts.

To prove this, follow **both** possibilities with numerical weights, initially one. Divide a live weight equally between keeping and advancing whenever the new loss requires the current one. In the version with parts, pass each resulting weight to every child of the acting part, unchanged. Measure the total of weight times part size. This is a sum over possible histories of decisions, including distinct ones ending at the same label. In the global version just sum the weights. Each step is a finite sum. The same conditional bounds hold term by term, because division conserves the weight on each resulting part. The resulting total divided by
$$
                       \prod_{t=s}^{n-1}(1-4\alpha/N_t)
$$
has conditional expectation at most its current value. This nonnegative quantity has finite supremum almost surely. Indeed, stop at the first crossing of $K$ or a fixed horizon, whichever comes first. Iterating the conditional inequality gives crossing chance at most the initial quantity divided by $K$. Let the horizon and then $K$ increase. A live path after $b$ choices contributes at least $2^{-b}$ to the unnormalized total. The product is at most $((s+2)/(n+2))^\alpha$, proving the claim.

The same bound concerns **extra bits about the future** in a precise model. Fix a deterministic way to read a bit string from the beginning, with no information in its length, delivery times, or a supplied end time. One tape is available to the observer. At a split copy its unread position to each child, which then advances its own position independently. A branch's decision may read the physical history but cannot import later bits from elsewhere. Average the live mass or indicator over a fair infinite tape independent of growth. Each fixed tape obeys the original drift, hence so does this average on the physical history. If $b$ bits along one branch suffice to keep it alive to $n$, every tape with this prefix succeeds there. The average is at least $2^{-b}$. The same stopped argument gives the bound for every fixed decoder, also simultaneously for a countable family. No growing computational cost or independent entropy of the bits follows.

A particular decoder spends one bit to take or skip each qualifying new loss, passing the same decision to all children. It can reproduce an arbitrary line on its own branch without any bits identifying that branch. A rule always advancing after a fixed finite prefix fails by the earlier countable-prefix result. Keeping competing causes live in one part, or replacing a discarded choice in hindsight, is outside the single-mark rule.

## A control against the wrong inference

Keep the same growth, but for this control alone drop both actual loss and causal dependence. Require only that the earlier receipt be untouched through the selected next payment. The single-choice online bound still holds. Yet on almost every history an infinite succession exists if one can see three more payments.

Call a birth good for this control when its receipt survives the next three draws. Three consecutive bad births would require hits on three disjoint receipts among the next five draws starting just after the first of the three births. At least two distinct draws must hit one of them. At each draw at most eighteen names from the three receipts already exist. Each endpoint is marginally uniform, since the menus are complete. Thus the conditional hit probability is at most $36/N_t$. Summing over the ten possible pairs of draws gives a bound of order $1/t^2$ on a bad triple. These bounds are summable. Eventually every three consecutive births contain a good one. Consecutive good births then have gaps at most three, and give the promised endless succession.

This control is deliberately weaker than the causal question. It proves that extinction of every fixed observer alone cannot settle existence in hindsight, even with the exact same draws and expiry test. For the actual omission question, [the mixed return proof](both.md) excludes some entire families even in hindsight. To extend the argument unrestrictedly would require counting competing still-live causes in the same part without paying for the same work repeatedly.
