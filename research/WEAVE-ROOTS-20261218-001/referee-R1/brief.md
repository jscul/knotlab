# Referee brief: WEAVE-ROOTS-20261218-001

You are the independent referee of a preregistered numerical study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md
first. You did not write this study. Do not commit, do not edit any file outside
`research/WEAVE-ROOTS-20261218-001/referee-R1/`, stop no other process. Cap every run with
`systemd-run --user --scope -q -p MemoryMax=12G ...`, each under about 30 minutes, the whole check under about two hours of
compute. Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/WEAVE-ROOTS-20261218-001/` — `finding.md` (claims), `preregistration.md` and `frozen.json` (frozen
03:08:52 UTC, with hashes), `advisor/`, `code/` (driver including the archived kernel unchanged, checks, analysis, post-hoc
scripts), `results/`, `raw/`. The earlier studies: `research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/` (fine-weight
study and its registered grade), `research/ROUGH-CLOSING-WEIGHTS-20261206-001A/`, scaffold A457 in docs/ASSUMPTIONS.md.

Claims to referee:
1. The design was frozen before any study tape was grown (check timestamps and hashes against files) and the driver adds
   measurement only to the archived kernel (check the equality checks).
2. At 3.748 on the 48 held-out tapes the grown pair passes the registered quadratic grade in all seven cells and the seed set
   fails all seven (about 1.4); the paired grown − seed difference at (16M, 64→128) is 0.61 [0.05, 1.09] at 98.33% coverage,
   so the registered stop rule says SEPARATION.
3. The grown reading falls to 1.74 at 128→256 and 0.91 at 256→512 (no plateau).
4. The attribution and shell-size results as finding.md states them (age through the selvage; Spearman −0.80, −0.71, −0.57
   against radius over local shell size; the seed's residual +0.39).
5. The prediction tally (13 held, 7 failed) and that post-hoc analyses are labelled as such.

What to do: recompute claims 2 to 4 from `raw/` with code of your own (not the study's analysis scripts), regrow at least
two held-out tapes at 3.748 to a smaller checkpoint (for example 1M names) with the archived kernel and check the recorded
values at that checkpoint, and look for any deviation from the frozen design (windows, roots, protection rule, the order
interval and its coverage). Press on the weakest point: SEPARATION rests on an interval lower bound of 0.05. Say whether the
"band crossed on the way down" reading is right, and whether anything here is a G1 candidate. Prior work check with
`python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude WEAVE-ROOTS-20261218-001`. Publication hold
check.

Write `research/WEAVE-ROOTS-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and reply with a
summary under 300 words.
