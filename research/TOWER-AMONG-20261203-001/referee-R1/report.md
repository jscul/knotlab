**Confirmed with fixes. No Block for A347.** The supplied strict tower can survive outside knots that restrict its states. The single-knot classification holds at every height. Two stronger statements have counterexamples. A passing stage can imply a tower law, and towers reading different blocks can constrain their joint top words.

| Scope | Verdict | Why |
| --- | --- | --- |
| Independent referee check | **Status: Successful** | Rebuilt the gate, towers and deletion tests |
| One outside knot | Confirmed with fixes | Exact refusal and replacement rules |
| Two towers sharing distinctions | Identification matters | Matching blocks admit constant lifts |
| G18, comparing growth laws | Capability gained | Supplied growth can survive or fail |

**Next step:** Continue — selected #1. STOP at this referee report.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Resolve the disputed claims | 2/3 | 3/3 | Check each claim → give witnesses | Selected · complete |
| 2 | Let a law supply the next layer | 3/3 | 1/3 | Specify eligible births → test survival | Alternative · outside this brief |

## What holds

In the first six-law tower (P6), any two matched A/B pairs have an allowed C word in common. All equal pairs therefore have the same value and force precisely their allowed C words to its opposite. The table covers every outside knot on three tower distinctions, including the grown gate and top deletions at height four.

| Height | Tested | Refused at start | Kept, every tower law needed after growth | Kept, law place | Kept, next layer refused |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 78 | 25 | 44 | 3 | 6 |
| 2 | 2,889 | 840 | 1,995 | 18 | 36 |
| 3 | 85,104 | 23,067 | 61,713 | 108 | 216 |

Both deletions worked for all 18 height-two replacements, before and after growth. The height-three census includes 44,721 other knots one substitution from a predicted exception. Pair knots with one loose distinction gave 3/36 and 36/351 refusals. During growth, 11 C pairs were refused, 16 prevented one law and nine prevented two. All 315 other pairs were harmless. [Single-knot counts](census_counts.json) · [Height-three census](height_three_counts.json) · [During-growth census](joint_counts.json)

## Fixes

1. **Narrowing — Lemma T.** In `proof.md`, “refused together in every stage and every order” requires z to differ from both endpoints of the common A/B pair. The height-one tower with (A[0], C[0], C[1]) passes on **100 states**. With five distinct distinctions the three laws alone leave 14 states and exclude 001 and 110 on (A[p], B[p], z). To deduce the stated tie, include the further tower law on z. In item 3 replace “outside every common cube” with “some common row differs from the endpoint’s row.” The three disjoint refusal counts are **1+12+12** and **84+612+144**. The converses, the $6^h$ next-layer refusals, the $3^h 2^{h-1}$ law places and strictness after either replacement follow at every height. [Proof audit](proof-audit.md) · [Earlier deletion witness](../../TWO-STACK-20261130-001/referee-R1/substitution.md)

2. **Narrowing — implication and cadence.** In `decision.md`, “no tower law was ever implied” misses **three laws of the supplied copy in two passing samples**. At height one, held-pair weighting 0.6, 16 outside knots and seed 20261203065, the others imply both (0,9,19) and (1,10,19). Testing only remaining births suffices with the start fixed. The 2,400 during-arrival rows followed only one cadence. The whole-layer verdict reads the final gate directly. Before arrival, 43 failures and 58 height-three passes were inferred. All recorded cadence comparisons agree. Qualify “every order” in `README.md` and `proof.md` by the requirement that each new birth share a held distinction. [Certificates and seed replays](growth_counts.json) · [Earlier prefix lemma](../../ONE-HELD-20261202-001/proof.md)

