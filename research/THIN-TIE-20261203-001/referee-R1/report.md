**Confirmed with fixes. Block for thinning rule A to strictness at height 3 with the written labelling.** No subset binds the top and all 54 crossings while making every retained knot needed at the top. This holds for every single-special placement by rotation and all 16 whole-class placements. Rule B’s height-4 minimum is **two**. [Counts and evidence index](counts.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Recorded thinning | Successful replay | All 48 drop lists and end readings matched |
| Other drop orders | Exhausted | Every crossing-preserving subset tested or excluded |
| Changing the cover | Open | The exclusion fixes the covers and slot labels |
| G18 · Comparing growth laws | Obstruction learned | These deletions cannot restore strictness |

**Next step:** Research directions — No next action selected. STOP at this referee brief.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Refit the cover beneath (1,10,23) | 2/3 | 3/3 | Replace that cover → read strictness and pieces | Alternative · deferred |

**Replay.** Single-special runs dropped 0–8 knots and ended with 2–22 spare. Whole-class runs dropped 0–24 and ended with 9–99 spare. All 383 drops came from first covers. All 48 ends passed the gate. Two whole-class ends had shared-pair pieces of 204 and 66 knots. The other 46 had one piece. All **242 + 240 + 759 = 1,241** spare-knot removals (name, seed, whole class) freed their own layer-2 crossing. None was forced. Another layer-2 crossing came free in 45 cases, a layer-1 crossing in 332, both in 12. [Rebuilt ends](replay_counts.json)

**Any order.** The representatives (0,9,19), (1,10,21) and (2,11,18) had zero legal first drops, with 18, 2 and 10 spare. A knot whose single deletion frees the top or a required crossing must survive every legal order. In seven classes, removing one such knot from the mandatory set alone still leaves the top bound. In the other nine, each state freeing a crossing requires keeping at least one knot it breaks. No choice satisfying those requirements gives every retained knot its own top-equal deletion witness. The seven/nine split also held for whole classes. The plain 288-knot substitution was strict. [Exclusions](order_counts.json) · [Independent verification](reconcile.py)

**Fixes**

1. **Narrowing.** In `decision.md` lines 15 and 97 and assumption A352, change “the ends differ … in 4” to **eight different retained sets, four different spare counts**. For (0,11,23), both ends had 19 spare, yet only the name order dropped (0,39,69). In `thin.py` and A352, “fixed order” for seed 1 means a fresh shuffle after each drop. Qualify “cannot” at lines 51–57 and 67 with the exact test and fixed labelling. [Identity comparison](reading_counts.json)
2. **Narrowing.** In `decision.md` lines 24–26 and the six-block entry in `docs/ADVISOR_HIVEMIND.md`, the two spares are correctly named, (4,31,70) and (5,32,69), slots 111 and 220 beneath (1,10,23). The first eleven-knot list admits four contents reading 0001 on (1,10,23,11), plus their complements. **Replace (3,32,64) with (4,31,65).** The repaired eleven and the original second eleven exclude exactly 0001 and 1110. Those are the only words compatible with equal top readings and the other 47 parent crossings. Removing either or both spares therefore keeps the top bound and frees just (1,10,23). After both go, all 287 survivors are needed. [Counterexample and truth tables](local_counts.json)
3. **Narrowing.** In `decision.md` lines 52–54 replace “over-tied by the smallest step” with “two is the fewest deletions that free the top.” The named pair (13,94,193), (68,149,239) works, and its parents share no distinction. Another pair works beneath a single parent. The maximum removable together while preserving the top remains open. The earlier single-deletion result supplied the lower bound. Its 1,152 individually forced knots reproduced. Strictness already entails both control minima of one. [Witness states](margin_counts.json) · [Earlier deletions](../../TIE-EVERY-20261203-001/referee-R1/report.md)
4. **Not a block.** Qualify “every block constant” at `decision.md` lines 21–23 with “at its value in an allowed upper state.” Each cover binds its parent, and every allowed upper state extends this way. This entails all 16 rows of 48 bound triples among 729 and six special-crossing words. Gate passage is also inherited here. All 32 starts passed, and none of 9,280 held knots was forced at its start. Further deletions preserve the witnesses. [Counts](reading_counts.json) · [Earlier constant-block argument, §5](../../TAKE-UP-20261202-001/proof.md)
5. **Not a block.** Change “widens that pool” at `decision.md` line 91 to “changes which digit must differ.” Both pools have 13,122 candidates, with 4,374 unique to each. The five earlier qualifying samples had 45 or 47 shared-pair pieces. Their recorded two or four were work groups. [Earlier sample recount](reading_counts.json)

**Method and limits.** Fresh code rebuilt the knots and majority readings, ran both drop procedures and replayed the saved lists. It enumerated all 262,144 six-block contents per local list and evaluated break witnesses directly. **Not run:** thinning under other labellings, cover refits, a census of least pairs, or higher heights.

**Corrections:** Endpoint identities, one eleven-knot list, and the wording above.  
**Goals:** G18 retains the finite obstruction.  
**Assumptions:** A351 fixes the covers and labels. A352 fixes legal drops.  
**Scaffolds:** Written covers and retained crossings. The order obstruction covers every drop order.
