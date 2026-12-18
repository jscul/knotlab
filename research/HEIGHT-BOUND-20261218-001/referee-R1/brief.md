# Referee brief: HEIGHT-BOUND-20261218-001 (the height bound)

You are the independent referee of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not write it.
Do not commit, do not edit any file outside `research/HEIGHT-BOUND-20261218-001/referee-R1/`, stop no other process. Cap every
run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/HEIGHT-BOUND-20261218-001/` — `finding.md` (the claims), `paper_section.tex`, `bench/` (scripts,
`out/summary.json`, `out/report.md`), `brief.md`. Context: `research/BOND-WIDTH-20261211-001/balls/proof.md` ("Paying for
the height of a prefix" and "Eight places"), `research/THREE-FLIP-20261218-001/` (finding with its added sections, tapes in
`bench/out/grow/`, engine `bench/engine3.py`, `advisor_close_answer.md` A.1), `research/THIRD-KNOT-20261218-001/`,
`research/OBSTRUCTION-PAPER-20261218-001/what_growth_reads.tex` (Proposition 5.6, Lemma 5.7).

Claims:
1. Lemma H: charge each birth to an earlier holder of one of its two names; with C_n = (n + 1) times the largest chance
   that one knot is charged for the next birth, a normalized potential over the charge tree is an exact martingale, so the
   depth is at most e·C·ln n + O(1) almost surely once C_n ≤ C from some birth on; each birth where the bound fails costs
   at most ln(1 + e). Every knot is then within that many holder steps of the seed, and no fixed number of directions is
   possible at any size.
2. Proved at every state (C < 2, every cap of three or more): the flip menu alone (N_p = L), the blind draw, the law's menu
   under the odd rule (N_p ≥ L − 2), draws weighted by joint-state counts.
3. Proved where a condition holds, with the condition measured: the law's menu under W0 (needs a full knot; two full knots
   at every state from birth 16 on its 16 samples extended to 25,600 births); missing-word weights (need a < 1/2; Lemma 5.7
   gives a ≤ 2^−7,367 on the blind tapes).
4. Measured only: three-name flips (FT, TF), the witness draw, cap four, the menus without minimality: N_p/n at 5.0 to
   5.9, exponent within 0.002 of 1 (0.006 on scaffolds); C at 1.07 to 1.42. No proof from the menu alone: a legal history
   under FT and TF keeps only 18 names with a partner after any number of births (checked to 2,005 births).
5. The uniform pair draw escapes: under the frozen charge C_n grows like n^0.38 on FTpair and TFpair to 25,600; two charge
   rules chosen after the data rise like n^0.10; holder steps from the seed stay small (12.9 and 10.6).

What to do: check Lemma H's proof line by line, including the martingale identity, the exceptional-birth cost, the step
from bounded depth to "no fixed number of directions at any size" (what exactly is excluded, in which distance), and
whether the charge link persists in the knot graph of names with two or more holders under every arm. Check each proof
in claims 2 and 3 and look for counterexamples (states where the stated N_p bound fails). Recompute with code of your own
(importing nothing from the study's `bench/`) at small sizes, and on several stored tapes: N_p, C_n under the frozen
charge, the charge tree's depth, and the pair-draw C_n. Press on the pair-draw escape: is it about the draw or only about
the charge rule (does any charge rule keep C bounded there; does the depth itself stay logarithmic, which would make the
"escape" a weakness of the method rather than of the growth)? Check the advisor's history in claim 4. Check that
`paper_section.tex` states only what is proved or measured. Words: glossary (`publication/knotlab/INTUITIONS.md`), "holder
steps", no words from a space of two or three dimensions for the program's own objects. Prior work:
`python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude HEIGHT-BOUND-20261218-001`. Publication hold
check.

Write `research/HEIGHT-BOUND-20261218-001/referee-R1/report.md` with a shell heredoc (verdict first; a table of claims with
verdicts; details), confirm it exists, and reply with a summary under 300 words.
