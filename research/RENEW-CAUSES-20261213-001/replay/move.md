# Preparing before the same fixed loss

Move `G=(45,69)` after the two adjacent crosses `(41,53)` and
`(59,65)`. The same physical rows keep their original output names.
The complete projected relations agree on the same 64 names after
birth 14 and on the same 68 names after birth 15. Both comparisons
use the literal labels.

| Order at births 12–14 | Birth of `G` | Actual loss on `(37,70)` | Survivor meetings lost at `G` |
| --- | ---: | --- | ---: |
| `G`, first cross, second cross | 12 | offered → refused | 52 |
| First cross, second cross, `G` | 14 | offered → refused | 68 |

In both orders `e=(66,81)` at birth 15 loses exactly the same 72
survivor meetings. Withholding only `G` restores the same 60 pairs
before and after the retained `e`, including `(46,68)`. Each of the
remaining 12 pairs uses a name from the absent `G` receipt. The
checker compares all these pairs and the full before and
after relations in both orders. [Original preparation](check.md)

On the postponed order, neither adjacent cross loses an old meeting.
Withholding either cross alone keeps `(37,70)` offered immediately
before `G` and refused immediately after it. These omitted preparations
restore zero of the 68 losses at `G`. The test isolates the change in
when the preparation occurs. Each retained payment passes K1–K3.

## Reproduce

The timed pilot through the first moved cross took 0.20 seconds at
44,596 KiB peak resident memory. The full comparison took 0.58 seconds
at 46,144 KiB under a 512 MiB cap. The checker prints the exact named
lost and restored pairs. [Checker](move.py)

```sh
part=research/RENEW-CAUSES-20261213-001/replay
timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/move.py" --pilot
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/move.py"
```
