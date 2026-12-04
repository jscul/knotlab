**Confirmed with fixes. No Block to the sampled height-3 result. Block to the claim that strict growth requires a completion at every crossing.** All 40 saved thinnings passed the gate, bound the top and every crossing of both upper layers, and matched their stored readings. [Replay](replay.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Height 3 beneath P6² and S6², bound arm | Confirmed | P6² strict in 6/8, two gate-forced knots in each other finish. S6² strict in 4/4 |
| F5², 27-knot and one-knot-added layers | All 14 bound-arm runs finished | 136, 88 and 35 spare knots, all needed for crossings without a completion |
| Repeated strict growth | Unresolved | Earlier shared-pair growth beneath grown layers finished 7/9, none strict |
| G18 · Comparing growth laws | Capability gained | Two supplied plain layers yielded strict sampled growth |

All 35 spare knots beneath P6² plus one knot lay under the added crossing. C7² stopped twice after 20 attempts, at units of nine and three crossings. Completions numbered 36/36 each in P6² and S6², 9/25 in F5², 12/27 in the 27-knot layer, 36/37 after the addition, 5/49 in C7², and 7/35, 6/33, 7/33, 6/33 in the grown layers. Knot count together with shared-pair unit count distinguishes all 14 strict thinnings up to relabelling. [Counts](counts.json) · [Crossing witnesses and classes](census.json)

**Fixes to [decision.md](../decision.md)**. Carry the same qualifications into the study’s [G18 checkpoint](../../../docs/RESEARCH_GOALS.md).

1. **Block to necessity.** Replace “For growth it is the layer above” and “beneath others it keeps spare knots” with the sample counts. Under the same bound, legal orders of 125, 162 and 343 births finish strictly beneath F5², the 27-knot layer and C7². Every prefix passes the gate, each unit stops on its last prescribed birth, and thinning keeps every knot. The uniform weighting gives each order positive probability. [Birth orders and unit stops](reachability.json)

2. **Narrowing.** Change “strict beneath every supplied layer” to “strict in the six substitution rows.” The omitted one-knot addition needs 216/222 knots. Its six spare knots form the added crossing’s cover. Only one of four grown-layer substitutions is strict. Earlier studies already established the four plain cases and the 27- and 48-knot cases. [Substitution and prior records](substitution.json)

3. **Narrowing.** Replace “ends strict as often.” Bound versus no check gave 6/8 versus 3/4 for P6² and 4/4 versus 1/2 for S6². Five of six controls lost 672–36,000 states. Zero loss under the bound follows by construction. The zero-loss control needed nonconstant lifts for 104,192 states. In proposed direction 1, the deletion-witness rule likewise guarantees strictness on finishing. Finishing is the test. [State counts](replay.json)

4. **Narrowing.** Qualify “growth beneath it is growth beneath P6² renamed.” Exchanging groups 1 and 2 changes privacy from 9/9 to 0/9. The bounded pools correspond. Transporting offer order reproduced all eight seeded histories, while re-sorting changed all eight thinnings. Without the bound the first pool changes from 243 to 972 offers. “P6² and S6² only” also overlooks the 48-knot layer’s vacuously private sole unit. [Renaming](rename.json)

5. **Narrowing.** Split “17 of 384” into 14/343 under shared-pair growth and 3/41 under single-crossing growth. Two further examples occur in the S6² no-check control. All 17 grown-layer examples violate the unrestricted implication at crossings sharing a pair. The earlier argument excluded those crossings. On F5² all 217 need-set memberships meeting its premises were top-needed. **Not a block.** Change “one SAT call” to “one completion decision.” The code can query both values. [Earlier argument](../../../docs/ADVISOR_HIVEMIND.md) · [Deletion witnesses](counts.json) · [Query](../completion.py)

6. **Narrowing.** Restrict “11 to 23” to the ten strict bound-arm layers, with 167–182 crossings. The four strict controls give 11/187, 16/184, 4/185 and 21/182. Replace “a fourth layer grown beneath them would keep spare knots” with an unmeasured prediction. A referee check found a spare knot in each of ten fourth-height written substitutions. Fourth-height random growth beneath these layers was **not run**. [Census](census.json) · [First spare knot in each substitution](fourth_witness.json)

**How checked.** Fresh code rebuilt majority readings, gate projections, single-knot deletions and exact state realisation. It verified 14,162 retained birth prefixes, 423 unit stops and legal thinnings totalling 7,083 deletions. Eight P6² bound-arm histories matched from seed through thinning. Other seeded trajectories and their discarded attempts were **not run**. [Histories](histories.json) · [Seeded replay](rename.json)

**Next step:** Research directions — No next action selected. STOP at the referee brief.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Explain one shared-pair counterexample | 2/3 | 3/3 | Check simultaneous changes at its two shared distinctions against the saved witness | Alternative · deferred |

**Corrections:** The universal criterion fails. The sampled counts stand with the qualifications above.  
**Goals:** G18, comparing growth laws.  
**Assumptions:** The supplied layers are samples.  
**Scaffolds:** Unit order, birth pools, retry cap and thinning.
