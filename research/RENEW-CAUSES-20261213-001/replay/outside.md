# A loss can depend on an earlier payment wholly outside its marks

The physical tape gives `e → f → g`. After `f`, all eight payments
use only `C`, `W` or their descendants. The surviving old marks and
the six new names issued by `f` stay untouched. The last loss `g`
has a second actual cause at the payment pinning the original parity
of `C`. [Named evidence](outside.json)

## The physical losses

The five-payment opening from the eight-name seed releases an
independent mixed-even `Q=33–38`. A double and a cross give separate
mixing predicates on three, five and six names, with even total.
The first loss `e=(36,40)` splits off the opposite pair `(37,38)`
and leaves the mixed four `F=41–44` and sixes `W=51–56` and `C=45–50`
in the same part. Doubling `(41,42)` issues `U`. Paying
`f=(43,57)` issues `Y=63–68` and leaves the actual marked
condition `44 + p(U5) + p(Y) = 1` with `U5=58–62` and `Y`
both mixed. That part and `W+C` are separate. The latter consists
of two mixed sixes with odd total.

| Paid loss | Watch | Actual before → after | Omission restoring the watch | Restored survivor meetings |
| --- | --- | --- | --- | ---: |
| `e=(36,40)` at birth 8 | `(37,45)` | offered → refused | | |
| `f=(43,57)` at birth 10 | `(45,58)` | offered → refused | `e` | 36 of 72 |
| `g=(54,105)` at birth 18 | `(55,100)` | offered → refused | `f` | 20 of 20 |
| `g=(54,105)` at birth 18 | `(55,100)` | offered → refused | birth 15, pin `C` | 20 of 20 |

Under omission of `e` the `f` watch works with the restored name
`40` fixed to zero and the last old mark `44` fixed to one. The
checker holds these exterior values fixed for both words witnessing
the flip. Withholding only `f` permits both parities of `W+C`.

## The work outside the marks

Double the three disjoint pairs of `C`, then cross `(69,75)` and
`(70,81)`. The last payment fixes the original `C` parity at odd.
Although the original six names are then spent, each of the five
`C`-only births toggles the total parity of its descendants. Their
current even total therefore reads the original odd one. `W` is an
independent mixed-even six on the actual tape. Withholding `f` leaves
both parities of `W` possible after the same `C` work, including the
odd entrance that can restore the `g` watch.

Inside `W` pay `(51,52)`, `(53,99)` and `g=(54,105)`. The first two
payments lose zero survivor meetings. The third separates the pair
`(55,56)`. Withholding just `f` keeps `(55,100)` offered before and
after `g`. The postpayment flip can use an odd `W` entrance with the
same exterior in both witnesses. The fresh meeting `(100,111)` passes
after the actual `g`.

The `C` pin at birth 15 loses 120 survivor meetings, including
`(51,76)`. Withholding only that pin restores all 20 meetings lost at
`g`, so it too is an actual cause of `g`. Omitting `f` restores zero
of the meetings lost at the pin. Omitting `e` leaves the comparison
through `g` undefined because the first `W` double needs missing
`51,52`. The checker attempts every earlier single omission on the
named tape through each tested target. It also finds restorations from
some preparations that themselves lost zero meetings. Those remain
separate from the actual loss-to-loss links.

## Reproduce

All retained births pass K1–K3 using exact conjunction and forgetting
and the backward check of the resulting relation. The pilot through
`f` took 0.43 seconds at 45,196 KiB peak resident memory. The full tape
and omissions took 1.03 seconds at 48,644 KiB under a 512 MiB cap.
This is a finite witness for an effect outside the old marked names.
[Checker](outside.py)

```sh
set -o pipefail
part=research/RENEW-CAUSES-20261213-001/replay
timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/outside.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/outside.py" | cmp - "$part/outside.json"
```
