# Expanding both sides of a daughter before the high

Pay `(1,2)`, `(3,9)`, `(4,10)`, `(5,11)`, and `(6,7)` from the
eight-name seed to obtain the separate mixed-even `Q=33–38`. Start
the [nine-payment cell](../exchange/proof.md#the-present-table-and-a-genuine-loss)
on `Q`, and pause just before its high. In the daughter `R`, double
its first and second pairs. On each resulting six make three
successive doubles, always taking the first two names of the newest
six. The two series leave the three fours `R1,R2,R3` and `T1,T2,T3`,
their terminal sixes `A3,B3`, and the original last pair `P` of `R`.
Now pay the high `e`, then cross the first names of `R3` and `T3`
at `G`.

| Birth | Slot | Actual inputs | Watched meeting |
| --- | ---: | --- | --- |
| `e1` | 22 | `(63,60)` | `(45,111)` |
| `G1` | 23 | `(107,125)` | `(55,111)` |
| `e2` | 42 | `(183,180)` | `(165,231)` |
| `G2` | 43 | `(227,245)` | `(175,231)` |

Each watched meeting is offered immediately before its actual birth
and refused after it. The entries below give the post-birth answers
with one designated birth omitted. Every retained prefix is legal and
every immediate precondition stays positive.

| Omitted birth | After `e1` | After `G1` | After `e2` | After `G2` |
| --- | --- | --- | --- | --- |
| `e1` | skipped | restored | refused | refused |
| `G1` | refused | skipped | restored | restored |
| `e2` | refused | refused | skipped | restored |
| `G2` | refused | refused | refused | skipped |

All three adjacent links pass. Among the four designated births, the
additional direct restoration is `G1 → G2`. Each omission erases just
its one physical row and keeps every other row on the same names.
The omitted receipts stay unused through the final test. [Exact named results](both.json)

The return makes the next source by crossing `(101,89)`, then doubling
`(102,103)`. Its six `153–158` is an independent mixed-even factor on
the actual tape and with `e1` omitted. Omitting `G1` instead admits
all 62 mixed words of the same six at supporting exteriors. Omitting
this six's producer stops the replay at slot 26 because inputs
`153,154` are unavailable.

After each actual `e`, the left six and the 38-name expanded right
daughter are separate factors. After each actual `G`, `P` is a
separate opposite pair and the remaining 40 names form a factor. Its
exact table has 222,249,775,104 missing words and all 780 internal
offers. The retained older fours and both tips are mixed. Each
shortened last four is mixed or its tip even, and the full forty has
even total parity. At `G1` the fresh `141` can meet `111`, while the
old `55` cannot meet `141`. A trial on an omitted receipt's first two
names is unavailable although the pair is offered on the actual tape.

## Reproduce

The pilot through the first new `Q` took 1.09 seconds at 53,128 KiB
peak resident memory. The two-cell replay took 4.56 seconds at 77,176
KiB under the 1 GiB cap. Each retained birth is tested by conjoining
the physical rule and forgetting both inputs, with K1–K3 and a
separate backward calculation. [Checker](both.py)

```sh
set -o pipefail
part=research/REMEMBER-CAUSES-20261213-001/replay
timeout 60s prlimit --as=1073741824 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/both.py" --pilot >/dev/null
timeout 90s prlimit --as=1073741824 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/both.py" | cmp - "$part/both.json"
```
