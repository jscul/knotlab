# Author brief: WEAVE-ROOTS-20261218-001

You are the author of a bounded study in the Prespatial Labs repository at /home/jscul/p-vs-np-contact-first, working for the
Claude thread that orchestrates it. Read AGENTS.md (standing rules, words, compute limits) and the glossary of
publication/knotlab/INTUITIONS.md first. Write only inside `research/WEAVE-ROOTS-20261218-001/` (and `/tmp` scratch). Do not
commit, do not edit any other file, and stop no other process. Cap every run with
`systemd-run --user --scope -q -p MemoryMax=12G ...`; time a small part first, keep each run under about an hour, and the
whole study under about three hours of compute. Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

## The question

The rough weave (an accretion law that grows a locally finite two-fold weave from one knot, with a closing weight set by hand,
scaffold A457 in docs/ASSUMPTIONS.md) has a late change in step radius near closing weight 3.747 to 3.748. At 3.748, step balls
about grown names had exponents 1.812 to 2.395, while seed-based readings and the discovery height windows failed the registered
quadratic grade. Direction 2 of `research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/decision.md` was deferred: **separate age
and root choice near 3.748** — match the step-ball readings about the seed and about grown roots on new independent tapes. If
they fall into one quadratic band on held-out tapes, that is a candidate for a plane-like growth (G1); if they stay apart, the
transition is recorded as a jump. The advisor ranks this as G1's one candidate whose law reads its own meetings (odds about
0.15 of a positive).

## Records to read first

- `research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/decision.md` and `...-001A/` (finding.md, design.md,
  preregistration.md, analysis.py, tabulate.py, the timing files): the fine-weight study, its code and its registered grades.
- `research/ROUGH-CLOSING-WEIGHTS-20261206-001A/finding.md`, `research/ROUGH-WEAVE-20261206-001/decision.md`,
  `research/ROUGH-JOINS-AND-CLOSINGS-20261206-001/decision.md`, and FIFTH-JOIN-TAIL-20261206-001: the law, the weights, the
  one-end proof, the earlier step-ball results. Find the growth code they used (search the experiments/ and artifacts/ folders
  named by those records) and reuse it unchanged; record its path and hash.
- docs/RESEARCH_GOALS.md G1 (around line 70 and line 139) and docs/ASSUMPTIONS.md A453, A454, A457.

## What to do

1. Write `research/WEAVE-ROOTS-20261218-001/preregistration.md` before any new run: the exact readings (step balls about the
   seed; about grown roots of stated ages; the radius windows; the quadratic grade as registered before, unchanged), the tapes
   (new seeds, disjoint from earlier ones, stated), the held-out split, the weights (3.748 and the two neighbours the earlier
   study used), the stop rule (one quadratic band on held-out tapes for both readings, or persistent separation), and
   predictions. Before freezing, consult the advisor with `/tmp/advisor/ask_opus.sh weave-roots <question.md>` (write the
   question under /tmp; it runs Opus 5.5 at max effort as John asked while Fable is at its limit; read the answer with
   `/tmp/advisor/wait.sh <ticket>` as a background command; one consultation, ask for counterexamples and checks and for the
   predictions it would freeze). Record what it said and what you adopted.
2. Time a small part, then run within the limits; if a full run would exceed an hour, cut to a prefix or a seeded sample and
   record the cut before running.
3. Write `research/WEAVE-ROOTS-20261218-001/finding.md`: the question, the frozen design, the results with exact numbers and
   file paths, what held and what failed among the predictions, the scaffolds (A457's weight above all), and what it means for G1
   in plain words (the glossary's words; no words from a space of two or three dimensions for the program's own objects; name
   the weighting whenever you say typical or rare). Keep raw outputs under the study folder.
4. Publication hold: say whether anything bears on SAT, factoring or cryptography.

Reply with a summary under 400 words: the result, the evidence class, the files, and anything the orchestrator must check.
