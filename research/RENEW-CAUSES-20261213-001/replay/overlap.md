# Three earlier losses can restore the same later refusal

On one 35-birth history, each of `h1`, `h2` and `h3` separately restores
the same 20 meetings lost at the terminal cross. A single exterior
payment on the receipt of `h2` ends that literal comparison. The
actual terminal loss and the other two restorations still read the
same named meetings. [Exact receipts and verdicts](overlap.json)

The five opening payments release an independent mixed-even six
`Q=33–38`. Apply rows 1–9 of the high construction to `Q`, then to the
continuing daughter of the first round, then to the continuing daughter
of the second. No private cleanup is paid in these three rounds. At
each round's ninth payment, all 36 meetings between its `C` and `D`
names disappear. Both daughters are independently mixed even
afterwards. [Opening](../../REMEMBER-CAUSES-20261213-001/record/rolling.md) · [Nine-row construction](../../REMEMBER-CAUSES-20261213-001/merge/proof.md)

| Actual loss | Birth slot | Named meeting | Earlier single omissions restoring it |
| --- | ---: | --- | --- |
| `h1` | 14 | `(45,51)` | |
| `h2` | 23 | `(99,105)` | `h1` |
| `h3` | 32 | `(153,159)` | `h1`, `h2` |
| Terminal cross `(201,207)` | 35 | `(157,202)` | `h1`, `h2`, `h3` |

Each displayed meeting is offered immediately before its actual loss.
Each restoration keeps it offered both before and after the same
retained payment. At the terminal test, double `(153,154)` and
`(155,156)` from `D3`, then cross the new outputs on `(201,207)`. The
separate opposite pair `(157,158)` loses 20 meetings with the surviving
names of the two intermediate receipts. The actual projected missing
words of `D3` have weights 2 and 4 at its entrance. Each of the three
literal omissions admits all mixed weights there and restores all 20
meetings, including `(157,202)`. The fresh control `(202,213)` remains
offered, while `(157,213)` is refused.

## Expire one comparison with an actual payment

After `h3`, insert `(141,142)` in the separate 28-name private part
holding the receipt from `h2`. The same terminal rows then use the
original names and again lose all 20 meetings. Omitting `h1` or `h3`
alone retains the exterior payment and restores the same 20. Omitting
`h2` alone stops at the exterior payment on absent `141,142`. It is an
undefined comparison at the terminal cut. Neither of the other two
high receipts has been used.

## Reproduce

The checker calculates the missing relation by exact conjoin and
forget, checks it in the backward orientation, and uses direct named
trials for the watched pairs. Each retained payment passes K1–K3.
The same-named omitted tapes preserve every other physical row. The
two-round pilot took 0.39 seconds at 47,424 KiB peak resident memory.
The full check took 2.32 seconds at 59,484 KiB under a 512 MiB cap.
[Checker](overlap.py)

```sh
set -o pipefail
part=research/RENEW-CAUSES-20261213-001/replay
timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/overlap.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/overlap.py" | cmp - "$part/overlap.json"
```
