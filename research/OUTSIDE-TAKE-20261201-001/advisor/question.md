Advisor consultation for `OUTSIDE-TAKE-20261201-001` (nothing frozen yet; short and concrete, please). Read
docs/ADVISOR_HIVEMIND.md first, then:
- research/HOLDER-LAW-20261201-001/decision.md and its referee report referee-R1/report.md, especially
  referee-R1/rival_findings.md (the recorded meeting rule MET of PARTS-MEET-AGAIN-20261124-001 makes strict first
  layers with a birth needed in ONE round on 6 to 18 of the 7,075 census starts, none with every law needed) and
  referee-R1/fresh_argument.md (your F1-F4 lemmas: what holds and what fails);
- research/PARTS-MEET-AGAIN-20261124-001/definitions.md sections 2 and 3 (MET's exact clauses), and the engine
  experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py;
- research/TWO-STACK-20261130-001/decision.md and README.md (two layers, crossing reading, A334 in docs/ASSUMPTIONS.md);
- the draft study research/OUTSIDE-TAKE-20261201-001/outside_take.py and the pilot out/pilot/*.jsonl, out/controls.json.

The coordinator's task: a growth law in which a birth may take an old shared distinction its own parent does not hold,
as a G18 rival law and a scaffold. Does it make one layer of the block-majority tower from small census starts, and ever
two? Test under a second form.

My draft design (the law is the recorded MET, run by its own engine unchanged):
- Forms: MO = MET(oldest eligible), FLOOR0, CANCEL-OFFSHOOT, RELEASE, closing IMPLIED; MN = the same with the newest
  (second form); M1 = MO with FLOOR1 (a fresh distinction at every birth; control).
- Weighting: 1,000 census starts sampled with seed 20261202, each counted once; six rounds; every stage read.
- One layer: the rule Q referee's exact reader (strict_recount.inspect_stage): strict bound triples, with a birth needed,
  with every law needed.
- Two layers (crossing reading): nine disjoint strict blocks in three upper blocks; a set U of crossing triples, each a
  strict bound triple of the stage, holding all nine readings, binding the top with the readings otherwise free
  (A332: the same relation one layer up); then exact SAT: top takes exactly the six not-all-equal words, no top reading
  read at a single knot; every law needed for the top reported. A scratch count says U needs at least five triples
  (four if a reading may be held by no upper relation: 54 four-law sets bind using only six readings).
- Pilot (30 starts per form, partial): stages grow about 3-4 distinctions a round; holders reach 14 under MO; under MN
  one start's strict triples with a birth needed go 2, 7, 32, 72 over rounds 3-6, none with every law needed; no
  two-layer candidate yet. Controls: G5, C6 read; the TWO-STACK 36-knot carrier passes the screen and the exact check
  (hit, every law needed).

Questions:
1. Is MET the right law for the task, and is FLOOR0 + CANCEL-OFFSHOOT the right primary setting? Name any trap in
   MET (IMPLIED closing, zero-fresh joins, the guard) that could make a hit an artefact, and the cheapest control for it.
2. The two-layer definition and screen: give a counterexample where a genuine two-layer hit (crossing reading) fails my
   screen (e.g. the top is bound only through correlations not carried by crossing bound triples), or argue none. Is
   "U holds all nine readings" the right analogue of "the blocks are the stage's distinctions"?
3. One-layer "every law needed" means every law of the whole stage; on grown stages laws far from the blocks are never
   needed, so it is near-impossible after round 1. Is there a better standard (the triple's carrier: the least set of
   laws whose own allowed set already binds; or every law within the connected part) that is not tuned to the answer?
4. Predictions to freeze, per form: (a) share of funded starts with a strict triple with a birth needed by round 6;
   (b) with every law needed (your standard from 3); (c) any two-layer screen candidate; (d) any two-layer hit.
   Give numbers or ranges, weakly held.
5. Ask for counterexamples and checks, not verdicts. Mark each claim's status.
