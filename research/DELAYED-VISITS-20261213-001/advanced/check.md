# A first ten with two or three earlier losses

Two consecutive doubles can be paid before a high to postpone the next
whole ten on its continuing ancestry. In the two-high tape the first
whole ten follows both highs. In the three-high tape it follows all three.
One later payment loses 20 survivor meetings, and withholding any one
of the earlier highs restores all 20 at that same payment. The later
payment counts once. [Checker](check.py) · [Named rows and results](results.json)

## Physical order

The five opening inputs are `(1,2)`, `(3,9)`, `(4,10)`, `(5,11)`, and
`(6,7)`. They give `Q=33…38`. For each cell, use these inputs in order.
Slots within a six start at one.

| Inputs | Receipt |
| --- | --- |
| `Q1,Q2` | `B` |
| `Q3,Q4` | `D` |
| `Q5,Q6` | `C` |
| `B1,B2` | `I` |
| `B3,B4` | `S` |
| `I1,I2` | `T` |
| `B5,I3` | `W` |
| `T1,W1` | `J` |
| `S1,I4` | High receipt |

Use `D` as the next `Q`. Immediately before each nonfinal high, pay the
next cell’s first two doubles on this `D`. Keep their output names and
use them in the next cell. Watch `(C1,D5)` at each high. After the last
high the chosen `D` is a separate six. Double its first pair to make
`U`, then its second pair to make `V`, then pay `(U1,V1)` while watching
`(D5,U2)`.

## First visit and literal omissions

| Highs | Actual high births | Continuing part sizes just after the highs | First whole ten after each high | Later loss and watch |
| ---: | --- | --- | ---: | --- |
| 2 | 16, 23 | 14, 6 | 24 | Birth 26, `(97,148)` |
| 3 | 16, 25, 32 | 14, 14, 6 | 33 | Birth 35, `(151,202)` |

The checker reads each complete menu at every cut between the first high
and the later loss. It follows a surviving name on the chosen `D` ancestry
and checks that the old and new followed names share the same whole part
at each change of reference. Between successive highs that part never
has ten names in the advanced order. At birth 24 or 33 the announced ten
is separate with the exact missing relation of a mixed four and mixed six
at odd total parity. There are 432 missing words. Its next double makes
the 14-name part in which the later loss acts.

Every actual high loses its named watched meeting. The two-high tape loses
608 and 368 survivor meetings at its highs. The three-high tape loses
608, 608 and 368. In the two-high tape, omitting the first high restores
36 lost meetings at the second, including the named watch. In the
three-high tape the first omission restores 84 at the second high, and
each earlier single omission restores 36 at the third. At the common
later loss all 20 survivor meetings are offered before birth 26 or 35
and refused after it. On each earlier single omission they remain
offered at both cuts. Every high receipt is untouched through the final
cut, and all retained payments pass on their original inputs and output
names in their original order.

## Delaying the same two doubles

Move the two prepaid doubles in each cell to immediately after that
cell’s high. This preserves every payment and output name. The first
whole tens after the highs are now at births 15 and 24 in the two-high
tape, and at 15, 24 and 33 in the three-high tape. The two orders agree
on the complete actual allowed relation at all 25 or 32 cuts with the
same sets of paid rows. The final named meeting and all earlier single
restorations still agree. As a missing-input control, withhold the
prepaid `B2` double at birth 14 of the advanced order. At birth 18 the
fixed payment for `I2` needs `(87,88)`, and the comparison stops on those
two absent names.

## Reproduce

The checker conjoins each physical knot, forgets the paid inputs and
checks K1–K3. It verifies the named before/after trials and whole menus.
An independent raw-roster SAT checker verifies every actual and retained
payment and each named two-cut trial. The pilot through the first high
took 0.29 seconds at 48,112 KiB peak resident memory. The full run took
6.12 seconds at 69,796 KiB under a 512 MiB address-space cap. The checks
cover the two prescribed finite tapes and their reordering controls.
They give no probability of retaining an earlier cause under either
random drawing.

```sh
set -o pipefail
part=research/DELAYED-VISITS-20261213-001/advanced
timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 55s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```
