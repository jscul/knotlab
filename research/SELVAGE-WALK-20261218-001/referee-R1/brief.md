# Referee brief: SELVAGE-WALK-20261218-001

You are the independent referee of a short analysis in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not
write it. Do not commit, do not edit any file outside `research/SELVAGE-WALK-20261218-001/referee-R1/`, stop no other
process. Cap every run with `systemd-run --user --scope -q -p MemoryMax=12G ...`, each under about 30 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/SELVAGE-WALK-20261218-001/` — `finding.md` (claims), `preregistration.md` and `frozen.json` (frozen
before the computations; check), `advisor/`, `code/`, `results/`, `raw/`. Its sources: `research/WEAVE-ROOTS-20261218-001/`
(finding.md with "After the referee" and "After the closing advice", results/, raw/, code/).

Claims:
1. Height increments follow the sum of dn/L with one constant c ≈ 0.59 to 0.62 at 3.747, 3.748, 3.749 and 3.754 (Spearman
   0.99 to 1.00, log-log slope 1.01 to 1.02); each frozen seed shell holds about L/0.59 names.
2. On short selvages the coefficient a of a/L in the drift is zero within ±0.015 at every weight (against the 1/2 of
   Lamperti's test); the earlier "0.005" was the constant drift b read through a fit forced through zero; b crosses zero near
   3.749.
3. The frozen verdict is NOT L ALONE (test I-3 failed at 3.747 and 3.749); post hoc, the I-3 rule fails 60 to 76% of the
   time on histories drawn from the L-only walk itself, so it is miscalibrated. Check that the post-hoc analysis is labelled
   as such and that the report does not replace the frozen verdict.
4. "No hand-set weight changes a, so this law never gives quadratic seed balls."

What to do: recompute claims 1 and 2 from the stored data with code of your own; check Lamperti's test as you know it from the
literature (state it, and whether a drift of a/L with a < 1/2 indeed gives a walk that keeps returning, and what a constant
drift b does); check the I-3 calibration claim by your own simulation; press on claim 4 (is it a statement about the measured
range of weights only?). Prior work check with `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude
SELVAGE-WALK-20261218-001`. Publication hold check.

Write `research/SELVAGE-WALK-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and reply with a
summary under 300 words.
