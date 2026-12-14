# An older loss and its successor continue in separate daughters

One reachable payment `f` both retains the comparison with an earlier
loss `h` in one daughter and supplies its own comparison in the other.
The two daughters each have a real later loss on a single legal tape.
Both orders of the daughter tests give the same full final relation on
the same physical names. [Checker](check.py) · [Named rows and results](results.json)

## Prepare the twelve first

Use the usual five opening payments from the eight-name seed and the
first eight rows of the nine-payment construction. The continuing six
from its second double is `D=45…50`. Before paying the ninth row, double
`(45,46)` to make `A`, then cross `(47,87)` to make `F=93…98`. Double
`(93,94)` and require odd entrance on that receipt by the four private
payments. This retains a mixed four `C=(95,96,97,98)` at `F`'s old parity.
The other groups are `R=(48,49,50)` and `A2…A6=(88,…,92)`.
[Nine-payment construction](../../RENEW-CAUSES-20261213-001/renewal/together.md) ·
[Private odd test](../../SMALL-RETURNS-20261213-001/review/returns.md)

At birth 21 pay `h=(63,60)`. It loses `(49,51)` and separates the entire
twelve of the triple, four and five. Its exact missing relation requires
all three groups mixed and their total parity even. At birth 22 cross
`f=(48,95)` and watch `(49,96)`. The actual payment loses 16 survivor
meetings, including that watch. Omitting just `h` keeps all 16 offered
before and after the same `f`.

Redeem the separate opposite pair `(49,50)` into `R′=141…146`. Double
`(96,97)` in the other daughter to make `C′=147…152`. The two payments
lose zero survivor meetings. The two sixes are separate mixed-even
factors on the actual tape. Their effective entrance parities on the
omission tapes are as follows, ordered `R′,C′`.

| Omitted birth | Supported parities |
| --- | --- |
| None | `00` |
| `h` | `00,10` |
| `f` | `00,01` |
| Both | `00,01,10,11` |

Each supported parity of either six has its entire mixed slice available
at a fixed exterior. With `h` omitted the opposite-pair predicate on the
remaining `R` names is relaxed by the odd old entrance. With `f` omitted,
restored `C1=95` can differ from `C4=98`. Both equal orientations of the
two paid `C` names then work, so the new `C′` supports odd parity.

## Use both comparisons

In each six double slots 1–2 and 3–4 and cross the first names of the two
receipts. Watch slot 5 of the tested six with slot 2 of its first double.
The earlier paid work in the other six remains in each replay. Both
watches are offered before their designated actual loss and refused after.

| Watch | Birth with `R′` first | Birth with `C′` first | Actual survivor losses | Restored by omitting `h` | Restored by omitting `f` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `(145,154)` in `R′` | 27 | 30 | 20 | 20 | 0 |
| `(151,172)` in `C′` | 30 | 27 | 20 | 0 | 20 |

The positive omission keeps the watch offered both before and after the
retained payment. The other single omission also stays legal and restores
zero of its survivor losses. Each positive watch stays offered through
the end of the respective omitted tape. With both `h,f` omitted, both
watches are individually offered at the end. The six receipt names of
each of `h,f` stay available through the end of both actual orders.

## Reproduce

The checker conjoins and forgets at every retained physical birth, tests
K1–K3, verifies the exact parity sections and counts restored survivor
meetings from the same named menus. The independent raw-roster SAT check
verifies every paid input and every named before/after comparison. The
pilot through `f` took 0.62 seconds at 52,792 KiB peak resident memory.
The full checks of the two orders took 4.69 seconds at 68,108 KiB under a
512 MiB address-space cap. These finite controls verify coexistence on a
supplied order.

```sh
set -o pipefail
part=research/CARRY-CAUSES-20261213-001/controlled
timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```
