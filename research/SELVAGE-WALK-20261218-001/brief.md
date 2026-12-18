# Author brief: SELVAGE-WALK-20261218-001

You are the author of a short analysis in /home/jscul/p-vs-np-contact-first, working for the Claude thread that orchestrates
it. Read AGENTS.md first (rules, words, compute limits). Write only inside `research/SELVAGE-WALK-20261218-001/` (and /tmp
scratch); do not commit; stop no other process. Cap every run with `systemd-run --user --scope -q -p MemoryMax=12G ...`; this
should take minutes of compute, not hours. Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

## Question

In the rough weave near closing weight 3.748, WEAVE-ROOTS-20261218-001 found that step-ball readings follow radius against the
local shell size and that the grown roots' quadratic band is crossed on the way down. The advisor reads the cause as the
selvage walk: each write changes the selvage length L by exactly one, its drift on short selvages is about 0.005/L (from
`research/WEAVE-ROOTS-20261218-001/results/heldout_tables.md`), against the 0.5/L a recurrence test would need for the walk to
leave short selvages (Lamperti's test, recalled; check it in the literature you know and say what it states). If shells are
laid in proportion to L, height grows like the sum of dt/L. Direction 2 of the advisor's answer
(`research/MENU-TREE-20261218-001/advisor_close_answer.md`, section A, item 2) gives the first step and stop rule.

## What to do

1. Read `research/WEAVE-ROOTS-20261218-001/finding.md` (with its "After the referee" and "After the closing advice"
   sections), its `preregistration.md`, `code/` and the stored data in `results/` and `raw/` (find where the selvage
   trajectories and heights are stored; if they are not stored, say so and stop, or regrow a few histories with the study's
   driver within the compute limit, recording that).
2. Write `research/SELVAGE-WALK-20261218-001/preregistration.md` before computing anything on the data: per history, compare
   the height with the sum of 4096/L over the stored selvage trajectory; count the height built in each factor-two band of L;
   fit the coefficient a of a/L in the binned drift; at 3.747, 3.748 and 3.749. Predictions (the advisor's, unchanged): at
   3.748 a ≈ 0.005 (far below 1/2) and the walk keeps returning to short selvages; below the zero-drift weight the walk runs
   away and step balls grow exponentially; above it the weave reads chain-like; the advisor gives about 0.6 that the mechanism
   holds, and names the failure of F9 (the seed reading does not rise out to 2,048 steps) as the evidence against it. Stop rule
   as the advisor wrote it. Consult the advisor once before freezing if you see a hole: `/tmp/advisor/ask_opus.sh selvage-walk
   <question.md>` (question under /tmp; read with `/tmp/advisor/wait.sh <ticket>` run in the background).
3. Compute, and write `research/SELVAGE-WALK-20261218-001/finding.md`: the design, the numbers with file paths, which
   predictions held or failed, the scaffolds (A457's hand-set weight above all), and what it means for G1 in plain words (the
   glossary's words; no words from a space of two or three dimensions for the program's own objects; name the weighting
   whenever you say typical or rare).

Reply with a summary under 300 words: the result, the evidence class, the files, and anything the orchestrator must check.
