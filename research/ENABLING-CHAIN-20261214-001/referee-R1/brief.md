# Referee brief: ENABLING-CHAIN-20261214-001 (is an "enabling" product more than the part its six is issued into?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/ENABLING-CHAIN-20261214-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules; reuse your own referee code (research/DEEPER-RULES-20261214-001/referee-R1/,
research/THREE-INPUTS-20261214-001/referee-R1/ and R2/).

**Context.** In DEEPER-RULES your report found one "product of the gate itself" that enables the next permission (seed
120: H = (34, 335) paid in 27 histories, its rival (339, 342) elsewhere; (334, 351) legal in all 27 and refused when the
rival is paid there). This study searched for two such steps in a row, each reading a new gadget
(code/chain.py, results/chain_ref_any_step1_any.json: with any rival legal in every history, 1,386 of 1,402 rivals give 72
strictly enabled step-two candidates each). The advisor argued (by hand) that a payment never adds a meeting between two
names present in both arms, so "enabled" is decided by which part the step's six is issued into, and any rival lying in
another part passes. `code/artifact_check.py` (results/artifact_check.json) finds: in all 27 histories of seed 120 the
rival (339, 342) was not in 334's part before the payment; and for 40 sampled rivals of this study, no step-two candidate
has the rival in its old name's part in any history where it is legal.

Check and press:
1. **The lemma.** Is it true that, under the eight-name law, paying a pair never makes two names that are unpaid in both
   arms (the gate arm and the rival arm) meet in one arm and not the other, except through the part into which the new
   six is issued? State it exactly and prove it or give a counterexample (literal check on small histories). In
   particular: can a pair (u, z), u in the new six and z an old name, be legal after the gate and refused after a rival
   that lies in z's part?
2. **The two cases.** Confirm or refute the artifact check for seed 120 and for the sampled step-two candidates, on your
   own engine.
3. **Reading.** If the lemma holds, is "a product enables the next permission" anything more than "the six sits with its
   parents"? Is a chain of genuine enabling steps then impossible by proof, or only unseen? Say which, with what you
   checked. No "cannot" without proof.
4. **Words.** The glossary's words; no words from a space of two or three dimensions for the program's objects.

Verdict first; report what you could not check; the publication hold applies.
