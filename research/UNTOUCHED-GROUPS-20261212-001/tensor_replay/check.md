# Exact projection counts for the untouched-six comparison

Use the common prefix `(39,40)`, `(41,42)`, `(45,46)` on the two seven-knot preparations. Watch the 36 pairs between `51–56` and `57–62`. Compare the trigger `(43,47)` with a last double `(43,44)` from the same prefix. The counts below are for any one monitored pair, at a fixed original exterior supporting the stated entrance parity. [Frozen comparison](../tensor_comparison.md)

Let $m$ count the old missing words. Let $a$ and $b$ be the drops from $m$ after projecting away the spent and watched pairs respectively. At fixed total parity a fibre has at most two words, so a drop counts two-completion fibres. The joint count counts complete four-row orbits under the two independent flips. Each complete orbit contributes two fibres to each individual drop. In every incomplete orbit, twice either individual drop plus the other is at most its row count. A complete orbit exceeds that row count by two. Summing gives the stated lower and upper bounds.

| Spent pair | Entrance | $m$ | $a$ | $b$ | Bounds | Exact joint count | Post-write watched fibres |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `(43,47)` | Even | 83,328 | 25,920 | 25,200 | 0–12,600 | 0 | 0 |
| `(43,47)` | Odd | 115,072 | 53,568 | 50,400 | 21,232–25,200 | 21,600 | 669,600 |
| `(43,44)` | Even | 83,328 | 41,664 | 25,200 | 12,600–12,600 | 12,600 | 378,000 |
| `(43,44)` | Odd | 115,072 | 57,536 | 50,400 | 25,200–25,200 | 25,200 | 781,200 |

The bounds certify survival at odd entrance after the trigger and at either entrance after the last double. They leave the even trigger undecided. All 36 meetings disappear after crosses and remain possible after doubles because only the latter preparation has an odd entrance.

For the even trigger and monitored pair `(51,57)`, a two-word modification preserves $m$ and both entire individual projected sets. Add the word whose ones are `48,52,58` and remove the word whose ones are `43,47,49,51,52,57,58`. The first change completes one four-row orbit. The second shrinks a three-row orbit to two rows that still supply both of its original projections. The literal checker confirms the original has zero complete orbits and the modified list has one. The modified list serves as a projection comparison outside the histories produced by these writes. [Exact counts and witnesses](results.json)

## Computation and replay

The compressed calculation keeps all four marked letters explicit and multiplies by the binomial counts for the weights of the remaining letters in each holding. If an old two-completion fibre has even parity on the spent pair, it gives 32 missing words on the fresh six. With odd spent parity it gives 30. The same weights turn complete old orbits into post-write watched fibres. The literal calculation constructs both whole physical projections, fixes every original exterior name for the selected even and odd settings, and separately checks the unconditioned totals. There are 21,449,520 supporting even exteriors after crosses. After doubles there are 24,909,120 supporting even and 12,052,800 supporting odd exteriors. In each case the counts agree on every monitored pair and on the actual successor.

The pilot took 0.39 seconds at 64,044 KiB peak RSS. The full check took 1.22 seconds at 191,748 KiB under the same 512 MiB address-space cap.

```sh
set -o pipefail
replay=research/UNTOUCHED-GROUPS-20261212-001/tensor_replay
/usr/bin/time -f '%e s %M KiB' timeout 30s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$replay/check.py" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$replay/check.py" | cmp - "$replay/results.json"
```
