# What is the least grown stage holding the five-name parity kind, and how often do the laws form it?

## Final report as sent

**The five-name parity kind ("a = b forces x ⊕ y ⊕ z", every part free) has a least stage of 10 names and 13 knots that the pair rule can grow one write at a time and that is attachable on every pair it holds, so under the walk law it recurs almost surely on a history that does not stall. Law A forms the kind early, at the birth-60 read in 14 of 5,529 growing histories (about one in 400), but in none of them through a least stage: their least causes take 12 names or more.** The other two signed classes need 11 names; there the fewest knots with an order is 14. No stage holds the kind on fewer names, checked with and without symmetry clauses and by the referee's own code. An implied knot is a set the stage constrains as a whole with every part free.

Computed, refereed (confirmed with fixes; the referee recomputed the least sizes, the orders, the attachability, 31 native sets, 3,200 regrown histories and the 30 found sets with its own code). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Deviation](deviation.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · the least grown stage and a visible rate | **Status:** Successful · computed, refereed (confirmed with fixes) | Least sizes 10 / 11 / 11 exact; growable and attachable least stages; law A's early rate measured |
| Local direction · the five-name kind | Continue | It recurs by a 10-name pattern under the walk law, and forms early under law A by larger causes |
| Broader exploration · something new going up | Continue | Two kinds in a row give a seven-name implied knot that neither holds alone (built control, post-close) |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed + refereed theorem) | The kind's least growable pattern, and the gap between it and what a run meets |

**What was run.** The exact search in all three classes to 11 and 12 names, with and without symmetry clauses, the orders and attachability of the least stages, the 219 native sets' classes and births, and 10,000 law-A and 2,000 walk-law short histories read exactly at births 20, 40 and 60. Three cuts are recorded before their outputs existed: the walk-law sample to 2,000 seeds, the 12-name order checks, and a rerun of the attachability step after a fault in the run script.

**The frozen predictions** (the advisor's). Most held, including all three nulls without the clauses, the eq_opp fewest ordered knots and "none whose cause is a ten-name stage"; "none under either law" (0.25) did not occur. Four were real misses:
- forced dimension 0 on every least-cell stage (0.9);
- (0, 1) held on eq_opp (0.7);
- neq's fewest ordered knots, 14 against "15 to 18" (0.6);
- eq_opp's every-pair attachability (0.55).

Two were not decided: the walk law's half of "at least one history each law", and the 12-name orders.

**Next step:** Research directions. The coordinator picks; #1 is my recommendation.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Two pins force a parity: the kind's next layer, built and native | 3/3 | 3/3 | The built control (two least stages in a row), then the five candidate sets on law A seed 0 at read 200, then all 16 stored histories and the kinds study's "check" sets searched for a middle name → the table by law, or stop at once if the built control fails | Alternative · deferred |
| 2 | The kind's rate by size and law, with its endings | 2/3 | 3/3 | The pinned-parity reader at 40, 60, 80, 100 and 150 names on 200 growing histories a law; re-read the 219 at names 400 and 600; the 14 sample histories and the 219 as known answers → the size at which half the histories hold one, per law, or a read over an hour | Alternative · deferred |
| 3 | From the kind to a full class by the opposite pin's half | 2/3 | 2/3 | On a least eq_same stage with its knots fixed, the fewest added legal knots on up to 14 names after which a ≠ b forces the same parity → 6 added knots, or a cell over an hour | Alternative · deferred |
| 4 | This study's leftovers, as one | 1/3 | 3/3 | Ordered 12-name stages with 13 knots for eq_opp and neq; the second sets on stages 6 and 28; the walk-law remainder at births 20 and 40 only; proof certificates for the nulls → after the table | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks:
- **#1's built control holds** (computed after the close, seconds). Two copies of a least eq_same stage are laid in a row, the second through its pinned pair (0, 1) onto the first's (0, 4). The result is an 18-name stage that passes the archived gate, and the second copy is admitted write by write.
  - The seven names {0, 1, 2, 3, 2′, 3′, 4′} allow exactly 112 of 128 words, and every six-name part is free: "0 = 1 and 2 = 3 force 2′ ⊕ 3′ ⊕ 4′". It misses an eighth of its words, where a knot or a kind misses a quarter.
  - With either copy deleted, the seven names are full, so the fact is held by both copies together.
  - It is built by hand, as the lift was (A482's kind of scaffold); whether the laws grow it is the native step.
- **#1 has a neighbour in the record.** B394's six-name relation, "a = b and c = d force x = y = 1 − a" (the copy-up and row-sources studies), is the same two-pin layer ending in a tie rather than a parity. #1's native search should read both.
- **#4 is partly done.** The referee already gave the exact least causes of the 30 sample sets, the counts up to renaming, and a second solver on the nulls.
- **Where I differ.** None in order. #2 is the cheaper G17 question and could run beside #1, within the cap on parallel threads.

**An intuition, not evidence** (the advisor's; the literature's terms). An affine implied knot is a clause of parity conditions:
- a knot is (a ⊕ b) ∨ (a ⊕ c);
- the kind is (a ⊕ b = α) ∨ (a ⊕ x ⊕ y ⊕ z = β);
- a full class is one condition.

Two kinds in a row are one resolution step on the middle name, in resolution over parities (cited from memory). "One layer up" then becomes a count of conditions in the clause, in place of copies laid by hand. The cheapest test is #1's.

**Known mathematics.** Every relation closed under the global flip is definable from not-all-equal with names quantified away (Post's lattice, the co-clone IN₂; Böhler, Reith, Schnoor and Vollmer, 2005). So some stage holding the kind exists classically. What this study adds is faithfulness, the least size, an order the pair rule can grow, and attachability.

**Corrections:** None to published records. Before publication, the referee's fixes replaced three readings: "a knot that shares no pair" on 11 names (now "pieces that share no pair"), "the fewest knots on 12 names is 16", and "nothing forces the exclusive-or by itself". The advisor's check made "never by its least stage" exact.
**Goals:** G18 and G17 checkpoint.
**Assumptions:** A483 new (scaffold): the short-history reads at births 20, 40 and 60 with a 10⁶-state cap.

**Scaffolds:**
- **The pair-rule order** is A347's "legal growth" test. Attachability is the recurrence theorem's own definition.
- **The symmetry clauses** were checked against the plain encoding on every null and on the eq_same 10-name cell, and by the referee.
- **The caps and cuts** are recorded in deviation.md.
- **The sample's laws, seeds, reads and state cap** (A483) are about what a run sees at these sizes, not about the model. The model is expected to replace them with a read at any size (direction #2).

**Advisor:** Fable 5.2 checked the design before the freeze. It found the reader defect (half of the a ≠ b orientations missed) and the state-list design, and set the predictions. At the close it pressed "never by its least stage", which I then checked exactly. It also proposed the two-pin layer and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