3. **Narrowing — what takes a law’s place.** In `run_a.py`, ten height-one during-arrival samples counted 11 future tower laws as outside knots. Five passing samples consequently retained a duplicate as their sole “outside” law. In `summarize_a.py` and the sampled table of `decision.md`, require a genuinely outside knot, every crossing bound and the gate passing. In table order the layer grew **3,651 / 1,888 / 1,600 / 959 / 324 / 58** times. The specified thinning finds **369 / 159 / 65 / 28 / 4 / 0** strict grown cores. Allowing other deletions gives **370 / 159 / 65 / 30 / 4 / 0**. In four cases every tower-law deletion that preserves the bound top frees a crossing. An outside knot can therefore replace a law in an alternative core for the chosen top. Outside-first thinning returns the original tower. Scope “readings never changed” to the measured grown layers. All 8,480 passing rows retain six top words and 126 below. At the height-one start the lower reading is raw and changed in 1,761/4,000 before-arrival samples. [Thinning, duplicate knots and projections](growth_counts.json)

4. **Narrowing — two towers.** In `decision.md`, “nothing crosses at the top” holds for the **five sampled different-block maps in nine role pairs each**. Reverse the two letters of every shared C distinction at height two. All four shared top-reading pairs occur, but the full tops admit **26 joint words against 36** permitted by the shared readings alone. Below the top the counts are **9,090 versus 10,530**. All 279 archived configurations reproduce. Matching blocks give $W_{AB}=F$ by constant lifts, with the P6/P6 counts **2,322 / 1,998 / 2,052**. In `proof.md`, the two-shared-group **4/9** rule needs corresponding A/B positions. Exchanging two B positions alone can restrict AB on AB both ways. Extend AC or BC with the pointwise opposite partner. A C block can have a minority member. With one shared group neither tower restricts the other, by the earlier opposite-constants construction. [Proofs and witnesses](shared-note.md) · [Counts](shared_counts.json) · [Earlier construction](../../TIED-COPIES-20261203-001/proof.md)

5. **Narrowing — the second six-law tower (S6).** Replace “same rule” in the scaffold table of `decision.md`. The six-copy statement holds. Five copies lose two knots at the next layer, while the copy under (2,5,8) loses neither. Of nine height-one law places, six make **one** law spare and three make two spare. At height two the counts are 36 and 18 under the tested copy. S6 alone has 130 raw height-one states. [Copy and deletion counts](census_counts.json)

6. **Not a block — counts, controls and words.** In `decision.md`’s two-knot table, “each is kept alone” gives **424 / 189 / 60** joint refusals. The printed **340 / 189 / 48** requires each knot to be harmless alone. All **408** joint law places stand. All **six** joint losses grew with two implied knots laid apiece. Selecting failed final stages guarantees a refusal on reversing arrival. The measured one-versus-two refusal counts are 318/31 and 40/1. Laying rescues 13/349 and 0/41. Nine height-one failures first labelled as implied also contain a bond of another shape. Among the 349, a single knot explains 329 losses, a pair explains 13 and a triple explains seven. [Joint census](joint_counts.json) · [Minimal witnesses](loss_counts.json) · [Controls](growth_counts.json)

   The arrival examples in `decision.md` count **completions**. Under held-pair weighting 0.6 with 16 proposals, only 37/100 completed during height-one growth. The batch row includes 65 exhausted redraws with zero outside knots. Among batches retaining the requested number, 1,823/1,935 completed. Name the weighting behind “almost all.” For the weighting uniform on kept three-distinction knots, the denominators are 53, 2,049 and 62,037, giving leading share $(3/10)(2/9)^h$ for next-layer refusals. Use “outside knot” and “allowed C words of an A/B pair.” In `census.py`, the symmetry count includes exchanges within individual A/B pairs. [Sample counts](growth_counts.json) · [Relabellings](census_counts.json)

**Method and limits.** Fresh code rebuilt the copy under (0,3,6) and checked pair and triple projections, majority readings and single-law deletions. Truth tables and independent readers checked the gate. All 9,460 main sample rows were recounted, twelve samples were replayed from seeds and all 390 saved controls were checked. **Not run** — fresh draws for every seed, all identifications above height one, or growth with an unsupplied next layer. [Reader](reader.py) · [Height-three checker](height_three.py) · [Sample checker](growth_samples.py)

**Corrections:** Six groups above.  
**Goals:** G18 gains a checked example of survival under supplied growth.  
**Assumptions:** A347’s surroundings question is answered for the stated tower and weightings. A354’s summaries need the qualifications above.  
**Scaffolds:** Supplied tower and next layer, identification, weighting, arrival order and thinning.
