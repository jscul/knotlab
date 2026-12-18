# Referee brief: PAPER-REVISION-20261218-001 (the G1 paper's second draft, changed text only)

You are the independent referee of the changed text of a working-paper draft in /home/jscul/p-vs-np-contact-first. Read
AGENTS.md first. You did not write it. Do not commit, do not edit any file outside
`research/PAPER-REVISION-20261218-001/referee-R1/`, stop no other process. Cap every run with
`systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

The first draft, `research/OBSTRUCTION-PAPER-20261218-001/what_growth_reads.tex`, was refereed (its `referee-R1/report.md`:
no Block, fixes applied). The second draft is `research/PAPER-REVISION-20261218-001/what_growth_reads.tex` (and `.pdf`,
`replay.py`, `changes.md`, which lists every change by section and line with what it rests on). Check only what changed:
run `diff -u` between the two .tex files and the two `replay.py` files, and for every changed hunk:

1. The inserted section (from `research/HEIGHT-BOUND-20261218-001/paper_section.tex`; its study's `finding.md` with "After
   the referee", `referee-R1/report.md`, `decision.md`, `advisor_close_answer.md` section C): every statement matches the
   refereed record, proofs are complete as written in the paper (Lemma 7.2, Corollary 7.3, Propositions 7.4 and 7.5), and
   nothing is stated beyond the record's scope (as size grows, almost surely, in holder steps; four arms proved; W0 under a
   measured condition; three-name flips, cap four and the menus without minimality on a measured count; the uniform pair
   draw open for the method; nothing at a fixed size; bond distance not compared).
2. The revised abstract, first-page table and conclusion state exactly that scope.
3. Each of the six sentences `changes.md` says the new section made wrong: was it wrong, and is the fix right? Did any
   other sentence of the first draft become wrong and stay unchanged?
4. The page-one condensation changed no statement.
5. Words: "directions" for the program's growth, "dimension" once and marked; glossary words; no words from a space of two
   or three dimensions for the program's own objects.
6. Run `replay.py --quick` (and say whether you ran the full replay); check the new `height` part's numbers.
7. Publication hold check.

Write `research/PAPER-REVISION-20261218-001/referee-R1/report.md` with a shell heredoc (verdict first: Block, fixes needed,
or ready for John; then a table of the changed hunks with verdicts), confirm it exists, and reply with a summary under 250
words.
