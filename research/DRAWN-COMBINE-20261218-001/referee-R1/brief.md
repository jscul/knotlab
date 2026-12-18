# Referee brief: DRAWN-COMBINE-20261218-001 (two drawn choices combining inside one part)

You are the independent referee of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not write it.
Do not commit, do not edit any file outside `research/DRAWN-COMBINE-20261218-001/referee-R1/`, stop no other process. Cap
every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes (the machine is shared; another
referee may be running, so keep to one heavy run at a time). Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.
**Hazard:** never import or run `research/FOUR-RECEIVERS-20261216-001/entrance_check.py` from its folder; treat every other
study's files as read-only.

Records: `research/DRAWN-COMBINE-20261218-001/` — `finding.md`, `preregistration.md` (frozen; hashes in
`bench/out/FROZEN.txt`; deviations, including that the stop was seen in smoke tests before the freeze),
`advisor_freeze_question.md`, `advisor_freeze_answer.md`, `bench/` (`search.py`, `model.py`, `seven.py` and others) and
`bench/out/`, `brief.md`. Context: `research/DRAWN-CHOICE-20261218-001/`, `research/FOUR-RECEIVERS-20261216-001/`
(decision, `turnover.md`, `review/internal.md`), the law `research/COMBINE-AGAIN-20261215-001/words.py`; prior combination
records TWO-CHOICES-20261215-001, COMBINE-AGAIN-20261215-001, JOINT-PAYMENT-20261215-001, COMBINE-CHOICES-20261212-001.

Claims:
1. At the state S just after the four-issue transfer, of 988 classes of payment pairs in the 88-name part (9,316
   group-pair configurations, 128 renamings), 15 classes (141 configurations) combine: a reader, readers in turn and single
   payments all pay after either payment alone and are refused after both. Simplest: a Q companion paid with a name of Q's
   output and the same in R: U's output (and P's) reads odd after either, not after both. Chances 1/17,052, then 1/12,870;
   the first two free draws make such a pair with chance 205,696/131,065,935.
2. The combination at S is weak (conjunctive): no list is removed by the pair that neither removes alone; the old
   restriction does the combining. Checks: the composition formula in every class, commutation, the issue-level model, a
   second representative per class, the exterior control, 4,192 paid readers, the five-payment test.
3. The advisor's reason (crossings compose by intersection) is right about crossings: none of the 448 classes with a
   two-crossing member combines; every joint class pays a Q or R companion with a name of its own output.
4. At a seven-list preparation (the seed paid in four doubles) 69 classes combine, 54 strongly (U's output paid with P's,
   then Q's with R's, removes 0000, which neither removes alone); the first two free draws combine with chance about 0.45
   (about 0.35 strong). With all eight odd lists only readers in turn combine (3 classes). With the within copy in the
   transfer, 936 of 2,788 classes combine (chance about 0.025): the registered prediction of none failed.

What to do: with code of your own (importing only the law `words.py`, after checking it against literal tables), rebuild S,
recompute the joint classes (all of them if feasible, else a stated sample with a seed plus every class claimed to combine),
replay the simplest case's readings by the law, check the weak/strong distinction and the composition formula, rebuild the
seven-list preparation and check its strong cases, and check the within-copy result on a sample. Press on: whether
"pays after either alone, refused after both" is a combination in G19's sense (B509: two independently established
relationships produce a new distinction that requires both) or only a joint failure, and whether the weak form adds anything
beyond the old restriction; the stop being seen before the freeze; what is supplied (the state, the preparation). Check
against the prior combination records and say what is new. Words: glossary (`publication/knotlab/INTUITIONS.md`), no words
from a space of two or three dimensions for the program's own objects; "draw", not "choose", for the law. Prior work:
`python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude DRAWN-COMBINE-20261218-001`. Publication hold
check.

Write `research/DRAWN-COMBINE-20261218-001/referee-R1/report.md` with a shell heredoc (verdict first; a table of claims with
verdicts; details), confirm it exists, and reply with a summary under 300 words.
