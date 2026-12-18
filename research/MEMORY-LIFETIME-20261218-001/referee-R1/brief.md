# Referee brief: MEMORY-LIFETIME-20261218-001 (how long the drawn-choice memory lasts)

You are the independent referee of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not write it.
Do not commit, do not edit any file outside `research/MEMORY-LIFETIME-20261218-001/referee-R1/`, stop no other process. Cap
every run with `systemd-run --user --scope -q -p MemoryMax=8G ...` (the study peaked at 7.1 GB), each under about 20 minutes.
Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`. **Hazard:** never import or run
`research/FOUR-RECEIVERS-20261216-001/entrance_check.py` from its folder; treat every other study's files as read-only.

Records: `research/MEMORY-LIFETIME-20261218-001/` — `finding.md`, `preregistration.md` (frozen 18:16:52 UTC; hashes in
`bench/out/FROZEN.txt`; deviations), `advisor_freeze_question.md`, `advisor_freeze_answer.md`, `bench/` and `bench/out/`,
`brief.md`. Context: `research/DRAWN-CHOICE-20261218-001/` (decision, finding with its added sections, `referee-R1/`
including `out/erase.json` and its code), the law `research/COMBINE-AGAIN-20261215-001/words.py`.

Claims:
1. Every class of the next draw from each branch state, labelled with the law: 292 fixing against 384 erasing pairs in
   branch 1 and 792 against 96 in branch 2 (first decisive draw erases with chance 96/169 and 4/37); after every fixing
   draw every living pair of the erasing classes is refused; erasing and fixing draws leave only parity parts, neutral
   draws keep a guard.
2. Fixed states can still be joined: the four distinct fixed states of branch 1 each join the eight of branch 2 within 6
   further draws; all 32 joinings replayed with the law end in exact renamings (route chances about 6e-14 to 3e-6).
3. Under free draws (16 runs per branch to 2,000 draws, frozen weighting, exterior included) the paid difference (2
   against 1 odd-capable outputs) ends in all 32 runs, after a mean of 14.9 and 17.9 draws; a refused output never pays
   again (proved); 141 of 146 pairs of settled states join, 5 undecided at the search cap, none refuted; the lineage lists
   and co-presence keep their branch's shape in 11 and 13 of 16 runs but read the record's labels; starting part shares
   follow a Pólya urn; guards return in 27 of 29 settled runs.
4. The stop verdict: "every fixed pair still joinable", reported as "not fixed", not "erased".

What to do: with code of your own (importing only the law `words.py`, after checking it against literal tables), recompute
claim 1's labels and counts at both branch states, rebuild and replay several of claim 2's joinings, regrow several free
continuations with the stated seeds and check when the paid difference ends, and check the proof that a refused output
never pays again. Press on: whether "joinable by a further route of tiny chance" is the right test of "not fixed" (both
branches drawn freely meet, or one route exists?); whether the five undecided pairs could be fixed pairs; whether
"the paid difference ends" can be told apart from "both branches lose the readers" (a reading that no longer pays in either
branch carries no memory either way); whether the result is about the model or the scaffolds (the supplied state, the
copies, the reader). Words: the new study-local words "parity part", "settled", "starting part" against the glossary
(`publication/knotlab/INTUITIONS.md`) and the records; no words from a space of two or three dimensions for the program's
own objects. Prior work: `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude
MEMORY-LIFETIME-20261218-001`. Publication hold check.

Write `research/MEMORY-LIFETIME-20261218-001/referee-R1/report.md` with a shell heredoc (verdict first; a table of claims with
verdicts; details), confirm it exists, and reply with a summary under 300 words.
