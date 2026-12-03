**Confirmed with fixes. No Block to height-2 existence.** Single held-pair births reach a strict 48-knot stage from the founder. With two births accepted together, 48 occurs *inside* an accepted pair. The next gate reading is at 49. [Counts](counts.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Tie on the six-crossing cover (P6) | Confirmed | 48/48 knots needed, 12 joining knots, one shared-pair component |
| Forward growth | No strict prefix | 0 of 210 sampled orders |
| Written substitution, height 3 | Obstruction learned | Three components of 96 knots |
| G18 · Comparing growth laws | Capability gained | Legal growth from one founder on these crossings |

**Next step:** Research directions — No next action selected. STOP at the closed-study review.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Strict endpoint after paired births | 2/3 | 3/3 | Test an odd-size candidate → verify a founder order or reject the candidate | Alternative · deferred |

**Exact readings.** The 48-knot stage passes the gate and binds exactly six of 27 reading triples. Its crossing need sets have sizes 7, 7, 7, 9, 9, 9. The plain stage has nine components. The 39-knot exchange gives 39/39 needed, seven components and five unrestricted copies. The recorded seven-knot cover's labels give 42/48 needed. Both controls pass the gate. At height 3 both constructions pass. Written substitution needs 288/288 and binds all 54 crossings. Copying needs 117/270, binds 6/6 upper and 30/48 lower crossings, and has one component. Written substitution gives groups 0 and 1 the same last index, preventing pair sharing between different indices. [Layer counts](layers.json)

**Changes to make**

1. **Narrowing — cadence.** Qualify “at either cadence” in `decision.md` and correct the prefix schedule in `replay.py`. The 18 rows cover nine orders twice. All prefixes pass. The original lacks (0,9,18). Exchanging members 0 and 2 in blocks a₀ and b₀ gives five verified orders from the founder. Each birth shares a held pair, so at most one distinction needs the next new name. This meets A347. One specified single-birth order has probability `10^(-102.302)` at q = 0.1, a lower bound. Paired replay reads sizes 2, 4, …, 48. Growth reads 3, 5, …, 47, 49. At 48, 411/447 eligible additions pass, including (0,9,19). [Orders and additions](orders.json)

   The prefix argument holds. Removing constraints preserves every previously allowed word. A part could fail the gate only by forcing a missing knot of the full stage. Then deleting that knot alone would preserve the top binding, contradicting strictness. [Missing-word lemma](../../TAKE-UP-20261202-001/proof.md) · [Faithful-prefix lemma](../../ONE-HELD-20261202-001/proof.md)

2. **Narrowing — parts.** In `decision.md`, “124 splits” means 124 directed choices on 62 unordered splits. Both sides restrict each other throughout. Allowing all joining-knot placements alongside a nonempty proper union of whole copies leaves **12 unrestricted parts out of 253,952**. Three have 16 knots, six have 18 and three have 20. Each restricts its complement. Only the three 16-knot parts are unions of crossing need sets. All 12 stay unrestricted under every finite written substitution. Matching group-0 and group-1 suffixes can receive opposite values, and the remaining outside knots receive opposite constants. Closure under held-pair births within the stage gives the single component instead. Inside individual copies, 141 of 468 nonempty proper subsets are unrestricted. [Parts and witnesses](parts_counts.json)

3. **Narrowing — stops and weighting.** In `decision.md`, replace “growth does not find it unguided” with “all 210 sampled orders kept joining knots and none had a strict prefix.” In the decision, `README.md` and `heldtie.py`, the top stop tests the **accepted batch**. Of 120 runs, 112 bound the top and eight hit the refusal cap. In 27/52 successful paired runs, the first birth already bound the top and the second was spare. Of 90 crossing-stop runs, 20 bound all six and 70 hit the cap. The first capped endpoint in each of six arms with joining knots admits a further proposal. All 30 controls hit the cap at 25–35 knots. Their pool confines the founder to 54 candidates and at most two crossings by construction. In the README, uniform weights the eligible candidates. At the founder 12/21 are joining, against 486/648 in the pool. [Growth counts](growth_counts.json)

4. **Not a block — controls.** In `decision.md`, qualify “kept only to stay connected” at the endpoint. All 400 shrinking endpoints fail strictness and the gate. In 315 a further deletion preserves all crossings and connection. Call “the joining knots alone” a single exchange that leaves 35 plain knots and adds four joining knots. [Deletion checks](growth_counts.json)

5. **Narrowing — precedent.** Change “no original pair, no copy” in the earlier tied-copies study's 39-knot row to “no unrestricted original pair, three unrestricted copies.” All 50 shared words of each four-knot copy extend. That stage has nine shared-pair components. None of the 546 earlier strict, gate-passing samples with joining knots is pair-connected. The earlier strict 44-knot held-pair example uses a seven-crossing cover and binds only three of the present six. [Earlier table](../../TIED-COPIES-20261203-001/decision.md) · [Precedent checks](precedents.json)

**How checked.** Two reconstructions from the written recipe agree knot for knot. The layer reconstruction also had sight of the original function. Fresh code checked majority readings after deletions, projections on shared distinctions and all 640 saved endpoints. Four cases also used the registered `read_law_sat`. One seeded history per file was regenerated, 12 in total. **Not run** — remaining seeded histories, every subset of the 48 knots, or numerical stages above height 3.

**Corrections:** Four narrowings and one control clarification.  
**Goals:** G18 retains the height-2 existence witness.  
**Assumptions:** A347 uses legal growth. A348 requires a stated closure rule.  
**Scaffolds:** Founder labels, pool, weighting, cadence, stops and substitution.
