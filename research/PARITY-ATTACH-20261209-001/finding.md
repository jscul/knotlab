# The 12-name parity stage is attachable, so on a history that does not stall the walk law fixes four-name full parity classes almost surely; no sampled history grew one by itself

**Every gate-passing stage found that gives four names a full parity class is attachable in the sense of the walk-law recurrence result, on exactly the pairs its knots hold.** A four-name implied knot (constrained as a whole, every part free) missing four pairs is a full parity class.
- **What this gives (by the refereed theorem).** Under the walk law (A477), on a history that does not stall (chance 689/1175 at 9/10), every attachable pattern is written infinitely often almost surely, and roots completed copies at a positive lower share of names (SELF-LAYER-LAW and PATTERN-RATE, both refereed). So fixed four-name parities form almost surely, without bound.
- **The class is permanent.** At a copy's completion no knot lies inside the four names, and the gate then refuses every first knot inside them. A knot on three of them would take a word from a fourth, unwritten triple. So the four names keep exactly the eight even words, every part free, on every later stage (the referee's argument, checked on the stage and on two planted stages).
- **It can be planted inside stored growing histories under both laws.** After a launch on 8 walk-law and 8 law-A exteriors (300 and 600 births), on every attachable entrance pair of the two base forms, all 152 plants pass. Every write is admitted by the archived gate on the whole stage, and afterwards the whole stage fixes exactly one exclusive-or, on the four names.
- **No sampled history grew one by itself.** 400,000 histories per law, each to 150 births, fix no parity except a stalled history's trivial one. That bounds the rate below about 1.3 × 10⁻⁵ per growing history by 150 births (one-sided 95%, per law).

All of this is computed with no reader; the "almost surely" is the refereed theorem applied to the exactly computed attachability. Refereed (confirmed with fixes; the referee reproduced every attachability verdict, 12 plants and 8,000 sampled histories with its own code). [Instrument](instrument.md) · [Analysis](analysis.json) · [Attachability](attach.py) · [Plant](plant.py) · [Sample](sample.py) · [Referee](referee-R1/report.md)

**Part 1: attachability, exact, on every entrance pair.**
- **The stages.** 16 stages were found, by capped enumerations. They are 6 up to relabelling:
  - the 21-knot stage (7 copies);
  - its 20-knot form (2 copies);
  - two 22-knot stages;
  - another 20-knot stage (3 copies);
  - one 13-name stage of 25 knots.

  The second symmetry choice (lex-leader on outside names only) produced no stage new up to relabelling. The 13-name stage is genuinely another size: it contains no 12-name parity stage.
- **Attachable exactly when held.** On every one of them, the attachable entrance pairs are exactly the pairs some knot holds: 30 to 39. A pair in no knot cannot be an entrance pair, since the first write must pay it. Every held pair attaches, and the search never had to backtrack.
- **What attachable means.** A pattern H on an entrance pair (y, z) is attachable when:
  - every prefix is faithful by itself;
  - no pair of other names is knotted with both y and z;
  - each write pays a held pair (or the entrance pair) with a fresh third, or an old third reached by a route of partners through the pattern's names.

  The route condition never binds separately: a pattern that pays held pairs stays connected through partners.
- **Which choices matter.** Attachability depends only on the stage and the entrance pair, so it is exact. The 16 exteriors do not test it: they test the theorem's admission step and the class on the whole stage.

**Part 2: planted on stored growing histories.**

| Law | Plants | Every write admitted | Exactly the class fixed after | Chance per launch, at least |
|---|---:|---:|---:|---|
| Walk law (seeds 1, 3, 4, 6; 300 and 600 births) | 76 | 76 | 76 | 10⁻⁸⁴ to 10⁻⁷³ |
| Law A (seeds 0, 2, 6, 8; 300 and 600 births) | 76 | 76 | 76 | 10⁻⁹⁸ to 10⁻⁸³ |

- **The launch.** A fresh name y on the pair of the last fresh birth, then z on (a, y), as in the self-layering study's planted control. Its two offers were admitted on all 152.
- **The chance.** Given the launch, the chance is at least the product of the draw chances along the plant. These are lower bounds for the stricter event that no exterior birth intervenes, and they fall with the exterior's size (each fresh write is (1 − b) over the number of held pairs). The advisor estimates the attempt's own race product, free of the exterior's size, at about 10⁻³²; that is unverified.

**Part 3: the sample.**

| Law | Histories | Stalled | Growing | Growing with a fixed parity | Mean names (growing) |
|---|---:|---:|---:|---:|---:|
| Law A | 400,000 | 177,810 | 222,190 | 0 | 56 |
| Walk law | 400,000 | 165,739 | 234,261 | 0 | 66 |

- **Stalled histories.** A stalled history has only the four triples on names 0 to 3, which allow the six words of weight two. That is a fixed parity with every triple written: not the full even class, and not an implied knot.
- **The stall counts agree with the exact chances.** 486/1175 for the walk law and 81/182 for law A (the referee's enumeration), within one standard deviation.

**The advisor's frozen predictions.**

| Prediction | Credence | Outcome |
|---|---:|---|
| The 20-knot stage passes with the class and its order | 0.93 | holds (before the freeze) |
| The planted control passes with exactly one fixed parity | 0.90 | holds (152 of 152) |
| The four-name parity is the stage's only fixed parity | 0.75 | holds (before the freeze) |
| A fixed parity in the short-history sample (frozen for 10⁶; run on 8 × 10⁵) | 0.15 | did not occur in any growing history |
| The exact chance of the stage as the first writes below 10⁻¹⁵ under either law | 0.85 | undecided: only lower bounds were computed |

**Not shown.**
- **A rate.** The theorem gives a positive lower share of names under the walk law; the sample bounds the rate below about 1.3 × 10⁻⁵ per growing history by 150 births. Neither gives the number.
- **Law A.** Under law A the plants pass, so a fixed parity is legal, but it is not shown to recur. The advisor reads the refereed race bound as making a protected attempt of this order improbable after name 300 (about 10⁻⁹ in all); that is unverified.

**Cost.** The sample took about 40 minutes on 14 cores (about 9 core-hours); the enumerations under 45 minutes; the plants and the search seconds each.
