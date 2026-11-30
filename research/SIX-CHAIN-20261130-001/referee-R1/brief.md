# Referee brief SIX-CHAIN-R1

For an independent referee. You are refereeing one closed study of this repository: `SIX-CHAIN-20261130-001`. It is
a computed study with an exact check at small sizes.

The objects:
- **Knots, patches and the law.** Three-place not-all-equal knots on binary distinctions. A patch: knots connected
  through shared pairs, every pair in at most two knots, the knots at each distinction one path or cycle, Euler count
  1. A closed distinction's knots form a cycle; the rest lie on the selvage.
- **Bonds and shortcuts.** A bond is a set of distinctions whose projected allowed states pass the canonical K1–K3
  test. Steps apart is the distance in the pair graph. A shortcut is a pair whose least bond holding both has fewer
  than steps + 2 members.
- **Faithful to d steps.** The law reads the patch faithfully (no frozen distinction, no tied pair, every constrained
  triple a knot), and no two distinctions at most d steps apart are a shortcut. The code calls this `admissible`.

It claims:
- **The method.** A swap chain (remove a removable knot, add a patch move) with Metropolis–Hastings acceptance
  min(1, |Aut(new)| R(old) / (|Aut(old)| R(new))). Its stationary weighting is uniform over patches faithful to three
  steps, once each up to relabelling, within the swap class of its starts (README hand item 1). This is checked
  exactly: detailed balance in exact fractions for every pair at every size to 12 knots (`exact.py`,
  `exact_target.json`), and the 12-knot chains match the exact listing (gate (iv)).
- **The faster faithfulness test** (`faithful_pool`) is exact (hand item 2).
- **The results.** All seven gates hold and every size converged. P1 (six's share level between 24 and 36 knots,
  within 0.03) is inconclusive. P2 holds: four is the most common closed count and six holds under a third.
  - The shares at 12, 24 and 36 knots are four 0.656, 0.581, 0.531 and six 0.151, 0.183, 0.203.
  - The closed distinctions stay about 3.5% of all distinctions at every size.
  - Almost none is surrounded (all co-knotted distinctions closed).
- **The decision's readings.** The weighting stays on the selvage. The intuitions link this to Euler's count
  (Σ_off(6 − k) + Σ_on(3 − k) = 6) and to the literature's free-boundary disc triangulations.

**Your main task is to break the method, then the results.**
- Check hand item 1's derivation and the identity behind it, and whether `exact.py`'s kernel check tests the kernel
  the chain actually runs. Watch the proposal: a removable knot uniformly, then a move uniformly. Watch the same-patch
  case and the labels of new distinctions.
- Check `faithful_pool` against the free-growth study's test (`census.faithful`) and a truth table on patches of your
  own, including large ones.
- Rebuild the chain or an independent sampler with code of your own. Reproduce the 12-knot exact values, and
  estimate the 24- and 36-knot shares on your own seeds; never use seeds 12000–12015, 24000–24015 or 36000–36015 as
  new runs. Check the convergence statistics (split R-hat, effective samples) and the standard errors (mean of 16
  chain ratios, t at 15 degrees of freedom).
- Check P1's three-way scoring against the frozen rule (compare the freeze commit `5c1a788f2` with the close
  `ebbb1eb85`). P2 is recorded in `summary.json` under a key named P3; check that the score is the frozen P2.
- Check whether the headline, the decision, the goals row, the notebook entry or the assumption entries (A330, A331)
  say more than the tables.
- Words: "typical" with its weighting; no words of two- or three-dimensional space for the program's objects.

## Your job

1. **Read the hand-off.** `research/SIX-CHAIN-20261130-001/decision.md` states the claims. `README.md` holds the
   design, the frozen predictions, the reviews and the results. The code is `sixchain.py` and `exact.py`, and the
   outputs are `gates.json`, `summary.json`, `results.json.gz`, `exact_target.json` and `exact12.json.gz`.
   - The code imports `research/SIX-WEIGHT-20261129-001/sixweight.py`, `research/KEPT-RULER-20261128-001/keptruler.py`,
     `research/EVEN-BOUND-20261129-001/evenbound.py` and the free-growth `census.py`.
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount** with code you write yourself in this folder. Do not import `sixchain.py`; you may use evenbound's
   enumerator, pysat and networkx.
3. **Press.**
   - A prediction judged kindly, or a threshold changed after the results.
   - Whether the counting is stated wherever a count is given.
   - Earlier work and the literature: uniform random disc triangulations, degree distributions, local limits.
   - Rerun `python3 -B scripts/track.py objects-gate research/SIX-CHAIN-20261130-001/README.md`, plus one objects
     search of your own.
4. **Report.** Write `research/SIX-CHAIN-20261130-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether there
     is a **Block**;
   - **What holds**, claim by claim, with your counts;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file,
     and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**, with the commands that rerun your files.

## Rules

- **Where you write.** Only inside `research/SIX-CHAIN-20261130-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start.
- **Compute.** The machine is shared: at most 4 worker processes and 8 GB in all, `OMP_NUM_THREADS=1`, the
  repository's `.venv/bin/python`. The study's own run took 5,737 seconds on 20 workers, so sample far less than it
  did and say so. Run computations in the foreground and do not end your session while one is running.
- **Independence.** A refutation is as welcome as a confirmation. Do not soften a finding, and do not invent one.
- **Words.** Use the glossary's words, and say "knot". Do not name the program's own objects by words from a space of
  two or three dimensions, except the literature's names, each marked once. Never call anything typical, rare or
  likely without naming its weighting.
- **No names of AI models, agents or tool versions** in any file you write.
- **Publication hold.** If anything you find would amount to an efficient general method for SAT, factoring or
  breaking cryptography, write nothing about it in the repository and say so in your final message only.
- **No claims** about physics, minds, living things, time or space from this work.
