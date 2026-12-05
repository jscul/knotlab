# A free use of 157 fixed another grown distinction on the same original input

**Birth 446 used the value of 157 to fix distinction 156 on two of the twelve original inputs. Removing only birth 397 restored the excluded value of 156 on both, with 442 and 446 still in place.** These two inputs are complementary. They are among the twelve on which 198 fixed 30 and 397 needed that determination to fix 157. On one the three values were 0 → 1 → 0, on the other 1 → 0 → 1. Each successive use has an intervention on the same pair of complete inputs. Direct dependence of 446 on 198 remains open. [Frozen test](preregistration.md) · [Earlier use of 30 at 397](../SAME-INPUT-397-20261204-001/decision.md) · [Independent replay of 446](independent/carry_receipt.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| First further determination by 157 | Successful at 446 | Omitting 397 returned the lost 156 value on both affected inputs |
| Passage through the value of 157 | Verified on one complementary pair | Changing only physical 157 in a previously allowed state restored the old partner values |
| Dependence of the final reading on 198 | Open | The two adjacent interventions are established separately |
| G18 Comparing growth laws | Capability gained | Two successive uses determined already grown distinctions on the same original inputs |

## What did growth choose?

The twelve signed original inputs were fixed before reading any birth after 442. The next four accepted births were 443 through 446. Only 446 involved 157. At raw offer 1621 the proposer drew the pair (75,157), held since birth 351, with the already grown third 156. Distinction 75 had appeared at birth 145, 156 at 349 and 157 at 351. The scan counted four acceptances, ten refusals and one repeat. All 446 accepted prefixes passed the growth check. The stop was reached on this first later use. [Ordered scan](../../artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses/replay/scan.json) · [Prefix checks and sponsorship](../../artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses/replay/validated_chronology.json)

Write *t* for the value of 157 fixed at 397 on a given original. On all twelve 157 retained that value. The table uses the order **(157,75,156)**.

| Original input | *t* | Allowed at 445 | Allowed at 446 | Effect on 156 |
| --- | --- | --- | --- | --- |
| 0x003e73f | 1 | 110, 111 | 110 | Newly fixed to 0 |
| 0x7fc18c0 | 0 | 000, 001 | 001 | Newly fixed to 1 |
| 0x003a73f | 1 | 100, 101, 110, 111 | 100, 101, 110 | Both values survive |
| 0x7fc58c0 | 0 | 000, 001, 010, 011 | 001, 010, 011 | Both values survive |

All twelve original inputs survived. Each of the other eight retained every previous triple, including the two originally singled out before birth 198, 0x003a53f and 0x7fc5ac0. Across **all 566** feasible original inputs, 446 restricted joint choices on 338 and erased no original input. The two originals in the first two rows were the **only** ones on which it newly fixed 156. It also newly fixed 157 on 86 other originals. The broader counts concern this same birth. [All-input census and signed tables](../../artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses/context.json) · [Independent census](independent/context_receipt.json)

## Why did 446 fix 156 on just this pair?

On 0x003e73f, 75 was already 1 and 157 had been fixed to 1. Either value of 156 had been possible. The law at 446 excludes the all-equal triple, so 156 had to be 0. The nearby original 0x003a73f differs at **original distinction 14 alone**. On that input 75 was still free, and 156 could stay 1 by taking 75 equal to 0. The six earlier laws at births 33, 35, 63, 160, 175 and 234 suffice to force 75 on the successful original, well before 397. Reversing all signs gives the complementary cases. [Earlier laws, exact partner tables and comparison on original 14](../../artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses/mechanism/explanation.json)

For the source test, keep every accepted law except 397 and hold the entire original input fixed. On 0x003e73f take a complete state at 445 with (157,75,156) equal to **111**. Changing only 157 gives **011**, which satisfies 446, 442 and every other retained law, and violates 397. The intact 397 copy still reads 1 for 157, so the same old values of both partners are recovered under that reading. On the complementary input the corresponding states have triples **000** and **100**. On the two inputs that lost only a joint choice, this control also restored the lost equal reading, while both values of 156 had remained possible throughout. [Matched states under the single omission](../../artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses/replay/interventions.json.gz) · [Literal one-distinction changes](../../artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses/mechanism/explanation.json)

The calculation can be replayed from the repository root. The saved-history scan ends at 446.

```sh
study=experiments/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses
.venv/bin/python -B "$study/replay/certify.py"
.venv/bin/python -B "$study/context.py"
```

**Next step:** Research directions — No next action selected beyond the registered first determination.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does the final value of 156 still depend on the first birth, 198? | 3/3 — Major | 3/3 — Ready | On the two successful originals omit only 198, retaining 397, 442 and 446 → both signed final values and intervening states verified | Alternative · deferred |
| 2 | Does the final use at 446 need original lower knots? | 2/3 — Substantial | 2/3 — Testable | Free original pins around the successful pair → one qualified deletion and matched fresh-pair comparison or no qualifying reading | Alternative · deferred |

**STOP** at the first verified new determination, as registered. The first direction asks whether the oldest dependence still reaches 156. It requires only two original inputs and one different omission at the same stopping birth. The local rules give a precise prediction. On 0x003e73f, 75 is forced to 1 by laws that do not use 198. For 156 to regain 1 with 446 still present, 157 must become 0. With 21 still 0, retained birth 397 then requires 30 to become 1. Birth 442 also requires 172 to be 1. These are necessary conditions. Whether all retained laws admit that state is the proposed test. The second direction asks about the grown starting layer. Deleting a lower knot with all its original values already fixed cannot change that same input. A comparison with some original pins freed needs a reading that can also be matched on a fresh pair. [Precedent for the lower comparison](../USE-CONDITIONAL-30-20261204-001/decision.md)

**Corrections:** None.

**Goals:** G18 Comparing growth laws gains a chain of two successive conditional uses, each checked on the same complementary pair. B346 reached its positive stop.

**Assumptions:** A376 records the frozen original inputs, chronological stopping rule and static omission. Both advisor versions returned the account limit. An independent referee checked the chronology, signed tables, exact intervention and full-input census.

**Scaffolds:** One independently grown 33-knot starting layer, its saved offer weighting, twelve complete original inputs, and a copy of the intact 397 reading sharing only the original distinctions. The result establishes existence in that history.
