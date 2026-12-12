# One exchange keeps both sets of meetings

Exchanging names `42` and `47` between the second and fourth writes passes the matched test. All 36 meetings at each measured cut are possible in both preparations. The exchange keeps each fresh name at its original birth and leaves the final four writes exactly as registered. The intervention search stopped after this first candidate. [Frozen comparison](../instrument.md)

## Physical replay

XY denotes the seven-knot start with two earlier crosses, and XX the start with two earlier doubles. Both starts use Q `39–44`. The baseline writes `(39,40)`, `(41,42)`, `(45,46)`, `(43,47)`. The successful exchange changes the second and fourth writes to `(41,47)` and `(42,43)`. All four records then write `(51,52)`, `(53,54)`, `(69,70)`, `(55,71)`.

At birth 4, the monitored groups are B `51–56` and C `57–62`. At birth 8, they are `75–80` and `81–86`. Neither group in either comparison supplies the tested birth. Each cell counts the meetings before and after that birth, with XY first in each pair.

| Record | Before birth 4 | After birth 4 | Before birth 8 | After birth 8 |
| --- | --- | --- | --- | --- |
| Baseline | 36, 36 | 0, 36 | 36, 36 | 0, 36 |
| Exchange names 42 and 47 | 36, 36 | 36, 36 | 36, 36 | 36, 36 |
| Exchange the second and third writes | 36, 36 | 0, 36 | 36, 36 | 36, 36 |
| Exchange the third and fourth writes | 0, 36 | 0, 36 | 36, 36 | 0, 36 |

All 64 written prefixes across the four records and two starts pass K1–K3. For each write the checker adjoins the eight-place knot, forgets the two inputs and checks the resulting relation. An independently ordered projection of the complete physical roster reproduces each prefix. Another 1,152 direct trial relations give the table above. For every trial, missing words lie in one parity class and the all-zero word is allowed, which verifies K2 and K3. K1 determines the meeting's availability. The checker also forms one representative trial from the raw roster at every listed cut in each preparation. In offering cases it checks a saved assignment against the raw knot clauses with SAT. This assignment witnesses two forbidden old completions at the same exterior and a forbidden word on the fresh six. [Executable replay](check.py) · [Receipts](results.json)

## What the exchange changes

The late pair still descends from B in all four records. The successful exchange adds A as an earlier supplier of B. At cut 4 in XY, the group whose missing words have only even parity moves from B to D `63–68`. The two other groups each have mixed missing words of both parities. Under the second/third-write control the even-only group moves to C, so the B–C loss still happens, but it leaves both parities on the B used by the tail. Under the third/fourth-write control B remains even-only. The B–C meeting is already absent before birth 4 and the late loss still occurs. In XX all three groups support both parities in every record at cut 4. These parity checks range over the full missing words with the physical exterior retained.

At cut 4, the successful exchange adds 60 and removes 60 XY offers, leaving 135 total internal offers. At cut 7 it raises the total from 273 to 393. At cut 8 it adds 316 and removes 60, raising the total from 255 to 511. The XX menus are identical across the records at cuts 4, 7 and 8. Keeping the measured meetings therefore changes other offers as well. The controls distinguish a measured loss on B and C from the restriction on B that the fixed tail receives.

## Reproduction

Run from the repository root. The pilot replayed the baseline through birth 4 in 0.75 s at 64,364 KiB peak RSS. The full deterministic replay took 8.51 s at 73,364 KiB peak RSS. Both used a 512 MiB address-space cap.

```bash
checker=research/LOSS-DEPENDENCE-20261212-001/replay/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```
