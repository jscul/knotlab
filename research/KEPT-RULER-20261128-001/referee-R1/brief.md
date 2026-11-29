# Referee brief KEPT-RULER-R1

For an independent referee. You are refereeing one closed study of this repository: `KEPT-RULER-20261128-001`.

The objects:
- **The growths.** The free-growth study (`GROW-COUNT-20261111-001`) grows patterns of three-place not-all-equal knots
  one knot at a time, keeping each knot only while the law reads the pattern faithfully. Its code is
  `experiments/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.py`, and its archive is
  `artifacts/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.json`. This study grows
  under its disc rule (at most two knots on a pair, the knots at every distinction in one cycle or one path) at closing
  biases 0.6 and 0.9, seeds 0–19. Each seed is grown with and without one more test. Under the **ruler test**, a knot
  is refused if, after it, some pair three steps apart lies in a bond of four.
- **Shortcuts.** Steps apart are counted on co-knotted pairs. A bond is a set of distinctions whose projected allowed
  states pass the canonical K1–K3 test. Bond distance is the least size of a bond holding both, minus one. A shortcut
  is a pair whose bond distance is below steps plus one.
- **Cores.** For a bond and its first excluded pattern, a core is a minimal set of knots that already excludes it,
  found by deletion in the knots' order. A core uses a cycle of k when two or more of its knots lie at one closed
  distinction at a cycle of k.

It claims:
- **By hand:** items 1–5 of the README.
- **Gates (i)–(vi).** All hold. With the ruler off, seeds 0–9 reproduce the archive knot for knot (20 of 20), the two
  readers agree, kept bases are faithful with no three-step shortcut, every core is minimal and in no weave patch,
  and five hand-built patterns agree with truth tables.
- **P1 (frozen, a replication).** Every refusal's core uses a cycle of fewer than six. Held at 337 of 337.
- **P2 (frozen).** Every four-step shortcut's core, on kept and free bases, uses a cycle of fewer than six or of an odd
  count. Held at 1,133 of 1,133 (987 of 987 without the two free bases read before the freeze). Even counts above six
  appear in 262 cores, always beside a short or odd one.
- **P3 and P4 (measured).** The ruler does not select six: 20% of 140 kept closed distinctions are at six against 15%
  of 208 free. Short cycles kept: 88 against 139. Three-step shortcuts 0 against 311; four-step 31 against 1,102.
- **Before the freeze:** a ten-knot patch whose one distinction off the selvage is at a cycle of seven reads short at
  four steps. This answers the short-cause study's direction 2 in the negative (a note in that record).

**Your main task is to break the hand items, the readers and the counts.**
- Check hand items 1–5, especially item 4: that with the ruler off the program is exactly `census.grow`, and that a
  ruler refusal restores the distinction count.
- Rebuild the growths on several seeds with code of your own: the ruler-on and ruler-off growths, knot for knot.
- Rebuild the three- and four-step shortcuts on several bases of each kind with exact code of your own, including the
  bases with the most shortcuts.
- Rebuild a sample of refusal cores and four-step cores, and what they use.
- Check the ten-knot patch and the four-step claims by truth table.
- Check the literature claims: Heawood's theorem on three-colourable triangulations, the systolic class, and the
  combinatorial Gauss–Bonnet theorem as used.
- Say whether the headline says more than the evidence, given one growth law, its 80-knot cap, two closing biases,
  20 seeds, the first excluded pattern and one deletion order.

## Your job

1. **Read the hand-off.** `research/KEPT-RULER-20261128-001/decision.md` states each claim, and `README.md` holds the
   design, the frozen predictions, the review and the results. The code is `keptruler.py`; it imports `census.py`
   and the short-cause study's `research/SHORT-CAUSE-20261128-001/shortcause.py`. The outputs are `results.json.gz`,
   `gates.json` and `summary.json`.
   - Read the short-cause study's decision and its referee report (`research/SHORT-CAUSE-20261128-001/`).
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim with code you write yourself in this folder. Do not import `keptruler.py` or
   `shortcause.py`. You may import `census.py` for the growth and use pysat and knotlab's `check_knot`.
3. **Press.** Take the points above, then look for what neither lists:
   - a prediction judged kindly, or a threshold changed after the results were seen (compare the freeze commit
     `a152001e2` with the closing one);
   - whether the counting is stated wherever a count is given;
   - a headline, summary, notebook entry, goals row or assumption entry that says more than the tables do;
   - earlier work. Rerun `python3 -B scripts/track.py objects-gate research/KEPT-RULER-20261128-001/README.md`, plus
     one objects search of your own and a full-text search.
4. **Report.** Write `research/KEPT-RULER-20261128-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether there
     is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/KEPT-RULER-20261128-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 4 worker processes and 8 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. The study's own run took 1,140 seconds with four workers. Use the repository's `.venv/bin/python`.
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
