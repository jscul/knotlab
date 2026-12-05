# No single starting knot released the binding at 446 on the first eligible reading

**The actual binding survived all 33 single deletions. The matched fresh-pair control also survived all 33.** The reason can already be seen at birth 397. Holding the six selected original distinctions fixed, each single deletion leaves 157 with its original sign. At 446 the two partners 75 and 156 therefore cannot both equal that sign. [Frozen study](preregistration.md) · [Actual comparisons](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/actual/deletions.json) · [Matched control](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/control/deletions.json) · [Independent verification](independent/sealed_panels_receipt.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Conditional binding at 446 | Verified on the selected six pins | All eight joint words were possible before 446. Exactly the six mixed words survived. |
| Dependence on an individual starting knot | No witness on this reading | Zero of 33 individual deletions restored either excluded word. Two did admit new original inputs. |
| Origin of the protection | Present by 397 | Every single omission already preserved the source sign of 157 at that earlier birth. |
| G18 Comparing growth laws | One bounded negative with an explanation | The end-to-end dependence on grown birth 198 stands. The other 300 eligible minimal pin choices received intact checks. |

## Which reading did the test select?

The exact original inputs `0x003e73f` and `0x7fc18c0` came from the [earlier test of birth 198](../END-TO-END-156-20261204-001/decision.md). The pins were ranked using only the states allowed through 397. Of 33,349,961 pin sets preserving the two source signs, 321 were inclusion-minimal and 301 of those gave all four partner pairs per sign before 446. The first ranked set was **10, 11, 23, 24, 25 and 26**. Six complete original inputs survived per sign. The record of this choice was committed before any lower deletion was read. [Source roster](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/actual/source_roster.json) · [Selected reading and signed tables](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/actual/selection.json)

Across all pin choices, **16,664,397** preserve the determination at 397 and give all eight words before 446. The original input differing from the smaller anchor only at distinction 14 already permits all four partner pairs. All **16,601,390** source-valid choices leaving 14 free therefore qualify. Another **63,007** qualify with 14 held. These are counts of ways of reading the same history. No lower deletion was scored on a second pin set. [Exact pin counts](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/pin_choices.json) · [Independent count](independent/pin_choices_receipt.json)

## Why did no single deletion work?

Each comparison keeps all 446 grown knots, including 198 and 397. An independent intact copy through 397 shares only the six pins and supplies the reference sign. After a deletion the physical 157 is free to differ from that reference. A release requires the two actual partners to agree with the reference after 446. In every one of the 66 signed cases, physical 157 still agreed with its reference. [Full signed replay](independent/observed_receipt.json)

Removing **(0,11,21)** or **(8,16,18)** separately added four complete original inputs per sign. For example, the first removal admitted `0x003e73e`, one change at original 0 from the smaller anchor. The second admitted `0x007e73f`, one change at original 18. Neither freed the binding. The other 31 omissions admitted no new state on these bins. [All new original inputs and opposite-holder checks](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/single_deletion_effects.json)

Two subsets of the laws through 397 suffice to force the sign of 157 on both bins. They use eight and three starting knots respectively, with only **(6,16,19)** in common. Thus every deletion except that one leaves at least one sufficient set intact. With (6,16,19) itself omitted, a direct check on the other 32 starting knots and the 397 grown laws still forces the same sign. These checks place the protection before the final use. [Raw-name source checks](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/source_protection.json)

The private comparison kept all the raw context through 445. A supplied copy of 28 source laws shared only the six selected pins. The copied holder joined the real 75 and 156. Its sponsor and final join both used previously held pairs. All 475 written prefixes passed the growth check, and the signed joint tables matched before and after the use. Only 2 of the 28 copied source knots met both offer conditions in their written order. Because the actual arm released no state, there was no positive actual state for the full-state matching test. [Control construction and gates](../../artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots/control/arms/001.json)

The actual panel can be replayed from the repository root.

```sh
study=experiments/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots
.venv/bin/python -B "$study/actual/deletions.py"
.venv/bin/python -B "$study/single_deletion_effects.py"
.venv/bin/python -B "$study/source_protection.py"
```

**Next step:** Research directions — STOP after the registered one-reading comparison. I would next settle whether any eligible reading at this birth needs one starting knot.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does any of the other eligible readings at 446 need one starting knot? | 3/3 — Barrier | 3/3 — Ready | Use the 300 remaining source-minimal choices in their sealed order → first matched single-knot release, or exhaustive absence across the eligible minima | Alternative · deferred |
| 2 | Does the selected six-pin reading need the starting knots collectively? | 2/3 — Substantial | 3/3 — Ready | Compare one omission of the entire actual starting layer on the same bins with the matched fresh-pair control → both signed outcomes | Alternative · deferred |

A release for a tighter eligible choice of pins also survives on a source-minimal subset. Loosening the pins preserves the witness and the reference sign. An exhaustive absence of actual releases on the other 300 minima would cover every eligible pin choice on this history. Any actual release requires a qualified private comparison to establish the controlled contrast. An unmatched case remains unresolved. The second direction probes the finding that several different subsets of the source laws suffice. Any collection of deletions that frees 157 must hit each sufficient subset. This is the literature's minimal hitting-set connection. The two observed sufficient subsets explain 32 of the individual outcomes, and the direct test settles the last. [Related mathematical formulation](https://research.monash.edu/en/publications/from-contrastive-to-abductive-explanations-and-back-again/)

**Corrections:** None.

**Goals:** G18 Comparing growth laws gained a controlled single-deletion result and a source-level explanation. B348 reached its registered stop. The remaining eligible readings are filed as B349.

**Assumptions:** A375 records the choice of pins and matched comparison, building on the A376 source inputs. The advisor and its fallback reached the account limit. The independent referee reconstructed the source choices and signed comparisons.

**Scaffolds:** One independently grown start, one saved history and offer weighting, two complementary anchors, the source-only pin ranking, an intact copy for the readout and a constructed private source for the control.

**Basket:** The further-reaching first meetings (WIDENING-ROSTERS-20261125-001#1) and the joint part of a changing link (LINKED-UNDER-CAP-20261126-001#1) address other questions. The owner selected the lower comparison at the final use from the preceding study.
