# Referee brief: THIRD-KNOT-20261218-001

You are the independent referee of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not write it.
Do not commit, do not edit any file outside `research/THIRD-KNOT-20261218-001/referee-R1/`, stop no other process. Cap every
run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/THIRD-KNOT-20261218-001/` — `finding.md` (claims and report tables), `preregistration.md` (with its
deviations appended), `bench/` and `bench/out/`, `brief.md`. Context: `research/LAW-NOTE-20261218-001/` (the draft, Theorem 4
and Lemma 0), `research/COMBINE-AGAIN-20261215-001/words.py` (the law), THIRD-HOLDER-20261123-001.

Claims to referee:
1. The variant law (a name stays available until a third knot takes it; W0; the table of missing words; the menu) is defined
   unambiguously, and with the cap at two holders the engine reproduces words.py's tables and menus.
2. (a) Equal labelled hank data with different tables, from three knots up (432 of 432 groups at six knots with up to two
   spent names per knot; 1,215 of 1,326 in a sample; all 79 and 660 groups in the variant's own histories).
3. (b) One-letter differences between missing words appear; the menu (L1) and "the next table is nonempty" (L2) differ only on
   births that spend no name; L1 was frozen.
4. (c) Lemma A (two full knots make every pair legal) and Lemma B (two independent checks made of knots with at least five
   names of their own make every pair legal): check the proofs line by line, and look for a counterexample. Then: 1,599 of 1,600
   grown states certified, 15 of 16 tapes identical to the blind draw, 0 of 16 gains; the same with a cap of four holders.
5. The post-hoc account (one check: x and y may meet exactly when that check holds them with the same parity) is labelled post
   hoc and computed, not proved.
6. The deviations (a pilot seen before the freeze, lemmas added after it, cuts to the six-knot runs) are disclosed and do not
   change the frozen stop verdict.

What to do: reproduce (a) to (c) with code of your own at small sizes (and the identity of the named and blind draws on a few
tapes), check the lemmas' proofs, and press on whether "growth is blind" depends on the menu's definition (L1 against L2) or on
the draw. Prior work check with `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude
THIRD-KNOT-20261218-001`. Publication hold check.

Write `research/THIRD-KNOT-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and reply with a summary
under 300 words.
