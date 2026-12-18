# Author brief: LAW-NOTE-20261218-001, a working-paper draft

You are the author of a working-paper draft in /home/jscul/p-vs-np-contact-first, working for the Claude thread that
orchestrates it. Read AGENTS.md first (rules; words: the glossary of publication/knotlab/INTUITIONS.md and
.codex/skills/common-verbiage/SKILL.md; no words from a space of two or three dimensions for the program's own objects, the
literature's name given once and marked; known mathematics cited once with what the note adds). Write only inside
`research/LAW-NOTE-20261218-001/` (and /tmp scratch). Do not commit, do not touch `publication/` (publishing a paper is John's
decision), and stop no other process. Cap any computation with `systemd-run --user --scope -q -p MemoryMax=8G ...`. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`; pdflatex and latexmk are installed.

## What the note is

A short working paper (about 8 to 12 pages) on **what the eight-name growth law can see**: its missing tables, its menu, and
what its growth reads. Follow the format of `publication/knotlab/notes/what-the-present-remembers/` (LaTeX preamble and
style, README with a short summary and a table, a replay script that checks every number the note states, CITATION.cff);
byline "John Cullen · Prespatial Labs" as in the existing notes, marked **Draft, not published**. Sections:

1. **The law and its local tables.** The eight-name law (`research/COMBINE-AGAIN-20261215-001/words.py`) and the first section
   of `research/BEYOND-EIGHT-20261215-001/reduction/proof.md` ("Which exterior words are missing", lines 9 to 35): the single
   exception criterion, blocks, local tables. This section is all the note rests on; it was re-derived by the MENU-TREE referee
   (`research/MENU-TREE-20261218-001/referee-R1/report.md`). Say plainly that the rest of BEYOND-EIGHT's reduction is not used.
2. **Every missing table is a free-fermion pattern.** `research/SHARING-LINKS-20261217-001/freefermion.md` (proof, the
   referee's general node lemma, computed checks), corollary: exchange for all missing words (Bouchet). Cite matchgates and
   fermionic Gaussian states once.
3. **Rules whose missing words share one parity read only labelled blocks.** The advisor's theorem in
   `research/KEEP-LINKS-20261218-001/advisor_stop_answer.md` (section A) is a **sketch, not yet checked**: write a full proof
   (from the single-exception argument with "constant" read as "an allowed word of the other parity"), check it against the
   KEEP-LINKS data (`research/KEEP-LINKS-20261218-001/scan.md`, its referees' reports), and state its exact scope. Then the
   complement mechanism: the law's rule has both constant exceptions, exchanged by reversing every letter, and at a knot with
   all names spent and two odd blocks its table merges those blocks; the six one-sided rules keep them but their own growth
   almost never makes such knots (`scan.md`, `referee-R1` and `referee-R2` of KEEP-LINKS, `advisor_grow_answer.md`). Also the
   JUNCTION-ORDER result that the table cannot give a block's ring (`research/JUNCTION-ORDER-20261217-001/decision.md`).
4. **The menu is unit propagation on the block tree.** `research/MENU-TREE-20261218-001/menu.md` and its referee (Berge-acyclic
   citation; ODD-EXCEPTIONS-20261211-001 as prior work, with what this adds).
5. **What the full states keep (optional, short).** The LINK-COUNT pair counts (`research/LINK-COUNT-20261217-001/`,
   preregistration and `bench/pairs_checks.log`; advisor's predictions 1 to 5 matched exactly, 6 not run; its closed formula is
   unverified, so state only what was computed).
6. **What it means for space from a law (G1)** in two paragraphs: an obstruction for laws built on one counting rule; what a
   law would need (to read its own meetings inside a block). Keep claims within the evidence; no claims about physics.

## Rules for the draft

- Every theorem has a proof in the note or a precise citation to a refereed record; label anything computed as computed, with
  its range; label conjectures.
- The replay script recomputes the note's numbers from the law's own engine at small sizes (seconds to minutes), and the
  README says how to run it.
- Compile the PDF; fix all LaTeX warnings that affect the output.
- Write `research/LAW-NOTE-20261218-001/draft_notes.md`: what each section rests on (file and line), what you proved that was
  only sketched before, anything you found wrong in the sources (say which file and line; the orchestrator logs corrections).

Reply with a summary under 400 words: the draft's files, the theorems and their status, anything found wrong, and what a
referee should press first.
