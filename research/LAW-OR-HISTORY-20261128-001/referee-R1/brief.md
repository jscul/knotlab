# Referee brief LAW-OR-HISTORY-R1

For an independent referee. You are refereeing one closed study of this repository: `LAW-OR-HISTORY-20261128-001`.

The objects:
- The histories, members, pairs, witnessed steps s and cheapest path counts W are those of the ruler study
  (`RULER-GROWN-20261128-001`, refereed): ordinary growth from m mutually sharing knots with two loose distinctions each,
  m = 3 through round 6 and m = 4 through round 4, 953 unordered pairs of members. Every distinction has one or two
  holders, and loose distinctions are wired to one outside knot that carries no law.
- **B_NAE(u, v)** is the least size minus one of a set of distinctions holding a distinction of each member whose
  projected allowed not-all-equal states pass the canonical K1–K3 test. B_par is parity's, read by the ruler study.

It claims:
- **By hand, for every two-holder system with an outside knot** (knots of at least three places, single meetings):
  - item 1: a part of the free distinctions holding the outside knot can always meet its needs;
  - item 2: every not-all-equal bond holds a joined set's whole cut;
  - item 3 (absorption): the least cut of a joined set holding a distinction of each member has its rest joined, so it
    is parity's bond;
  - item 4 (the tree rule): a part can fail exactly when it misses the outside knot, its free meetings form a spanning
    tree, and every fixed meeting inside joins one colour of that tree's 2-colouring; so a bond has cut(C) + c(C)
    distinctions;
  - item 5: the forcing chain;
  - item 6: B_par ≤ B_NAE ≤ W + 1, and, with the ruler study's counts, B_NAE ≥ 2s with s + 1 exactly at the offshoot
    pairs.
- **Gates (i)–(ix).** All hold.
- **P1 (frozen).** B_NAE = W + 1 at all 86 pairs where B_par < W + 1, so at all 953 pairs.
- **P2.** B_NAE − B_par is 1 at 63 departures and 2 at 23.

**Your main task is to break the hand items, the readers and the counts.**
- Check items 1–5 by hand: look for a counterexample to each.
- Rebuild B_NAE at the 86 departures with exact code of your own, and check a sample of the 867 other pairs directly
  too. For example, a satisfiability-based projection test on candidate sets, or a reader of your own design. Do not
  rely on the tree rule without checking it.
- Say whether the headline ("law or history: the history; neither law reads the round's steps") says more than the
  evidence, given two start families, the rounds read, the two laws and item 6's use of the ruler study's computed
  counts.

## Your job

1. **Read the hand-off.** `research/LAW-OR-HISTORY-20261128-001/decision.md` states each claim, and `README.md` holds
   the design, the frozen predictions, the review and the results. The code is `lawhist.py`, which imports
   `research/RULER-GROWN-20261128-001/ruler_grown.py`, the growth engine `research/FORBID-EDITS-20261126-001/forbid.py`
   and knotlab. The outputs are `summary.json`, `gates.json` and `rounds.json.gz`.
   - Read the ruler study's decision and its referee report (`research/RULER-GROWN-20261128-001/`).
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim with code you write yourself in this folder. Do not import `lawhist.py` or
   `ruler_grown.py`; you may call the archived engine through `forbid.py` and knotlab's `check_knot`, and reuse the ruler
   study's referee code if you say so. In particular check:
   - the 86 departures and a sample of other pairs;
   - the corollaries at every pair;
   - items 1–5;
   - gate (i)'s random-pattern claims on patterns of your own.
3. **Press.** Take the points above, then look for what neither lists:
   - a prediction judged kindly, or a threshold changed after the results were seen (compare the freeze commit
     `173036935` with the closing one);
   - whether the counting (one per unordered pair per round) is stated wherever a count is given;
   - a headline, summary, notebook entry, goals row or assumption entry that says more than the tables do;
   - earlier work. Rerun `python3 -B scripts/track.py objects-gate research/LAW-OR-HISTORY-20261128-001/README.md`,
     plus one objects search of your own and a full-text search.
4. **Report.** Write `research/LAW-OR-HISTORY-20261128-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether there
     is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/LAW-OR-HISTORY-20261128-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 4 worker processes and 8 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. The study's own run took 208 seconds on one thread. Use the repository's `.venv/bin/python`.
  Run computations in the foreground and do not end your session while one of your own computations is still running.
- **Independence.** Another agent drafted and closed the study. A refutation is as welcome as a confirmation. Do not
  soften a finding, and do not invent one.
- **Words.** Use the glossary's words: distinction, knot, shared distinction, loose distinction, sample, weighting.
  Say "knot". Do not name the program's own objects by words from a space of two or three dimensions, except the
  literature's names, each marked once as the literature's. Never call anything typical, rare or likely without naming
  its weighting. Do not use a study label or a start number without saying what it is.
- **No names of AI models, agents or tool versions** in any file you write.
- **Publication hold.** If anything you find would amount to an efficient general method for SAT, factoring or
  breaking cryptography, write nothing about it in the repository and say so in your final message only.
- **No claims** about physics, minds, living things, time or space from this work.
