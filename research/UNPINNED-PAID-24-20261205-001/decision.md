# The paid copy loses the four-name restriction when all inputs are free

**The actual history admits 14 of the 16 words on (3,22,28,24). The paid copy admits all 16 with its final knot present.** The first differing word is **0001**. It can be realized even with all the actual and reference names of a released state kept fixed. The private holder has an extra allowed value on shared input 000. Bit complementation gives the same result for 1110 on shared input 111. [Frozen test](preregistration.md) · [Complete state certificates](explanation/issued_word.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Paid comparison with every original input free | Mismatch at 0001 | Word 0000 agreed in every comparison. At 0001 both private-on arms admitted a state absent from the intact real system after birth 24. |
| Actual four-name knot | 14 of 16 words | The actual history excludes exactly 0001 and 1110. Removing birth 23 or the starting knot (3,14,22) separately restores both. |
| Comparison on the two earlier input patterns | The earlier result stands | On the two originally licensed patterns the private sign is fixed. The mismatch uses another input pattern that was always possible. |
| G18 Comparing growth laws | An obstruction for the same three shared names and holder | The copy of holder 30 admits both values when the three shared names are 000. The actual correlations make only one of those signs compatible with the disputed raw state and the original path. |

## The counterexample

Read 0001 in the order (3,22,28,24). Birth 24 is (5,22,28). Since 22 and 28 are both 0, that knot forces 5 to be 1. Name 24 is already 1. In the actual intact history with birth 23 omitted, this word has a complete realization with physical holder 30=1. Every such realization violates real birth 23, (5,24,30), since restoring that law excludes this word. [Actual quartet and both omitted laws](../IMMEDIATE-JOINT-23-20261204-001/decision.md)

In the paid comparison the last knot is (5,24,q), where q=58 is the copy of holder 30. Only the names (3,6,22) are shared between the actual laws and the copied source. A released actual state can set all three to zero. At 000 the copy allows q=0. Choosing q=0 and helper 59=0 satisfies both sponsor knots and the final knot, whose values are then 110. The same complete actual and separate reference state can also be combined with a copy having q=1. That choice fails the final knot. Since q is free, the surviving q=0 state suffices to admit 0001. A second complete example keeps real birth 23 in the actual lower-only omission and gives the same private result. On the two originally tested patterns 010 and 101, q had respectively only values 1 and 0. [Both complete-state examples](explanation/issued_word.json)

The combination follows the usual natural join of relations on common names. Once two assignments agree on their shared names, the two disjoint sets of remaining names can be combined. Here the two sponsor knots admit every such compatible pair by setting the fresh helper opposite to 5. The final knot alone tests the chosen private sign. [Formal extension in the independent replay](independent/ordered_replay.json) · [PostgreSQL, joined tables](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-JOIN)

## The full table

| Laws in the fixed comparison | Before birth 24 | With birth 24 | Excluded quartet words after 24 |
| --- | --- | --- | --- |
| Actual, intact | 16 | 14 | 0001, 1110 |
| Actual, omit only birth 23 | 16 | 16 | None |
| Actual, omit only starting knot (3,14,22) | 16 | 16 | None |
| Private, all starting knots, last join off | 16 | 16 | None |
| Private, all starting knots, last join on | 16 | 16 | None |
| Private, omit the starting knot, last join off | 16 | 16 | None |
| Private, omit the starting knot, last join on | 16 | 16 | None |

The direct reader stopped at the second word after 28 membership queries across the seven systems and two stages. The remaining entries follow from checked complete states. For every word of the intact real relation, use its archived satisfying state and copy its values from the first 21 births onto the private names. This sets q to the real 30 and preserves the shared values. Set the helper opposite to 5. Because the real state satisfies birth 23, this single construction also satisfies the private final knot. It works across both lower contexts. The new counterexample and its complement supply the two remaining words in the private arms. This accounts for all 16 possibilities without opening another offer or scoring another quartet word. [Derived table and full witnesses](explanation/derived_table.json) · [Independent ordered replay](independent/ordered_replay.json)

All four chronological private arms omit the real birth 23. The actual lower-only omission retains it. In both lower contexts, the original private additions and birth 24 passed the unpinned growth gate. Birth 24 was still funded by (5,22) and passed the gate when the private final join was skipped as well. This is a failure to reproduce the observed relation in a lawfully paid control. [Stage and funding checks](../../artifacts/UNPINNED-PAID-24-20261205-001/UNPINNED-PAID-24-20261205-001-E001_quartet/result.json)

## What a holder would have to supply

Keep the same three shared names, the two sponsors, the final mixed-value knot (5,24,q), and the two earlier sign calibrations. Keep all eight assignments to the shared names available. To exclude the released state at 000, the source must rule out q=0 there. Its complementary state requires ruling out q=1 at 111. The old calibrations already force q=1 on 010 and q=0 on 101. Thus whenever 3 and 22 both have value x, either value of 6 requires q=1−x. In particular, 000 and 111 would be missing from the triple (3,22,q).

The registered gate requires every unwritten triple to admit all eight words. A source using only these three shared names and satisfying these sign requirements would therefore have to **write (3,22,q)**. In the saved copy the only written knot containing both 3 and 22 is (3,22,43). Name 43 copies original distinction 14 in the starting knot (3,14,22). It is the sole separate holder in this source meeting that necessary roster condition. The funding of revised offers and their whole-quartet effect are open. [Four necessary sign values and roster check](../../artifacts/UNPINNED-PAID-24-20261205-001/UNPINNED-PAID-24-20261205-001-E001_quartet/necessary_condition.json)

To reproduce the ordered read and its derived tables from the repository root, run the following commands.

```bash
family=experiments/UNPINNED-PAID-24-20261205-001/UNPINNED-PAID-24-20261205-001-E001_quartet
.venv/bin/python -B "$family/compare.py"
.venv/bin/python -B "$family/required_holder.py"
```

**Next step:** Research directions — No next action selected. STOP at the first verified mismatch, before any further growth.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can the copy of distinction 14 control the whole quartet? | 3/3 | 3/3 | Use private 43 as the candidate holder in the same three paid roles. Check funding, each unpinned gate, and the 16-word off/on tables in both lower contexts. Stop at a verified full switch or the first failed requirement. | Alternative · deferred |
| 2 | Can the original grown holder 30 supply the control with one more shared name? | 3/3 | 2/3 | Keep its independent private identity and screen one extra old source name at a time, excluding the quartet names, 30 and the original shared names. Stop at the first lawful full switch or exhaustion of the 25-name menu. | Alternative · deferred |

Direction 1 uses the only already written candidate compatible with the necessary sign condition. It changes which holder the control reads, to a distinction already in the independently grown starting layer. A successful comparison would enable a subsequent test for a further free use of the quartet. Direction 2 preserves the original holder and changes what information the copy shares with the actual laws. It would need a new check that the enlarged agreement still preserves the unaffected states. Neither alternative was scored here.

**Corrections:** None. The earlier paid result was explicitly confined to the registered patterns. The actual unpinned quartet and both actual deletions were independently verified again.

**Goals:** G18 gained the exact limit of this paid comparison. B356 stopped on its counterexample. A further use of the whole four-name knot remains open.

**Assumptions:** A380 fixes the shared identities, free values and measured quartet. A379 records the earlier fixed-prefix screen.

**Scaffolds:** The archived independently grown layer, one selected next birth, the supplied private source with three shared names, and the three paid offers. Releasing the two previously fixed input patterns exposed the extra private choice. Both program-advisor versions returned the usage limit. The independent referee rebuilt the comparison from the historical laws.
