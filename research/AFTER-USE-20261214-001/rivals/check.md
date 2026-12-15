# The two supplier payments still matter after their receipts are spent

All twelve names issued at the first two returns can be spent before forming the third supplier. The actual third return still newly loses the meeting `(31,92)`. Replacing just the first earlier return by `(21,10)`, or just the second by `(39,21)`, preserves that same meeting through the third return. All specified inputs survive and every payment is legal on all three paths. Both comparisons use the same older spare in separate replays. [Frozen test](../plan/first.md) · [Literal results](results.json)

## Earlier and later watches

The earlier named watches are `(7,32)` at the first return and `(13,44)` at the second. Each is offered just before its test on the original and two named replacement paths. The first replacement keeps the first watch at its own test. The retained second return then loses both earlier watches. The second replacement still loses its own watch, although it saves the third watch. It therefore changes which later effect follows from the second payment even when that payment still removes 52 old meetings.

| Replay with all twelve names spent | Old meetings lost at first return | At second | At third | Price of the named tape from the seed |
| --- | ---: | ---: | ---: | ---: |
| Actual payments | 40 | 52 | 112 | 1/3550720540293246000819938210611200000000 |
| Replace the first use of `27` by `21` | 0 | 108 | 0 | 1/4099245644448892279567294182457344000000 |
| Replace the second use of `28` by `21` | 40 | 52 | 0 | 1/3550720540293246000819938210611200000000 |
| Replace the other payer at the first return, `(27,21)` | 40 | 0 | 116 | 1/5103400258235777570492117648670720000000 |
| Replace the other payer at the second return, `(21,28)` | 40 | 0 | 228 | 1/5103400258235777570492117648670720000000 |

In the last two rows the third watch is offered immediately before its loss. In particular `(21,28)` leaves every old meeting in place at the second return and still produces the final loss, keeping the same supplier name `28` in use. The pairs `(16,28)` and `(16,32)` give shared-payer and disjoint-pair examples with the same full tape price as `(21,28)`. Each price uses uniform eligible first name then uniform legal partner, with each specified pair weighted by $2/[N(s-1)]$ from its own part of size $s$ among all $N$ eligible names. The first primary replacement changes the subsequent supplier birth and second return prices by factors $25/27$ and $29/31$. Its total price is $725/837$ of the actual named price. [Per-payment ledgers and representative shortcut prices](results.json)

## Omissions and timing

Omitting the first return leaves `(33,34)` missing at the first attempted use of its receipt. Omitting the second leaves `(45,46)` missing at its first attempted use. Each absence is observed after replaying every preceding retained payment legally. With retirement left out, both omissions are legal through the last payment and restore `(31,92)`. A missing input after retirement is a different outcome from a retained watch after a legal last payment.

Moving all six retirement doubles to just after the third supplier's birth preserves the complete literal missing relation immediately before and after the third return. It gives the same tape prices and the same watch answers in all five named cases. The third supplier uses `(29,30)`, disjoint from the twelve retired names, and neither set of acts spends a receipt made by the other. In the no-spending control the same loss and restoration answers hold with the six doubles absent. For example, the actual unspent tape costs $1/737673461876736000000$ from the seed. Its final loss affects 64 old meetings at a smaller serving part. [Named timing and omission ledgers](results.json)

## Exhaustion of single-return alternatives

At the first return the acting part has 24 eligible names and 276 pairs. At the second it has 30 names and 435 pairs, with a separate pair still competing under the drawing. For each alternative pair in that acting part, keep the other return and every later input fixed, including the six doubles and the final watch. These figures exclude the original pair at the varied return.

| Varied return | Alternatives checked | Fresh final loss | Fresh final loss with no split at the varied return | Fresh final loss with its own earlier watch still offered |
| --- | ---: | ---: | ---: | ---: |
| First | 275 | 27 | 0 | 0 |
| Second | 434 | 31 | 22 | 22 |

Among the 27 first-return alternatives with a fresh final loss, 13 lose their own earlier watch and 14 spend one of its names. The latter do not supply a surviving watch. Among the 31 second-return alternatives with a fresh final loss, 22 keep their earlier watch and lose no old meeting, seven lose that watch, and two spend one of its names. The 22 cases include 11 shared-payer alternatives and 11 disjoint pairs. This excludes a first-return shortcut within this fixed test. It exhibits a second-return shortcut even though the named replacement which preserves that return's partner restores the final watch. [Full outcome counts and representative prices](results.json)

## Why retiring the receipts does not settle the watch

In the three primary paths each receipt is a mixed six at the common total. Replacing it by three disjoint doubles excludes exactly the pattern in which the three fresh parities are all odd. An even fresh parity guarantees opposite letters in one old pair. When all three are odd, the original receipt can be constant in one completion. Both combined parities of the three new groups remain possible. This lets the retirement occur without forcing a different reading of the fixed later watch.

On the original path both earlier returns spend a distinction of the same supplier `27` through `32`. Its next double leaves only the two names `31,32` under the guard. The next cross forces those two opposite and separates them. In each primary rival one of the earlier names survives in that supplier. Its next double leaves three old names, and the cross can force mixing of that triple while it retains meetings with outside names. The issued receipts are fully spent in all three paths. The watched effect follows the two uses of the continuing supplier. The second return can therefore retain its own earlier loss under one replacement, or avoid that earlier loss under another replacement that keeps its use of the supplier. [Original guarded-supplier calculation](../../COMPETING-RETURNS-20261213-001/rhythms/proof.md#what-the-double-and-the-cross-do) · [Two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

## Reproduction

```bash
ulimit -v 524288
timeout 60s .venv/bin/python -B research/AFTER-USE-20261214-001/rivals/compare.py --output research/AFTER-USE-20261214-001/rivals/results.json
```

The checker conjoins the literal eight-name relation at every paid draw and projects the two paid names. Retained names from one physical issue are interchangeable. To price a draw or count a separation, the checker reads a representative of every within-issue and between-issue pair and verifies that the resulting menus are disjoint complete parts. The three- and ten-alternative pilots took 0.68 and 0.82 seconds including the named replays. The full check took 10.37 seconds and 174,596 KiB under the 512 MiB cap. A second run reproduced the JSON byte for byte. A separate check from the raw incidences agreed on 393 pair queries in the five named early-spending replays and four omission controls. [Checker](compare.py) · [Raw-incidence method](../../COMPETING-RETURNS-20261213-001/review/occurrence_control.py)
