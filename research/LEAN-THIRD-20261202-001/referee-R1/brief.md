# Referee brief LEAN-THIRD-R1

For an independent referee. You are refereeing one closed study of this repository: `LEAN-THIRD-20261202-001`. Under
the co-knotted-pair rule (GROW-COUNT-20261111-001, rule "free": each birth reuses a pair of distinctions an existing
knot holds, and is kept only while the not-all-equal law reads the stage faithfully under KNOTS-ALONE's `read_law_sat`),
it asks whether a three-layer crossing stage with no self-forcing set of laws (a set in which each law is forced by the
others) exists and can be grown from one knot. The PAIR-TOWER study proved that the plain height-3 substitution (343
laws) holds 48 eight-law self-forcing sets, so it cannot be grown. This study removes laws from that stage, and from
three-layer pools built on the PAIR-TOWER referee's leaner 35- and 40-law two-layer stages, in groups that leave no
removed law forced, until no self-forcing set remains, and then finds a birth order; it then prunes laws one at a time.
It claims:
- **the headline**: a 190-law three-layer stage grown from one knot (`out/min_lean_layered_40_3_keep_0.json`, built on
  the referee's 40-law stage), every prefix faithful under the registered gate, every birth legal under the pair rule,
  all 81 distinctions held, 40 of 49 first-layer and 7 of 7 second-layer crossing triples bound; the 40 bound
  first-layer crossings alone (not-all-equal imposed on them only) bind the 7 second-layer ones, which alone bind the
  top (six words); 64 laws needed at the top; 186 laws each needed for some crossing, and the other 4 kept because the
  rest forces them or because the rest would no longer be connected by shared pairs. It reads this as A339's layered
  form at three layers, not the strict form;
- from the plain 343-law substitution, only the joint form (247 laws; pruned, 158 to 169);
- that no stage binding all 56 crossing triples was grown (seeded searches stuck, not a proof);
- that the strict form of two layers was not found, and the four-law-cover carriers cannot be grown by the pair rule;
- that the advisor's 17-law recursion candidate is not faithful;
- rates under the registered census code (preliminary; if folded in by the time you start).

**Your main tasks.**
- **The grown stages.** Recheck the headline stage first, then the stages in `out/verify3_*.json` and a sample of the
  other `out/min_*.json` and `out/lean_*.json` stages with an order, with your own code: the registered gate on every
  prefix, pair legality of every birth, the top words, crossing triples bound by layer, readings covered, laws needed
  at the top, and what each other law is needed for.
- **The layered reading at three layers.** Is "the bound crossings alone bind the layer above" (`layered_check.py`)
  the right test of A339's layered form, and is it computed correctly? Should the 4 laws kept only by faithfulness or
  by shared pairs count against "every law needed for some crossing"?
- **The removal argument.** Is the condition in `third3.py` right: a sub-collection of the faithful 343-law stage is
  faithful exactly when it forces none of the laws it lacks on distinctions it holds, and removing a group of laws that
  the rest does not force keeps every earlier removal unforced? Is "no self-forcing set" correctly established (the
  largest self-forcing subset found by peeling is empty)?
- **The readings.** Are A339's three readings applied correctly? Does any grown stage meet a stronger reading than
  claimed, or a weaker one?
- **The stuck searches.** "Stuck" is a property of a seeded greedy search, not a proof: check that no claim says more.
- **The strict two-layer by-product** and the claim about the four-law-cover carriers of LAY-TWO (no two laws share a
  pair in any of the 16 layouts).
- **The 17-law check** (`rec17.py`).
- **Prior work:** search with `python3 -B scripts/track.py objects`.

## Your job

1. **Read the record.** `research/LEAN-THIRD-20261202-001/decision.md` states each claim. `README.md` describes the
   design (exploratory, not frozen). The code is `third.py` (the reader), `third3.py`, `core.py`, `lean.py`,
   `minimize.py`, `verify3.py`, `forward.py`, `relabel.py`, `rec17.py` and `census_rates.py`; the data is in `out/`
   (`out/invalid/` holds a first attempt that is not used, and why). Read PAIR-TOWER-20261202-001's `decision.md`,
   `order2.py`, `tower.py` and its referee's `report.md` and `spare_witness.json`; GROW-COUNT-20261111-001's
   pre-registration and census code (the rule and its gate); `docs/ASSUMPTIONS.md` A334 and A339; and the 2026-12-02
   entries of `docs/CORRECTIONS.md`. Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and
   the glossary at the end of `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim against the raw outputs (`out/`) with code you write yourself in this folder.
   Do not import the study's scripts. You may reuse the recorded engine `pm.py` and the registered gate
   (`read_law_sat`) if you say so.
3. **Press.** Take the points above, then look for what they do not list:
   - a "none", "every" or "any start" claim that almost nothing could have contradicted (count the cases that could
     have);
   - a control that could not have failed;
   - a proof step that uses more than its hypotheses, or a case it skips;
   - a headline, summary or goals row that says more than the tables do;
   - earlier work in the program that already has the result.
4. **Report.** Write `research/LEAN-THIRD-20261202-001/referee-R1/report.md`:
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

- **Where you write.** Only inside `research/LEAN-THIRD-20261202-001/referee-R1/`. Edit no other file. Do not commit,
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
