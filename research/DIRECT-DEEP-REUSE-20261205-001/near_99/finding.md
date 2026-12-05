# Birth 22 reinstated the source exclusion before birth 99

With birth 18 omitted, the source words `0101` and `1010` on `Q=(0,1,6,10)` returned and stayed feasible through birth 21. **Birth 22, `(6,13,21)`, was the first retained birth to exclude both again.** The choice used only the source words and ended at 22, before the double omission was evaluated at birth 99. The decision to examine this history followed the eight-history result. [Source-only choice and signed witnesses](selection.json)

The two births excluded the same Q words with opposite operand values. On Q word `0101`, the original birth 18, `(3,7,28)`, encountered only `111` before it was written. With 18 omitted, birth 22 encountered only `000`. The two cases exchange signs on Q word `1010`. [Source and replay panels](replay.json)

| Physical laws omitted | Originals supporting the nominated target word at 98, per sign | Retain that word at 99 | Retain its opposite at 99 |
|---|---:|---:|---:|
| None | 34 | 0 | 34 |
| Birth 18 | 48 | 0 | 48 |
| Birth 22 | 34 | 0 | 34 |
| Births 18 and 22 | 65 | 17 | 65 |

Birth 99 was `(11,42,45)`. The lost target words were `0111` and `1000` on `(0,1,45,10)`. The double omission retained starting knot `(1,11,21)`, introducing birth 13 `(20,27,28)`, birth 99 and every other written law. All 17 restored inputs per sign carried the corresponding forbidden Q word. Reimposing just the two Q exclusions removed every restoration. None of those inputs belonged to the intact cohort of 34 per sign. [Exact original-input counts and four-case comparison](replay.json)

For target `0111` in the double omission, the previously allowed Q word `0111` forced the operands of birth 99 to `111`, which that birth excluded. The restored Q word `0101` instead forced the operands to `101`, which it admitted. Distinction 42 provided the difference. The complementary alternatives were `000` and `010`. One restored complete state, `0x12c390eb0034fbe`, violates birth 18 at `111` and birth 22 at `000`, and satisfies the three retained knots above. In the intact history all 68 supporting original inputs survived. On 26 per sign a change of 45 alone sufficed in every losing state. On the remaining eight per sign, birth 75 required another grown distinction to change. [Complete restoration states](replay.json) · [Intact operand checks](ports.json)

**The double omission fails as a growth history.** All 98 literal prefix stages, including the starting layer, pass the whole-stage gate. But retained birth 20, `(3,13,28)`, loses its sole payer `(3,28)` when birth 18 is removed, and neither other pair was held. It is the only unpaid step among the 97 retained births. At 99 the supplied roster still holds its drawn pair `(42,45)` through `(16,42,45)`. The two births provide alternative sufficient exclusions in the fixed roster. The registered test required birth 18 to be individually necessary and its comparisons to be lawfully funded. This retrospective case preserves the zero primary count. [Payment ledger and full prefix certificate](replay.json)

From the repository root, use `.venv/bin/python -B` on [source_choice.py](source_choice.py), then [replay.py](replay.py). The second command verifies the fixed choice's SHA-256 before evaluating the target. [Independent intact operand script](ports.py)
