# Check both supplied divisions independently

Before the numerical check use the [specified payments and rivals](../costs/repeat.md) with two and three terminal copies. Start from the first six seed payments producing the even six. Reconstruct every actual menu and reproduce each one-payment change on its own, testing both its own watch and the later watch. At each terminal payment compare the full 14-name table and pair. Require that every resulting family is untouched at the end. Record the exact named prices including all family competition. Use the explicit parity-group implementation from the earlier [independent law implementation](../../KEPT-CHANGES-20261214-001/code/law3.py) as a second calculation, checking the two-orientation law in the proof separately.

Pilot the two-copy opening through its first four private services, with a separate trial of one complete input-table match, under a 2 GiB cap. If either later tape is too big for a 60 second check record its reached prefix as a check only. No probability estimate from frequencies.

The pilot took 0.08 s and 15,304 KiB for 24 rows including one full 16,384-word comparison. The two and three-copy tests total 128 rows with seven full comparisons. Estimate under two seconds allowing for the larger parts, with the stated hard cap.

The [full check](branch.json) took 1.49 s and 27,260 KiB. Each comparison checked all \(2^{14}\) possible words by the same matching of the two remaining originals and both ordered sixes, including the specified paid pair. Exactly 5,640 words were missing each time. The family prices below require the exact physical names and order within the family after the first \(J\). Work outside that family stays unrestricted. The record gives the exact fractions.

| Copies | Family services | Single-change links verified | Largest paying part | Unused names in the copies | Approximate price of this order |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 41 | 15 | 122 | 36 | \(1.018\cdot10^{-139}\) |
| 3 | 69 | 25 | 190 | 54 | \(1.931\cdot10^{-257}\) |

The [pilot](branch-pilot.json) checks a prefix only. Its later watches are planned inputs. These finite checks of the [general construction](../costs/repeat.md) do not include every order. For each link the same rival saved the source and target watches. The census of all rivals for eliminating a direct shortcut [uses the other three-payment construction](older.md). We have not excluded every shortcut in these branching histories.

Run [the script](branch.py) at the repository root, with --pilot for the smaller test.

    PYTHONHASHSEED=0 /usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=2147483648 -- python3 -B research/PAY-THE-FAMILY-20261215-001/retire/branch.py
