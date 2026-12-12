# Can a solution keep up without knowing later births?

**No, if each letter is fixed at birth.** Allow the choice to see the entire past, the new knot and its inputs. Give it arbitrary computation and private randomness. If the next first name and its partner are still drawn uniformly, any such strategy almost surely witnesses only finitely many of the released pairs at their actual uses. Even changing which line to follow does not help.

| Scope | Verdict | Why |
| --- | --- | --- |
| Permanent choices | **Status:** Successful · obstruction proved and independently reviewed | The fewest letters to change to reach any missing word grows linearly almost surely. A witnessed release requires just one. |
| Local cause | Exact | In a fresh separated six with two minority letters, the first use takes those two with chance 1/15. No filling of the new letters then keeps that part missing. |
| Already known history | Different answer | Almost every history admits a solution witnessing any prescribed nested line. The solution can depend on future choices. |
| G5, G7, G9, G17 and G18 | Capability gained | An observer can follow the continuing family. Choosing permanent letters to keep requiring its uses has a separate obstruction. |

**What counts.** At a witnessed use, fixing the other available letters to their assigned values must force the two inputs to agree. Merely seeing equal values is insufficient. After the first use of the minority pair, at least two letters in that part must change to reach a missing word. Of the fifteen pairs just one guarantees this loss against every possible completion. [All 31,200 trials](controls/check.md) · [Local proof](local.md)

**Why it accumulates.** Carry many disjoint groups through four single uses, one joint use and a further meeting. Some are spoiled by intervening births. A positive fraction survive and the costs in their separate parts add permanently. Conditional on the past at n knots, failure to reach a linear cost by twice that size is exponentially small. The proof gives no practical onset. [Simultaneous trials](phases/proof.md) · [Independent challenge](audit/review.md) · [Question](instrument.md) · [Earlier work](prior_work.md)

**Intuition and limit.** Choosing an entire solution can anticipate a later meeting. Committing its letters early exposes it to a meeting it cannot repair. The exceptional histories can differ for different strategies. The theorem allows neither rewriting earlier letters nor using their values to change the draw.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can bounded changes keep one line witnessed? | 2/3 — Substantial | 3/3 — Ready | Let the choice revise a bounded number of existing letters per birth while retaining every knot → one continuing line or a lower bound on changes | Alternative · deferred |
| 2 | Can the current solution itself choose the pair? | 2/3 — Substantial | 2/3 — Testable | Draw only pairs compatible with a nearest missing word → continuing releases or a trap | Alternative · deferred |
| 3 | How soon does the cost become visible? | 1/3 — Incremental | 3/3 — Ready | Minimize the first loss at small sizes → an exact finite comparison | Alternative · deferred |

**STOP on irreversible choice.** The next questions change which actions are permitted.

**Corrections:** None.

**Goals:** G5, G7, G9, G17 and G18 advanced.

**Assumptions:** A556.

**Scaffolds:** Eight-place growth, uniform eligible first name then uniform partner conditional on the past, permanent values and the fixed-context witness test.

**Basket:** Took [one solution](../RELEASE-CONTEXT-20261211-001/decision.md), direction 1. The order question (ORDER-FREE-20261210-001#2) and the fixing tests (FIX-PATTERNS-20261210-001#1) concern knowledge of an existing history.
