# When a rival saves both meetings

[Frozen comparisons](limits.md) · [Replayer](agreement.py) · [Main panels](results.json) · [Matched controls](controls.json)

In two successive links on the shortened, protected tape, every usable change of an opening preserves its own watched meeting if and only if it preserves the next watched meeting. In each link **63** rivals save both while causing a different loss. Thus the presence of a loss at the changed payment does not decide whether the next watch survives.

## Named replay and all rival counts

Six seed payments `(1,2),(3,9),(4,10),(5,11),(6,12),(7,8)` release mixed even `E=39…44`. Three disjoint doubles in `E` issue `S,T,D`. Three in `S` issue `A,B,C`. The opening pays `A1×T1` and separates the watch `D1,T4`. Spend its six outputs by three private doubles. Then pay `T4×T5` in the old part and make the next opening in the released `D`. One version also pays `T3×T6` immediately after `T4×T5`. The shortened version puts three extra payments before each opening, `A6×B6` for `J`, then `B5×J1` and `B4×J2`. Those prepays leave three available names in `B` at its opening.

An alternative must leave both names of each watched pair available at its score. The later watch must still be offered immediately before the later payment, and each common payment must be legal. Permuting as-yet equivalent issue siblings while fixing all watched and later paid names leaves the result invariant. The replayer evaluates a representative and adds its full multiplicity.

| Source and target | Restore both, no old loss at changed source | Restore both, other old loss at changed source | Lose both | Missing payment input | Missing source watch only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain, keep old watch untouched, 13→23 | 163 | 0 | 89 | 159 | 23 |
| Plain, `T4×T5`, 13→24 or 24→36 | 159 | 0 | 71 | 204 | 0 |
| Plain, both old `T` payments early, 13→25 or 25→38 | 154 | 0 | 35 | 245 | 0 |
| Shortened first, `T4×T5`, 16→27 | 234 | 63 | 263 | 300 | 0 |
| Shortened each time, both old `T` payments early, 16→31 or 31→47 | 229 | 63 | 203 | 365 | 0 |

There is no mismatch among the usable alternatives in these panels. In the untouched-watch control, five rivals save the later watch and 18 lose it while spending the first watch as an input. Those 23 do not yield two watch answers. In the shortened early tape the first opening still pays `(63,51)`. The rival `(69,65)` preserves the first watch `(57,54)` and the next watch `(147,144)`, but loses `(52,70)`, which remains offered after the actual first opening. It loses 76 old meetings in total. At the next opening the corresponding rival `(159,155)` preserves the two successive watches and loses `(142,160)`. Using the surviving `J3` in place of `A3` also works in both rounds. Using `B1×C1` instead loses both tested meetings even though the common tape stays legal.

## Which earlier changes can matter?

After the second opening, the delayed check pays the first opening's old `A2×T2`, physically `(64,52)` in every panel. The actual third loss is at 35 without the check and at 36 with it. Without it, 159 of the 434 rivals at the first opening restore the third watch. With it, 245 lack a later input, and the remaining 189 legally replay but lose the third watch again. The 275 substitutions at the only earlier seed loss, birth 5, also cannot restore the third watch, on either the plain delayed tape or the repeated shortened early tape.

There is a different shortcut. Take `(53,56)` instead of `(43,44)` at the third outer double, birth 9, and keep all other inputs fixed. This earlier lossless change preserves the second and third watches on the plain delayed tape and still reaches them when the first opening is shortened. Paying the old `T3,T6` in the common tape blocks it. Both placements are legal and lossless on the plain actual tape, and the early placement is also legal and lossless on the repeated shortened tape. With the early placement, **all 90** alternatives at birth 9 fail before or at the second opening on both the ordinary and repeatedly shortened tapes. Eighty encounter a missing input first and ten encounter a refused payment first. The named shortcut through birth 9 specifically fails at the now-missing old `T3,T6` payment. The later opening still has restorers of both watches, including the loss-making shortened rivals.

The early shortened tape has zero first-opening substitutes that restore the third watch. Of 860 alternatives at 16, 426 first hit a missing input, 144 first hit a refused payment and 290 replay legally but lose the target watch at 47. The 275 alternatives at seed loss 5 give zero as well. These are all actual losses earlier than the immediately preceding opening on this tape. Among older lossless payments, the exhaustive check covers the third outer double.

## Exact prices under the declared draw

With `v` eligible names held in the family and an acting part of size `c`, the next family draw selects a specified unordered pair at `2/[v(c−1)]`. Each source family includes every daughter after the source payment, including the two released sixes at a shortened opening. All global ledger prices also include the earlier independent parts. When waiting on a fixed set of parts while outside work proceeds, the chance of serving it after `j` outside draws is `v/(N+4j)`, so one eventually obtains a draw in the held parts almost surely.

| Named work | Acting sizes | Exact price in the specified family |
| --- | --- | --- |
| Enter a plain opening from an even six | `6,10,…,30` | `1/306917176190625` |
| Enter a shortened opening from an even six | `6,10,…,42` | `1/104217951276622630321875` |
| Plain link, `T4×T5` | `28,32,36,40,6,10,…,30` | `1/699869429917143479992357734375` |
| Plain link, both payments early | `28,32,36,40,44,6,10,…,30` | `1/1173681033971049615947183920546875` |
| Repeated shortened link, both payments early | `34,38,42,46,50,6,10,…,42` | `1/181358652345001940151706587482637276162890625` |

The delayed old gate is outside the current source family. To charge it, hold the required old main part and the entire current family until their next service, requiring that draw to be the gate. On the plain `T4×T5` tape this costs `2/[78·43]=1/1677` and on the plain two-early-payment tape it costs `2/[82·47]=1/1927`. On the repeated shortened tape it costs `2/[100·53]=1/2650`, from 54 old and 46 current family names. After it pays, release the old part and pay the current-family link at the listed price. This staged price admits arbitrary outside draws. The consecutive global version instead prices the shortened gate at birth 32 as `1/3498` and every row at the entire global count, as recorded in the JSON. Each finite prescription has positive probability. One infinite prescribed sequence has probability zero since a fresh independent six again has 15 distinct first choices. No bound on all competing continuations follows from its price.

## Verification boundary

The seed, all actual payers and each exact price were replayed in the native factored model. The full missing-word decision diagram separately checked the actual watches, the exact independent even factor at each actual release, and the named rival outcomes including the different lost pair. The census uses this diagram where a dense factor would exceed width 12. There are no unresolved comparisons in the recorded counts. An initial dense-factor-only run hit its 90-second cap. The final main run took 15.58 seconds and 704,764 KiB under a 2 GiB limit. The matched controls took 10.07 seconds and 320,816 KiB and the one-link pilot took 0.64 seconds and 45,340 KiB.

Run from the repository root with `python3 -B research/SAVE-BOTH-20261215-001/finite/agreement.py --panel delayed --panel early_spending --panel shortened_repeat_early --output research/SAVE-BOTH-20261215-001/finite/results.json`. For the controls, use `--panel untouched_watch --panel ordinary --panel shortened --panel late_spending` and output `controls.json`.
