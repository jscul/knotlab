# What the birth-99 source supplies

The archived birth (11,42,45) qualifies on the 30-knot lower layer. On R=(0,1,45,10) it excludes exactly 0111 and 1000. **All 34 complete original inputs per sign allow the opposite value of 45 after birth 99 with the other three entries held fixed.** The lower layer used by the earlier two-generation example had 32 knots. The eight new continuations share this one historically selected 30-knot layer and its prefix. Their result measures further free growth conditional on this source. [Signed replay and immutable input hashes](source.json)

The complete-state version of the sibling test gives a different count. On 26 original inputs per sign, every losing state can change 45 alone. On each of the other eight, the old knot at 75, (29,38,45), prevents it. For 0111, (29,38) is always 00 before the loss and always 10 on the same-input sibling afterwards. For 1000 the two cells are 11 and 01. Thus 29 and 45 must both change on these inputs. They are also sufficient. At original `0xaffa`, full states `0x283f11c800affa` and `0x281f11e800affa` differ only at 29 and 45. [All 16 exceptional original inputs and signed witnesses](source.json)

The immediate and ancestral comparisons also distinguish two input domains. On R word 0111 the immediate omission admits 34 original inputs with 6=1, whereas the joint source omission, starting-knot omission and introducing-knot omission admit 17, six and two, all with 6=0. The values reverse on 1000. Demanding the original restored in the immediate and ancestral comparisons be identical would make such a test impossible on this source. The sibling comparison fixes the original within the intact before/after pair. [Complete original-input sets](source.json)

## What persists for any later reading

At birth 99, every state on a forbidden R word in each of the three ancestral omissions is also on its matching forbidden Q word. Restrict any later satisfying state to the existing distinctions. It still satisfies this implication because the fixed omitted roster remains present and subsequent growth only adds laws. Any later target restored exclusively through R in one of these ancestral omissions must therefore be removed when Q alone is reimposed. The converse fails at the source. With R's exclusions reimposed, the ancestral omissions still admit the forbidden Q word on 34, 12 and eight original inputs per sign. The immediate omission admits the forbidden R words on the previously allowed Q signs. [Signed implication tests and counterexamples](source.json)

The three retained slots of a proposed later reading also specify which forbidden R sign can support it. If those three values match neither forbidden R word, reimposing R cannot remove any state in that target cell. If a required omission has already lost the compatible R word, subsequent laws cannot reopen it. While it remains open, an exclusive return of the target must use a subset of that omission's original source inputs. This necessary condition says nothing about a target being hit, preservation of every sibling, or payment of a new knot.

## Controls on the 32-knot layer

Each row independently reconstructs an earlier nominated reading, including the signed projections before and after the knot and after each reinstatement. Counts are per sign. The third row measures the literal immediate omission. Under the actual earlier draws its paid comparison had already stopped at 75. [Raw states and reinstatements](source.json) · [Historical payment audit](../../REQUEST-AND-FURTHER-USE-20261205-001/independent_request/further_ancestry_decision.md)

| Previously selected birth | What survived on the same original | Exclusive through the immediate reading | Exclusive in all three older omissions |
| --- | ---: | --- | --- |
| First free suffix, 60, (8,9,38) | 14 of 14 | Neither sign restored | Yes |
| Third free suffix, 55, (5,15,35) | 28 of 28 | Both signs restored, eight originals per sign bypassed R | Only the starting-knot omission restored |
| Third free suffix, 101, (9,34,46) | 18 of 18 | Yes, eight originals per sign | Joint M/K and introducing J restored neither sign |
| Enumerated birth 72, (9,15,46) | 36 of 36 | Yes, 14 per sign | Yes, 20 per sign in each |

The archived ancestry replay recovers six paid histories through birth 99, the sole payer (42,45) supplied by 70, and the donors that disappear on omission. The literal joint M/K omission loses the payer of birth 20. The registered comparison supplies the six matched histories and the historical starting-knot alternative at 15. The free future requires the actually drawn payer. [Payer menus and six receipts](ancestry.json)

Run the following from the repository root.

```sh
.venv/bin/python -B research/FREE-TWO-GENERATION-20261205-001/calibration/source.py --write
.venv/bin/python -B research/FREE-TWO-GENERATION-20261205-001/calibration/ancestry.py --write
```
