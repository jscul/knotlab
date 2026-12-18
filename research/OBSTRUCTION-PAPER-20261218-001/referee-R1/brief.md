# Referee brief: OBSTRUCTION-PAPER-20261218-001 ("What Growth Reads of Its History", draft)

You are the independent referee of a working-paper draft in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did
not write it. Do not commit, do not edit any file outside `research/OBSTRUCTION-PAPER-20261218-001/referee-R1/`, stop no
other process. Cap every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/OBSTRUCTION-PAPER-20261218-001/` — `what_growth_reads.tex` and `.pdf` (16 pages), `README.md`,
`replay.py` (`--quick` runs in about 2 minutes; the full run about 17), `variant.py`, `replay.log`, `draft_notes.md` (what
each statement rests on, file and line), `brief.md` (the author's brief). Sources: `research/LAW-NOTE-20261218-001/` (the
earlier refereed draft and its referee), `research/THIRD-KNOT-20261218-001/` and `research/FLIP-MENU-20261218-001/` (findings
with their "After the referee" and "After the closing advice" sections, referee reports, advisor answers),
`docs/CORRECTIONS.md` (entries of 2026-12-17 and 2026-12-18).

What to do:
1. Check every theorem, lemma and proposition line by line. Press first: Lemma 5.7 (new here, not refereed anywhere: a bound
   on the share of allowed words by the parity checks on knots with own names; it carries the claim that count weights are
   near uniform at 100 births); Proposition 5.6 and the count-weighting scope; Theorem 6.3 and Corollary 6.4 as rewritten
   (I2 widened to "nonzero syndrome", (iii) at every cap); whether "history" is enough for Proposition 5.4 and Lemma 5.2;
   Propositions 3.5 and 4.1 and Lemma 5.1, proved here from hand arguments. Look for counterexamples with code of your own
   at small sizes, including systems that are not histories where the statement claims more.
2. Check every number the draft states against the records and against `replay.py` (run `--quick` at least; say whether
   you ran the full replay). Check that each cited record says what the draft says it says.
3. Check the scope: the draft's account of what is closed for G1 must match the referees' narrowings (L1 at caps two and
   three or more; the flip menu under the parity rules at caps three to six; every other count rule's flip menu empty from
   the seed; three-name flips open; count weights bounded, not closed, since no growth weighted by counts was run).
4. Words: the glossary (`publication/knotlab/INTUITIONS.md`), "hank", and the draft's new phrases ("named process", "blind
   process", "coarse" and "fine" hank data, "holder steps", "joint states"): clashes with the glossary or older records; no
   words from a space of two or three dimensions for the program's own objects; known results cited once.
5. Prior work: `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude OBSTRUCTION-PAPER-20261218-001`
   for each new statement. Publication hold check.

Write `research/OBSTRUCTION-PAPER-20261218-001/referee-R1/report.md` with a shell heredoc (verdict first: Block, fixes needed,
or ready; then a table of claims with verdicts; then details), confirm it exists, and reply with a summary under 300 words.
