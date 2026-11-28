# Referee brief RULER-GROWN-R1

For an independent referee. You are refereeing one closed study of this repository: `RULER-GROWN-20261128-001`.

The objects:
- **Members** of round t are the knots born in round t of ordinary parity growth from m mutually sharing knots with two
  loose distinctions each (m = 3 and m = 4). **Witnessed steps** s(u, v) count steps between members, a step needing a
  third knot that shares a distinction with both.
- **B(u, v)** is the least bond distance between a distinction u holds and one v holds. A bond is a set of distinctions
  whose allowed states, all else forgotten, pass the canonical K1–K3 knot test; bond distance is its size minus one.
  Under parity, with each distinction held by one or two knots, a bond is a minimal edge cut of the meeting graph, the
  loose distinctions wired to one outside vertex.
- **W(u, v)** is the least sum, over the knots of a path from a knot meeting u to a knot meeting v avoiding u and v, of
  each knot's places minus two.
- **S** is the start knots and P_0, the first sum. B_S and W_S keep S out of the set and the path.

It claims:
- **By hand.**
  - Item 3: the cut of a joined set is Σ (places − 2) + 2 − 2c, so a cheapest path's cut gives B ≤ W + 1.
  - Item 4: members s steps apart are 2s meetings apart, and two newest offshoots 2s − 1.
  - Item 5: B ≤ 2 = s + 1 at the m offshoot pairs.
  - Item 6: the start sets of the pre-freeze review beat the cheapest path.
- **Gates (i)–(x).** All hold.
- **P1 (frozen)** fails at m = 3 and holds at m = 4. With S barred:
  - 42 of 917 held pairs are below W_S + 1, all at m = 3 rounds 5–6, by one;
  - 51 of 365 loose pairs depart, at m = 3 rounds 4–5.
- **P2 (frozen)** holds: B ≥ 2s at all 953 pairs, and B = s + 1 exactly at the 27 offshoot pairs.
- **P3.**
  - B = W + 1 at 867 of 953 pairs; every departure is by one or two.
  - Every departure read has a least set holding a start knot or, at m = 3, a chain cycle: E_i^r, E_i^{r+1},
    P_{(r+1)e_i}, P_{re_i}, a pure sum passed by its three offshoots.
  - At one-step pairs, B is the cheapest common parent's places minus one.
  - The mean of B by s is not monotone.

**Your main task is to break the counts, the gates and their reading.**
- Rebuild the histories, the members and steps, B (both readings, with and without S), W and the comparisons with exact
  code of your own.
- Check the symmetry reduction (one pair per orbit at m = 3 rounds 5–6 and m = 4 round 4) by reading some non-
  representative pairs directly.
- Say whether the headline ("the law's bond distance reads the history between members, never their steps") says more
  than the evidence, given two start families, the rounds read and the one law.

## Your job

1. **Read the hand-off.** `research/RULER-GROWN-20261128-001/decision.md` states each claim, and `README.md` holds the
   design, the frozen predictions, the review and the results. The code is `ruler_grown.py`, which imports the archived
   growth engine `research/FORBID-EDITS-20261126-001/forbid.py` and knotlab (`tools/knotlab`). The outputs are
   `summary.json`, `gates.json` and `rounds.json.gz`.
   - Read the prior work the README cites: `proofs/FRESH-COUNT-20261118-001A/FRESH-COUNT-20261118-001A-P001_free_count/proof.md` §5,
     `proofs/BOND-NEXT-JOIN-20261117-001/BOND-NEXT-JOIN-20261117-001-P001_distance_reader/proof.md` §2 and
     `proofs/WIDENING-ROSTERS-20261125-001A/WIDENING-ROSTERS-20261125-001A-P001_unit_transfers/proof.md` §2.
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim with code you write yourself in this folder. Do not import `ruler_grown.py`. You
   may call the archived engine through `forbid.py` and knotlab's `check_knot`. In particular check:
   - B at every pair at m = 3 rounds 2–5 and m = 4 rounds 2–3, and a sample of non-representative pairs at m = 3
     round 6 and m = 4 round 4, by a least-bond method of your own: for example exhaustive or a different exact
     formulation;
   - P2 at every pair;
   - P1's departures and their mechanism;
   - the knot test on some least cuts;
   - items 3–6 by hand.
3. **Press.** Take the points above, then look for what neither lists:
   - a prediction judged kindly, or a threshold changed after the results were seen (compare the freeze commit
     `8a63930db` with the closing one);
   - whether "every pair counted once" is stated wherever a count is given;
   - a headline, summary, notebook entry, goals row or assumption entry (A321) that says more than the tables do;
   - earlier work. Rerun `python3 -B scripts/track.py objects-gate research/RULER-GROWN-20261128-001/README.md`, plus one
     objects search of your own and a full-text search.
4. **Report.** Write `research/RULER-GROWN-20261128-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether there
     is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/RULER-GROWN-20261128-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 4 worker processes and 8 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. The study's own run took 717 seconds on one thread. Use the repository's `.venv/bin/python`.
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
