# Two earlier losses and a prepared split

From the advanced loss `h` at birth 22, pay `p=(123,118)` to release
the independent mixed-even six `A=129…134`. Here `h` denotes the loss
called `advanced loss` in the named rows. [Opening replay](bridge.md)

Number each group by its output slots. Use the four inputs below and
save `(B5,U1)` for `f`.

| Inputs | Output |
| --- | --- |
| `A1,A2` | `B` |
| `A3,B1` | `C` |
| `A4,B2` | `Q` |
| `B3,B4` | `U` |

Before `f`, double the three consecutive pairs of `C` to make `I,J,K`.
Pay `(I1,J1)` and `(I2,K1)`. The resulting missing relation admits only
odd effective entrance parity on `C`. One nine-payment construction
inside `Q` leaves the two output sixes of its second and third doubles
available. Repeating that construction in the second output of the
first construction gives three terminal sixes on one tape. The checker
reads the original `C,Q` parities through the actual descendants, accounting
for the one parity change at each internal payment.
[Nine-payment recipe](../../REMEMBER-CAUSES-20261213-001/merge/proof.md)

| Terminal sixes | Birth of `f=(151,165)` | Named watch | All survivor meetings lost | Meetings between terminal sixes lost |
| ---: | ---: | --- | ---: | ---: |
| 2 | 42 | `(207,213)` | 108 | 36 |
| 3 | 51 | `(213,261)` | 216 | 108 |

The actual `f` pins the effective entrance of `Q` even and leaves every
terminal six separate and mixed even, with 30 missing words apiece.
Withhold `h` alone, `p` alone or both at their original birth slots.
Each omission restores all the meetings lost between terminal sixes at
`f`, and odd `Q` is supported again. The two cuts defining restoration
still use the same names, physical inputs and later receipt. The retained
`p` without `h` still removes 216 survivor meetings, while leaving its
usual watch `(127,129)` offered. [Named results](outer.json)

## Later losses in the separate sixes

In each terminal six double slots 1 and 2 to make `B_leaf`. Cross slot 3
with `B_leaf1` to make `Z`. Pay `g` on slot 4 and `Z1`, watching slot 5
with `B_leaf2`. In the two-sixes tape the two losses use `(217,274)` and
`(211,292)` at births 47 and 50. In the three-sixes tape the losses use
`(217,328)`, `(271,346)` and `(265,364)` at births 56, 59 and 62.
Each `g` loses 20 survivor meetings. Omitting `f` alone restores all 20
at each `g`, with the other paid `g` operations retained.
The exact cofactor permits the watched flip after `g` precisely at odd
leaf entrance parity on the `f`-omitted tape. An alternate last cross
using `B_leaf3` in place of `Z1` also works at the tested watches and has
the same odd entrance requirement. All fresh controls are offered.

One control spends both `h,p` receipts on their first two slots just
after `f`. Both spends are legal and remove zero survivor meetings. On
omitting `h` or `p`, the matched comparison stops at that receipt’s spend
with the named inputs absent. The control with both spends held out shows
why this distinction matters. The `h` and `p` omissions then also restore
all 20 lost meetings at both `g` payments.

## One exterior payment with both receipts still available

Replace the two spends by `(116,124)`, the singleton `s` of the prepared
24 and slot 2 of the original `U` used by `p`. The payment is legal in
the 22-name part outside the terminal sixes. All twelve names of the two
earlier receipts remain available through the final cut. The checker
compares the full omission tapes with every other named row retained.
In either earlier single omission, this payment removes odd support for
`Q`. The exterior payment removes zero actual survivor meetings. Both
later `g` payments, now at births 46 and 49, still remove all 20 meetings
on either earlier single-omission tape. Both tapes are defined through
both `g` payments. The `f` omission restores all 20 at each, and omitting
the exterior payment alone restores zero. The joint omission of `h,p`
keeps odd `Q` supported and restores all 20 at both `g` payments.

## Reproduce

The checker uses the exact whole-stage relation and checks K1–K3 on all
retained rows. It tries each watched meeting by conjoining a fresh knot
and forgetting its inputs. It checks all survivor pairs at each measured
loss, the omission roster agreement, and the old parities through their
current descendants. The prescribed finite histories give no frequency
or unrestricted survival claim. [Checker](outer.py)

The two-leaf pilot through `f` took 1.95 seconds. A separate pilot through
the exterior payment took 1.41 seconds. The four full tapes took 21.02
seconds in one run with 142,140 KiB peak resident memory, below the
512 MiB address-space cap.

```sh
set -o pipefail
part=research/COMPETING-RETURNS-20261213-001/replay
timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/outer.py" --pilot >/dev/null
timeout 75s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/outer.py" | cmp - "$part/outer.json"
```
