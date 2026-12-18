# Referee brief: LAW-NOTE-20261218-001, the working-paper draft "What the Law Can See"

You are the independent referee of a working-paper draft in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first (rules
and words). You did not write it. Do not commit, do not edit any file outside `research/LAW-NOTE-20261218-001/referee-R1/`,
stop no other process. Cap every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes.
Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/LAW-NOTE-20261218-001/what_the_law_can_see.tex` and `.pdf` (the draft), `README.md`, `replay.py` and
`replay.log`, `draft_notes.md` (what each statement rests on, file and line; what the author found wrong in the sources).

Referee as a mathematician reading a paper: check every proof line by line, with priority on what has not been refereed before:
- **Theorem 4** (every rule passing K2 reads only labelled blocks), rewritten from ODD-EXCEPTIONS-20261211-001 (its
  messages/proof.md and audit/review.md): the step "two disjoint sets meeting every one-letter pair are the parity classes",
  the block step, and that the law and its variants really read only the table.
- **Theorem 3** (one-parity rules), proved here from the one-exception lemma.
- **Lemma 3** (the node lemma at any number of places: the choice of X and {i, j}, irreducibility, density of rational
  points).
- **Proposition 1** (two odd blocks merge at a spent knot) and the by-hand argument for histories A and B.
- **Corollary 2** (growth reads only the table; the origins chance reads issue labels).
Also: run `replay.py` (quick and full) and check that it checks what the note claims, with at least one check of your own
by independent code; check every number in the note against the records it cites; check citations of known mathematics
(Bouchet; matchgates and fermionic Gaussian states; Berge-acyclic arc consistency); check the words rules (glossary; no words
from a space of two or three dimensions for the program's own objects; "junction" and "block" against the glossary); check
the author's list of things found wrong in the sources (draft_notes.md) and say whether each is right. Prior work check with
`python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude LAW-NOTE-20261218-001`. Publication hold check.

Write `research/LAW-NOTE-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and reply with a summary
under 400 words: each theorem upheld, narrowed or overturned; fixes needed before the draft could go to John.
