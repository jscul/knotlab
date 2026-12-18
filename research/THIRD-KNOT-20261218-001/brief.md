# Author brief: THIRD-KNOT-20261218-001

You are the author of a bounded study in /home/jscul/p-vs-np-contact-first, working for the Claude thread that orchestrates
it. Read AGENTS.md first (rules, words, compute limits; the glossary of publication/knotlab/INTUITIONS.md, including the new
entry "Hank; hank table"). Write only inside `research/THIRD-KNOT-20261218-001/` (and /tmp scratch); do not commit; stop no
other process. Cap every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`; time a small part first; keep each run
under about an hour and the study under about three hours of compute. Use `/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

## The question

The LAW-NOTE draft (`research/LAW-NOTE-20261218-001/what_the_law_can_see.pdf`, Theorem 4 and section 06; its referee report)
proves that under the eight-name law and every rule passing the knot test, growth that reads only its missing table sees the
labelled hanks and never which knots of a hank are joined. The theorem needs **two holders per spent name** (Lemma 0). The
advisor's top open route (`research/LAW-NOTE-20261218-001/advisor_close_answer.md`, section A, item 2): **let a name stay
available until a third knot takes it**, keeping everything else (the rule W0 = odd counts and both constants on eight
places; the table of missing words as the projection of all rules; the menu; the named draw). By hand it found that Theorem 4
fails at once for parity with three holders (its example of four odd-parity knots). THIRD-HOLDER-20261123-001 found that
ordinary growth never takes a name a second time and that one such birth already makes new structure.

## What to do

1. Define the variant law exactly and implement it, preferably by generalising the law's own engine
   (`research/COMBINE-AGAIN-20261215-001/words.py`; see how `research/KEEP-LINKS-20261218-001/bench/words_w.py` parametrised
   it) or with a count-vector engine like `research/KEEP-LINKS-20261218-001/bench/scan.py`. Check it reproduces the law
   exactly when no name is taken a third time.
2. Write `research/THIRD-KNOT-20261218-001/preregistration.md` before the first evidence run, with the advisor's first step
   and stop rule: (a) under W0, systems on three to six knots where some names have three holders: do tables differ between
   systems with equal labelled hanks (name for name, as the law reads tables; KEEP-LINKS's lesson)? (b) can two missing words
   now differ in one letter, so that "the pair is legal by the menu" and "the next table is nonempty" come apart; if so,
   freeze one of them as the variant's legality and say why; (c) grow 16 tapes to 100 births under the variant against a draw
   blind to the table; does growth close short cycles (and pay linked knots) more often than the blind draw on at least 13 of
   16 tapes? Stop: no separation under W0 up to six knots, or no gain on 13 of 16 tapes. Predictions: the advisor's (a
   separation about 0.8; a G1 candidate 0.05 to 0.1). Consult the advisor once before freezing:
   `/tmp/advisor/ask_opus.sh third-knot <question.md>` (question under /tmp; read with `/tmp/advisor/wait.sh <ticket>` as a
   background command). Name every scaffold (the cap of three holders, the legality chosen in (b), the blind draw).
3. Run, and write `research/THIRD-KNOT-20261218-001/finding.md`: the definitions, the frozen design, the results with exact
   numbers and file paths, the predictions held or failed, the scaffolds, and what it means for G1 in plain words (glossary
   words; "hank" for graph theory's block; no words from a space of two or three dimensions for the program's own objects;
   name the weighting whenever you say typical or rare). Note: deciding a word with three holders is a general constraint
   problem; keep sizes small.
4. Publication hold: say whether anything bears on SAT, factoring or cryptography (it should not).

Reply with a summary under 400 words: the result, the evidence class, the files, and anything the orchestrator must check.
