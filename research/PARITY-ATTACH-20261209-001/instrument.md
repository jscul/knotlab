# Can the 12-name parity stage attach to a growing history, and how often do the laws grow a fixed parity?

**Question.** The parity-stage study found a stage of 21 knots on 12 names (20 suffice) that passes the archived gate and gives four names exactly the even words. Its parity class is a fixed exclusive-or of four names with every part free, and the pair law can grow it one write at a time. The walk-law recurrence result (SELF-LAYER-LAW, refereed; PATTERN-RATE) says every *attachable* pattern is written infinitely often, almost surely, under the walk law. Is this stage attachable, does it attach inside real growing histories under both laws, and how often do the laws grow a fixed parity by themselves? [Parity stage](../PARITY-STAGE-20261208-001/finding.md) · [Recurrence proof](../SELF-LAYER-LAW-20261208-001/proof.md)

**Part 1: attachability, exact.** [Search](attach.py)

A pattern H on an entrance pair (y, z) is attachable (the proof's definition) when:
- (i) every prefix is faithful by itself;
- (ii) no pair of other names is knotted with both y and z;
- (iii) each write pays a held pair (or the entrance pair) and has a fresh third or an old third reached by a route of partners through the pattern's names.

Every entrance pair and every order is searched, on these stages: [Stages](stages.py)
- the 21-knot stage;
- its 20-knot form;
- up to 10 further 12-name even stages from the referee's encoding with lex-leader symmetry, and up to 5 with lex-leader on outside names only (another symmetry choice);
- the first 13-name even stage (another size).

Each enumeration mode is capped at 45 minutes.

**Part 2: planted on growing histories.** [Plant](plant.py) · [Driver](plants.py)
- **The exterior.** A stored history cut at 300 or 600 births: walk-law seeds 1, 3, 4, 6 and law-A seeds 0, 2, 6, 8, all at 9/10.
- **The launch.** As in SELF-LAYER-LAW's planted control: a fresh name y on the pair of the last fresh birth, then z on (a, y).
- **The plant.** The stage's attachable order on (0, 3), both forms, on every exterior. Every attachable entrance pair of both forms is also planted on walk seed 1 and law-A seed 0 at 300 births.
- **The checks.** Each write must be admitted by the gate on the whole stage, pay a held pair, and under the walk law have its route. After the plant, the whole stage's forced exclusive-ors must be exactly one, on the images of the four names.
- **The chance.** The product of each write's draw probability is a lower bound on the chance that the next births after the launch are exactly the pattern.

**Part 3: how often the laws grow a fixed parity by themselves.** [Sample](sample.py)
- **The sample.** 400,000 histories per law from the single knot (seeds 0 to 399,999), at 9/10, each to 150 births.
- **The reading.** Each final stage's forced exclusive-ors, read exactly. A prefix allows every state the whole allows, so a parity fixed anywhere is fixed at the end.
- **Stalled histories** (the four triples on the first four names) fix a parity trivially, with every triple written. They are counted apart.

**Decision.** Reported, not tested:
- the attachable entrance pairs per stage;
- the plants that pass;
- the chance bounds;
- growing histories with a fixed parity per law, with a rate bound if none (three over the count).

"Cannot attach" for any stage or pair is reported as unverified until refereed.

**Seen before the freeze.**
- The 21- and 20-knot stages are attachable on 32 and 30 of 66 entrance pairs, (0, 3) among them.
- One plant on walk seed 1 at 300 births passed with exactly the class fixed, chance bound 10^(−78).
- 200 histories per law at 150 births: every fixed parity found was a stalled history's.

**Scaffolds.**
- **The start knot and launch** (exteriors, births, entrance pairs: varied).
- **The size cap** (12 and 13 names).
- **The symmetry clauses** of the encoding (two choices).
- **The sample's length** (150 births) and seeds.

**Frozen predictions (the advisor's, from its review of the 12-name stage).**

| Prediction | Credence |
|---|---:|
| The 20-knot stage passes the gate with the class and its order | 0.93 (held, before the freeze) |
| The planted control passes with exactly one fixed parity | 0.90 |
| The four-name parity is the stage's only fixed parity | 0.75 (held, before the freeze) |
| A fixed parity in 10^6 short histories (here 4 × 10^5 per law at 150 births) | 0.15 |
| The exact chance of the stage as the first writes under either law below 10^(−15) | 0.85 |

**Compute.** About 0.03 seconds per sampled history, so 400,000 per law on 14 cores takes about 30 minutes. The enumerations are capped at 45 minutes; the plants take seconds each.
