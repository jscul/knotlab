# Author brief: HEIGHT-BOUND-20261218-001

You are the author of a bounded study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first (rules, words, compute
limits). Write only inside `research/HEIGHT-BOUND-20261218-001/` (and /tmp scratch); do not commit; stop no other process.
Cap every run with `systemd-run --user --scope -q -p MemoryMax=8G ...`; time a small part first; each run under about an hour
(cut a longer one, record the cut before the run, report what was not run as "not run"). Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

## The question

Every menu read from the table that the program tried for G1 (space from a law) grows a tree, a blind draw, or holder
steps that add about one per doubling of size (`research/THREE-FLIP-20261218-001/decision.md` and `finding.md` with "After
the referee" and "After the closing advice"; `research/FLIP-MENU-20261218-001/`; `research/THIRD-KNOT-20261218-001/`; the
refereed paper draft `research/OBSTRUCTION-PAPER-20261218-001/what_growth_reads.tex`). At these sizes that only excludes
four or fewer directions. The advisor (`research/THREE-FLIP-20261218-001/advisor_close_answer.md`, section A.1) proposed
closing the family at every size with an argument already proved in the record:
BOND-WIDTH-20261211-001's height argument (`research/BOND-WIDTH-20261211-001/balls/proof.md`, "Paying for the height of a
prefix", and its "Eight places" paragraph): charge each birth to one earlier knot that stays linked to the newborn for
good; if every knot's conditional chance of being charged for the next birth is at most C/(n + 1) (with a stopping-time
treatment of an eventual random constant, and at most O(log n) exceptional births), the charge tree has depth O(log n)
almost surely, so every knot is within O(log n) holder steps of the seed, the balls grow exponentially, and no fixed number
of directions is possible. Here a newborn shares its first name with that name's first holder for good, and the named draw
takes the first name uniformly among the N_p available names that have a partner, so a knot's chance is at most 8/N_p. The
advisor's odds: N_p stays linear on the named-draw arms 0.97; the pair draw escapes the bound 0.1; a G1 positive at most
0.02. These are ideas to test, not results.

## What to do

1. **Lemma (the height bound for these menus).** State and prove, for the variant law (THIRD-KNOT's: a name available with
   one or two holders, spent at three; caps four and above as parameters), a general lemma: for any menu and any draw whose
   chance of charging one knot is at most C/(n + 1) from some birth on, the depth of the charge tree is O(log n) almost
   surely. Check every step of BOND-WIDTH's argument against this setting (that the charge link persists in the knot graph
   of names with two or more holders; how births on two names of one knot are charged; which births, if any, must be
   exceptional). Say exactly what is proved and what is assumed.
2. **The hypothesis, arm by arm.** For each draw tried, give the charge chance:
   - the named draw (a uniform name among names with a partner, then a partner): at most 8/N_p; prove a linear lower bound
     on N_p where you can (for example under the flip menu, where every knot with two own available names offers them, or
     for the law's menu once it is complete), and otherwise measure N_p / n on every arm to the largest sizes stored;
   - the witness draw (THREE-FLIP's scaffold), which picks its first name the same way;
   - the pair draw (a pair uniformly among allowed pairs): the largest share of allowed pairs touching one knot's names,
     times n; measure it on FTpair and TFpair at 400, 1,600 and 6,400 births (and further if cheap);
   - the blind draw and the law's menu with a third holder once it is complete (uniform over available names);
   - draws weighted by counts of missing words, using the pair-weight bound of OBSTRUCTION-PAPER's Proposition 5.6 and
     Lemma 5.7, or by counts of joint states (within 33/32).
   Use THREE-FLIP's stored tapes (`research/THREE-FLIP-20261218-001/bench/out/grow/`, gzipped; its engine
   `bench/engine3.py` may be imported read-only or copied) and grow further only where needed and cheap; FT, TF and F tapes
   exist to 25,600 births.
3. **Directly measure the depth**: the charge tree's depth and the largest holder steps to the seed on the stored tapes, against
   log n, as a check of the conclusion (not evidence for the lemma).
4. Write `research/HEIGHT-BOUND-20261218-001/finding.md` (the lemma and its proof, the arm-by-arm table with what is proved
   and what is measured, the stop verdict as stated in the ticket, what it means for G1 in plain words) and
   `research/HEIGHT-BOUND-20261218-001/paper_section.tex`, a LaTeX fragment ready to go into the paper's section 7 or 8
   (same macros as `what_growth_reads.tex`), which the orchestrator inserts later. Do not edit the paper.
5. Consult the advisor once, before you call the lemma proved: write the question under /tmp, run
   `ADVISOR_CAP=60 /tmp/advisor/ask_opus.sh height-bound <question.md>`, read the answer with `/tmp/advisor/wait.sh <ticket>`
   as a background command. Ask for counterexamples to each step, not a verdict. Record what you adopted.
6. **Scaffolds and words.** Name each scaffold the lemma depends on (the charge rule, the draw, the cap) and say whether the
   result is about the model or about a scaffold. Glossary words (`publication/knotlab/INTUITIONS.md`): knot, hank, holder
   steps (counted between knots); no words from a space of two or three dimensions for the program's own objects (say
   "directions"; a classical name such as dimension at most once, marked as the literature's); name the weighting whenever you
   say typical or rare. Cite BOND-WIDTH once and say what this adds.
7. **Publication hold:** say whether anything bears on SAT, factoring or cryptography.

Reply with a summary under 400 words: the result, the evidence class, the files, and anything the orchestrator must check.
