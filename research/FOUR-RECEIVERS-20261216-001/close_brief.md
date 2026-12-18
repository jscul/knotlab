# Brief: the close of FOUR-RECEIVERS-20261216-001 (ticket Z and the decision record)

You are writing the closing record of a study in /home/jscul/p-vs-np-contact-first for the Claude thread that closes it.
Read AGENTS.md first, then `research/FOUR-RECEIVERS-20261216-001/handover.md` (all of it). Write only these new files in
`research/FOUR-RECEIVERS-20261216-001/`: `decision.md` and `close_notes.md` (and /tmp scratch). Do not edit any other file
of the study (frozen files and files bound by a manifest must stay byte for byte), do not commit, stop no other process.
Cap any computation with `systemd-run --user --scope -q -p MemoryMax=8G ...`; use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.
Never import or run `entrance_check.py` from the study folder (it rewrites a hash-bound file); copy it under /tmp if you
must run it.

## What the study is

Entries B543 and B544 of the tracker (G19), the epic `tickets/FOUR-RECEIVERS-20261216-001.json` and its tickets F, A, B, Z.
- F (B543, the foundations question): `principle.md` (frozen), `minimum.md`, `pairs.md`; its check `review/foundation.md`;
  proof family `proofs/FOUR-RECEIVERS-20261216-001F/` (Proved).
- A (B544, the first test): `design.md` (frozen), `collection.md`, `reading.md`, `controls.md`; its check
  `review/internal.md`; proof family `proofs/FOUR-RECEIVERS-20261216-001A/` (Proved).
- B (B544, the turnover test): `test.md` (frozen), `entrance.md` (both layers), `entrance_advice.md`, `turnover.md`,
  `draw.md`; its check `review/output.md` ("holds with fixes": F1 to F13 on the author's notes, C1 to C6 on the
  coordinator's entrance files; none a Block); proof family `proofs/FOUR-RECEIVERS-20261216-001B/` (Partial).
- Z: "What can the count certify and what can growth carry?" Reconcile the observation, the actual uses and their controls.
- The advisor's reading at the close of THREE-FLIP (`research/THREE-FLIP-20261218-001/advisor_close_answer.md`, A.2):
  `turnover.md` 137–159 prove the restriction survives after all 24 receiving names are spent and through any number of
  replacements (Corollary 7), a finite case of B508 with the schedules supplied by hand; the two registered histories are
  one history in two orders, so no choice is transferred. Check both statements against the records.

## What to write

1. `decision.md` in the program's close format (`.codex/skills/research-next-steps/SKILL.md`, "Report Position and Next
   Directions in Two Tables" and "Record and Report"; see `research/THIRD-KNOT-20261218-001/decision.md` for the shape):
   a **Result** paragraph in plain words for the owner (what F, A and B established, with evidence class, and what Z
   reconciles: what the counts certify, what growth carries, what was supplied by hand: the schedules, the copy's third
   payment, the frozen weighting, the reading of U); links to every note, check and proof family; a section **After the
   independent checks** that states each of ticket B's fixes F1 to F13 and C1 to C6 as it now applies (quoting the
   checker's proposed wording where it narrows a claim; the notes themselves stay unchanged, so this section holds where
   they differ), and the same for any of F's or A's fixes not already folded (check whether they were); the position
   table; leave the next-directions table as a placeholder line "Ranked by the advisor at the close" (the thread asks the
   advisor); **Corrections**, **Goals**, **Assumptions** and **Scaffolds** lines with your proposals.
2. `close_notes.md`: (a) every claim of this study that left its session (reported to the owner in the project thread, or
   in a committed record: search `git log`, `docs/`, the tracker with `python3 -B scripts/track.py show B544` and `B543`,
   and `/tmp/orchestration/STATE.md` for what was told to the owner) that the checks narrow, with a proposed corrections
   entry (verdict Block, Narrowing or Not a block, judged against the theory under test) for each; (b) proposed goals
   checkpoint rows (G19 and any other goal moved); (c) proposed scaffold entries for `docs/ASSUMPTIONS.md` (search the
   register first; supplied schedules, the copy's third payment, the frozen weighting, the reading of U, the entrance
   rules); (d) proposed `proof.md` text for ticket B's proof family and the list of files its closed manifest should bind
   (turnover.md, draw.md, their code and outputs, review/output.md, decision.md); (e) a one-paragraph objects-index entry
   for B and for the study.
3. Words: the glossary (`publication/knotlab/INTUITIONS.md`): "knot" only in summaries ("junction" once in parentheses
   where a record uses it), no words from a space of two or three dimensions for the program's own objects, name the
   weighting whenever you say typical or rare, no study label or start number without saying what it is.
4. Publication hold: say whether anything bears on SAT, factoring or cryptography.

Reply with a summary under 400 words: what the study established, the fixes as folded, the proposed corrections, and
anything the thread must check before closing.
