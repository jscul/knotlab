# Referee brief: THREE-INPUTS-20261214-001 (can one later permission need three contributions?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/THREE-INPUTS-20261214-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules (research/THREE-INPUTS-20261214-001/code/*.py, research/SELF-ORGANIZE-20261214-001/code/*.py);
you may reuse your own earlier referee code in research/{SELF-ORGANIZE,KEPT-CHANGES,SECOND-KIND}-20261214-001/referee-R1/
(your literal solver literal_histories.py and incidence engine sample_engine.py of SELF-ORGANIZE are the natural tools;
note the study itself used your KEPT-CHANGES law.py as its second engine, so it is not independent here).

**The study.** Read context.md, instrument.md, results.md and decision.md (if present). Claim: under the eight-name law,
for every k from 3 to 12 there is a legal common order on 2^k matched histories (k contributions, each grown way A or
B by two inside births; names matched by swapping u4 and v1) in which one later birth (the probe) is legal in every
history except all-B; so each of the k contributions is decisive at all-B. The tapes are produced by code/tree.py
(prelude) and code/general.py (joins in a cycle, four-birth narrowing of every join six but the first, three births
inside the first, then the probe); results/tree_ref_B_*.json and tree_law3_B_*.json hold them with the probe and the
count of histories where it is legal. Variation C gives no dependence (results/tree_ref_C_3_4_5_6.json). A random
structured search found no joint control (results/search_*.json, k2_s1.out, k3_s2.out).

Check and press:
1. **Literal check.** From the eight-place primitive itself (odd weight or the two constant words; missing iff no
   filling of paid names; two names meet iff a missing word and its two-flip are both missing), replay the k = 3 tapes
   on all 8 histories: every common birth legal in every history, and the probe legal exactly in the seven histories
   other than all-B. Then k = 4 (16 histories) and as far as your tools reach; your own exact engine for larger k.
2. **The mechanism and a proof.** The study's reading: the probe's pair sits in the closure of the first join's six;
   while some contribution allows both parities that closure keeps both and the pair meets; once all contributions have
   narrowed and every other block of the part allows one parity, it is cut to the part's parity and divides. Is that
   right? Can you prove the construction works for every k (induction on k, or a direct parity argument), or find the k
   where it fails? Does it contradict the prior lemma research/PRODUCTIVE-CHOICES-20261214-001/binding/common.md (at most
   two inputs read along a common sequence when an untouched mixed spare of three names remains)? Is that spare absent
   here, as the study says?
3. **Reading and scaffolds.** Is "a later permission needs k contributions" fairly stated by an all-but-one pattern (each
   decisive only at all-B)? Do the matched histories control names, competing births and physical history as the owner
   asked in the previous study? Which choices does the result depend on (prelude, seed names 7 and 8 unpaid, join
   cycle, narrowing pattern, probe position, variation pair)? The variation C result: is the effect then about the
   contributions' narrowing bits, as the study says?
4. **Words.** The glossary's words; no words from a space of two or three dimensions for the program's objects.

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check. Never call anything typical,
rare or likely without naming the weighting. The publication hold applies.
