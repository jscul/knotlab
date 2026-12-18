# Author brief: OBSTRUCTION-PAPER-20261218-001, a working-paper draft

You are the author of a working-paper draft in /home/jscul/p-vs-np-contact-first, working for the Claude thread that
orchestrates it. Read AGENTS.md first (rules; words: the glossary of publication/knotlab/INTUITIONS.md and
.codex/skills/common-verbiage/SKILL.md; "hank" for graph theory's block, "hank table" for the parity table where a hank's
branches meet; no words from a space of two or three dimensions for the program's own objects, the literature's name given
once and marked; known mathematics cited once with what the paper adds). Write only inside
`research/OBSTRUCTION-PAPER-20261218-001/` (and /tmp scratch). Do not commit, do not touch `publication/` (publishing is
John's decision), do not edit `research/LAW-NOTE-20261218-001/` (copy what you reuse), and stop no other process. Cap any
computation with `systemd-run --user --scope -q -p MemoryMax=8G ...`. Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python
-B`; pdflatex and latexmk are installed.

## What the paper is

One working paper (about 15 to 20 pages) on **what a growth law that reads only its own table of missing words can read of
its history, and why every reading tested so far grows nothing like a space** (the program's goal G1, `docs/RESEARCH_GOALS.md`).
It extends the refereed draft `research/LAW-NOTE-20261218-001/what_the_law_can_see.tex` (with its README, replay.py,
CITATION.cff, `draft_notes.md`, `referee-R1/report.md` and `decision.md`). Same format and byline ("John Cullen · Prespatial
Labs"), marked **Draft, not published**; a new title of your choice in plain words. Parts:

1. **Two holders: no knot rule reads inside a hank.** The note's content, kept, with its referee's fixes and the
   corrections already logged against it (`docs/CORRECTIONS.md`, entries of 2026-12-17 and 2026-12-18: ODD-EXCEPTIONS-20261211-001
   proved first that every rule passing the knot test reads only labelled hanks; ordered places do not help; the third holder
   is an exit from the theorem, not a route for growth). Shorten where the new parts make a section secondary.
2. **Three holders: the table reads joins, the menu fills.** `research/THIRD-KNOT-20261218-001/` (`finding.md` with "After the
   referee" and "After the closing advice", `referee-R1/report.md`, `advisor_close_answer.md` section C). Lemma A stated for
   histories (the referee showed it fails outside them), Lemma B, the identity T + 2S = 2(K − 1), the menu account, and the
   count bounds C2 and C3 of the advisor's answer. C2 and C3 were never recomputed: prove them in the paper or check them
   against `referee-R1/out/press.txt` and label them; do not state them unchecked.
3. **The flip menu: reads joins, grows only doubled links.** `research/FLIP-MENU-20261218-001/` (`finding.md` with both
   added sections, `preregistration.md` for the full proofs of F1 to F3, `referee-R1/report.md`: its proof of corollary (iii),
   that the hanks form a tree; section 7a, only the two parity rules give a nonempty flip menu at the seed among the 88 count
   rules passing the knot test; F3 is a sketch). Include the quotient intuition (a menu that pairs only names equal in the
   cokernel never joins two classes) as a remark, labelled.
4. **What is left open.** Three-name flips: the referee's probe (section 7b) and the frozen study now running
   (THREE-FLIP-20261218-001). Leave this section as a short statement of the probe's numbers, labelled exploratory, and a
   placeholder sentence for the study's outcome; the orchestrator fills it in when the study closes.
5. **What it means for G1** in two or three paragraphs: the readings closed (the law's existence menu at caps two and three
   or more, the flip menu under the parity rules at caps three to six, every other count rule's empty flip menu, draws
   weighted by counts) and the scope the referees set; keep claims within the evidence; no claims about physics.

Leave SELVAGE-WALK out (a different family). Cite prior records once each: ODD-EXCEPTIONS-20261211-001,
THIRD-HOLDER-20261123-001, PRODUCTIVE-CHOICES-20261214-001, READ-THE-NEXT-SIX-20261212-001.

## Rules for the draft

- Every theorem has a proof in the paper or a precise citation to a refereed record; label anything computed as computed,
  with its range; label conjectures and sketches.
- The replay script recomputes the paper's numbers at small sizes (seconds to minutes) from the records' engines or your
  own, and the README says how to run it.
- Compile the PDF; fix all LaTeX warnings that affect the output.
- Consult the advisor once, on the finished draft, for counterexamples to the theorems as you stated them and for wording:
  write the question under /tmp, run `ADVISOR_CAP=40 /tmp/advisor/ask_opus.sh obstruction-paper <question.md>`, read the
  answer with `/tmp/advisor/wait.sh <ticket>` as a background command, and record what you adopted.
- Write `research/OBSTRUCTION-PAPER-20261218-001/draft_notes.md`: what each section rests on (file and line), what you
  proved that was only sketched before, anything you found wrong in the sources (file and line; the orchestrator logs
  corrections).

Reply with a summary under 400 words: the draft's files, the theorems and their status, anything found wrong, and what a
referee should press first.
