# Four roles on the same passive succession

Each legal history begins at the reachable independent mixed even issue 39–44. After all six names have paid, the mark moves to 93–98. The next time all six marked names have paid, the last payment is (97,98) and the new mark is 309–314 in every history. The intervening preparation assigns different expansion lengths to four groups in the same family. Those lengths use the same total work, with each assignment putting a different length on the eventual marked group. The checker keeps the physical payers and outputs intact. [Frozen observation](../plan/roles.md) · [Replays and complete unmarked bijections](roles.json)

At the observation, birth 51, the 212 available names occupy parts of 2, 6, 24 and 180. The 180-name part and the independent even six come from the common host family. The 2 and 24 came from earlier seed work and remain independent. One bijection per history equates the complete unmarked relation with the first history. It matches groups by their expansion length and exact missing-word blocks, including each replacement of a paid guard pair. Replaying primitive Boolean constraints and transporting their complete predicate independently verifies every bijection. All four marks are on the actual latest issue of the passive succession.

The next draw is unrestricted. A service pays one marked name and an older name. The outcome counts lost meetings between two surviving names both older than the mark. The checker rebuilds the physical menu and compares with the factored update on every one of the 1,044 service draws in each history. The marked group has 174 legal older partners per slot. Every row has the same global service chance 522/9487, or 348/5549 when taking the next draw of the whole 186-name family.

| Current marked body size | Minimum lost older meetings | Service draws attaining the minimum | Old survivors meeting the new issue at the minimum | Joint global chance | Joint family chance |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 3,450 | 144 | 28 | 72/9487 | 48/5549 |
| 32 | 4,402 | 192 | 36 | 96/9487 | 64/5549 |
| 40 | 5,226 | 240 | 44 | 120/9487 | 80/5549 |
| 48 | 5,922 | 288 | 52 | 144/9487 | 96/5549 |

The minimum is attained exactly when the older payer comes from the marked body. A body of size $v$ splits its $v-1$ older survivors from all $174-v$ older names outside it. In that case fewer than half of the 178 survivors of the acting part can meet the new issue. Every other service loses more older meetings and leaves more than half of those survivors meeting the new issue. Non-service draws keep their probability in the denominator. The resulting four predictive distributions use the mark alone and count changes between older distinctions.

The scheduled histories provide finite starting examples. The calculation prices the prescribed routes and the entire subsequent next draw. It leaves the repeated occurrence of those routes under free growth to the separate renewal argument.

The one-slot physical pilot took 0.16 seconds. The two-history Boolean pilot took 2.93 seconds and 518,916 KiB. The four complete physical and primitive Boolean checks took 13.13 seconds and 730,732 KiB under a 1 GiB cap. [Checker](roles.py)

```sh
ulimit -v 1048576
.venv/bin/python -B research/CROSSED-RETURN-20261214-001/profiles/roles.py --output /tmp/crossed-return-roles.json
```
