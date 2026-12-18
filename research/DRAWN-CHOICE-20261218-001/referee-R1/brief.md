# Referee brief: DRAWN-CHOICE-20261218-001 (memory of a choice the law draws)

You are the independent referee of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not write it.
Do not commit, do not edit any file outside `research/DRAWN-CHOICE-20261218-001/referee-R1/`, stop no other process. Cap every
run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes (the study's claim check took
138 s and 3.0 GB). Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`. **Hazard:** never import or run
`research/FOUR-RECEIVERS-20261216-001/entrance_check.py` from its folder; treat every other study's files as read-only.

Records: `research/DRAWN-CHOICE-20261218-001/` — `finding.md`, `preregistration.md` (frozen 15:10:50Z; hashes in
`bench/out/FROZEN.txt`; its deviations), `advisor_freeze_question.md`, `advisor_freeze_answer.md`, `bench/` (code and
`out/`), `brief.md`. Context: `research/FOUR-RECEIVERS-20261216-001/` (decision.md with "After the independent checks";
`turnover.md`, `draw.md`, `review/output.md`; `advisor_close_answer.md` A.1), the law
`research/COMBINE-AGAIN-20261215-001/words.py`.

Claims:
1. At the state just after the frozen transfer (392 names; the 88 descendants one part; every pair at 1/17,052 under the
   frozen weighting), branch 1 pays a companion of U with a companion of P and branch 2 a companion of U with one of Q;
   each branch then spends all 92 names alive at the choice in 53 legal payments; the reader then pays on Q's and R's
   newest outputs in branch 1 and only on R's in branch 2; no renaming the state allows matches the branches (128
   group-level renamings computed); reader prices, parts and missing-word counts differ too. All 11 predictions held;
   the totals are 0101, 0110, 1001, 1010 and 0101, 0110, 1100, 1111.
2. The result rests on supplied scaffolds: with the within copy for the transfer, no paid difference remains; with the
   within copy in the spending, verdicts match and only prices differ; one further drawn payment (562, 579) makes the
   branches coincide exactly. Not scaffold-dependent: the spending order, the reader (the five-payment test agrees), a
   second pair from each class.
3. The advisor's hand claims corrected: only 540 of the 924 pairs inside one issue's descendants keep the six lists; the
   first draw changes the lists with chance 2,804/17,052 = 701/4,263, not 2,420/17,052; there are 128 group-level
   renamings, not only two exchanges; the advisor's pre-freeze claim that two missing-word counts differ fails.
4. The deviations (`swap_check.py` added; `iso.py` a faster cross-check, unused; the choice-at-the-cut cases dropped
   before the freeze) do not change the verdict; the 304 exterior names are a separate factor that cannot carry the
   difference.

What to do: with code of your own (you may import only the law `words.py`, after checking it against literal tables),
rebuild the state at the choice from the records, recompute claim 3's counts and chance, rerun both branches and their
readings, recompute the renaming group and check that no element matches the two branches, and check the erasing payment
and the within-copy controls. Press on: whether the two branches are a choice the law draws (both legal, positive chance,
one state) or one supplied by the study; what part of the difference rests on the supplied preparation, transfer and
spending schedule; whether "differs after every renaming the state allows" is the right test (renamings of names, of
groups, of the whole table); and what "memory" means here given that one drawn payment erases it. Words: glossary
(`publication/knotlab/INTUITIONS.md`), no words from a space of two or three dimensions for the program's own objects.
Prior work: `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude DRAWN-CHOICE-20261218-001`.
Publication hold check.

Write `research/DRAWN-CHOICE-20261218-001/referee-R1/report.md` with a shell heredoc (verdict first; a table of claims with
verdicts; details), confirm it exists, and reply with a summary under 300 words.
