# Author brief: THREE-FLIP-20261218-001

You are the author of a bounded study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first (rules, words, compute
limits). Write only inside `research/THREE-FLIP-20261218-001/` (and /tmp scratch); do not commit; stop no other process. Cap
every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`; time a small part first; each run under about an hour
(cut a longer one to a prefix of its sizes or seeds, record the cut before the run, and report what was not run as "not
run"). Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

## The question

FLIP-MENU-20261218-001 (`finding.md`, with "After the referee" and "After the closing advice"; `decision.md`) found that the
flip menu F (two available names meet when flipping both keeps the table of missing words and flipping either alone does
not; under the odd rule, equal nonzero syndromes) grows only doubled links. Its referee (`referee-R1/report.md`, section
7b; code `referee-R1/code/r1_probe3.py`, `r1_probe3_growth.py`, `engine.py`; outputs `referee-R1/out/r1_probe3*.json`)
probed **three-name flips** T: x and y meet when s(x) and s(y) are nonzero and different and some other available name z
has s(z) = s(x) + s(y), so that flipping x, y, z keeps the table and no smaller flip inside the three does. T alone is
empty at the seed; the menu "F or T" with the named draw, cap three, beat the blind draw's short-cycle share on 16 of 16
tapes, and mean steps apart between knots grew 2.83, 3.89, 4.74, 5.53 at 25, 50, 100, 200 births (blind: 2.32, 2.83,
3.23, 3.67): increments 1.05, 0.86, 0.79 per doubling.

The advisor's top direction (`research/FLIP-MENU-20261218-001/advisor_close_answer.md`, sections A.1 and B): does this
growth settle into a fixed number D of independent directions (increments of steps apart rising about 2^(1/D)-fold per
doubling of size; ball ratios |B(r+1)|/|B(r)| falling like (1 + 1/r)^D), or stay tree-like or small-world (increments flat
or falling, as a logarithm; flat ball ratios; several large groups once the seed's neighbourhood is removed)? Its odds:
increments stay flat 0.9; a fixed number of directions at most 0.03; one end at most 0.15. It argued by hand that births
spread across knots of all ages (so steps to the seed stay of order the logarithm), that only a T birth spending both
names merges classes of the quotient (closing z's class for good), and that this closing is the only route by which
births could be confined to the newest knots. These are ideas to test, not results.

## What to do

1. **Engine.** Build an incremental engine under the odd rule at cap three (as THIRD-KNOT froze the variant: seed knot on
   names 1..8; birth k places a knot on two available names and six fresh names; a name is available with one or two
   holders and spent at three): keep a basis of the checks and each name's syndrome class, update them at each birth,
   and draw from the menu without rebuilding it (rejection sampling is fine if it reproduces the draw's law exactly; for
   the tape-for-tape match use the referee's draw calls). Match the referee's `r1_probe3.py` pair for pair and d for d on
   its 16 F-or-T tapes and its blind tapes at 100 births, and its `r1_probe3_growth.py` steps apart at 25 to 200 births,
   before any evidence run. Time 800 births before planning sizes.
2. **Preregistration** `research/THREE-FLIP-20261218-001/preregistration.md`, before the first evidence run:
   - arms: F-or-T; T alone (F used only when T is empty, each such use counted); calibrations F alone and the blind draw;
   - 16 tapes per arm (seeds 1 to 16), sizes 100·2^j up to 6,400 births (cut to a prefix if the timing demands, recorded);
   - measures: mean steps apart between knots (all pairs, or a stated sample of pairs with a seed, in the graph of knots
     joined when they share a name with two or more holders) and its increments per doubling; the older half's share of
     births; ends (groups holding 1% or more of the knots once the knots within two or three steps of the seed are
     removed, both reported); ball ratios for r = 1 to 5 about random knots at three sizes; the short-cycle share against
     the blind draw; the counts of births that merge classes, keep the number of checks, or add one;
   - the stop (refine with the advisor, keep it falsifiable): the mean of the last two increments below 1.3 times the
     mean of the first two on 13 or more of 16 tapes in both flip arms, and more than one large group: close three-name
     flips for G1; what would count as a positive (increments rising as for a fixed D, one end, ratios falling like
     (1 + 1/r)^D at agreeing sizes); what is a hyperbolic reading (one end, flat ratios) and how it is reported;
   - the advisor's predictions and odds, and your own.
   Consult the advisor once before freezing: write the question under /tmp, run
   `ADVISOR_CAP=40 /tmp/advisor/ask_opus.sh three-flip <question.md>`, and read the answer with
   `/tmp/advisor/wait.sh <ticket>` as a background command. Ask it for counterexamples and checks of the design and the
   stop, not verdicts. Record what it said and what you adopted. Freeze by recording the file's sha256 and time in
   `bench/out/FROZEN.txt`.
3. **Run and write** `research/THREE-FLIP-20261218-001/finding.md`: definitions, the frozen design and its deviations,
   results with exact numbers and file paths, predictions held or failed, the stop verdict, and what it means for G1 in
   plain words. Check the advisor's hand claims about T and the quotient (which births merge classes) along the tapes.
4. **Scaffolds.** Name each one and test the result under a different choice where cheap: T's definition (minimality,
   the witness z), F's use after birth 1 (T alone shrinks it), the named draw (a second draw, for example a pair drawn
   uniformly among allowed pairs), the cap of three (a cap of four at the smaller sizes), the odd rule (the even rule gives
   the same syndromes). Say for each whether the result is about the model or about the scaffold.
5. **Words.** Glossary words (`publication/knotlab/INTUITIONS.md`): knot, hank (graph theory's block), "taken pair" for
   the two names one birth took; no words from a space of two or three dimensions for the program's own objects (a
   classical name at most once, marked as the literature's); name the weighting whenever you say typical or rare.
6. **Publication hold:** say whether anything bears on SAT, factoring or cryptography.

Reply with a summary under 400 words: the result, the evidence class, the files, and anything the orchestrator must check.
