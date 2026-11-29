# Referee brief SHORT-CAUSE-R1

For an independent referee. You are refereeing one closed study of this repository: `SHORT-CAUSE-20261128-001`.

The objects:
- **The bases.** The free-growth study (`GROW-COUNT-20261111-001`) grew patterns of three-place not-all-equal knots one
  knot at a time, keeping each knot only while the law read the pattern faithfully, under three rules (free; open, at
  most two knots on a pair; disc, also the knots at every distinction in one cycle or one path). Its 90 not-all-equal
  bases are archived in
  `artifacts/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.json` (field `T`). The
  study reads the 67 of more than four knots, each of 80 knots.
- **Shortcuts.** Steps apart are counted on co-knotted pairs. A bond is a set of distinctions whose projected allowed
  states pass the canonical K1–K3 test, and bond distance is the least size of a bond holding both, minus one. A
  shortcut is a pair whose bond distance is below steps plus one.
- **Cores.** For a bond F and one excluded pattern of F, a core is a minimal set of the base's knots that already
  excludes it, found by deletion in two orders.
- **What a core uses.** Two or more of its knots at a distinction at a cycle of fewer than six; its knots in two groups
  of a split distinction; three of its knots on one pair; its pairs holding a triple with no knot; a cycle of its pairs
  that is an unfilled cycle of the base (no GF(2) sum of the base's knots' cycles).

It claims:
- **By hand:**
  - item 2: no set of the base's knots that holds a shortcut's core is a patch of the endless six-regular weave
    (from the weave-heights study's Theorem 7, `WEAVE-HEIGHTS-20261118-001`, with steps counted in the patch);
  - item 3: on a faithful base there is no shortcut at two steps, and a three-step shortcut is a pair in a bond of
    four.
- **Gates (i)–(iv).** All hold: plain enumeration agrees with the pooled reader on the smallest base of each rule; all
  5,856 cores are minimal; no set of knots between a shortcut's core and the base's knots on its distinctions is a
  patch of the endless six-regular weave (274 cores tested only at the largest such set); no shortcut at two steps
  among 31,732 pairs.
- **P1 (frozen).** On the disc rule's bases, every core of every bond of four through a three-step shortcut (both
  deletion orders) uses a cycle of fewer than six. Held at 1,102 of 1,102 cores (194 shortcuts, 551 bonds), and at 812 of
  812 without the base seen before the freeze. Null cores use such a cycle at 119 of 718.
- **P2 (measured).** The README's table: under the free and open rules each of the five frozen departures is used
  more often by shortcut cores than by null cores, and none separates them.
- **After the run (not frozen, `posthoc.py`).**
  - Every one of the 5,856 shortcut cores uses two knots on a cycle of fewer than six knots around a distinction
    (whether or not the base branches there), a triple with no knot, or an unfilled cycle. Null cores do at 731 of
    2,007.
  - The 142 free cores outside the five frozen departures each take two knots on a cycle of four around a branching
    distinction.
  - The 5 disc bases without a shortcut are the 5 without a cycle of fewer than six; four of them have no distinction
    off the selvage.
  - The decision's intuitions cite the literature's systolic complexes (Januszkiewicz and Świątkowski, 2006) and the
    combinatorial Gauss–Bonnet theorem.

**Your main task is to break the hand items, the readers and the counts.**
- Check items 2 and 3 by hand: look for a counterexample to each, including to the use of Theorem 7 on a set of knots
  that is not the whole base.
- Rebuild the shortcuts on several bases of each rule with exact code of your own (for example, every pattern of every
  candidate set by satisfiability), including the bases with the most shortcuts, and check a sample of non-shortcut
  pairs too.
- Rebuild a sample of cores and check minimality, then rebuild what they use with code of your own. Pay particular
  attention to the labels at split distinctions and to the unfilled-cycle test.
- Check whether the null (up to 30 non-shortcut three-step pairs per base, a least bond of five among distinctions
  within two steps, seed 1000 + seed) is a fair comparison for P2, and whether any P2 sentence says more than the
  counts.
- Check the readings chosen after the run the same way, and say whether the decision keeps them apart from the frozen
  result. Check the literature claims in the intuitions (the definition of a systolic complex, and that its balls are
  geodesically convex).
- Say whether the headline says more than the evidence, given one archived growth, its 80-knot cap, one excluded
  pattern per bond and two deletion orders.

## Your job

1. **Read the hand-off.** `research/SHORT-CAUSE-20261128-001/decision.md` states each claim, and `README.md` holds the
   design, the frozen predictions, the review and the results. The code is `shortcause.py`, and `posthoc.py` for the
   readings chosen after the run. The outputs are `summary.json`, `gates.json`, `bases.json`, `posthoc.json`,
   `rows.jsonl.gz` and `null.jsonl.gz`.
   - Read the weave-heights proof (`proofs/WEAVE-HEIGHTS-20261118-001A/WEAVE-HEIGHTS-20261118-001A-P001_heights/proof.md`)
     and the free-growth study's record (`research/GROW-COUNT-20261111-001/`).
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim with code you write yourself in this folder. Do not import `shortcause.py` or
   `posthoc.py`;
   you may use pysat and knotlab's `check_knot`. In particular check:
   - the shortcuts on a sample of bases of each rule;
   - the cores' minimality and what they use;
   - P1's every-bond scope on the disc rule;
   - the gates' claims.
3. **Press.** Take the points above, then look for what neither lists:
   - a prediction judged kindly, or a threshold changed after the results were seen (compare the freeze commit
     `dffa62ab0` with the closing one);
   - whether the counting (one per unordered pair per base) is stated wherever a count is given;
   - a headline, summary, notebook entry, goals row or assumption entry that says more than the tables do;
   - earlier work. Rerun `python3 -B scripts/track.py objects-gate research/SHORT-CAUSE-20261128-001/README.md`, plus
     one objects search of your own and a full-text search.
4. **Report.** Write `research/SHORT-CAUSE-20261128-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether there
     is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/SHORT-CAUSE-20261128-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 4 worker processes and 8 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. The study's own run took 602 seconds on one thread. Use the repository's `.venv/bin/python`. Run
  computations in the foreground and do not end your session while one of your own computations is still running.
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
