# One turn is enough to price all competing visits

[Plan](../plan/visits.md) · [Expected number of children](../physical/returns.md) · [What this says about survival](growth.md)

**Claim.** Fix an actual loss \(h\) at a finite beginning. Use the unchanged eight-name drawing, uniform eligible name and then uniform legal partner. A loss is reached if some finite succession of [the matched legal comparisons](../context.md) from \(h\) ends there. Count \(h\) itself. A positive type is a complete prepayment relation on the acting part together with the actual pair, up to a single renaming, from which the payment as a fresh loss has positive chance of an infinite causal line. The chance is for that loss as sole source. It need not be known to an observer or computable.

There is a **finite list** \(F\) of positive types with the following property. Take a measurable event \(E\) of the actual complete history whose probability conditional on the past is at least \(a>0\) whenever a reached payment of a type in \(F\) has just occurred. This may be required only after a fixed initial rank. Then, almost surely, on survival from \(h\), \(E\) occurs. The list can be the same for every \(h\). If no positive type exists the implication is vacuous.

The proof uses the [short-word argument](../../RESTARTING-SIXES-20261214-001/positive/proof.md#shortening-the-first-transfer-after-a-bounded-visit) in a different way. We ask whether **any transfer is still possible just before the first local payment**. One need not see a short success in order to test this necessary condition. The test is made before starting to count the children of a visit. This avoids estimating a union of events identified after seeing their competing futures.

## One observed small part

Add the independent unit clocks for first names. They implement exactly the original ranked drawing, including work in other parts. The argument also applies to a clock event if the posterior hypothesis holds for that enlarged filtration. Take \(K\) large enough for the [visits](../physical/returns.md) and the [all-lines bound](../../ESCAPING-CAUSES-20261214-001/gap/proof.md). Consider the observed entry of a whole actual part \(B\) of size \(b<K\). It may be one of several at this same payment. All intervening work is real, including work in every sibling. The first loss on an infinite continuation inside this family can use only a comparison from a reached loss at or before entry: a new root of a comparison in a separate family has no effect here. Every loss on every infinite line has positive type almost surely. Indeed at each actual birth a nonpositive type has conditional probability zero of supporting such a suffix, and the births are countable.

Hold the actual part idle for the following *calculation*. Generate only the exterior future to elapsed time \(t\), with its actual choices on its own independent clocks. For every earlier reached source retain every admissible alternative, playing all required exterior payments after the visit. Reject missing or refused inputs. From each replay at this cut retain the missing-word table on the common names of \(B\) at **one fixed assignment of every exterior input**, including restored names. Record as a mask any of the at most two names missing in \(B\). Include every subtable of such a section. Never combine sections from different settings or different rivals.

For a test consisting of the full actual \(B\), mask and one such subtable, ask whether some finite positive-length word of legal payments in the entire \(B\) family ends with an actual loss of positive type whose surviving watch is restored by that subtable. Preserve all later inputs, issue slots and order. Require the watch possible before on both and after on the changed version. Require no other use of a missing name. This is the earlier shortening test. At sizes below \(K\) it has only finitely many possible data up to renaming. For each affirmative test fix one shortest word. Let \(L\ge1\) bound their lengths and \(F\) be the set of their terminal positive types. This is an existence argument. It does not use a procedure deciding positivity.

The available tests only decrease with \(t\). Pull one assignment of the exterior after a payment back using the same one of its two completions for every common internal word. Every member of the new section is then in that earlier section, and masks inside \(B\) do not change. The two-completion requirements also commute between disjoint sets of actual payments on this family and the exterior. In particular:

* If the first further loss along a surviving line here is paid later, then the test was still affirmative **immediately before the first service** of \(B\). To see this, fix the exterior of its final two-flip witness on the alternative. Pull the internal payments back at that setting with their full two-completion requirements. They give an admissible test at that exterior time and therefore at the earlier time as well. If an interior input had been stolen, it could not have appeared in this word.
* If a short word works in an available section after the exterior services to \(t\), the same word works with any actual interleaving finishing it by \(t\). It uses no exterior payments as internal inputs. Pull later exterior services back to the time of completion, retaining their common section on all internal tests. A nonempty final witness supplies all earlier legal prefixes. The two possible payers at a payment are reversed on the same remaining assignment. This is why just two unrelated settings would not suffice.

This last assertion only concerns exterior rows needed through the word. It imposes no future condition on the attained loss. Both assertions use the [full physical replay argument](../../RESTARTING-SIXES-20261214-001/positive/proof.md).

## Price the first turn, then the shorter transfer

Let \(D\) be the end of availability of at least one affirmative test on that frozen-interior calculation, zero if none and infinite if it never ends. This variable depends on the exterior **alone** given entry. Endpoint conventions do not matter. The first local waiting time has rate \(b\), independently of that future. Let \(V\) be the event that at least one test is available just before that service. It is measurable by that row, since no family work has yet taken place. Write \(q\) for its conditional probability at entry:
\[
             q=\mathbb E[1-e^{-bD}\mid\text{entry history}].
\]

The next \(L\) waiting times inside the **whole family** have rates \(b+4i\), \(0\le i<L\), independently of its ranked choices, and independently of the exterior. Given \(D\), the chance they add up to at most \(D\) is bounded below by requiring each to be at most \(D/L\). This gives
\[
       (1-e^{-bD/L})^L\ \ge\ L^{-L}(1-e^{-bD})^L .
\]
One cannot in general omit the factor \(L^{-L}\). Condition on these times and the exterior. When the waits fit, choose any affirmative test still available at the last of these times. The conditional probability of its particular word, through its own length, is at least
\[
                 c=\prod_{i=0}^{L-1}\binom{K+4i}{2}^{-1}>0
\]
because each named pair is charged as the very next service of the whole family. There is no need to complete any extra rows of this word after the first reached short type. Averaging and using convexity gives
\[
 \Pr(\text{some reached }F\text{ by local service }L\mid\text{entry history})
             \ \ge\ cL^{-L}q^L .
\]
Stop on the first actually observed such arrival and apply the posterior hypothesis for \(E\) **there**, without the fictitious exterior conditioning. In particular, writing \(p\) for the posterior of \(E\) at entry,
\[
                    p\ \ge\ a\,c L^{-L}q^L .                         \tag{1}
\]
If \(F\) is empty no entrance can support a survivor. Drawing independent future clocks for this proof has given no information to the payment law.

## Why the price works when there can be arbitrarily many alternatives

Form a family of visits as follows. From each retained small entry let its next service take place. Include every first subsequent entry to size below \(K\) down every branch from that service, even immediate small children. A waiting part contributes just one visit. Use only the permanent exclusions of the [whole-family price](../physical/returns.md). Every actual infinite line through this visit continues through a child in this list. The child is recorded as it is born, without knowing whether it will serve the line. Dropping a child requires a physical certificate that it is already inaccessible to every incoming cause and its reached descendants. In particular a currently clear large part is **not** discarded by guessing that its clear condition will last.

Given the history through the first service, the mean number of children in this list is bounded by one finite \(M\), uniformly in the earlier history and all exterior alternatives. This is the essential second ingredient. The mean bound counts all competitors. It holds even when \(V\) has occurred because \(V\) is known then. It would generally be invalid after conditioning on a long successful passage.

Choose \(\varepsilon>0\) so small that
\[
                    \rho=M L(\varepsilon/(ac))^{1/L}<1 .
\]
At a visit after the fixed initial rank, drop the visit if its entry posterior exceeds \(\varepsilon\). Otherwise keep its children only if \(V\) occurs. By (1) and the conditional child bound the expected number of children retained for this trial is at most \(\rho\). Starting at any one specified observed visit, the expected count at generation \(j\) is at most \(\rho^j\). To justify this with arbitrary waits and dependence, sum over the possible actual birth positions of a visit and the finite indices of simultaneous children. Its admission by all earlier tests is known at that birth. Condition there, apply the same bound and sum nonnegative contributions. This uses no independence between the fates of different visits. Each actual part has one parent in this count even when several losses could reach it.

The chance of an infinite path in this test is zero. On \(E^c\) the posterior of \(E\) along the whole growing history tends almost surely to zero, by convergence of bounded conditional expectations to the event revealed by the history. On survival there are arbitrarily late small visits on at least one continuing descent, including between actual losses. Past some rank on \(E^c\), every new entry there would meet the small-posterior cutoff. Start afresh at any such small entry, allowing every reached earlier loss there. Every subsequent visit on that surviving descent must pass \(V\). This contradicts the zero probability just proved, by a countable union over starting entries.

The argument permits a choice of the entire causal line from the whole future. Its use of the first local service and the finite expected number of still accessible child visits is stronger than the one-visit comparison alone. It does not bound the sum of the probabilities of all later short arrivals by their union.
