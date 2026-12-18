# Referee brief R2: KEEP-LINKS-20261218-001, the growth branch

You are the independent referee of the growth branch of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first.
Do not commit, do not edit any file outside `research/KEEP-LINKS-20261218-001/referee-R2/`, stop no other process. Cap
every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/KEEP-LINKS-20261218-001/scan.md` (section "Growing the one-sided rules"), `preregistration.md` (section
"The growth branch", frozen before the runs), `bench/words_w.py` (the law's words.py with the rule as a parameter),
`bench/step0.py` and `step0.log`, `bench/grow.py`, `bench/grow/` (one file per rule and tape), `bench/grow_summary.log`.
The first referee's report on the scan is `referee-R1/report.md`.

Claims:
1. `words_w.py` with W0 = {0,1,3,5,7,8} reproduces `research/COMBINE-AGAIN-20261215-001/words.py`; with a one-sided rule it
   gives the referee's histories A and B different states; its missing-word counts agree with the count-vector engine.
2. The growth table in scan.md: means and ranges of the largest block's share at 100 payments, linked share, names with no
   partner; no stops; spent knots always cut knots; {0,2,4,6,7} and {0,2,4,6,7,8} grow identically on every tape, as do the
   complement partners.
3. The stop test as frozen fails (largest block 16/16, linked share 6/16).

What to do: re-derive the engine change independently (is "keep a row when the count is in W" right for every knot rule;
is legality still "next table nonempty"?), recompute 2 and 3 with your own growth code on at least four tapes per rule, and
explain why {0,2,4,6,7} and {0,2,4,6,7,8} grow identically (is the count 8 unreachable at every knot after the seed, or is
it something else?). Check whether "almost every knot in one block" is a real property of the one-sided rules or an
artifact (for instance of how blocks are computed). Say whether the stop test was applied as frozen. Publication hold check.

Write `research/KEEP-LINKS-20261218-001/referee-R2/report.md` with a shell heredoc, confirm it exists, and reply with a
summary under 300 words.
