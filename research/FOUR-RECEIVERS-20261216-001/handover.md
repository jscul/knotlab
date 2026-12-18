# Change of hands

**The thread that froze this study stopped four minutes after the freeze, and a second thread took it over on the owner's word.** The first thread reached its usage limit at 09:28 UTC on 2026-12-16. Its registration, [the foundations question](principle.md), [the first test](design.md) and [the turnover test](test.md) were frozen at 09:24 UTC, after the advisor's challenges were written into them. The owner gave the study to a second thread the same day. That thread runs it to its registered stop from the frozen files, which it does not change.

**What existed at the change was pilot work, none of it reviewed.** The first thread wrote code and output between the freeze and its stop: `compare.py`, `comparison.json` and `subspaces.json` for the foundations question; `collection.py`, `payment.json`, `replace0.json`, `replace1.json`, `skip0.json` and `skip1.json` for the first test; and a helper's partial replay in `replay/`. The second thread treats these as unverified pilots. Every number it reports is recomputed, and checked by a second implementation that imports none of them.

| File | Kind | sha256, first 16 |
| --- | --- | --- |
| `preregistration.md` | frozen | `f31ea8301f5b5f70` |
| `principle.md` | frozen | `ac76d1deff72886d` |
| `design.md` | frozen | `42a9f3a7b3bc13fa` |
| `test.md` | frozen | `371bf122fafb957c` |
| `compare.py` | pilot | `ec8fdd10bc72121e` |
| `comparison.json` | pilot | `e81169ea14d26d6f` |
| `subspaces.json` | pilot | `6ac955dd910c678d` |
| `collection.py` | pilot | `af7b09cf70fc4db7` |
| `payment.json` | pilot | `7ae7db5fd4654317` |
| `replace0.json` | pilot | `9b4069cec1631875` |
| `replace1.json` | pilot | `6d95f98e6e8169f1` |
| `skip0.json` | pilot | `efa653060bf0fc67` |
| `skip1.json` | pilot | `ff763d919fc99704` |
| `replay/check.py` | pilot | `929c8ac5c114d98f` |
| `replay/pilot.json` | pilot | `3f8d3f8f7bfc1242` |

**How the work is divided.** Each ticket has one author and one independent checker, and the coordinator reconciles them. Helpers may consult the program's advisor, and each consultation is logged in its shared file. A referee pass over the earlier studies this one stands on runs alongside, each report in that study's own referee folder.

## Close by a third thread (2026-12-18)

The second thread finished tickets F and A (each with its independent check) and ran ticket B's author and its
independent checker (`review/output.md`, "holds with fixes", no Block, finished about 04:03 UTC on 2026-12-17). It then
held the fold-in, ticket B's close, ticket Z and the epic close for the owner's word, after the owner paused automated
research on 2026-12-16. Research has since resumed. On 2026-12-18 the advisor ranked closing this study first for G19
(`research/THREE-FLIP-20261218-001/advisor_close_answer.md`, A.2) and the coordinator gave the go-ahead under the owner's
standing rule that go-aheads follow the advisor. A third thread (the Claude thread that orchestrated THREE-FLIP) closes it:
it folds the checker's fixes into the decision record, closes B and Z, and commits the study, whose files were never
committed. It changes no frozen file and no file bound by a closed manifest.
