**Confirmed with fixes. No Block.** In 89 checked runs, the block majorities at the growth stop realised exactly P6’s 126 states. None was strict then. Thinning made 76 strict. Gate-only controls supplied the other 12 of the 88 strict layers. [Counts, fixes and scope](counts.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Growth beneath P6 | Confirmed | 1/112 main unbounded runs finished |
| Least strict layer on the crossings’ blocks | Gate matters | 27 knots with the gate, 24 without |
| Second height | Existence confirmed | Written substitutions pass. Forward growth finished 0/50 |
| G18 · Comparing growth laws | Narrowed | Finishing and becoming strict have separate counts |

**What held.** Constant blocks realise every allowed upper state when all knots lie on crossings’ blocks. At k = 0 exactly 162/729 knots preserve these realisations. For k = 0, 1, 2, 3, fixed-founder any-knot births finished 4, 1, 4, 3 times in 15 runs each. Held-pair births finished 0/15, 1/30, 1/30, 5/30 and 0/20 through k = 4. The 88 strict thinnings occupy 88 classes under the stated relabellings, with P6² in a separate class. All 174 alternative thinnings matched. Of 15 finishes at positive bounds, two were strict in all six orders and four in none. [Births](replay_counts.json) · [Classes and thinnings](classes_counts.json)

**Fixes to [decision.md](../decision.md)**

| Verdict | Sentence | Correction |
| --- | --- | --- |
| Narrowing | “Finish by themselves”; “a different layer every run” (lines 10–22, 153–159) | Growth used supplied blocks, majorities and a stop. Distinctness concerns the 88 strict thinnings. At k = 1 the same offer preserves every state beside the founder and loses four after one more birth. The earlier 48-knot construction already has a legal held-pair order at k = 4 and unbounded. [Witness](precedent_counts.json) |
| Narrowing | “Every second choice fails”; “14 of 30 with no state lost”; “falling as k grows” (lines 36–40, 51–55, 115, 173) | Positive off-crossing weightings finished 1/15 and 3/15. Crossing-first checked growth finished 59/165. Of 14 crossing-first gate-only binders, **two** realised all states when grown, all 14 after thinning. The bounded counts are nonmonotone. [Controls](control_counts.json) |
| Not a block | “First at births 19 to 47” (lines 25–31) | First losses occurred at **19–75 knots including the founder**. The 117/210 on crossings counts individual knots. In paired runs 61/105 first losses came inside a batch. [Losses](loss_counts.json) |
| Narrowing | “Over every unbounded arm”; “only at a state’s last realisation” (lines 41–47, 122, 185) | Every finished extension lies inside the union of individually admissible knots. If that union leaves a crossing unbound, the prefix is certified dead. Main count 101/111, first certified at 37–131 knots, median 58. With crossing-first stalls included, **213/334** overall. The two traces fell from 1,308 and 600 lifts at 20 knots to one and two at 40. A birth can remove many remaining lifts at once. [Certificates and traces](dead_counts.json) |
| Narrowing | “The rest … together with the crossing that shares two blocks” (lines 16–19, 67–73) | Of 528 crossings, 143 bind alone and 370 more with their partner. **Fifteen in nine layers need other knots.** Nine strict layers retain off-crossing knots. In five, the rest restricts an original pair. [Counterexamples](classes_counts.json) |
| Narrowing | “Least strict layer”; gate failure “persists in any layer containing the set” (lines 79–90) | A pair’s violating word extends over the others using opposite constants. Each pair therefore must bind its own crossings. Eight knots are necessary. All 51,678 binding eight-sets fail the gate. Other pairs cannot repair one, but implied knots added to the same pair can. Nine suffice with the gate, giving 27 by rotation. **Not a block** — the earlier claimed floor of 36 overlooks a verified 29-knot layer. [Census](least_counts.json) · [Earlier sample](classes_counts.json) |
| Not a block | “Beneath five finished layers” (lines 20–22, 91–100, 148) | Growth ran beneath **four** layers. The 48-knot layer had a substitution check only. All 19,917 remaining candidates on the allowed lists failed the gate. The three supplied substitutions passed and were strict at 216, 288 and 162 knots. [Second height](height_counts.json) |

**How checked.** Fresh code enumerated realisations, tested majority constraints and deleted each knot to check strictness. All 104 finished or control-bound runs replayed from seed. All 208 grown and thinned profiles matched, including the registered gate. **Not run** — new growth, the other 338 height-2 proposal histories, every preterminal refusal at height 3, or an unrestricted minimum or class census. [Coverage](counts.json)

**Next step:** Research directions — No next action selected. STOP at the referee brief.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Isolate the bound’s effect | 2/3 | 3/3 | Match births, pool and stop → compare P6 recovery before thinning | Alternative · deferred |

**Corrections:** Seven groups above.  
**Goals:** G18 retains the height-2 witnesses.  
**Assumptions:** A355 needs the grown and thinned control counts distinguished.  
**Scaffolds:** P6, blocks, founder, pool, weighting, cadence, bound, gate, stop and deletion order.
