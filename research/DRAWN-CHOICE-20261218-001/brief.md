# Author brief: DRAWN-CHOICE-20261218-001

You are the author of a bounded study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first (rules, words, compute
limits). Write only inside `research/DRAWN-CHOICE-20261218-001/` (and /tmp scratch); do not commit; stop no other process.
Cap every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`; time a small part first; each run under about an hour
(cut a longer one, record the cut before the run, report what was not run as "not run"). Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

**Hazard.** Never import or run `research/FOUR-RECEIVERS-20261216-001/entrance_check.py` from its folder (it rewrites a
hash-bound file). Treat every file of that study as read-only; if you reuse its code (`prepare.py`, `turnover.py`, the law
`research/COMBINE-AGAIN-20261215-001/words.py`), import it read-only or copy it into your folder, and check first that the
module writes nothing at import.

## The question

G19 asks what growth can discover about itself; its Memory sub-goal (B508; `python3 -B scripts/track.py show B508`) asks
for an effect that survives the replacement of everything that carried it. FOUR-RECEIVERS-20261216-001 (`decision.md`,
with "After the independent checks"; `turnover.md`, `draw.md`, `review/output.md`) showed a restriction of four intact
issues U, P, Q, R (six sign lists; U and P never odd together) surviving the spending of all 24 receiving names, exactly in
the totals over each issue's descendants. But every schedule was supplied, and the two registered histories were one set of
independent payments in two orders, so no earlier choice was carried.

The advisor's top direction (`research/FOUR-RECEIVERS-20261216-001/advisor_close_answer.md`, A.1): make the choice one the
law itself draws. Just after the transfer (the four-payment copy of each issue), the 88 descendants form one complete part
(`draw.md`), and every pair there costs the same under the frozen weighting (a uniformly drawn eligible first name, then a
uniformly drawn legal partner). A pair inside one lineage keeps the six lists on the totals (Lemma 3 of `turnover.md`); a
pair across lineages i and j keeps only the lists σ for which σ + e_i + e_j is also a list (proved there for companion
pairs; the advisor derived it by hand when one payer is an output name). So a pair across U and P keeps four lists and a pair
across U and Q forces σ_P = 0 or the like; the only symmetries of the state exchange U with P and Q with R; and the first
free draw changes the lists with chance 2,420/17,052 (all by hand, unchecked). Its proposed first step: take a U–P and a
U–Q companion pair as the two branches; in each branch spend every name alive at the choice (the across copy of each
output, then doubles inside every other group); then run the four-payment reader on each newest output. Its prediction:
the totals keep each branch's lists; Q's newest output reads odd after U–P and is refused after U–Q; the outputs allow
0000, 0001, 0010 in the first branch and only 0000, 0001 in the second. Its odds: 0.8. A referee will press first that the
preparation and the copies are still supplied. These are ideas to test, not results.

## What to do

1. **Check the advisor's hand claims first** against the exact law: the 88-name part after the transfer, the classes of
   its 3,828 pairs by the lists they keep, the cross-lineage rule (for every kind of payer, output names included), the
   symmetries of the state, and the chance 2,420/17,052.
2. **Preregistration** `research/DRAWN-CHOICE-20261218-001/preregistration.md`, before any evidence run: the two branches
   (and why they are a choice the law draws: both legal, both of positive chance under the frozen weighting, at one state);
   the spending schedule (every name alive at the choice spent, in a stated order, with what is supplied named); the
   readings; what "differs after every renaming the state allows" means operationally (compute the state's symmetry group,
   or the renamings that preserve the table, and compare verdicts up to them); the stop as in the ticket
   (`tickets/DRAWN-CHOICE-20261218-001.json`); controls (a second pair from each class; the within third payment; a branch
   pair inside one lineage, which should change nothing); the advisor's predictions and odds and your own. Consult the
   advisor once before freezing: write the question under /tmp, run
   `ADVISOR_CAP=60 /tmp/advisor/ask_opus.sh drawn-choice <question.md>`, and read the answer with
   `/tmp/advisor/wait.sh <ticket>` as a background command; ask for counterexamples and checks, not verdicts; record what
   you adopted. Freeze by recording the sha256 and time in `bench/out/FROZEN.txt`.
3. **Run and write** `research/DRAWN-CHOICE-20261218-001/finding.md`: definitions, the frozen design and deviations,
   results with exact numbers and file paths, predictions held or failed, the stop verdict, and what it means for G19 (B508)
   in plain words. If the branches differ after renaming, state exactly which part of the result rests on the supplied
   preparation, copies and spending schedule, and which on the drawn choice.
4. **Scaffolds.** Name each scaffold (the preparation, the copies, the spending schedule, the reader, the weighting) and
   test the result under a different choice of each where cheap (another spending order, another pair from each branch
   class). Say for each whether the result is about the model or about a scaffold.
5. **Words.** Glossary words (`publication/knotlab/INTUITIONS.md`); "knot" only in summaries; "issue" as the records use it
   (the six fresh names one birth issues), said once; no words from a space of two or three dimensions for the program's own
   objects; name the weighting whenever you say typical or rare.
6. **Publication hold:** say whether anything bears on SAT, factoring or cryptography.

Reply with a summary under 400 words: the result, the evidence class, the files, and anything the orchestrator must check.
