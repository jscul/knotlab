# Does each birth beat every earlier reading?

**No. Two different tests fail at different births.** The available list grows at every step. Other physical names can already belong to a wider binding. And one impossible word can need even more names, because dropping a letter need only repair that particular word. A binding requires **every** word on each proper part to be possible.

| Scope | Verdict | Why |
| --- | --- | --- |
| Earlier binding, every proper part free | **Status:** Successful · sharp bounds proved and reviewed | The first possible tie with the new available list is birth 5 at six places and 7 at eight. The first strict defeat is at 8 and 11. |
| Earlier missing word, every single omission repairs it | Strictly stronger competition | First ties at births 4 and 6, first defeats at 5 and 7. Every physical knot can be essential even for this longer word. |
| Equal chances for legal pairs | The distinction persists | At six the available list is a widest binding infinitely often. At both six and eight individually minimal words eventually beat it by a linear amount almost surely. |
| G18, G6, G1 and G17 | Obstruction learned | Widening relative to the actual parents, exceeding all older readings and joining separate contributions are different tests. |

**Example.** Two six-place knots share two names. Set all four outer letters of the first to zero, exactly one outer letter of the second to one, and one shared letter to one. The other shared letter must be zero at the first knot and one at the second. Dropping any of the nine pins repairs the word. Yet the widest binding has only eight places. Even on a chain repeating this doubled use, with $n\ge2$ knots, the widest binding is always the available list while a longest individual word has $\lceil n/2\rceil$ more letters. [Proof for the chain](audit/review.md#exact-separation-on-the-doubled-chain)

**Sharp bounds.** Count the seed in $n$. Over all histories the widest individual word can add exactly $n-1$ letters. A whole binding adds at most $2\lfloor(n-1)/3\rfloor$ at six. At eight its sharp excess is $4\lfloor(n-1)/5\rfloor$ plus two when the remainder is four. If every written knot must matter to a whole binding, only the available list qualifies. [Bindings](extreme/proof.md) · [Individual words](pins/proof.md)

**Under equal legal pairs.** At six the gap for a full binding has bounded tails uniformly at fixed sizes. On one history its running maximum grows on the scale $\log\log n/\log\log\log n$ almost surely, with the exact coefficient open. Individual words gain at least $(1/4-o(1))n$ places eventually. At eight even the full binding gap is eventually linear. [Six](six/proof.md) · [Eight](eight.md) · [Census through six knots](controls/check.md)

**Intuition and limit.** Fewer possible words can coexist with a smaller binding. What makes one precise prescription impossible need not make all of its proper lists free. Under A347 this obstructs the strict test against all earlier widths. It leaves intact the other way to be new by joining separately grown parts. [Question](instrument.md) · [Added test](extension.md) · [Context](prior_work.md)

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | How much can hidden pins add at six? | 2/3 — Substantial | 2/3 — Testable | Combine the untouched ends with longer doubled parts → a better lower coefficient or a matching upper bound | Alternative · deferred |
| 2 | Can a widest binding be recovered efficiently? | 2/3 — Substantial | 2/3 — Testable | Optimize the boundary on the reconstructed supports → an exact algorithm on a new class or a reduction | Alternative · deferred |
| 3 | Determine the peak coefficient at six | 1/3 — Incremental | 2/3 — Testable | Optimize the cost of repeated three-birth patterns → a matching coefficient or a competing construction | Alternative · deferred |

**STOP on the width test.** Both sharp deterministic maxima and the distinction on random histories are settled. A change of the criterion is a separate decision.

**Corrections:** None. The contrast between single words and whole lists was registered separately.

**Goals:** G18, G6, G1 and G17 advanced.

**Assumptions:** A545. The challenge in A347 is kept open.

**Scaffolds:** The odd-or-constant relations, two-input birth, equal-pair weighting, permission to read spent physical names and two different width comparisons. The histories attaining the maxima are chosen.

**Basket:** Answered the comparisons proposed by the six-name study and the bond-distance study.
