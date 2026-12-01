# Referee brief HOLDER-LAW-R1

For an independent referee. You are refereeing one closed study of this repository: `HOLDER-LAW-20261201-001`. It
takes rule Q (A235, A236), the record's growth law in which a one-parent birth also takes one of its parent's shared
distinctions, so holders can exceed two, in three forms (oldest or newest shared distinction; under the arity floor),
grows a seeded sample of census starts six rounds, and reads every stage of at most 22 distinctions for strict block
majorities bound by not-all-equal. It finds none at all on any stage read, and names the missing ingredient: a birth
holding an old shared distinction its parent does not hold.

**Your main task is to break the none**: recount on the stages read and on the ones not read (time-limited or cut off),
with your own code; check the advisor's lemma F4 that bounds the stages a hit with every law needed can lie on; check
that the strict search could have found a hit (the controls); and test the named missing ingredient (does a law with
that kind of birth make a strict first layer from a census start?).

## Your job

1. **Read the record.** `research/HOLDER-LAW-20261201-001/decision.md` states each claim; the code is
   `holder_law.py` with `research/ONE-RULE-20261130-001/strict_blocks.py` and the frozen engine
   `research/ONE-PARENT-REREAD-20261123-001/thread_checks/rule_q_engine.py`; the data `out/` and `out/first_pass/`; the
   advisor's answer `advisor/answer.md`. Read the TWO-STACK and STRICT-CLOSED referee reports. Read `AGENTS.md`
   ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
   `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`, `post/`) with code you write yourself in this
   folder. Do not import the author's `holder_law.py`, `strict_blocks.py`, `blocks.py` or `ringbond.py`; you may reuse the frozen rule Q engine if you say so and check it. For the growth itself, either reuse the earlier
   referee's independent `research/NAE-LAYER-20261127-001/referee-R1/growth_rule.py` or write your own. Say which, and
   what you checked it against.
3. **Press.** Take the points above and in the hand-off, then look for what neither lists:
   - a prediction judged kindly, or a threshold or reading changed after results were seen;
   - a count on a sample, a prefix or the author's own picked cases stated as general;
   - a "none", "every" or "is a function of" claim that almost nothing could have contradicted (count the cases that
     could have);
   - a control that could not have failed;
   - a difference that a simpler reading explains;
   - a headline, summary, guide passage or goals row that says more than the tables do;
   - earlier work in the program that already has the result: search with `python3 -B scripts/track.py objects`.
4. **Report.** Write `research/HOLDER-LAW-20261201-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether
     there is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**: what the study stood on is false; **Narrowing**: true only in a
     smaller scope or for another reason; **Not a block**: wording or credit), the exact sentence and file to change,
     and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/HOLDER-LAW-20261201-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 8 worker processes and 16 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. Time a small part at the exact configuration before any run. A run finishes in about an hour,
  two at the outside. Cut a longer one to a stated prefix or to a sample with a stated seed, and report what was not
  run as "not run". Use the repository's `.venv/bin/python`.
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
