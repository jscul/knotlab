# Author brief: PAPER-REVISION-20261218-001, the G1 paper's second draft

Write only inside `research/PAPER-REVISION-20261218-001/` (and /tmp scratch). The first draft's folder
`research/OBSTRUCTION-PAPER-20261218-001/` is committed and its files are bound by a closed proof manifest: read it, copy
from it, never edit it. Do not commit, do not touch `publication/` (publishing is John's decision), stop no other process,
cap any computation with `systemd-run --user --scope -q -p MemoryMax=8G ...`, use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

1. Copy the first draft's `what_growth_reads.tex`, `README.md`, `CITATION.cff`, `replay.py` and `variant.py` into this
   folder (same file names), and mark the copy "Second draft, not published".
2. Insert `research/HEIGHT-BOUND-20261218-001/paper_section.tex` (as revised to its referee) where it belongs (section 7 or
   8), renumbering as needed, with the fixes in the HEIGHT-BOUND decision record and its advisor's checks
   (`research/HEIGHT-BOUND-20261218-001/decision.md`, `finding.md` with "After the referee", `advisor_close_answer.md`
   section C). Revise the abstract, the first-page table and the conclusion to state the family's closure as the advisor
   worded it: no fixed number of directions as size grows, almost surely, in holder steps; proved for four arms (the flip
   menu alone, the blind draw, the law's menu under the odd rule, joint-state weights), under a measured condition for the
   law's menu under W0, resting on a measured count for three-name flips (FT, TF), cap four and the menus without
   minimality; the uniform pair draw open for the method (the record's equal-slot weighting, A454); nothing settled at a
   fixed size; bond distance not compared. Cite BOND-WIDTH-20261211-001 once. Keep every other part of the first draft as
   refereed, except where the new section makes a sentence wrong (then fix it and list it).
3. Words: prefer "directions" for the program's growth; "dimension" only once, marked as the literature's word; glossary
   words otherwise.
4. Extend `replay.py` with the section's cheap checks (at small sizes, seconds to minutes) if any can be replayed; otherwise
   say which numbers are taken from the refereed records. Run `--quick`, compile the PDF with no LaTeX warnings that affect
   the output.
5. Write `changes.md`: every change from the first draft, by section and line, with what it rests on (file and line), so a
   referee can check only the changed text. Include `diff -u` statistics.

Reply with a summary under 250 words.
