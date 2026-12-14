# A wide loss returns to the marked fourteen

Three histories from the eight-name seed give the successive direct losses `35 → g → 35′`. Here 35 is the original payment on `(201, 207)`. The return `35′` has the same entire fourteen-name missing relation and paid pair under one renaming. The acting part at `g` has 24, 36 or 66 names.

| Stock crosses | Extra crosses to reach a multiple of six | Acting width at `g` | `g` birth and watched pair | `35′` birth and watched pair |
| ---: | ---: | ---: | --- | --- |
| 0 | 0 | 24 | 38, `(205, 226)` | 44, `(253, 256)` |
| 3 | 0 | 36 | 41, `(205, 244)` | 47, `(271, 274)` |
| 10 | 1 | 66 | 49, `(205, 292)` | 55, `(319, 322)` |

Start by crossing `(202, 208)` and `(203, 209)` between the two fives after birth 35. Set aside the opposite pair `(151, 152)` and the six `213–218` issued at 35. For the three-cross stock history, use the first live name from each of the two latest stock groups. For the ten-cross history, first use four names of the initial stock six `219–224`, one at a time against the latest fresh stock group. This releases the opposite pair `(223, 224)`, which stays idle. Use the same two-latest rule for the remaining six stock crosses and the extra width adjustment.

At `g`, cross name 204 with the first slot of the latest stock six. The opposite pair `(205, 206)` separates. The first shortening of the surviving stock five uses the first surviving name of the preceding stock group. The second uses a fresh name issued by the first shortening. Double the first two names of the remaining triple. Its new six has exactly the 30 mixed even words as missing words, independently of the other parts. Two doubles within that six and a cross between their outputs give `35′`. Each return loses 20 surviving meetings. The [receipt](results.json) records every paid pair after 35, each new issued group and the complete fourteen-name correspondence.

The diagrams construct each successive part by conjoining and forgetting. A separate raw SAT replay checks every retained payment from the seed and each watch on either side of its loss. Both watches are legal before and refused after their payment in each actual history. With only 35 withheld, the `g` watch is legal on both sides and the `35′` watch still goes from legal to refused. With only `g` withheld, the `35′` watch is legal on both sides. Every retained payment in both omissions is legal with the same named inputs and outputs. The original opposite pair and both loss receipts stay intact on all three actual histories.

The receipt also includes the probability of each prescribed named draw conditional on the next service in the family of 35, under uniform eligible first name then uniform legal partner. A part of size `s` in a family of size `N` gives the selected pair probability `2/[N(s−1)]`. The three finite schedules check repeatable causal eligibility at the listed widths. A bound on the mean supply of returns requires averaging over competing draws.

## Reproduce

Run from the repository root with the same Python environment as the prior raw replays.

```bash
part=research/PAYING-TWENTY-TWO-20261214-001/reaches/stretch

/usr/bin/time -f '%e s, %M KiB' prlimit --as=1073741824 -- \
  env PYTHONPATH=tools timeout 80s .venv/bin/python -B "$part/check.py" --stock 0

set -o pipefail
/usr/bin/time -f '%e s, %M KiB' prlimit --as=1073741824 -- \
  env PYTHONPATH=tools timeout 120s .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```

The single-history pilot took 1.89 seconds and 51,980 KiB peak RSS. The three-history reproduction matched the receipt byte for byte in 5.81 seconds and 56,340 KiB.
