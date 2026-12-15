# Referee brief: DEEPER-RULES-20261214-001 (can a jointly allowed birth's products do it again?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/DEEPER-RULES-20261214-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules (research/DEEPER-RULES-20261214-001/code/*.py); reuse your own referee code from
research/THREE-INPUTS-20261214-001/referee-R1/ and referee-R2/ and research/SELF-ORGANIZE-20261214-001/referee-R1/ (the
study's main engine is your KEPT-CHANGES law.py, so it is not independent; your literal solver and incidence engine are).

**The study.** Read context.md, instrument.md, results.md and decision.md (if present). The histories now diverge: a
gate is "paid" when each matched history pays it where it is legal and a fixed rival (legal there) where it is not; both
issue the same six names. Claims:
1. Level two (results/levels_ref_g2_g2_two_gates.json; base = THREE-INPUTS' four-as-two-pairs tape, results/gadgets_base_2.json):
   after paying G1 = (7,13) [rival (22,23)] and G2 = (19,21) [rival (24,25)], the pair (20,219) is legal exactly when G2
   holds and G1 does not; (26,219) exactly when G1 does not. Not monotone in the contributions, so no shared sequence gives it.
2. Levels three and four (results/levels_ref_g3_g3_four_levels.json; three-gadget base results/gadgets_base_3.json, 64
   histories): gates G1 (7,13), G2 (19,33), G3 (25,31), then Q = (20,327) = "G2 and not G1", then R = (328,36) = "G3 and Q";
   after R, (36,37) reads "G2 and not R".
3. An automatic rule (code/auto.py) continues the chain for up to eight further levels in most seeds when rivals pay two
   names of one gate-issued six, and rarely starts with arbitrary rivals (results/auto_ref_*.json).
4. The chain only recombines the three level-one values.

Check and press:
1. **Literal replay** of claim 1 (16 histories, all births including the divergent ones) and as much of claim 2 as your
   tools reach (64 histories), from the eight-place primitive; your incidence engine for the rest and for a few
   automatic chains.
2. **Reading.** Is "a level-two permission reading two level-one permissions" a fair description, given that the
   paying rule is supplied (the histories pay different births by our rule)? Is the "not G1" part just the rival's
   names showing which birth was paid (an indicator of the comparison rule), or a property of the law? Does the
   divergent birth's choice of rival decide the rules? Is there a parity explanation (in the style of your parity_proof.md)?
3. **"Same recipe unchanged."** Is one paid birth per level, with the next gate read off, fairly called an unchanged
   recipe? What does the rival-rule comparison say? Is the honest summary that depth grows while the information stays
   at the three level-one bits?
4. **Words.** The glossary's words; no words from a space of two or three dimensions for the program's objects.

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check. Never call anything typical,
rare or likely without naming the weighting. The publication hold applies.
