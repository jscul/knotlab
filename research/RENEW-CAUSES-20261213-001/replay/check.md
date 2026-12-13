# What the two unused receipts can still change

Immediately before `e`, withholding the single earlier loss `G`
restores some lost meeting for 318 possible next payments. Immediately
after `e`, that count falls to 99. Withholding `e` restores no meeting
lost at the next payment. Its receipt is still wholly available and
admits all 36 meetings with the receipt of `G`. Two additional payments
make `e` necessary for a later loss. [Named evidence](results.json)

## Complete next-payment census

The two cuts are just before and after birth 15 on the named history
from the eight-name seed. Birth 12, `G=(45,69)`, loses `(37,70)`.
Birth 15, `e=(66,81)`, loses `(46,68)` and 71 other survivor meetings.
Withholding `G` while paying `e` restores 60 of those 72 meetings.
[Predecessor](../../REMEMBER-CAUSES-20261213-001/replay/two_live.md)

| Cut | All offers | Offers in the active part | Actual losses, by paid pair | Restores a loss under omission of `G`, by paid pair | Restores a loss under omission of `e`, by paid pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before `e` | 1,012 | 780 | 447 | 318 | `e` has yet to be paid |
| After `e` | 1,094 | 861 | 381 | 99 | 0 |

Before `e`, the 318 payments account for 22,104 restored combinations of
payment and watched meeting. They are precisely the crosses from one of
the four triples to another group in the active part with the `G` receipt
left untouched. Counting crosses between two triples once gives
`4 × 3 × (5+5+6+6) + 6 × 9 = 318`. After `e`, all 99 use a name from just
the first triple, `42–44`, with any of the other 33 names outside `G` in
the active part. The 99 payments restore 6,264 watched meetings with
multiplicity. Eighty-one keep both receipts untouched. The other 18 use
`E=93–98` and end the literal comparison to `e`.

After `e`, the intersection of the restoration counts is zero, whether
the same watched pair is required in the two comparisons or two
different watched pairs suffice. Of the other payments that lose a
meeting, 192 restore none with a defined comparison to each cause and
90 have at least one undefined comparison. The outside parts contribute
232 and 233 legal payments, respectively. They account for 57 loss
payments at each cut and zero restorations in these comparisons. The
`G` receipt is paid into on 219 offers before `e` and 231 offers after
`e`. After `e`, 231 offers pay into the `e` receipt. There are 36 offers
using one name from each receipt, and none of these loses a survivor
meeting.

For eligible name count `N` and legal partner counts `d(a),d(b)`, the
uniform-first weighting gives the unordered pair `{a,b}` probability
`(1/d(a)+1/d(b))/N`. The uniform-pair weighting gives each pair the
reciprocal of the global menu size. Inside the complete active part,
conditional on its service, both give equal weight to each pair.

| Event | Uniform first, global | Uniform pair, global | Conditional on service of the active part, either weighting |
| --- | ---: | ---: | ---: |
| `G` can matter at the next payment before `e` | 53/208 | 159/506 | 53/130 |
| `G` can matter at the next payment after `e` | 99/1394 | 99/1094 | 33/287 |
| `G` can matter after `e` and both receipts stay untouched | 81/1394 | 81/1094 | 27/287 |
| `e` can matter at the next payment after `e` | 0 | 0 | 0 |

Conditional on active-part service and keeping the relevant protected
receipts untouched, the rates for `G` are `106/187` before `e` with one
receipt to keep and `27/145` afterwards with two to keep. The exact
counts and both weightings for touches, comparisons with absent inputs,
and outside service are in the named evidence.

## Actual further use

Pay `(82,87)` and `(83,88)` after `e`, shortening the survivors of `Z1`
twice. Now pay `f=(46,84)`. It removes `(47,85)`. With only `e`
withheld, that same pair can meet immediately before and after `f`.
With only `G` withheld, `f` still removes it. Omitting the second
shortening also preserves `(47,85)`. The shortening itself removes
zero survivor meetings.
Replacing both shortenings by the legal double `(82,83)` leaves
`(47,85)` offered after `f` as well.

On the same actual tape, pay `(47,99)` then `h=(48,117)`. It removes
`(49,100)`. Withholding only `f` preserves that pair throughout `h`.
Withholding only `e` leaves this second loss intact. Withholding only
`G` also restores `(49,100)`. Thus this continuation has a verified
shortcut from `G` to `h`. The [separate replay](renew.md) rebuilds the
full preparation and checks every earlier omission on its two new losses.

## Method and reproduction

For each cut the checker reads the complete current menu through the
missing-state diagram. It pays each representative by conjoining the
eight-name knot and forgetting the two paid names. The reverse
calculation checks the whole resulting relation. Every paid birth
passes K1–K3. It then reads every survivor offer and compares with the
same proposed physical birth on each omitted tape. A restoration
requires the watched meeting on both sides of the proposed birth in
the omission. Missing inputs and unavailable watched names are recorded
separately.

Each available name occurs only in its producing physical knot. The
checker verifies this in the actual and omitted tapes. All permutations
of the available names within such a group preserve the three rosters,
with a wholly omitted receipt absent from its comparison tape. This
reduces the two complete menus to 60 and 61 paid representatives.
Their data determines every named lost and restored pair by permutation.
The checker also pays 5 and 9 distinct nonrepresentatives directly and
compares every loss and restoration with the permutation result. The
seed passes the literal knotlab test on its 130 allowed words.

The pilot scored four payments in 0.54 s at 46,864 KiB peak resident
memory. The full two-cut check took about 3 seconds under a 512 MiB
address-space cap. The counts cover the two complete menus and the named
extension only. No waiting policy or indefinitely growing history was
scored. [Checker](check.py)

```sh
set -o pipefail
part=research/RENEW-CAUSES-20261213-001/replay
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```
