# The first later use of 157 reused a pair that already had opposite values

**Birth 442 was the first accepted use of 157 after birth 397. It passed the growth check and left every allowed state on the twelve selected original inputs intact.** It joined (21,157,172). Birth 397 had already made 157 opposite to original distinction 21 on each of those inputs. Hence 442 was satisfied whatever value 172 took. All twelve inputs survived, including the two chosen before birth 198. On each, 172 could still flip by itself. [Registered test](preregistration.md) · [Independent signed replay](independent/receipt.json) · [Full states differing only at 172](../../artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use/mechanism/first_use.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| First later free use of 157 | No transfer on 12 of 12 inputs | Birth 442 preserved all 24 signed triples that were possible just before it |
| Reusing the pair (21,157) | Obstruction established | Opposite values already satisfy the law for either third value |
| Reuse with different partners | Open | A later birth could matter if both partners could agree with 157 in the same state |
| G18 Comparing growth laws | Obstruction learned | A legal use can constrain other inputs while leaving the particular reading it drew on untouched |

## Which birth did growth choose?

At 397 the actual knot (21,30,157) fixed 157 on twelve original inputs where the earlier birth 198 had fixed 30. Removing 198 had restored the excluded 157 value on all twelve. We froze these exact 27-bit inputs and their signs, accepted the first later incidence in any role, and permitted a fresh third. The 44 intervening accepted births, 398 through 441, omitted 157. An earlier offer involving 157, on (10,75,157), was refused. At raw offer 1606 the proposer drew the pair **(21,157)** and the already grown third **172**. Birth 397 was the only earlier knot holding that pair. The two grown names 157 and 172 had first appeared at births 351 and 376 respectively. All 442 accepted prefixes passed the registered check. [Prior determination and its omission](../SAME-INPUT-397-20261204-001/decision.md) · [Sealed offers, refusals and accepted prefixes](../../artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use/replay/chronology.json)

## What could still change?

| Selected original inputs | Allowed (157,21,172) at 441 | Allowed (157,21,172) at 442 |
| --- | --- | --- |
| Six with 21 equal to 0, including 0x003a53f | 100, 101 | 100, 101 |
| Six with 21 equal to 1, including 0x7fc5ac0 | 010, 011 | 010, 011 |

On the first named input, 21 and 30 were 0. Birth 397 had forced 157 to 1. The next use therefore already contained a 0 and a 1. The complementary input reverses every sign. As a check on whether both displayed choices for 172 were physically possible, the replay supplies two complete allowed states per input differing only at 172, valid immediately before and immediately after the use. The earlier knot introducing 172 was (42,53,172), and 42 and 53 differ in these witnesses. There was no original erasure, no equal triple to restore and no reason to trigger the registered omit-397 intervention. [Two-knot explanation and complete witnesses](../../artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use/mechanism/one_pair.json) · [Exact joint tables and intervention decision](../../artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use/replay/primary.json)

## Did the new knot do anything elsewhere?

Yes. Of the **566** complete original inputs feasible immediately beforehand, **386** lost a joint choice of 157 and 172 and all 566 remained feasible. Their 1,898 allowed combinations of original input and the two values fell to 1,512. Neither 157 nor 172 lost an individually available value on any of the 566. Thus the effect at 442 was a restriction on which values could occur *together*. Of the wider set of 112 inputs on which 397 had first fixed 157, 110 were still feasible at 441. All 110 kept every joint choice at 442. The twelve selected inputs belong to those 110. This wider accounting uses the same birth and does not change the primary population. [All-original-input tables](../../artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use/context.json) · [Independent row-by-row check](independent/context_receipt.json)

There is a general reason the same pair could not carry this reading further. Fix an original value *x*. Adding the law that (*x,h,y*) must contain both values preserves **every** earlier state with *y* opposite to *x*. If *y* previously had both values and this law fixes it, the value that survives must be the one opposite to *x*. From then on, any new law of the same kind on (*x,y,z*) is satisfied for every feasible continuation on that input. This holds even if *z* depends on the other distinctions. The finite truth-table check allows every possible prior relation on (*h,y,z*) for each of the two fixed values of *x*. All 90 cases in which *y* became fixed gave this result. At 397, *x* was 21 and *y* was 157. This identifies which uses can be set aside before testing new data. [Truth-table check and full-input comparison](../../artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use/context.json)

The primary replay and the full-original census reproduce their sealed files from the repository root.

```sh
study=experiments/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use
.venv/bin/python -B "$study/replay/first_use.py"
.venv/bin/python -B "$study/context.py"
```

**Next step:** Research directions — No next action selected beyond the registered first use.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can 157 pass its reading on with different partners anywhere in the remaining saved history? | 3/3 — Major | 3/3 — Ready | Keep all twelve inputs and count every later use → one verified new determination of an already grown partner that needs 397, or birth 798 | Alternative · deferred |
| 2 | Which original knots does the established use at 397 need? | 2/3 — Substantial | 2/3 — Testable | Free original pins around the twelve → one qualified original-knot deletion and fresh-pair comparison, or no qualifying reading | Alternative · deferred |

**STOP** at the registered first use. The first direction would settle the remaining saved history in one bounded study of at most 356 more accepted births. Count every actual use of 157, including any on a pair already forced to differ. The test suggested by the simple implication above is whether both other values could equal 157 on one and the same surviving original input. At each qualifying use distinguish losing a joint word from newly fixing an already grown partner. A third determination requires the same excluded partner value to return on the same original input with only 397 omitted and **442 and the later use retained**. The second direction tests a different part of G18, the original layer beneath the successful 397 link. It has a working comparison at 348 and still needs an appropriate set of original pins for 397. [Earlier deletion and fresh-pair comparison](../USE-CONDITIONAL-30-20261204-001/decision.md)

**Corrections:** None. The verified dependence from birth 198 to 397 still stands on the twelve original inputs.

**Goals:** G18 Comparing growth laws gains an exact obstruction to passing a conditional determination on through the same opposed pair. B345 is answered for its first later use.

**Assumptions:** A376 records the fixed original inputs, signs, archived history and first-accepted-use rule. Both configured advisor versions returned the account limit. The independent review checked chronology, the exact signed tables and the full-state witnesses.

**Scaffolds:** One independently grown 33-knot starting layer, its saved held-pair offer weighting, and twelve complete original inputs fixed before selecting the use. A loss of a signed word would have triggered the source-omission control. The original-layer fresh-pair comparison belongs to the separate lower-knot question.
