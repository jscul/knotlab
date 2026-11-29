# Referee brief EVEN-BOUND-R1

For an independent referee. You are refereeing one closed study of this repository: `EVEN-BOUND-20261129-001`. Its main
claim is a proof, and your first task is to check it.

The objects:
- **Knots and bonds.** Three-place not-all-equal knots on binary distinctions. A bond is a set of distinctions whose
  projected allowed states pass the canonical K1–K3 test: constrained as a whole, every proper subset free, some state
  allowed. Steps apart s(x, y) is the distance in the pair graph. Bond distance b(x, y) is the least size of a bond
  holding both, minus one. A shortcut is a pair with b below s + 1.
- **An even patch.** Knots connected through shared pairs; every pair in at most two knots; the knots at each
  distinction one cycle or one path; Euler count 1; every distinction whose knots form a cycle at an even count of six
  or more.

It claims:
- **The proof** (`research/EVEN-BOUND-20261129-001/proof.md`). On every even patch, every bond holding two distinctions
  has at least s + 2 members, so the law has no shortcut. It extends the refereed weave-heights proof
  (`proofs/WEAVE-HEIGHTS-20261118-001A/WEAVE-HEIGHTS-20261118-001A-P001_heights/proof.md`) by Lemmas A (a disc), B
  (flag), C (three classes) and an adapted Lemma 5 (no level knot), reusing the rest word for word. Section 6 shows that
  neither half of the condition can be dropped.
- **The frozen checks.** All seven gates hold, and so do P1 to P3. No shortcut was found on the 38,862 even patches from
  2 to 13 knots, on 1,720 seeded ones of 16 to 23 knots, or on 40 grown ones. Every lemma check and faithfulness hold
  on all of them, and Proposition 3 agrees with the truth table on 2,095,906 sets. P4 (measured): among wheels with
  added knots, only the cycle of seven reads short.
- **Two corollaries added at close** (decision.md, not frozen): every even patch is read faithfully; and a ruler test at
  any depth refuses no knot that keeps the pattern even, so the law's own reading cannot single out six.

**Your main task is to break the proof, then the checks.**
- Check every step of Lemmas A, B, C and 5:
  - the closed case in A;
  - Schoenflies and Gauss–Bonnet in B, including curves along the selvage;
  - the homotopy step in C;
  - the a′/b′ step in 5, including a selvage distinction.
- Check whether any step reused "word for word" silently uses the endless six-regular weave, the plane or the count of
  six.
- Check the citations' hypotheses: the bridged-graph theorems (Chepoi; convex balls; the triangle condition),
  three-colourability, and Thurston's height functions.
- Search for a counterexample beyond the checks: larger even patches, several counts above six sharing pairs, and
  selvage distinctions with many knots.
- Rebuild the exhaustive count and a sample of readings with code of your own. Check the canonical code, the
  enumeration's reach, the truth-table reader, the lemma checks and the growth rule.
- Check the two corollaries' short proofs (decision.md).
- Say whether the headline and the "What it adds" paragraph say more than the proof, and whether any claim of novelty
  is too strong.

## Your job

1. **Read the hand-off.** `research/EVEN-BOUND-20261129-001/decision.md` states each claim, `proof.md` holds the proof,
   and `README.md` holds the design, the frozen predictions, the review and the results. The code is `evenbound.py`. It
   imports the kept-ruler study's `research/KEPT-RULER-20261128-001/keptruler.py` and the free-growth code
   `experiments/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.py`. The outputs are
   `gates.json`, `summary.json`, `patches.json.gz`, `wheels.json.gz` and `grown.json.gz`.
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check the claims with code you write yourself in this folder. Do not import `evenbound.py`; you may use
   pysat, networkx and knotlab's `check_knot`.
3. **Press.** Take the points above, then look for what neither lists:
   - a prediction judged kindly, or a threshold changed after the results were seen (compare the freeze commit
     `e6f490793` with the closing one);
   - whether the counting is stated wherever a count is given;
   - a headline, summary, notebook entry, goals row or assumption entry that says more than the proof or tables do;
   - earlier work and the literature: is the theorem, or a close form of it, already known? Rerun
     `python3 -B scripts/track.py objects-gate research/EVEN-BOUND-20261129-001/README.md`, plus one objects search of
     your own and a literature search.
4. **Report.** Write `research/EVEN-BOUND-20261129-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether there
     is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/EVEN-BOUND-20261129-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 4 worker processes and 8 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. The study's own run took 1,811 seconds with four workers. Use the repository's `.venv/bin/python`.
  Run computations in the foreground and do not end your session while one of your own computations is still running.
- **Independence.** Another agent drafted and closed the study. A refutation is as welcome as a confirmation. Do not
  soften a finding, and do not invent one.
- **Words.** Use the glossary's words: distinction, knot, shared distinction, sample, weighting. Say "knot". Do not
  name the program's own objects by words from a space of two or three dimensions, except the literature's names, each
  marked once as the literature's. Never call anything typical, rare or likely without naming its weighting. Do not
  use a study label or a start number without saying what it is.
- **No names of AI models, agents or tool versions** in any file you write.
- **Publication hold.** If anything you find would amount to an efficient general method for SAT, factoring or
  breaking cryptography, write nothing about it in the repository and say so in your final message only.
- **No claims** about physics, minds, living things, time or space from this work.
