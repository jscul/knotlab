# Drawing the old third among the payer's neighbours

**Question.** On the 47-original lower, credited closings thinned on running uppers under the registered A461 draw, whose old third is uniform over all present names (A428). Is the thinning the law's, or the uniform draw's? [Census](../RUNNING-CLOSINGS-20261207-001/decision.md)

**The neighbour third (a named weighting beside A428, not replacing it).** As in A461, each raw draw picks a uniform distinct held pair (a, b), offers the next fresh name with chance 1/10, and otherwise an old third. The old third is uniform among the names that share a knot with a or with b, the payer's own names excluded. An empty menu, a repeat or a refusal spends the draw. The archived whole-stage gate decides every offer. [Simulator](third_sim.py)

**Tapes.** Twelve on the 47-original lower, seeds 1 to 12: four from the bare lower (seeds 1 to 4) and eight after the ten archived births (seeds 5 to 12), each grown 3,200 accepted births so that the widths pass 1,200 names. The four stored uniform bare-lower tapes are regenerated with the same log: the uniform rule reproduces them exactly. Every attempted offer is logged per 250 accepted births by fresh or old, originals in the knot, originals in the payer, whether the third shares a knot with none, one or both payer names, and the gate's verdict.

**Reading.** The frozen RUNNING-CLOSINGS reader and its census (A464, unchanged, hashes in that study's frozen.sha256), with the same width bands. Credits re-closing the built pair (49, 52) on the after-ten tapes are counted apart.

**Decision rule.** The pooled ratio N(600,1200]/N(300,600] of credited closings, read by start (four bare against the uniform census's 0.39, eight after-ten against 0.62) with a bootstrap over tapes on each difference. At least 0.8 pooled reads as the thinning belonging to the uniform draw; at most 0.7 reads only as "the third is not the cause", never as "the law thins closings whatever the draw". The primary per-offer quantity is credited closings per original-pair offer by band.

**Frozen prediction (advisor).** The pooled ratio lies between 0.4 and 0.85, with credence about two in three that it is at most 0.8. The two-original class stays within 0.2 of 0.59. The share of new (not re-closing) credits is lower in both late bands than under the uniform draw. Accepted old writes with three original names are at least three times the uniform tapes' count.

**Compute.** Tapes take five to nine minutes, the census ten to twenty, one core and 4 GiB each, six at a time, registered as one batch.

**Scaffolds.** The neighbour third is a written rule (a named weighting) recorded in the register; the built lowers (A461) and the ten-birth start as before. Consulted with the advisor before freezing. [Consultation](../../docs/ADVISOR_HIVEMIND.md)
