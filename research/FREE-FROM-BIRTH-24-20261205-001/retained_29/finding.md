# The same original input can keep the holder by changing 29

Both readings retain distinction 29 from the repeat's reading `R=(3,4,29,25)`. Birth 74 on `(3,13,38)` removed `0110` and `1001` on `(3,4,29,38)`. Birth 77 on `(3,13,44)` removed those same words on `(3,4,29,44)`. Both births used the actual payer `(3,13)`. The physical history, literal omission of birth 46, and both previously prepared private histories used the exact drawn payer at every birth from 47 through 77 and passed each whole-stage check. [Chronological receipt](result.json.gz)

| Birth | With 29 fixed, intact inputs keeping the sibling per word | Inputs restored by omitting 46, per word | Of those restored inputs, intact with the old holder value and 29 reversed | Of those restored inputs, absent from the intact history |
| --- | ---: | ---: | ---: | ---: |
| 74 | 25/36 | 15 | 12 | 3 |
| 77 | 29/34 | 16 | 13 | 3 |

The other 11 and five inputs in the first column disappeared entirely. The later columns start from the original inputs supporting the word after deleting birth 46. On every one of those inputs that survives intact, the affected holder keeps its value and 29 must flip. For example, original input `0xfbd3` permits `(29,38)=(1,0)` with 46 omitted after birth 74. On that same input the intact history permits only `(0,0)`. At birth 77 the same original shows the same change for `(29,44)`. The receipt gives the complete real states and their paid extensions. [Signed fixed-input evidence](result.json.gz)

Both words return when 46 is omitted, when the matched replacement is used, or when 24 and 46 are omitted together. Reinstating only `R` blocks both words in each of those comparisons. Reinstating only `Q=(3,4,18,25)` leaves both available. The literal omissions of 24 alone, the starting knot, and the introducing birth each yield neither word. [Reinstatement evidence](result.json.gz)

These are retrospective checks on two later births. The registered study recorded zero qualifying intermediate readings. Reproduce with `.venv/bin/python -B research/FREE-FROM-BIRTH-24-20261205-001/retained_29/check.py`.
