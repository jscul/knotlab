# Author brief: MEMORY-LIFETIME-20261218-001

Write only inside `research/MEMORY-LIFETIME-20261218-001/` (and /tmp scratch); do not commit; stop no other process. Read AGENTS.md first (rules, words, compute limits). Cap every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`; time a small part first; each run under about an hour (cut a longer one, record the cut before the run, report what was not run as "not run"). Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`. **Hazard:** never import or run `research/FOUR-RECEIVERS-20261216-001/entrance_check.py` from its folder; treat every other study's files as read-only (copy code you reuse into your folder or import it read-only after checking it writes nothing at import).

## The question

DRAWN-CHOICE-20261218-001 (`decision.md`, `finding.md` with "After the referee" and "After the closing advice",
`referee-R1/report.md` and its `out/erase.json`, `bench/`) found that two outcomes of one free payment, just after the
four-issue transfer, leave a paid difference after a written rule spends every name alive at the choice, and that no
renaming joins them. But one further drawn payment of an erasing class makes the branches renamings. How long does the
memory last when growth goes on freely under the frozen weighting (a uniformly drawn eligible first name, then a uniformly
drawn legal partner, every living name competing, the exterior included)? The advisor
(`research/DRAWN-CHOICE-20261218-001/advisor_close_answer.md`, section A, #1) proposed by hand that some draws erase the
difference and others **fix** it (a fixing draw fixes R's output or R's companions even, leaves the lineage lists unchanged,
and after it no erasing pair is legal): 792 fixing against 96 erasing pairs in branch 2, 292 against 384 in branch 1, so the
first draw that changes anything would erase with chance about 0.11 in branch 2 and 0.57 in branch 1. It warned that part
shares behave like the literature's Pólya urn, so "the two laws differ" comes cheap: judge memory on a paid reading or on
the lineage relation. Its odds of a positive answer (a fixed pair no renaming joins, with positive chance): 0.6. Ideas to
test, not results.

## What to do

1. Label every class of the next draw from each branch state (66 in branch 1, 75 in branch 2, by the advisor's count) as
   erasing, fixing or neutral, with the exact law; check the advisor's counts; for outcomes that leave the group-vector
   form, decide by names.
2. Test at the group level whether fixed states of the two branches can ever be renamings (a proof if possible).
3. Preregister (`preregistration.md`, before any evidence run): the continuations (16 free continuations per branch, seeds
   stated, under the frozen weighting, exterior included, to a stated horizon timed first), the measure of memory (a paid
   reading on the newest outputs at checkpoints, and the lineage relation; not part shares), the stop as in the ticket
   (`tickets/MEMORY-LIFETIME-20261218-001.json`), the advisor's predictions and odds and your own. Consult the advisor once
   before freezing: question under /tmp, `ADVISOR_CAP=80 /tmp/advisor/ask_opus.sh memory-lifetime <question.md>`, read
   with `/tmp/advisor/wait.sh <ticket>` as a background command; ask for counterexamples and checks; record what you
   adopted. Freeze with the sha256 and time in `bench/out/FROZEN.txt`.
4. Run and write `finding.md`: definitions, frozen design and deviations, results with exact numbers and file paths,
   predictions held or failed, the stop verdict, what it means for G19 (B508 Memory, B510 Recursion) in plain words.
5. Scaffolds: name each (the supplied state at the choice, the transfer's copy, the two classes compared, the weighting, the
   reader) and say whether the result is about the model or a scaffold; vary what is cheap.
6. Words: glossary words; "knot" only in summaries; "issue" said once; no words from a space of two or three dimensions for
   the program's own objects; name the weighting whenever you say typical or rare; "draw", never "choose", for the law.
7. Publication hold: say whether anything bears on SAT, factoring or cryptography.

Reply with a summary under 400 words: the result, the evidence class, the files, and anything the orchestrator must check.
