# Birth 198 was still necessary at birth 446

**Omitting only birth 198 reopened distinction 156 on both selected original inputs.** All 27 original values stayed fixed. The complete history through birth 446 contained 33 starting knots and 446 accepted births. The comparison retained all 33 starting knots and every later birth, including 397, 442 and 446. The two inputs are complements from the same freely grown history. [Frozen question](preregistration.md) · [Preceding study](../CARRY-157-20261204-001/decision.md) · [Independent replay](independent/end_to_end_receipt.json) · [Independent verification of the issued states and proofs](independent/issued_receipt.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Distinction 156 on original `0x003e73f` | Reopened | Intact, only 0 was allowed. Omitting 198 admitted 1 as well. |
| Distinction 156 on original `0x7fc18c0` | Reopened | Intact, only 1 was allowed. Omitting 198 admitted 0 as well. |
| Change between complete states on the same original | Exactly four changes suffice and all four are required | Full witnesses differ only on 55, 30, 157 and 156 on each original. |
| G18 Comparing growth laws | An earlier determination remains necessary through two subsequent uses | Births 397 and 446 stayed present throughout the comparison. |

On the first original, earlier knots fix distinction 58 to 0. Original distinction 11 is also 0, so birth 198 on (11,55,58) requires 55 to be 1. Birth 104 then requires 30 to be 0. With original distinction 21 also 0, birth 397 on (21,30,157) requires 157 to be 1. Six other earlier births already fix 75 to 1, so the knot at 446 on (75,156,157) requires 156 to be 0. Each step uses the rule that forbids three equal values. [Earlier laws and complete projected relations](../../artifacts/END-TO-END-156-20261204-001/END-TO-END-156-20261204-001-E001_omit_first_birth/reading_rules.json)

Omitting 198 allows **(55,30,157,156)** to go from **(1,0,1,0)** to **(0,1,0,1)**. In the second state 172 must equal 1 to satisfy birth 442. It can already equal 1 in the first state, so it can stay fixed. On the complementary original, all the displayed values reverse. In both cases a complete witness realizes the four changes together. The restored state violates only birth 198. Independent calculations ruled out any pair differing on three or fewer distinctions. [Full paired states and minimum-change checks](../../artifacts/END-TO-END-156-20261204-001/END-TO-END-156-20261204-001-E001_omit_first_birth/mechanism/explanation.json)

In the registered order **(30,157,75,156,172)**, each original admitted two combinations intact and six with 198 omitted. Exactly one combination per original restored the lost 156 value. It was **10111** on the first and **01000** on the second. Full assignments certify all 16 feasible cases across the two inputs and rosters. Checked proofs exclude the other 112. The earlier experiment identified these as the only two of 566 feasible original inputs on which 446 newly determined 156. This experiment establishes end-to-end dependence on those two. [Primary result](../../artifacts/END-TO-END-156-20261204-001/END-TO-END-156-20261204-001-E001_omit_first_birth/replay/primary.json) · [Certificates for every exclusion](../../artifacts/END-TO-END-156-20261204-001/END-TO-END-156-20261204-001-E001_omit_first_birth/replay/proof_receipt.json)

**Next step:** Research directions — STOP after the registered single omission on both inputs. I would test the knots in the original grown layer next.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does the binding at 446 require a knot in the independently grown starting layer? | 3/3 — Barrier | 2/3 — Testable | Freeze which original pins may vary and the eligibility rule for a matched fresh pair → test all 33 single deletions for one qualifying reading, or report that none qualified | Alternative · deferred |
| 2 | Does the same chain occur on a second independently grown layer? | 2/3 — Substantial | 2/3 — Testable | Freeze the selection rules and one offer weighting on a second start → one controlled witness, or 600 births in one history | Alternative · deferred |

With every original value pinned, removing a satisfied starting knot cannot admit any new completion on that input. Freeing selected pins around the successful pair would let a lower deletion change the observed binding. A matched fresh-pair control has already distinguished dependence on particular starting knots at another free use. [Earlier controlled lower-knot comparison](../USE-CONDITIONAL-30-20261204-001/decision.md)

**Corrections:** None.

**Goals:** G18 Comparing growth laws gained a verified dependence from the first determining birth to the final reading. B347 reached its positive stop. The controlled starting-knot question is filed as B348.

**Assumptions:** A376 fixes the original pair and the single omission on the saved roster. The advisor and its fallback both reached the account limit. A separate referee reconstructed the history and endpoint.

**Scaffolds:** One independently grown starting layer, the saved offer weighting and two complementary complete inputs selected by the previous study. The comparison measures necessity in this history.

**Basket:** The further-reaching first meetings (WIDENING-ROSTERS-20261125-001#1) and the joint part of a changing link (LINKED-UNDER-CAP-20261126-001#1) remain open. This study took the direct question about the final reading from the preceding decision.
