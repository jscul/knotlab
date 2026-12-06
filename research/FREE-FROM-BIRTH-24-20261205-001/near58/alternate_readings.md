# One earlier reading can account for all four birth-58 returns

In the seventh saved continuation, there were 36 ways to choose `x` in `S=(3,4,x,25)` from the distinctions present at birth 46, excluding the three fixed distinctions. Seventeen had 14 allowed words immediately after the birth and nine narrowed from 16 to 14 at that birth. For each 14-word reading, the independent test imposed only its own two forbidden words at birth 58 and checked both signs of `T=(3,4,44,25)` in the K, joint M/K, D and J deletions.

Exactly five readings blocked both signs in all four deletions. All five use original distinctions and formed at birth 46. Each passes the finite knot test, including all eight words after forgetting any one distinction.

| Replacing distinction `x` | The two words lost at birth 46 |
|---:|---|
| 6 | `0100`, `1011` |
| 12 | `0100`, `1011` |
| 16 | `0110`, `1001` |
| 17 | `0110`, `1001` |
| 23 | `0110`, `1001` |

Distinction 6 is an operand of the actually drawn paying pair `(6,15)` at birth 58. In every intact state at birth 57 with `T=0110`, the distinctions `(6,15,44)` have word `111`. In every restored state with that sign at birth 58, in each of the four deletions, they have word `011`. The corresponding words for `T=1001` are `000` and `100`. Each restoration thus requires flipping 6 while keeping 15 and 44 within the actual written knot. For `S=(3,4,6,25)`, this puts the restoration exactly in the forbidden word `0100` or `1011`.

The physical birth at 46 was `(4,13,29)` on `(13,29)`. Its grown operand 29 first appeared at birth 22 in `(1,27,29)` on `(1,27)`. All five readings have the following literal birth-46 deletion counts. The units are distinct original inputs per lost sign.

| Birth-46 comparison | Returned inputs per sign for each of the five readings |
|---|---:|
| Omit birth 46 itself | 7 |
| Omit the designated lower knot D | 1 |
| Omit the actual introducing birth 22 | 0 |
| Omit birth 20, the introducing birth of 28 used in the older source | 2 |

Thus a single earlier four-original reading suffices for the static birth-58 deletion comparison. All five fail the raw first-source test at birth 46 because omitting the actual introducing birth 22 restores neither sign. The birth-20 comparison shows a dependence on the older introducing birth and leaves the birth-22 failure in place. This was a retrospective check on one sealed continuation with no new offers or source payment preparations.

The [independent MiniSat script](alternate_readings.py) checks the sealed physical stage and actual draw receipts. Its [machine receipt](alternate_readings.json) records every tested reading, the signed tables before and after birth 46, the exact remaining target signs, and the original-input identities in the four source deletions for each of the five blocking readings.
