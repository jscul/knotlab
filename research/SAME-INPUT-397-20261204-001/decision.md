# One free birth used a value fixed by an earlier birth on the same original input

On 12 complete original inputs, **birth 198 fixed distinction 30 and birth 397 used that value to fix distinction 157**. These include both complementary inputs chosen before either birth. All 12 inputs still had allowed states after 397. Removing only birth 198 returned the excluded value of 157 on every one of them, even with 397 kept. [Frozen question](preregistration.md) · [Independent replay](independent/same_input_receipt.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Same-input dependence at 397 | Successful | All 12 inputs with an equal triple regained their excluded reading when 198 was omitted |
| Reuse of a grown distinction | Continue | The free use of 30 fixed a different, already grown distinction |
| Dependence on the 33 original knots | Open for 397 | The intervention removed one grown birth |
| G18 Comparing growth laws | Capability gained | Two conditional determinations are linked on the same original inputs in one free history |

## What changed on the inputs fixed by birth 198?

We used one independently grown 33-knot layer on 27 original distinctions and its previously recorded history. At birth 198 the knot (11,55,58) fixed 30 on 54 complete original inputs that had allowed both values immediately beforehand. This set and both signs were sealed before reading the new results at 397. At birth 397 the free proposer used the pair (21,30), held since birth 24, with existing distinction 157. All 397 accepted prefixes passed the growth check. [Signed source inputs](../../artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/replay/source.json) · [Actual offer, prefix gates and full-input accounting](../../artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/replay/primary.json)

Ten of the 54 inputs had ceased to be feasible by birth 396. On 32 of the 44 surviving inputs, original distinction 21 already differed from the value fixed for 30. The triple at 397 was mixed whichever value 157 took. On the remaining 12 inputs, 21 agreed with 30 and 157 could still flip while every other distinction stayed fixed. Birth 397 ruled out exactly the value of 157 that made all three agree. The 12 comprise six complementary pairs. [Before-and-after states on all 54](../../artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/replay/source_to_use.json.gz) · [Literal single-distinction changes](../../artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/mechanism/partners.json)

For example, on the previously chosen original input `0x003a53f`, 21 and 30 were both 0. The allowed words in the order **(30,21,157)** went from `000` and `001` to `001` alone. With only birth 198 omitted, the actual word `100` became possible. The intact source still reads 0 for 30 on that same original input, so its reading together with the actual 21 and 157 again gives the excluded word `000`. On the complementary original input `0x7fc5ac0`, 397 excluded `111` and omitting 198 restored it in the same way. Each returned state satisfies 397 and every other retained law and violates 198. The intact copy and the changed history shared exactly the original 27 distinctions. [Exact omission states](../../artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/replay/static_omission.json) · [Independent witness check](independent/issued_witnesses_receipt.json)

## Why could 397 fix a distinction already present?

Write *s* for the sign first fixed for 30 at 198 on a particular input. On all 12, original 21 also equals *s*. The only earlier knot containing 157 was its birth at 351 on (75,104,157). Its partners 75 and 104 already differed on these inputs, so either value of 157 satisfied that knot. The forced disagreement follows from earlier births even with 198 omitted. Birth 397 therefore added a simple condition on each input. Whenever 30 equals *s*, 157 must take the opposite value. If 30 can differ from *s*, 157 has both choices. [Earlier partners and checked deductions](../../artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/mechanism/partner_core.json)

The same four comparisons hold on **each** of the twelve original inputs. In this table a 0 means the distinction equals *s*, and a 1 means it differs. The pair order is **(30,157)**.

| Birth 198 present | At birth 396 | With birth 397 present |
| --- | --- | --- |
| No | 00, 01, 10, 11 | 01, 10, 11 |
| Yes | 00, 01 | 01 |

The free history demonstrates this conditional dependence while preserving all 584 original inputs that were still feasible at 396. Across all 584 inputs, 157 became fixed on 112, was already fixed on 18, and remained open on 454. Holder 30 kept exactly its prior possible values on every input. The effect on the 12 attributes the fixing of 157 to the two specified births. Original-knot dependence at 397 would require its own deletion and matched fresh-pair comparison. [Four-way tables](../../artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/successor_reading.json) · [Independently checked counts](independent/successor_receipt.json)

The primary result and the four-way comparison can be replayed from the repository root.

```sh
review=research/SAME-INPUT-397-20261204-001/independent
evidence=8ee42b2f2d32219ae50d925a1b07b5ebd6588b63
.venv/bin/python -B "$review/same_input_audit.py" --design b064ec24b41a983d818febafe699d4a9e658b6b0
.venv/bin/python -B "$review/check_issued.py" --seal "$evidence"
.venv/bin/python -B "$review/successor.py" --seal "$evidence"
```

**Next step:** Research directions — No next action selected beyond the registered test of birth 397.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can 157 pass this determination on at its first later free use? | 3/3 — Major | 3/3 — Ready | Keep the twelve inputs and follow 157 → first later accepted use or the saved end at 798 | Alternative · deferred |
| 2 | Which original knots does the use at 397 need? | 2/3 — Substantial | 2/3 — Testable | Free original pins around the twelve inputs → one qualified deletion panel with a matched fresh-pair control or no qualifying reading | Alternative · deferred |

**STOP** at the registered use and its one omission. The first direction is the stronger next study for G18. The exact conditional implication in the table gives a cheap test of whether this can happen again. At the **first** later accepted birth containing 157, record whether its other distinctions already existed, test which of the same twelve inputs lose a completion, and omit 397 alone if a loss occurs. A single such birth, even one with an empty overlap, settles the proposed test. The second direction asks about the original knots beneath this use. For a complete feasible original input, an original law already holds at its pinned values. Testing a deletion therefore requires enough original distinctions to vary, with a matched fresh-pair control. The earlier matched result at 348 makes that comparison feasible. Finding a suitable reading for 397 remains open. [Earlier lower-knot comparison](../USE-CONDITIONAL-30-20261204-001/decision.md)

**Corrections:** None.

**Goals:** G18 Comparing growth laws gains an independently checked example of a conditional determination passed between two grown distinctions. B344 is answered on one recorded history.

**Assumptions:** A376 records the two births, the 54 signed source inputs, the whole-input comparison and the intact source copy. Both advisor versions returned the account limit. The independent referee checked the history, the signed tables, the omission and the four-way comparison.

**Scaffolds:** One independently grown starting layer, one saved held-pair weighting, the original input names and an intact reference sharing those names. The 12 affected inputs came from testing all 54 in the frozen source set.
