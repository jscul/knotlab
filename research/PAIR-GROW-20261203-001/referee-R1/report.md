**Confirmed with fixes. No Block.** Seven of nine height-3 layers in the main arm bound every crossing of both layers above and realised every state of their thinned parent. None was strict. A legal 365-knot layer finishes with a knot off the crossings and passes even the full check. [Counts](counts.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Saved growth | **Status:** Confirmed | All 19 height-3 rows replayed |
| Strictness at height 3 | Absent in sampled growth | One of four written substitutions was strict |
| Growth at height 4 | Unresolved | One capped failure and one censored control |
| G18 · Comparing growth laws | Capability gained | Forward growth beneath four thinned parents |

**What holds.** At height 2 all 153 layers with up to 20 attempts finished, including three pilot layers. With one attempt the counts were 11/30 with the bound, 11/30 with no check and 10/30 with the full check. None of the 185 finishes was strict before thinning. The 170 strict thinnings (141 with retry, 29 without), the previous check-from-above study’s 88, and the written layer P6² occupy **259 distinct classes**. Including all 185 current and 104 previous terminal thinnings gives 290 classes with P6². [Classes](height_two.json)

The seven height-3 thinnings needed **115/177, 122/178, 132/175, 138/176, 123/168, 143/185 and 132/189** knots at the top. The single-crossing arm finished 1/2 and needed 137/178. Substitutions needed **168/198, 192/198, 192/198 and 210/210**. The strict substitution admits a legal birth order through all 13 unit stops. [Deletion counts](strictness.json)

**Fixes to the record**

1. **Narrowing.** Qualify “one more height” and “new each run” in `decision.md` lines 10–12, 92–98 and 127 and `README.md` lines 9–13 and 29–30. The eight distinct finished thinnings came from forward growth with supplied units, pool, order, retry and stop. Thinning the parents removed 28, 20, 23 and 40 knots. Each removed crossing can read equal in a realised state. Earlier whole-layer growth finished 0/50, and earlier written substitutions already reached strict height 3. [Replay](replay.json) · [Earlier referee](../../CHECK-ABOVE-20261203-001/referee-R1/report.md)

2. **Narrowing.** Replace “knots off the crossings are what stop layers” in `decision.md` lines 17–19, 83–84, 97–98 and 160–162. The bound filters the pool once. Constant blocks guarantee state retention. On the same three parents, with two runs each, the bound finished 4/6 and no check 0/6. On the one common parent the balanced batches gave 1/2 with the bound and 0/2 with the full check. Insert **(24,51,61)** before the pilot’s last birth. Both gate readings pass. When its upper blocks read alike, flipping distinction 51 preserves the block majority and every old knot. Both enlarged-pool arms therefore admit this finish. Its frequency is unmeasured. [Accepted and refused offers](alternate_birth.json)

3. **Narrowing.** Correct “95 of 248,” “plain cover … is not strict” and “only … private pairs” in `decision.md` lines 42–46, 95 and 112–118. The 95/248 includes the single-crossing finish. The seven main layers give 87/219 spare beneath singleton parents that bind alone, against 256/1,029 elsewhere. In the 177-knot layer, deleting **(17,42,70)** frees its parent. Among the 109 top-equal states satisfying the other 32 parents with this one reading 000, one neighbour accepts 011 or 110 on block 13, the other 101 or 111. Complementation covers 111 at the parent. Deleting sibling (15,42,69) frees the top. This verifies one obstruction. Private pairs are not necessary in the proposed sense. In P6² nine pairs of distinctions always occur together. The strict substitution’s parent layer has zero such pairs among all 351 tested. [Witness](mechanism.json) · [Substitutions](strictness.json)

4. **Narrowing.** Replace “a quarter to a half” and “not independent” in `decision.md` lines 47–57, and mark table line 74 censored. Successes per recorded attempt were **43/55, 32/54, 23/79 and 5/76** at sizes 1, 2–3, 4–7 and 8–9. Raising 43/55 to powers 8 and 9 gives 0.140 and 0.109. The two size-eight units alone gave 2/44 and 2/6. These comparisons mix units and stages. Dependence and a failure probability for size 14 are unmeasured. Height 4 completed six units, then failed 20 attempts on 14 crossings in 1,167.8 seconds (1,234.9 overall). The no-check log ends after two units at 545.1 seconds under a one-hour limit. [Rates and logs](rates.json)

5. **Not a block.** In `decision.md` lines 26–28 and 68, label “9 of 15” as earlier held-pair births and “9 grown” as 9/11 one-attempt no-check finishes. Including partial runs gives 13/30. With retries 26/30 lost states before thinning and 0/30 after. In `README.md` lines 23–25 and 39–42, specify one realisation per upper state suffices for the full check, 20 total attempts, height-2 batches up to 2.1 seconds and recorded height-3 growth of 28–1,083.5 seconds. [State recount](pair_states.json) · [Rates](rates.json)

**How checked.** Fresh code rebuilt the units, gate, majority readings and state sets. It verified 4,743 retained birth prefixes, 179 unit stops and 1,254 legal deletions to the eight saved thinnings. Seven knots survived thinning solely because deletion failed the gate. **Not run** — fresh random histories, discarded attempts or rejected offers from seed, the original seeded thinning orders, growth under P6² or an unthinned parent, and height-4 continuation or thinning. [Replay](replay.json)

**Next step:** STOP at the closed-study referee brief.

| Direction | Payoff | Concreteness | First check | Status |
| --- | --- | --- | --- | --- |
| Measure the effect of pool enlargement | 2/3 | 3/3 | Fix parents and order, vary the weighting of off-crossing births | Deferred |

**Corrections:** Four narrowings and one reporting clarification.  
**Goals:** G18 retains the sampled height-3 binding result.  
**Assumptions:** No new assumption.  
**Scaffolds:** P6, thinned parents, majority readings, units, pool, weighting, order, gate, retry, stop and thinning.
