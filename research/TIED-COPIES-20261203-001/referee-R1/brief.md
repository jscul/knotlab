# Referee brief TIED-COPIES-R1

For an independent referee. You are refereeing one closed study of this repository: `TIED-COPIES-20261203-001`, an
exploratory study bounded to one question. A paper (a claimed counterexample to the invariant subspace problem; not
checked, inspiration only) builds a tower in which each stage is copies of the stage before plus a small change tying
the copies, so that no part stands apart. The study asks our version: in the tower of copies the copying law grows
(COPY-COVER, R^h from a first cover R), add a change at a height that ties copies of the layer beneath; does the stage
stay strict (every knot needed at the top, every crossing bound), is it then true that no part stands apart (readings
defined in `proof.md` and A348 of `docs/ASSUMPTIONS.md`), and can a growth law carry the tie up a height?

It claims (`decision.md`, `proof.md`):
- **Proved.** Proposition 1: in every stage the registered gate accepts, the rest never restricts a single knot.
  Lemma 2 (an autarky) and Corollary 3. Lemma 6: for a set C of first-cover laws whose outside slots have a
  two-colouring giving every other law two outside slots of different colours, in every stage whose knots each descend
  from one first-cover law, the rest never restricts the knots descending from C and their crossings' need sets stay
  in them; `slots.py`'s table (P6, S6 pairs; F5 copies; C7's (1,4,7) copy). Proposition 7: in P6^h and S6^h every copy
  under a first-cover law is never restricted by the rest.
- **Computed.** No single exchange off its copy stays strict (24,192 at height 2, P6); a pair of copies sharing two
  blocks resampled under W_shrink is strict in 200 of 200 (64 through the gate); the whole-layer samples (P6, S6, F5,
  C7); joining knots: 0 strict under W_shrink (1,100 P6, 300 S6), 16 strict, gate-passing, one-work-group stages under
  W_near (P6), each binding exactly six reading triples and each keeping 1 to 4 copies the rest never restricts; one
  height up, the copying law never strict (top free in all 16 joined stages; 0 of 64 tied pairs), the written
  substitution 15 of 16 strict and 5 with one group (43 of 64 from tied pairs), new joining ties at height 3 no strict
  one-group stage (100 + 100 samples).
- **Interpretation.** Whether "no part stands apart" holds depends on the reading; the tie is not carried by the
  copying law; on what was tested the change must be written in.

**Your main tasks.**
- **Rebuild** with your own code: the stage R^2 and its readings (block majorities, crossings, top bound, every knot
  needed, need sets), the registered gate (you may reuse `read_law_sat` if you say so), and the one-way test "the rest
  never restricts a part". Replay: the exchange count; 30 pairtie samples; all 16 joined stages from the saved knot
  lists (`out/near_*.json`, rows listed in `out/joined_*.json`): strictness, gate, one work group, which copies are
  unrestricted; their height-3 substitution and copying stages.
- **The proofs**: Proposition 1, Lemma 6 (its hypothesis "every knot descends from one law", and whether crossings
  need it too), Proposition 7 (the renaming when the copy's group-2 distinctions are shared with another pair's copy).
  Check `slots.py`'s table by your own enumeration.
- **The readings**: is A348's choice fair; is the one-way reading a fair carry-over of the paper's notion; does the
  work reading's nesting make heights 3 and up a height-2 fact; does any summary say more than the rows (in particular
  "the copies copy the hole", "no growth law here carries the tie up a height by itself", the W_shrink zeros given that
  every strict stage lies in its support).

## Your job

1. **Read the record.** `research/TIED-COPIES-20261203-001/decision.md`, `proof.md`, `README.md`, the code, the data in
   `out/`; it uses TAKE-UP-20261202-001's `controls.py` and `takeup.py` and COPY-COVER-20261202-001's records. Read the
   advisor's entries on this study in `docs/ADVISOR_HIVEMIND.md` (views to check, not results).
2. **Recount.** Check every listed claim against the raw outputs with code you write yourself in this folder. Do not
   import the study's scripts.
3. **Press.** A claim almost nothing could have contradicted, a control that could not have failed, a summary that says
   more than the rows, earlier work that already has the result.
4. **Report.** Write `research/TIED-COPIES-20261203-001/referee-R1/report.md`: the verdict first (**Confirmed**,
   **Confirmed with fixes** or **Refuted**, and whether there is a **Block**); what holds with your counts; the fixes,
   each with its verdict (**Block**, **Narrowing**, **Not a block**), the sentence and file to change and the evidence;
   what was not run; how it was checked. Keep it short; put counts in JSON beside it.

## Rules

- **Where you write.** Only inside `research/TIED-COPIES-20261203-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 8 worker processes and 16 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. Time a small part at the exact configuration before any run. A run finishes in about an hour,
  two at the outside. Cut a longer one to a stated prefix or to a sample with a stated seed, and report what was not
  run as "not run". Use the repository's `.venv/bin/python` (it has z3 and pysat).
- **Independence.** Another agent drafted and closed the study. A refutation is as welcome as a confirmation. Do not
  soften a finding, and do not invent one.
- **Words.** Use the glossary's words: distinction, knot, shared distinction, loose distinction, sample, weighting.
  Say "knot". Do not name the program's own objects by words from a space of two or three dimensions. Never call
  anything typical, rare or likely without naming its weighting. Do not use a study label or a start number without
  saying what it is.
- **No names of AI models, agents or tool versions** in any file you write.
- **Publication hold.** If anything you find would amount to an efficient general method for SAT, factoring or
  breaking cryptography, write nothing about it in the repository and say so in your final message only.
- **No claims** about physics, minds, living things, time or space from this work.
