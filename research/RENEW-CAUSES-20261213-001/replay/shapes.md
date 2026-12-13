# Which marks leave the receipt's part after another payment

The exact census confirms the first- and second-payment formulas for
the actual marked predicate `F` starting from a mixed five. At these
cuts, every marked name can flip individually and every pair of marks
can flip together. The census then classifies every next marked payment
at the resulting 3-, 8- and 13-mark cuts, and at the 8-mark cut reached
by doubling a mixed four. [Marked update](../paired/successor.md)

Write `T` for surviving original marks, `U` for the first fresh six of
marks and `K` for the second. Count a single with one fixed eligible
unmarked partner. For each payment, `t` counts the resulting marks
with no single flip in `F′`. Such a mark cannot meet the untouched
receipt `W`. A cell `t:n` counts `n` physical choices yielding `t`.

| Marks and history before payment | Singles by `t` | Doubles by `t` |
| --- | --- | --- |
| Mixed three, including after two singles on five | 2:3 | 6:3 |
| Mixed four before any payment | 0:4 | 0:6 |
| Mixed five before any payment | 0:5 | 0:10 |
| 8, sizes `T2,U6` | 2:6, 6:2 | 0:16, 12:12 |
| 8, sizes `T3,U5` | 0:5, 2:3 | 0:10, 2:15, 6:3 |
| 13, sizes `T1,U6,K6` after taking two `T` marks at the second double | 0:1, 6:12 | 0:30, 6:12, 16:36 |
| 13, sizes `T2,U5,K6` after taking `T,U` at the second double | 2:11, 12:2 | 0:55, 6:1, 16:22 |
| 13, sizes `T3,U4,K6` after taking two `U` marks at the second double | 0:13 | 0:78 |

At `T1,U6,K6`, doubling within either six gives `t=0`, crossing
`T` with either six gives `t=6`, and crossing the two sixes gives
`t=16`. At `T2,U5,K6`, the third double takes both `T` names for
`t=6`, takes `T` and either later group for `t=16`, or takes no `T`
for `t=0`. In the `T3,U4,K6` case every third double and every single
leaves all marks in `W`'s part. The data includes each class, its exact
multiplicity and the marked names that cease to flip. [Counts](shapes.json)

For example, at `T1,U6,K6`, the two orientations of a cross from `U`
to `K` must avoid odd parity on both old sixes. The two orientations
toggle both parities, so their sum must be odd. The two paid bits have
sum one plus the new six's parity, which makes the sum of the two
remainders and the fresh six even. All 16 of those marks lose their
single flips and the one `T` mark retains its flip. At `T2,U5,K6`, the
condition on the two `T` bits mixes them with the combined parity of
`U,K`. Spending one `T` and one letter from `U` or `K` toggles both the
spent `T` letter and that combined parity. They must be opposite in
both orientations for the triple to mix with the same surviving `T`
letter. This again fixes the parity of the 16 marks outside `T`.

## Exact finite check

Represent the actual predicate as a bit set indexed by Boolean words.
For a single, retain a remainder only when both completions of its
paid mark are present. For a double, tabulate the remainders with both
equal completions and those with both opposite completions. A mixed
fresh word uses the equal section at odd parity and the opposite
section at even parity. Test for a one- or two-letter flip by asking
whether any word and its literal bit flip are both present. These
operations never use the omitted predicate or a union of its sections.

Before taking one representative per group choice the checker verifies
invariance under every adjacent swap in that same group. Such swaps
generate all its name permutations. The multiplicity then follows
from the group sizes. Separately, seven named paths from the physical
15-birth fixture check the actual projected missing words at every
one of their three payments. In each case the marked names lacking a
single flip are precisely those that cannot meet `W`'s first name,
`93`. The physical payments pass K1–K3. [Checker](shapes.py)

The pilot scored the `T3,U4,K6` cut in 0.03 seconds at 15,560 KiB
peak resident memory. The full check including the physical controls
took 0.46 seconds at 47,412 KiB under the 512 MiB cap. The reported
classification is finite and concerns the specified initial predicates.

```sh
set -o pipefail
part=research/RENEW-CAUSES-20261213-001/replay
timeout 30s prlimit --as=536870912 -- .venv/bin/python -B \
  "$part/shapes.py" --pilot >/dev/null
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/shapes.py" | cmp - "$part/shapes.json"
```
