# The odds of a distinctive use pass on once in this panel

The two 64-name starts are the matched histories grown from preparation `01`. Their current permissions and both groupings match. Their guard condition involves different groups. The weighting draws an eligible name uniformly and then a legal partner uniformly. Every unordered pair in a part of size *s* among *N* names costs 2/[N(s−1)]. All births in both parts compete. [Starts and fixed naming](../../TOUCH-THE-CHANGE-20261214-001/counts/check.md)

Call a draw a separation when two surviving names could meet before it and cannot meet afterward. The first birth issues X, names 93–98. Service means the second draw spends exactly one X with an older partner. A use counts if this draw separates surviving names. A strict use also requires the old reserve F, names 27–32, to stay intact on the actual route. Spending 27 with the same older partner at the same prefix must be legal and leave every old surviving meeting intact. A hypothetical reserve payment receives no sampling weight.

## All two-draw continuations

| Quantity | Left start | Right start |
| --- | ---: | ---: |
| First draw separates | 583/976 | 607/976 |
| Second draw serves X | 96692560387/620106346776 | 3043775147/19519085976 |
| First separates and second serves X | 29846241521/310053173388 | 75281161/750734076 |
| Second serves X and separates | 1436040159273/26871275026960 | 51186664351/910890678880 |
| Second separates given service | 4308120477819/12570032850310 | 153559993053/426128520580 |
| First separates and second serves X and separates | 90264646467/4134042311840 | 857882303/35034256880 |
| Strict use | 5477/754936 | 513/82960 |
| Strict use given service | 58484682141/1257003285031 | 1207002303/30437751470 |
| First separates and strict use | 29/14518 | 0 |

Service is about 15.59% on both starts. The right has the larger separation chance given service, 36.04% against 34.27%. The intact-reserve comparison reverses the order. The left strict chance is 0.72549% against 0.61837% on the right. Among aligned proposals spending X exactly once, 1,191 first-and-second payment classes are legal on both sides. There are 63 classes available only on each side. Of the shared legal classes, 55 pass the strict test only on the left, 41 only on the right and nine on both. The tallies use the actual weight on each side, including when a matched payment has different numbers of competing partners. [Full probabilities and aligned classes](results.json)

Spending both guard names gives a separate X six with zero service. Spending one guard name or touching its groups and removing the condition gives zero strict use in this census. On the left, a first draw sharing the retained guard with X contributes 2581/377468 to the strict chance. A different condition alongside the old guard contributes the remaining 45/107848. On the right the whole strict chance comes through X sharing the old guard. First results checked to be exchangeable with F contribute zero strict use. These classes can still contribute ordinary separations when X happens to pay with a name that is already consequential.

Allowing any other older name in the serving part as a legal rival with the same partner gives a nonseparating rival for every separating X use on both sides. Restricting the fallback to an intact ordinary six in that part gives qualifying total mass 4729/539240 on the left and 513/67405 on the right. The weaker fallback and the designated reserve comparison are recorded separately, including F already spent, spent by the actual use, in another part, or separating on the comparison. [All comparison classes](results.json)

## The same first rival reverses the effect

Keep the second payers `(82,93)`. The named old meetings `(6,25)` on the left and `(6,19)` on the right match under the fixed correspondence. Both are available just before the same second draw in all four comparisons. The reserve substitution `(27,82)` at that actual prefix keeps the watched meeting and loses no old meeting in all four.

| First payers | First draw separates | Which side admits a strict X use on `(82,93)` | Weight of the named two-draw path on each side |
| --- | --- | --- | ---: |
| (60,64) | Both sides | Left | 1/4181184 |
| (35,41) | Neither side | Right | 1/4313920 |

On the first route, X joins the old guard on the left and mixes under total parity alone on the right. The rival reverses those roles. Either first payment has weight 1/1952 on both starts. The second payment has weight 1/2142 after `(60,64)` and 1/2210 after `(35,41)`, because the former has already released another pair. The named outcomes show that the initial condition changes what the actual first result can do. They also show that the first separation itself can be absent when the use occurs. [Named reversals and fixed watched names](results.json)

An older six remains in the guard on both routes, 75–80 on the left and 51–56 on the right. In all four prefixes paying 75 or 51 respectively with 82 loses the same watched meeting. In each strict-use case X can swap with this older participating six in the whole relation. The newly issued group has taken on a role that the retained guard already offered to an older group. [Older participating controls](../literal/check.md)

## Its immediate output

Each of the 64 qualifying left classes and 50 qualifying right classes issues Y, names 99–104. In every one, exchanging Y with the designated intact reserve F by slot preserves the complete actual missing relation. This is an equality of the full factored predicates under that one permutation. The swap fixes any older partner outside the two sixes. Thus a legal immediate Y payment with that partner has the same separation result as its F substitute. Spending an F member as the older partner forfeits the intact-reserve condition. The same argument also applies against the selected ordinary intact spare in all 75 left and 60 right classes that pass that comparison. This supplies the immediate next-use obstruction directly. [All successor exchange checks](results.json)

The calculation checks both starts from their paid scopes, then traverses all 106 common first-payer classes, each representing its exact named multiplicity. The second calculation checks 11,065 classes on the left and 11,055 on the right, covering 3,777,008 and 3,776,480 ordered paths of two legal unordered draws. The exact incremental replay, physical incidence and original factored calculation agree on each tested part partition. Reversing the named representative order reproduced every probability and every branch category. The referee independently counted the service and use odds, replayed the named reversal and checked every strict Y exchange by primitive projection. [Independent counts](../review/odds.json) · [Independent exchange checks](../review/exchange.json)

The five-class pilot took 0.29 seconds. The full census took 5.70 seconds and 31,196 KiB peak resident memory under a 1 GiB cap. Reproduce from the repository root with an unused destination. [Checker](draws.py)

```sh
ulimit -v 1048576
python3 -B research/PASS-THE-ODDS-20261214-001/census/draws.py --output /tmp/pass-the-odds-census.json
```

This census establishes a transferred advantage for one use under free draws after the two selected starts. Its exact exchange obstruction covers immediate repetition through the output of every qualifying use in this panel. Other starts and mechanisms remain open.
