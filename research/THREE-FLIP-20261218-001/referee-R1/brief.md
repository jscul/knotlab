# Referee brief: THREE-FLIP-20261218-001 (three-name flips)

You are the independent referee of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not write it.
Do not commit, do not edit any file outside `research/THREE-FLIP-20261218-001/referee-R1/`, stop no other process. Cap every
run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/THREE-FLIP-20261218-001/` — `finding.md`, `preregistration.md` (frozen; hash and time in
`bench/out/FROZEN.txt`; with its deviations), `advisor_question.md`, `advisor_answer.md`, `bench/` (engine `engine3.py`, runs
`grow3.py`, `run_all.sh`, `summarize3.py`, controls `grid_control.py`), `bench/out/` (`summary.json` holds every number;
tapes gzipped), `brief.md`. Context: `research/FLIP-MENU-20261218-001/` (finding, `referee-R1/report.md` section 7b and its
code `referee-R1/code/r1_probe3.py`, `engine.py`; `advisor_close_answer.md` A.1 and B).

Claims:
1. The engine reproduces the FLIP-MENU referee's probe pair for pair on all 32 tapes; Lemma T1 (only a T birth spending both
   names merges classes of the quotient) is proved, with 0 violations on all tapes.
2. Mean steps apart grows like a logarithm: each doubling adds 0.95 to 1.03 (FT) and 0.85 to 0.90 (TF); the per-tape slope
   β reads flat on 14 of 16 FT and 16 of 16 TF tapes to 6,400, 16 of 16 in both to 25,600; pooled β 0.021 [−0.007, 0.049]
   and 0.010 [−0.007, 0.029]; Eden growth on Z^2 to Z^4 rises on 16 of 16, Z^5 flat at 6,400 and rising by 25,600.
3. The frozen ends rule is undecided (FT 12 of 16, TF 6 of 16, 13 needed), so the frozen verdict is "no fixed D at these
   sizes; ends undecided", not the STOP.
4. The older half of the knots supplies 0.48 (FT) and 0.50 (TF) of taken names at every size; the advisor's 0.38 (its
   answer A.1, "the older half hosts about 0.38 of the births") is wrong, and 0.38 is the own-name share.
5. Scaffolds: "no fixed D" holds in every arm except the pair draw on FT (12 of 16); the ends reading depends on the
   scaffold (cap four and the witness draw several groups; the pair draw one group; dropping T's minimality a near-blind
   menu); the even rule gives identical menus.
6. The deviations (tapes gzipped; `summarize3.py` changed only in what it reports; the author's GO/STOP call beyond the
   frozen verdict) do not change the frozen verdict.

What to do: with code of your own (import nothing from the study's `bench/`), recompute at small sizes the engine's
classes, menus and d against the FLIP-MENU referee's probe and against the exact table where feasible; check Lemma T1's
proof line by line and look for a violating birth; recompute steps apart, β, the ends rule and the older-half share on
several seeds to 6,400 births (and the Eden controls on at least two grids) and compare with `summary.json`. Press on the
calibration: at these sizes does Eden growth on Z^d give β near 1/D, and so which fixed numbers of directions the data
really exclude (the finding says D ≤ 20; Z^5 reads 0.12 at 25,600, below 1/5)? Press on whether mean steps apart is the
right reading (largest steps apart, ball ratios), and on what "ends undecided" means for G1. Check claim 4's definition of
"taken names" against the advisor's "hosts ... the births" before agreeing that the advisor was wrong. Words: glossary
(`publication/knotlab/INTUITIONS.md`), no words from a space of two or three dimensions for the program's own objects
except the literature's grids named as such. Prior work: `python3 -B scripts/track.py objects "<query>" --until 2026-12-18
--exclude THREE-FLIP-20261218-001`. Publication hold check.

Write `research/THREE-FLIP-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and reply with a
summary under 300 words.
