# A growth law that adds holders: what stands

`HOLDER-LAW-20261201-001`. Frozen in commit 97313b1cb5, with a process deviation recorded in `README.md`. Results are in
`out/`, and the first pass is in `out/first_pass/`. Referee pending.

**Answer: under rule Q, the record's holder-adding law, no stage read carries even one strict bound triple. This holds in
all three forms.** Holders reach eight, yet the tower's first layer never appears on the stages read, so two layers
are out of reach there.

| Form | Starts read (of 1,000) | Funded at round 1 | With a re-reading birth | Stages read | Not read: over 22 distinctions / over 60 s | Stages with a strict bound triple | Most holders |
| --- | --- | --- | --- | --- | --- | --- | --- |
| QO, rule Q, oldest shared distinction | 705 | 484 | 484 | 2,202 | 387 / 315 | **0** | 8 |
| QN, the newest | 771 | 533 | 533 | 2,423 | 439 / 336 | **0** | 6 |
| QB, QO under the arity floor | 845 | 590 | 569 | 2,557 | 233 / 285 | **0** | 8 |

- **H1, H2 and H3 held** on the stages read: no strict bound triple with every law needed, none with a birth needed,
  and none at all, so no two sharing a block.
- The first pass, without a time limit, agrees: none on 1,213 stages of 390 starts.
- The controls pass, so the detector can see a hit. The advisor's five-knot G5 is open, with distinction 0 held three
  times: 114 states, 2 strict triples, every law needed. The six-knot C6 gives 130 states, 4 triples, every law needed.

**What was not read.** About 1,700 to 2,200 stages per form were not read: over 22 distinctions, over the 60-second
search limit, or on starts the 45-minute stop cut off (295, 229 and 155 starts). By the advisor's lemma F4, a hit with
every law needed lies on a stage of at most 21 distinctions, so the size cap loses none of those. The timed-out stages
and cut-off starts are not run. Stages read are weighted as the sample sets them, each census start once, so this is a
none on what was read, not a frequency over the whole sample.

**The missing ingredient, named.**
- Rule Q's re-reading birth takes one of its own parent's shared distinctions.
- The advisor's G5 is reached from census starts in one birth only by a birth taking a shared distinction its parent
  does not hold, or by a join with no fresh distinction that takes one. Rule Q makes neither.
- So adding holders is not enough. The birth must hold an old shared distinction that is not its parent's. That is a
  different law (the kind of A245).

**Two layers.** No first layer on any stage read, so two layers are out of reach there. By F4, a two-layer hit with every
law needed needs between 15 and 27 fresh distinctions on a stage of at most 39; such stages are above the cap and not
run.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The tower's first layer under a holder-adding law (rule Q) | **not made** on any stage read (0 of 7,182 stages over three forms) |
| Two layers | out of reach under rule Q on the stages read |
| The tower on built stages | stands at every height (`TWO-STACK-20261130-001`) |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: a holder-adding rival law | **Status:** STOP (H1, H2, H3 held on the stages read) | Rule Q adds holders but never takes a distinction its parent does not hold |
| Local direction: the tower made by growth | Narrowed | Holders alone are not the missing ingredient; whose shared distinction a birth may take is |
| Long-term goal: G18 | Obstruction learned | Ordinary growth, the cuts and rule Q make no strict first layer; uniform addition and co-knotted pairs do |

**Next step:** Research directions (the coordinator's call; a new law is the owner's choice).

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A birth that may take an old shared distinction its parent does not hold (the kind of A245), as a G18 rival | 2/3 | 2/3 | The two census starts that reach G5 in one birth, then the sample → a grown first layer, or none | Proposed (a new law) |
| 2 | Read the timed-out and cut-off stages with the advisor's satisfiability detector | 1/3 | 2/3 | Only if direction 1 is taken | Parked |

**Corrections:** none.
**Goals:** checkpoint row added (G18).
**Assumptions:** A335 (rule Q and its arity-floor form as the holder-adding rival) added before the run.
**Scaffolds:**
- The law's three forms.
- The census sample.
- The 22-distinction cap and the 60-second limit per stage (a deviation).
- Six rounds.

**Advisor:** consulted before the freeze. Its predictions held on what was read.
