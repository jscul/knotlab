# Author brief: DRAWN-COMBINE-20261218-001

Write only inside `research/DRAWN-COMBINE-20261218-001/` (and /tmp scratch); do not commit; stop no other process. Read AGENTS.md first (rules, words, compute limits). Cap every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`; time a small part first; each run under about an hour (cut a longer one, record the cut before the run, report what was not run as "not run"). Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`. **Hazard:** never import or run `research/FOUR-RECEIVERS-20261216-001/entrance_check.py` from its folder; treat every other study's files as read-only (copy code you reuse into your folder or import it read-only after checking it writes nothing at import).

## The question

G19's Combination sub-goal (B509; `python3 -B scripts/track.py show B509`) asks whether two independently established
relationships produce a new distinction that requires both. DRAWN-CHOICE-20261218-001 (`decision.md`, `finding.md` with
both added sections, `referee-R1/report.md`, `bench/`) showed one drawn choice, just after the four-issue transfer, leaving
a paid difference after complete replacement. Parts never join (`research/FOUR-RECEIVERS-20261216-001/review/internal.md`),
so combination must happen inside one part. The advisor (`research/DRAWN-CHOICE-20261218-001/advisor_close_answer.md`,
section A, #2) argued by hand: at this state two crossings a, b compose as S ∩ (S + a) ∩ (S + b) ∩ (S + a + b); the two
missing lists, 1100 and 1111, differ by 0011, so any two legal crossings either act independently or make the second
illegal: no joint effect at the lineage level. With a preparation that has seven lists, a pair of crossings (U with P, then
Q with R) together removes 0000, which neither removes alone. Its odds: 0.3 at this state, 0.6 with seven lists. Ideas to
test, not results. Also read the prior combination records (TWO-CHOICES-20261215-001, COMBINE-AGAIN-20261215-001,
JOINT-PAYMENT-20261215-001, COMBINE-CHOICES-20261212-001) and say what this adds.

## What to do

1. Define "a joint effect of two drawn choices on a paid reading that neither has alone" operationally (two drawn
   payments, both legal with positive chance at the states where they are drawn; a paid reading after them; compare with
   each alone and with neither, up to the renamings the state allows), and check it against the prior records' notions.
2. At the state just after the transfer, search every pair of drawn classes (exactly, with the law's engine) for such an
   effect; prove or refute the advisor's reason; if none, build the seven-list preparation (a supplied preparation is a
   sample tested by being possible under the law, A347) and repeat.
3. Preregister (`preregistration.md`) before the evidence runs: the definitions, the search, the controls, the stop as in
   the ticket (`tickets/DRAWN-COMBINE-20261218-001.json`), the advisor's predictions and your own. Consult the advisor once
   before freezing: question under /tmp, `ADVISOR_CAP=80 /tmp/advisor/ask_opus.sh drawn-combine <question.md>`, read with
   `/tmp/advisor/wait.sh <ticket>` as a background command; ask for counterexamples and checks. Freeze with the sha256 and
   time in `bench/out/FROZEN.txt`.
4. Run and write `finding.md`: definitions, frozen design and deviations, results with exact numbers and file paths,
   predictions held or failed, the stop verdict, what it means for G19 (B509) in plain words, and what is supplied.
5. Scaffolds, words and publication hold as in AGENTS.md: name each scaffold and say whether the result is about the model;
   glossary words; "draw", never "choose", for the law; name the weighting whenever you say typical or rare.

Reply with a summary under 400 words: the result, the evidence class, the files, and anything the orchestrator must check.
