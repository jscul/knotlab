# Reading earlier omissions at successive highs

From the eight-name seed pay `(1,2)`, `(3,9)`, `(4,10)`, `(5,11)`,
and `(6,7)`. This gives the separate mixed-even `Q=33–38`. Start
the [sixteen-birth construction](../merge/proof.md#seven-private-payments-whose-difference-disappears)
directly on `Q` and always continue in `D`. Each history completes two
sixteen-birth cells and stops at the third high, before its private
payments. The checker conjoins and projects the physical knot at every
retained birth, verifies K1–K3, and compares with the backward
completion.

The three actual highs at slots 14, 30, and 46 respectively lose
`(51,45)`, `(147,141)`, and `(243,237)` on all four tapes. At every
actual high each outgoing six becomes a separate mixed-even factor.
The complete actual relations match on the identical names at cuts
13, 14, 21, 29, 30, 37, 45, and 46. The two alternative readings after
three private payments have the same available names and different
relations, and the next four payments make those relations agree.

| Choices in the first two cells | Slot 30, omit 14 | Slot 46, omit 14 | Slot 46, omit 30 |
| --- | --- | --- | --- |
| `00` | refused | refused | refused |
| `01` | refused | refused | restored |
| `10` | restored | restored | refused |
| `11` | restored | restored | restored |

Every entry has an offered meeting immediately before the tested high
and a legal retained birth there. The earlier birth is the only erased
row. Its receipt stays untouched on every actual tape through slot 46,
and the same trial on the receipt's first two names is unavailable
when the birth is omitted. Every positive entry leaves outgoing parity
pairs `00,01,10` after the high. The actual and negative entries leave
only `00`. [Physical rows and verdicts](rolling.json)

## Fixed exterior check

Separately for slots 30 and 46, fix every name outside the pair on the
actual post-high tape to one common word. The actual relation has a
missing word with pair `00` at that setting. Every comparison's
precondition, and every positive comparison after the high, has two
missing words with pair `01` and `10` at the same values of the common
names. Names that exist only in one tape can be fitted to it. Such
names keep their chosen assignments across the two words witnessing
one flip. The exact intersections cover 10 flip contexts at slot 30
and 16 at slot 46. Both fixed words and their name orders are saved in
the results.

## Reproduce

Run from the repository root. The pilot through the second high took
1.11 seconds at 51,468 KiB peak resident memory. The full run through
the third high took 5.33 seconds at 63,984 KiB. Both use the same
512 MiB cap. [Checker](rolling.py)

```sh
set -o pipefail
part=research/REMEMBER-CAUSES-20261213-001/replay
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/rolling.py" --pilot >/dev/null
timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/rolling.py" | cmp - "$part/rolling.json"
```
