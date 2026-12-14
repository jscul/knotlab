# Two fresh copies of the same 14-name loss

The canonical 14-name loss at birth 35 gives two new losses of the exact
same type on one prescribed tape. The earlier birth pays for a high, and
that high pays for each copy. Both parts left by each copy are untouched
through the final cut. [Checker](fork.py) · [Named results](fork.json)

## Same acting relation and proposed pair

Start with the [actual history through birth 35](check.md). Redeem
`(151,152)` into `Q=219…224`. Use one nine-payment high inside `Q`. Double
its three consecutive pairs for `B,D,C`, then pay `B1,B2` for `I`,
`B3,B4` for `S`, `I1,I2` for `T`, `B5,I3` for `W`, and `T1,W1` for `J`.
The high is `(S1,I4)=(249,246)` at birth 45. This separates the two
untouched mixed-even sixes `D=231…236` and `C=237…242`.

In each daughter double its first two and next two names, then cross the
first name of each new six. The old two names and the two intact receipts
are the next 14-name acting part. For the type comparison map the old
two, first six and second six to their corresponding slots at birth 35.
The map takes the actual pair of birth 35 to the proposed pair in each
copy. The checker compares the whole missing relation on all 16,384
words under this map. In each case it is the same 5,640-word relation
in the entire acting part, which factors from the exterior.

| Actual loss | Old two in the acting part | Pair paid | Named watch | Survivor meetings lost |
| --- | --- | --- | --- | ---: |
| Original birth 35 | `(151,152)` | `(201,207)` | `(151,202)` | 20 |
| Copy from `D` | `(235,236)` | `(279,285)` | `(235,280)` | 20 |
| Copy from `C` | `(241,242)` | `(297,303)` | `(241,298)` | 20 |

Each copy leaves its two old names as an opposite pair, and its two
shortened fives and new receipt as a separate sixteen with 27,900 missing
words. The replay checks the precise factors immediately after the
payment. It then checks that no subsequent paid input uses any of the
18 names of the two parts, and confirms the same factors at the common
final cut.

## Which comparisons are restored

Each named watch is offered immediately before its actual payment and
refused afterwards. Withhold birth 35 and the named watch `(235,241)` at
the high is offered at both cuts. Withhold the high and all 20 meetings
lost at each copy are offered at both cuts. Thus `35 → 45` and both links
from 45 to its copies hold on the same tape. All payments in the other
daughter remain on each replay with their original input and receipt
names.

The birth-35 omission also restores all 20 at each copy while leaving
the high paid. Omitting any one of the earlier highs 16, 25 or 32
likewise restores the named loss at 45 and all 20 at either copy. Omitting
the first paid copy restores zero of the other copy's 20 losses, and
the other copy still loses its named watch. All these single omissions
are defined through the final cut. The source receipts are untouched
on the actual tape.

In separate controls at the common final cut, omit just 35 or just 45.
Both copy watches are individually offered. Paying either one leaves the
other refused in both orders, with both names still available. This
control measures joint payment of the two restored watches in an
omission. The two actual copies have already been paid together on the
actual tape.

## Order and reproducibility

The two serial orders pay their first copy at 48 and the other at 51.
Preparing both daughters before either cross gives two more orders,
with copies at 50 and 51. All four use the same producing rows and output
names, agree on the entire final allowed relation, and leave both parts
of each copy untouched at the common cut. The exact before and after
trial answers are the same in the four orders.

The checker uses the whole physical factor at every test. It checks
product equality whenever it splits a factor and K1–K3 at each retained
actual birth. An independent raw-roster SAT check verifies every paid input
on the actual and single-omission tapes and every named before/after
test. The pilot through the first copy took 4.76 seconds at 59,684 KiB
peak resident memory. The full four orders took 79.01 seconds at 64,752
KiB. Both ran under a 512 MiB address-space cap. These are paid finite
copies under the prescribed orders.

```sh
set -o pipefail
part=research/CARRY-CAUSES-20261213-001/replay
timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/fork.py" --pilot >/dev/null
timeout 100s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/fork.py" | cmp - "$part/fork.json"
```
