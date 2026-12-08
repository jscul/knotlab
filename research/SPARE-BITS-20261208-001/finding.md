# With the old-third chance lowered, open uppers make depth-two joins with no refusal rule, but spare bits alone do not set their rate

**Open A461 uppers with no refusal rule make depth-two joins on their own births when their only change is a lower old-third chance: 7/10 or 1/2, instead of A428's 9/10 (scaffold A470).** The joins pass the ladder's six tests (compatible parts, full panel, table, four causes, both parent closings, four-to-three) and the separate recheck. They appear on the built 94-original lower and on the grown 139-original lower:

| Lower | Chance | Tapes (400 births) | Tapes with a join | Joins | Births of the joins | Spare bits at the joins |
|---|---|---:|---:|---:|---|---|
| 94 (built) | 1/2 | 32 | **6** | 7 | 182–378 | 70–104 |
| 94 (built) | 7/10 | 32 | **4** | 4 | 142–206 | 29–39 |
| 139 (grown) | 1/2 | 32 (one cut at 350) | **6** | 6 | 246–381 | 90–127 |
| 139 (grown) | 7/10 | 32 | **3** | 3 | 236–396 | 42–54 |

By the frozen rule the open arm pays in all four cells: at least 2 of 32 tapes. So no refusal rule is needed for a depth-two join. The closed rule (A468) is replaced here by another scaffold, the lowered chance (A470), and not by the registered law: at 9/10 the open arm still shows none. Some further checks:
- 19 of the 20 joins pass the complete-original sibling; the one that fails is on 139 at 7/10.
- One join closes a pair held with an upper-born third.
- The tapes still write knots wholly on the originals: 43 to 72 a tape at 1/2 on the built lower, and 39 to 125 are present at each join.
- The referee's code rebuilds and passes all 20 joins.

All of this is computed on single histories, on stopped lowers, through the stored readings of a capped reader (A464). The matched true/fresh comparisons were not run. [Instrument](instrument.md) · [Counts](cells.json) · [Recheck](recheck.json) · [Referee](referee-R1/report.md)

**Against the registered chance.** The stored 9/10 open arm on the built lower has no join on 43 tapes: 35 read to 300 births and 8 to 1,000. By 300 births the knob arms have one on 4 of 32 tapes at 7/10 (one-sided Fisher p = 0.030) and on 3 of 32 at 1/2 (p = 0.074). On the grown lower the 9/10 arm had 0 of 8, which separates from neither knob arm. So the open law can make the join at a lower chance. That 9/10 cannot is not shown: its zero is consistent with up to about one tape in fourteen.

**Step 1: spare bits on the stored arms.** Spare bits are the names present minus log₂(4/3) ≈ 0.415 per knot present.
- **The frozen rule.** It sets the open arm's expected joins at the closed arm's join rate per old write in each band of spare bits. That gives 13.8 on the built lower and 7.0 on the grown one, against none seen (Poisson chances about 10⁻⁶ and 0.0009). So spare bits do not explain why the 9/10 open arm has no join. That is step 1's outcome.
- **A post-hoc hypothesis** (written after that count and before the knob tapes, not frozen). A depth-two join closes upper-born outputs, so the open arm's writes on the originals cannot carry one. Counting only old writes with at most one original, the expectations fall to 1.5 and 0.15. 97% of the 9/10 open arm's writes on upper-born names come below 8 spare bits.
- **The knob tapes test that hypothesis, and it fails.** At the closed arm's band rates the knob arms should show 17 to 47 joins (24 to 70 counting only writes with no original), and they show 3 to 7. At matched spare bits (25 to 60), per write with at most one original, the 7/10 arms pay at one sixth to one tenth of the closed arm's rate. On the built lower that is 4 joins on 1,780 writes against 14 on 953, and on the grown lower 3 on 859 against 9 on 264 (one-sided Fisher p about 2 × 10⁻⁴ each, from writes pooled over tapes; clustering by tape would weaken it). So at equal spare bits the closed arm pays six to ten times as often.
- **Conclusion.** Spare bits alone do not set the rate.
- **Not separated:** the closed rule's effect on the stored readings, the reader's caps on the knob arms' larger stages, the age of the tape, and the knob's other effects (more fresh names, fewer knots on the originals per birth, more upper-born operands).

[Bands](bands.json) · [Recount](bands_upper.json) · [Referee's test](referee-R1/matched.json)

**Spare bits on the knob tapes.** They stay above 25 on three arms, with minimums of 44.5, 68.2 and 26.3. On 94 at 7/10, six of 32 tapes dip to 20.2, with 170 old writes below 25. The joins arise at 29 to 127.

**The advisor's frozen predictions.**

| Prediction | Credence | Outcome |
|---|---:|---|
| Stored closed rows: at least half have a full panel at 25 or more spare bits, at most 0.15 under 8 | 0.7 | holds on both lowers (94: 33 of 44 and 14 of 99; 139: 19 of 23 and 2 of 15) |
| Open 94 at 1/2: a join on at least 2 of 16 tapes by 300 births | 0.5 | fails as registered: 1 of 16 on seeds 1–16, 3 of 32 on all seeds; holds only at 400 births (6 of 32) |
| Open 94 at 1/2: at most 40 knots wholly on the originals per tape | 0.75 | fails: 39 to 65 by 300 births (30 of 32 tapes over 40) and 43 to 72 by 400 |

**The freeze.** The instrument's hashes were written before the first tape and verify, but the commit freezing them came after the runs. The tabulation script existed before the instrument, so the record cannot show that step 1's rule was written before its count was seen. The rule went against the advisor's reading. The pilot tapes had no ladder run, so they could not inform step 2.

**Not shown.**
- **No rate at 9/10.** The registered chance is untested at its rate, and no law here keeps spare bits without a chosen chance.
- **No growing lower.** Both lowers are stopped.
- **Only stored readings,** so the counts are lower bounds on what the tapes hold.
- **No matched true/fresh comparisons, pinned four-to-three or cut tests** on these joins.

**Cost.** Each tape grew in under a minute. Censuses took a median of 8 minutes and at most 22, at one core and 4 GiB, sixteen at a time. The batch ran from 08:05 to 09:20 UTC.
