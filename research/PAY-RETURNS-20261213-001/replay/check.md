# Two paid returns after spending older receipts

One fixed actual loss `h` at birth 14 releases an independent mixed-even
six. Two continuations from that same start realize `h → f → g → k`.
The receipt of `h` is first used after `f` and before `g`. The receipt of
`f` is first used after `g` and before `k`. Every positive omission keeps
the actual payment that spent the older receipt. [Named evidence](results.json)

## The preparation and the losses

Pay the five-opening sequence `(1,2),(3,9),(4,10),(5,11),(6,7)` and
the nine high rows on the resulting six. The high `h=(60,63)` removes
`(45,51)`, releases the independent even six `45–50` and leaves its own
receipt `87–92` in a separate part. [Reachable opening](../../RENEW-CAUSES-20261213-001/renewal/move.md)

At each return, double two disjoint pairs of the released six to give
`A,B`, then cross the first name of the newest `A` with the first of
`B`. The longer preparation makes one more double on the tip of `A`
before that cross. Either cross loses the meeting of an old original
survivor and the surviving second slot of the tip. It leaves the
original pair opposite and separate. Redeeming that pair gives the
next independent even six. In the tested orders the first use of the
older receipt is a double in another part, paid just before this
redemption. [Two-double calculation](../../REBUILD-SPLITS-20261213-001/short/wide.md)

| Preparation | `f` slot and watch | First use of `h` receipt | `g` slot and watch | First use of `f` receipt | `k` slot and watch |
| --- | --- | ---: | --- | ---: | --- |
| Two original doubles | 17, `(49,94)` | 18 | 22, `(121,124)` | 23 | 27, `(151,154)` |
| One added tip double | 18, `(49,106)` | 19 | 24, `(127,142)` | 25 | 30, `(163,178)` |

In both continuations, omitting just `h`, `f` or `g` restores the
specified watch at the next loss, with a positive reading on both
sides of that retained payment. The corresponding omission restores
all 20 survivor losses per cross in the two-double continuation and
all 28 in the longer one. Each actual six has 30 missing words of even
parity. The same named six in the specified predecessor omission
admits all 62 mixed words, including the odd entrance. Every retained
payment passes K1–K3, including the fresh-name trials in the surviving
part. Attempts to omit `h` through `g` or `f` through `k` reach an
actual input missing at the recorded receipt use. [Exact checker](replay.py)

## Count each replacement payment once

The checker reads the complete menus and identifies every birth with
an actual survivor loss on these tapes. At each displayed target it
then tries each earlier losing birth as a separate omission and keeps
every present, offered-before and offered-after watched pair. The
control leaves out just the two exterior receipt uses and retains all
other payment names. Its three target loss sets are identical to those
with expiry. In this control `h` explains `f`, both `h` and `f` explain
`g`, and `h`, `f`, and `g` each explain `k` by individual omission.

| Comparison | Paid successor births, once each | Source and target explanations | Restored pairs counted with both source and target |
| --- | ---: | ---: | ---: |
| Two doubles, with expiry | 3 | 3 | 60 |
| Two doubles, expiry rows held out | 3 | 6 | 120 |
| Added tip double, with expiry | 3 | 3 | 84 |
| Added tip double, expiry rows held out | 3 | 6 | 168 |

The paid successor count is the one used by A587. A comparison whose
retained input is unavailable is recorded as undefined. The exact
records keep independent evidence for each earlier omission.

## Price the named path

Conditional on the state at `h`, the probability of the next 13 exact
global payments in the two-double tape is about `6.46 × 10⁻³³` under
uniform first name then partner and `4.78 × 10⁻³⁹` under uniform legal
pair. The next 16 exact global payments in the added-double tape have
probabilities about `4.81 × 10⁻⁴²` and `1.44 × 10⁻⁴⁸` respectively.
The data records the exact fractions and the factor for every draw,
including both exterior receipt uses and both redemptions. It also
records the per-payment factors conditional on service of its own
complete part. These are costs of the displayed named paths. The
probability of a return under all legal preparations remains open.

The pilot through the first return took 0.27 seconds at 47,216 KiB
peak resident memory. The complete check took 2.47 seconds at 53,432
KiB under a 512 MiB address-space cap. [Checker](replay.py)

```sh
set -o pipefail
part=research/PAY-RETURNS-20261213-001/replay
timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/replay.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/replay.py" | cmp - "$part/results.json"
```
