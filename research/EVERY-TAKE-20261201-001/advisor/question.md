Advisor consultation for `EVERY-TAKE-20261201-001` (nothing frozen; short and concrete, please). Read
docs/ADVISOR_HIVEMIND.md first, then:
- research/ONE-BLOCK-20261201-001/decision.md and its referee report referee-R1/report.md with referee-R1/pattern.md
  (the paired-birth pattern under the newest choice gives the sign, two strict bound triples sharing exactly one block
  with the other four apart, and never a fourth compatible crossing triple at any length);
- research/OUTSIDE-TAKE-20261201-001/decision.md (the meeting rule MET, five forms; first-layer rates set by the choice);
- research/OUTSIDE-TAKE-20261201-001/out/sign_needed.json (every crossing binding needs a sign pair; at least four
  triples);
- the draft research/EVERY-TAKE-20261201-001/branch_take.py and the engine's chooser hook (pm.py lines 905-935).

Task (coordinator's go-ahead): remove the convention that picks which eligible shared distinction a birth takes. Let
every eligible take branch, count histories under a named weighting and test a second one, and ask whether any history
reaches a fourth compatible crossing triple (through a sign pair) or a binding one layer up. If none, the line stops.

Draft design:
- Law: MET, FLOOR0, cancellation with offshoots, release (the registered settings); only the choice is replaced.
- W1: each eligible distinction equally likely, independently at each take. W2: in proportion to its holders at the
  start of the round. (Exhaustive enumeration of all histories explodes; a pilot shows 10 to 44 branch points by
  round 10.)
- Population: the 1,000 census starts of the outside-take sample (seed 20261202), 10 histories each per weighting,
  plus the 15 starts where the newest choice gives the sign, 100 histories each; rounds 1 to 12; read rounds 6 to 12
  (stages up to 127 distinctions; 120-second limit). A pilot history costs about 1 second.
- Readings: strict bound triples; sign pairs; on sign stages the seeded exhaustive search (largest compatible set
  through a sign, any binding set).

Questions:
1. Is the weighting pair right, or is there a better second weighting that is not tuned (for instance uniform over
   distinct resulting stages, or exhaustive enumeration to a small depth)? Is anything in the engine still a convention
   (the order of births, names, the cancellation rule) that would quietly choose?
2. Could a fourth compatible triple occur WITHOUT a sign pair in the set and still matter? Is "through a sign pair" the
   right hit, with "any binding set" as the rung?
3. Predictions to freeze, per weighting: share of histories (and of starts) with (a) a strict bound triple with a birth
   needed by round 12, (b) a sign pair, (c) four compatible triples through a sign, (d) a binding set. Numbers or ranges,
   weakly held.
4. Give counterexamples and checks, not verdicts. Mark each claim's status.
