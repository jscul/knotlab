# Two added knots kept the recorded payment available

In this retrospective check, birth 24 remained payable after removing starting knot `(0,11,22)`. The comparison then reached birth 62 with the original payer at every accepted birth. All 136 supporting original inputs survived with the other value of distinction 35. The history was chosen after its outcome was known. The registered eight-history result stands at five paid readings and zero paid readings preserving every supporting input. [Original result](../../../artifacts/PROSPECTIVE-LOWER-REUSE-20261205-001/PROSPECTIVE-LOWER-REUSE-20261205-001-E001_fresh_growth/result.json)

At birth 1, removing the starting knot left exactly one of its three pairs absent, `(11,22)`. The first eligible source added `(1,11,30)` on `(1,11)`, then `(11,22,30)` on `(11,30)`. Both additions passed the complete growth gate in all three comparisons. Setting the private distinction 30 opposite distinction 11 extends every complete state on the preceding real and private distinctions. At birth 24, the second addition was the sole donor for the drawn pair `(11,22)` in the comparison without the starting knot. [Sealed source and six gate certificates](source.json)

All 244 whole-stage checks passed across the 61 retained births in the physical history and the three paid comparisons. Birth 62, `(5,9,35)` in physical names, had one common payer, its recorded pair `(5,35)`. The table counts all words on `(0,8,9,35)`. The paid and physical tables agreed on every word. [Chronology, projection tables and complete states](replay.json)

| History | Before 62 | After 62 | After 62 with the old quartet reinstated |
|---|---:|---:|---:|
| Intact | 16 | 14 | 14 |
| Omit birth 1, `(8,10,18)` | 16 | 16 | 14 |
| Omit starting knot `(0,11,22)` | 16 | 16 | 14 |

The intact history lost only `0100` and `1011`. In each omission, reinstating the quartet on `(0,8,9,21)` excluded both words again. All four previously recorded restoration states extended with every real value fixed. Each of the 68 original inputs supporting `0100` still admitted `0101` after birth 62. The complementary 68 supporting `1011` admitted `1010`. The two added knots explain how payment could change here while all old states continued to extend. [Endpoint witnesses and complete input counts](replay.json)

Run from the repository root with the repository's Python environment. The source and endpoint commands verify byte equality if their results already exist. The source seal precedes the first replay of the suffix with this construction. [Sealed sensitivity plan](../payment_sensitivity_plan.md)

```sh
dir=research/PROSPECTIVE-LOWER-REUSE-20261205-001/payment_sensitivity
.venv/bin/python -B "$dir/check.py" calibrate
.venv/bin/python -B "$dir/check.py" select --plan-seal ad8c2cde48c90b507a523b94063f1ecbbe560887
.venv/bin/python -B "$dir/check.py" replay --plan-seal ad8c2cde48c90b507a523b94063f1ecbbe560887 --source-seal a589e303cb16681f7fd63454c840baf67e0a4073
```
