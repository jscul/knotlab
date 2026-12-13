# Two lengths distinguish equal-width senders

From the eight-name seed, open the independent mixed-even six at `39–44`. Double its slots 3,4 and 5,6 and grow the two arms. The literal checker projects all missing words to that part, verifies its independence and connectivity, and counts the projected words. It does this before and after a full turn spending every name in the part. [Registered test](../lengths/question.md) · [Full counts](control.json)

| Arm lengths | Initial width | Initial missing count | Width after one turn | Missing count after one turn |
| --- | ---: | ---: | ---: | ---: |
| 0, 2 | 22 | 1,243,008 | 66 | 8,906,405,704,704,000,000 |
| 1, 1 | 22 | 1,230,336 | 66 | 8,860,804,130,304,000,000 |
| 1, 3 | 30 | 273,948,672 | 90 | 92,653,238,913,901,977,600,000,000 |
| 2, 2 | 30 | 273,745,920 | 90 | 92,564,096,956,264,857,600,000,000 |

The separate arithmetic checker enumerates the two old orientations of each partly forgotten pair. For each two-, four- or six-name group it records the effective old parity and whether every old orientation keeps that group mixed. Products of these local counts give the arm and root totals. All 2,304 comparisons of consecutive length divisions, for sums 2–48 and heights 0–3, gave a strict increase in count with the difference of the two lengths. Reversing the arms gave the same count. [Counting proof](../lengths/count.md) · [Checker](check.py)

For the prescribed code, the base width $48m+62$ is prime to three. The decoder obtains height from the power of three in the observed width and then searches the possible shorter lengths by missing count. It receives just the width and count. It recovered the correct occasion, side and height for all 512 records through occasion 64 and height three, given in shuffled order. The largest count in that test occupied 11,690 bits. [Decoder receipts](control.json)

## The disabled side and the report-sixteen comparison

In the small raw comparison with lengths $(1,3)$ on side zero and $(2,2)$ on side one, either raw payment is legal and their joint trial fails. Raw zero separates side one and raw one separates side zero, each with the recorded 30-name missing count. The active sender then makes both prescribed deliveries from its original slots 1 and 2. Its rival keeps the same complete separate relation. [Physical receipts](control.json) · [Transfer proof](../lengths/transfer.md)

At the sixteenth synchronized cleanup, the two earlier histories still have the same multiset of tag widths. The paired observations of width and missing count differ. They identify the raw ones at 10,11 and 12,13. The tag height here includes the first cleanup and each subsequent scheduled turn. The public recurrence on a common all-zero continuation gives `000001` versus `000000` on occasions 17–22. This arithmetic uses completed tags. The physical checks above cover the small isolated and raw preparations. [Suffix comparison](control.json) · [The fixed-depth collision](../cost/forget.md)

## Reproduction

```sh
set -eo pipefail
part=research/MOVE-CHOICES-20261212-001/lengths_check
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/control.json"
```

The pilot took 0.18 seconds at 44,420 KiB peak RSS. The full check took 1.72 seconds at 62,656 KiB under the same 512 MiB cap.
