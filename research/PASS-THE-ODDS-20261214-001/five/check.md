# The later loss needs the second separation on this fixed tape

All 1,540 first pairs from the prepared 56-name part were checked. Six give a genuinely new loss of the fixed meeting `(6,19)` on the last payment. In every one, the second payment separates old survivors. All six pass the older comparisons and the changed-second replay. No first pair preserves the named final loss while avoiding the second separation, even when the weak test drops the reserve comparison and the whole-part entry requirement. This is an exact finite necessity result for these five intervening payments and this watch. [Frozen test](../instrument.md#s-the-nine-names-in-the-five-payment-test) · [Every first pair and replay](results.json)

## The actual and changed routes

The twelve opening payments grow the `00` preparation from the seed. The actual first payment `(35,36)` leaves all 60 available names together. The second `(18,81)` removes 112 old meetings by separating the pair `(37,38)`. Its older comparison `(18,27)` loses none. The actual route pays all five intervening pairs in order. The watch remains offered until `(75,87)` pays and removes 144 old meetings, including `(6,19)`. The same-prefix reserve comparison `(27,75)` removes none. In the replay paying `(18,27)` instead at draw two, all five intervening payments and `(75,87)` remain legal. The watch is offered before and after that last payment.

Both prices below start at the prepared entrance. Each factor is $2/[N(s-1)]$ in the state where that pair pays, with all competing parts counted in $N$. Rival queries contribute no factors to the actual route. [Full draw ledgers](results.json)

| Draw | Actual pair | Actual weight | With draw two changed |
| --- | --- | ---: | ---: |
| 1 | `(35,36)` | 1/1540 | 1/1540 |
| 2 | `(18,81)` or `(18,27)` | 1/1770 | 1/1770 |
| 3 | `(41,51)` | 1/1952 | 1/2016 |
| 4 | `(42,52)` | 1/2210 | 1/2278 |
| 5 | `(46,53)` | 1/2412 | 1/2484 |
| 6 | `(47,54)` | 1/2698 | 1/2774 |
| 7 | `(48,82)` | 1/2920 | 1/3000 |
| 8 | `(75,87)` | 1/3150 | 1/3150 |

The full actual tape has probability $1/703847752628907414528000000$. The changed tape has probability $1/815132279100010798080000000$. The five other successful first pairs are exactly the other doubles in `(35,36,37,38)`. Each has the same two prices under the same later names, by exchanging members of that original group. Each splits 112 meetings at draw two. [Named tape prices](results.json)

## What happens after changing the first payment

Of the 1,539 alternatives, 945 leave one part and the reserve intact at entry. Of those, 318 make the specified second payment without any separation. This is their complete outcome table.

| Outcome among the 318 | Alternative first pairs |
| --- | ---: |
| Later payment has a missing input | 123 |
| Later payment is refused on two present inputs | 54 |
| All payments legal and the fixed watch is newly lost at draw seven | 141 |
| All payments legal and the fixed watch is newly lost at draw eight | 0 |
| All payments legal and the fixed watch stays offered at draw eight | 0 |

The full output records missing inputs at their first attempted use, first payments spending the reserve or a watch member, losses before the last draw, and all changed-second replays separately. Across all first alternatives, no actual tape pays the last with the watch offered before and afterward. For example, changing the first payment to `(20,35)` makes `(75,87)` refused on the actual route. Replacing draw two as well keeps the watch, but that does not give a first-only restoration. Its paid replacement tape costs $1/5529100080029024378880000$. Using `(70,71)` first pays the full actual tape with the second separation avoided, and draw seven already loses the watch. Its paid tape costs $1/815132279100010798080000000$. Neither outcome counts as a shortcut. [Disjoint failure counts and per-tape prices](results.json)

## Why the observed alternatives fail

The five intervening payments spend respectively two, three and four of the original names in `(41,42,43,44)`, `(46,47,48,49,50)` and `(51,52,53,54,55,56)`. Each group ends with just two original names. If the first alternative crosses `35` to `43`, `49` or `55`, it shortens one of these ordinary mixed groups in advance. On the later succession of crosses that group reaches an opposite pair one draw earlier. Its remaining scheduled outside input then cannot meet its partner. In the three named comparisons the first refused payment is respectively draw four, seven or six. Neither input of the refused payment is missing. [Earlier untouched-group argument](../../TOUCH-THE-CHANGE-20261214-001/mechanism/proof.md) · [Paid prefixes](results.json)

All 141 complete alternatives with no second separation begin wholly inside the other contribution's ordinary groups. The census gives 121 crosses between its groups and 20 doubles in its five and six, excluding the fixed last payer `75`. After such a first draw, `W` is outside the source contribution. The second payment crosses `W` with `18`. If the two remaining original source letters `19,20` are equal, only one completion of `18` gives a constant original triple. The source condition therefore requires one parity on its retained local names, independently of `Y`. The first four intervening payments spend two names within this contribution. Their two backward completions keep its old local parity fixed. Draw seven spends `48` inside with `82` outside. Its two backward completions flip that parity, so the remaining original pair must be opposite and separates then. In the actual opening `W` and `Y` belong to the source contribution. Draw seven still spends two source names. The final `87` with `75` is the cross that forces the watched source pair opposite. [Guard condition](../../CHANGING-ODDS-20261214-001/series/proof.md) · [Two-completion law](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

This comparison fixes each later physical input and fresh correspondence, including the intervening order. It gives no estimate of how often unrestricted growth reaches any similarly necessary separation, and no claim for a different tape.

## Reproduction

```bash
ulimit -v 524288
export LAW_LIMIT=22
timeout 60s .venv/bin/python -B research/PASS-THE-ODDS-20261214-001/five/replay.py --output research/PASS-THE-ODDS-20261214-001/five/results.json
```

The timed pilots inspected three and eleven alternatives in 0.08 and 0.14 seconds. The full traversal took 6.09 seconds and 49,944 KiB peak resident memory. The saved evidence is ordinary compact JSON with all per-draw records, at 4,819,833 bytes. Its decoded data are identical to the original full result, and a fresh run reproduced it byte for byte. [Checker](replay.py) · [Saved evidence](results.json)
