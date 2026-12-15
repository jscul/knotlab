# Physical checks of the transferred losses

[place.py](place.py) and [eight.py](eight.py) both begin with the original eight named inputs. Each uses the literal allowed-state relation, conjoins the next physical knot and forgets its paid inputs before examining the complement for a two-letter flip. The conditional table identities in the proofs are checked against the entire global missing relation: the proposed part times the actual projection on every other live name must give equality. Every reported watch is tested both immediately before and immediately after the payment. Hypothetical changes use the same subsequent payers, clock order and fresh names.

| Construction | Tested birth | Old watch | Actual after | One changed earlier birth |
| --- | ---: | --- | --- | --- |
| Original two-ternary preparation | 10 | 41, 33 | Lost | Original reference for the complete 44-name type |
| Paying the earlier triples in the transplanted history | 30 | 67, 82 | Lost | Saved by changing \(J\) |
| Two-ternary target at the identical 44-name type | 31 | 161, 183 | Lost | Saved by changing 30 |
| Paying the temporary root triples before the eight-name target | 39 | 67, 86 | Lost | Saved by changing \(J\) |
| Joining the two still guarded old inputs | 40 | 209, 237 | Lost | Saved by changing 39 |
| The eight-name target, after eight actual private removals | 49 | 156, 92 | Lost | Saved by changing 40 |

Both latter changed source payments in the eight-name construction also save their own prior named watches. The changed payment at 30 does likewise. The program prints the price of every complete tested prefix as an exact fraction; its factors are \(2/[N(s-1)]\) using all currently eligible names \(N\) and the actual payer's complete menu size \(s\). The prescribed whole histories at 31 and 49 charge even the work outside the final target. In the family proof a finite sequence of length \(l\) from size \(n\) has lower price \(\prod_{j<l}\binom{n+4j}{2}^{-1}\). No summation of multiple explanations or estimate of a reproductive mean is used.

~~~sh
(ulimit -v 1800000 && python3 -B research/WHICH-SEPARATION-20261214-001/reverse/place.py)
(ulimit -v 1600000 && python3 -B research/WHICH-SEPARATION-20261214-001/reverse/eight.py)
~~~

For the first check the original-history pilot took 0.04 s at 19,428 KiB; all four histories took 0.27 s at 48,992 KiB. For the eight-name check the single complete actual prefix took 0.37 s at 68,808 KiB; all four histories took 1.03 s at 193,252 KiB. These finite controls use one literal evaluator on different, completely specified histories. They complement the algebraic constructions.

One additional full-size check placed a third ternary in the physical chain. The 50-name pre-loss factor equalled the mixed-group product with exactly one odd among five outer parity readings. Changing \(J\) saved 67,82 at birth 37, while changing only birth 37 saved 203,225 at 38. The unchanged program runs this extension with arguments "actual-long J-long h-long". The three histories took 0.40 s at 58,436 KiB.

A further test with four whole mixed fives in place of the four free letters verified the complete 24-name target and three successive actual links. At births 41,42,51 the old watches 67,82 then 167,249 then 120,88 all disappeared, and each was restored by the immediately preceding changed source. For the first comparison that source is \(J\). Invoke eight.py with "actual-fives J-fives g-fives h-fives". Its actual-history pilot took 0.48 s at 82,920 KiB; the four complete histories took 1.68 s at 283,856 KiB, below the same 1,600,000 KiB cap. The eight-name control still passed after this extension.

Two additional tests put the final payers outside the delayed arm. The same 24-name target at birth 51 now paid on opposite sides of its site, losing 172,88. Changing 42 restored it. In the 32-name target, the four fives and two mixed sixes form four outer parity readings with exactly one selection at every missing word. The tested pair of birth 53 spent one member of each of the two sixes **in the same side**. It separated 184,88 in two other outer arms. Changing only 44 restored that old meeting. The earlier watches 67,82 at 43 and 179,261 at 44 were each separately restored by changing the immediately preceding source. The original eight-name table still passed in this version. After a 0.55 s, 88,136 KiB actual 32-name pilot, the eight reported physical replays together took 3.71 s and 410,732 KiB.

~~~sh
(ulimit -v 1600000 && python3 -B research/WHICH-SEPARATION-20261214-001/reverse/eight.py actual-fives-opposite h-fives-opposite J-fives-same g-fives-same actual-fives-same h-fives-same actual h)
~~~

The original, opposite-side and same-side replays implement all three relative payer positions in the [general result on connected ternaries](many.md).

The all-parity-end test has two paying ten-name arms (each two mixed fives) and a spectator made of two free names. The complete original 22-name relation has exactly one even arm. Birth 31 on its seed history loses 97,88. In the reached preparation the 28-name prepayment table has the additional guarded six. Its successive losses at 50,51,60 remove 67,82 then 221,303 then 146,88. The rival for each immediate predecessor restores its named watch. At 60 the literal global BDD equals the exact original after-table on every old and fresh name of that family times the rest, and the six is independently mixed even. On replacing the actual 60 by 82,83 its mixed-even section recovers the complete original changed section on all those names. A two-route pilot took 0.90 s at 148,056 KiB. All six routes took 3.87 s at 447,616 KiB.

~~~sh
(ulimit -v 1600000 && python3 -B research/WHICH-SEPARATION-20261214-001/reverse/spectator.py)
~~~
