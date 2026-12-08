# Referee brief: READY-DEPTH-TWO-20261208-001

You are the independent referee for this study in /home/jscul/p-vs-np-contact-first. Write only inside
research/READY-DEPTH-TWO-20261208-001/referee-R1/ (your own code, results, logs; put the report text in your final
message, verdict first: confirmed / confirmed with fixes / refuted, then one section per claim, since you may not be able
to write report.md). Do not edit any other file, do not commit, do not stop other processes. Use the repository's .venv
python (pysat, numpy). Cap every run with `prlimit --as=8589934592`, keep each under 30 minutes, two cores at most (the
machine is shared and heavily loaded). Your checks must not import the author's modules; you may read the author's data
files and run the author's scripts only to compare outputs, saying so. Treat everything the author wrote as claims.

Read decision.md, finding.md, preregistration.md and probe.py's docstring first. The setting: one history (the A461 upper
weighting: uniform held pair, present third 9/10, fresh 1/10, whole-stage gate) read against its first W names; parts are
the credited depth-one closings of direction 1's frozen reader (parts/*.json.gz: output 'free', 'axes', 'word' (the lost
word; its letters but the last force the output to the opposite of the last letter), 'causes', 'operands', 'after_prefix').

Claims, in priority order:
1. **Ready writes are real under the stated test.** Pick at least eight distinct ready writes from probes/*.json.gz
   (checkpoint_result.ready) across at least three readings, rebuild each stage (histories/ via the base-reading rule in
   research/ONE-HISTORY-DEPTH-20261207-001/histories/prefix.py, read it but recompute yourself) with your own SAT code and
   check every step of the test: legal offer, gate (implement the whole-stage gate yourself: every written triple keeps its
   six mixed words, every other triple all eight), J with g prime and lost, panel exact, two separately necessary causes per
   side with the crossing, separateness of the parts.
2. **The zero elsewhere.** On one checkpoint with no ready write (e.g. law A seed 8, checkpoint 5) and one with ready
   writes, recount compatible pairs and ready writes with your own enumeration of pairs of live parts and legal thirds.
3. **The expected draws.** Recompute the chance per raw draw and the expected count per stretch from your own count of held
   pairs and widths and the raw draws in rawdraws/ (replay one seed yourself to check the raw draw index).
4. **The reader's verdicts.** Spot-check two reader verdicts in verified/ by running the frozen reader snapshot
   (research/ONE-HISTORY-DEPTH-20261207-001/reader/closings_snapshot.py; you may run it as a black box) to the checkpoint and
   probing the write.
5. **Positive control.** control.json: the archived depth-two writes (47/10, 139/10, 139/20) ready under your own test.
6. **A negative control.** Find a write that is a closing of two parts that should not count (for example parts sharing a
   cause, or a prime sub-word using one part only) and check the test refuses it.
7. **Overclaims** in decision.md and finding.md: anything beyond the evidence, "typical/rare/likely" without a weighting,
   computed claims stated as proved, and whether "ready" is kept apart from "paid".

Report what you could not check and why.
