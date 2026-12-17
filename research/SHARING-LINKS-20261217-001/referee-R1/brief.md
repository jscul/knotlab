# Referee brief: SHARING-LINKS-20261217-001 (both tickets)

You are the independent referee of a study in the Prespatial Labs repository at /home/jscul/p-vs-np-contact-first. Read
AGENTS.md (standing rules, words) and the glossary of publication/knotlab/INTUITIONS.md first. You did not write this
study. Your job is to try to break its claims, with your own code where a claim is computed. Do not commit, do not edit
any file outside `research/SHARING-LINKS-20261217-001/referee-R1/`, and stop no other process. Cap every run of your own
with `systemd-run --user --scope -q -p MemoryMax=8G ...` and keep each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B` (it has numpy; system python3 has none).

## The law and the records

- The law: `research/COMBINE-AGAIN-20261215-001/words.py` (decision diagram of the MISSING words of a state; `seed()`,
  `pay(h, x, y, first)`; names issued at payment k are `9 + 6(k-1)` to `14 + 6(k-1)`; `issue(x)` gives the issuing rule).
  Reached through `research/FOUR-RECEIVERS-20261216-001/prepare.py`.
- The structure theorem the study rests on: `research/BEYOND-EIGHT-20261215-001/reduction/proof.md`, in particular
  its first section "Which exterior words are missing" (single-exception criterion; blocks of the rule multigraph;
  local tables: at an O rule the even rows except the all-zero row and the row with one on each exposed letter and
  m_vB mod 2 at each incidence; at a block the parity |B|-1) and the later reduction to P, Q, T, C sites. BEYOND-EIGHT
  itself has had no independent referee.
- The study's code and outputs: `research/SHARING-LINKS-20261217-001/bench/` (fflib.py, divisions.py, ff_modp.py,
  histories.py, run_ff20.py, sep.py and their logs). Predictions written before the runs: `bench/predictions_16.md`,
  `bench/predictions_main.md`. The advisor's ranking: `advisor_ranking_answer.md`.

## Claims to referee

**Ticket A (four groups).** Definitions: a division is a split (D, rest) of the living names; its rank is the rank over
the rationals of the 0/1 table of missing words (rows: D-part words, columns: rest-part words). One bit passes when the
rank is at most two. For four names, the pairings ab|cd, ac|bd, ad|bc induced by rank-two divisions.
- A-i. In the 12-name state and the three 16-name states, the rank-two divisions with at least two names on each side are
  exactly 1; 2, 3, 2 in number, all made by removing one rule, and none cross.
- A-ii. Across all 18 states of three payments (one per choice of issuing rules, `histories.py`) and the bench's eight
  free draws (`histories.DRAWS`), rank-two crossing divisions occur exactly in the states whose rule multigraph has a
  block of four rules (three crossing pairs: the three pairings of the four rules' groups of names), and no rank-two
  division is new beyond single names, the links of the block-and-rule tree (after BEYOND-EIGHT's split of an O site
  with two changing places, which explains the extra divisions {7,8} and {13,14}), and the groupings at a block of four.
- A-iii. In all those states, the number of pairings of four names induced by rank-two divisions is 0, 1 or 3, never 2;
  likewise at rank at most three; at rank at most four every four names get all three.
- Method note: divisions are reduced to their counts per issuing rule, using that names issued by one rule are
  interchangeable (checked on each table by exact transposition invariance). This reduction is a candidate scaffold:
  check it, and check at least two 20-name states without it (by sampling divisions, or exhaustively if you can).

**Ticket B (free-fermion form).** Claim: for every state of the law (indeed every connected system of BEYOND-EIGHT's
family with a nonempty missing table), there is a skew-symmetric matrix A over the rationals (or any field large enough)
and a base word w0 such that a word w is missing exactly when the principal Pfaffian of A on the set where w and w0
differ is nonzero. Construction (fflib.glued_matrix): one matrix per local table of the block-and-rule tree, in the frame
twisted by the base filling (a rule's table then vanishes exactly at two sets, a block's at none); glue along each
incidence by adding a coupling +1 between the two copies of y_vB and taking the Schur complement on that pair. Claimed
reason it is exact: in the twisted frame every node's support holds even sets only, so the Pfaffian of the glued pair is
a single product (b = parity of the rule side), never a sum of two terms.
- B-i. Exact agreement over all 2^n words at 12, 16 and all 26 states at 20 names (`bench/ff20.jsonl`).
- B-ii. On the FOUR-RECEIVERS 80-payment history (328 living names), over GF(2147483629) and GF(2147483587): 200
  sampled missing words, 200 uniform words, 200 two-name flips and 65,400 flips of one fixed name with every other name,
  all predicted correctly (`bench/ff80.log`).
- B-iii. Corollary: every missing table of the family is an even delta-matroid (the literature: the nonsingular principal
  submatrices of a skew-symmetric matrix form a delta-matroid, Bouchet), so the exchange property holds for all missing
  words in every state.

## What to do

1. Reproduce A-i to A-iii with an implementation of your own (rank over the rationals; your own enumeration of states).
   Try to find a rank-two division outside the stated list, or four names with exactly two pairings, in any state up to
   20 names; and say whether the "interchangeable names" reduction is exact.
2. Check B by an independent route: for instance compute, without the tree, whether the missing table at 12 and 16 names
   is a twisted Pfaffian support (your own construction or search), and test the study's glued matrix against words.py
   on states the study did not run (four payments, 24 names, exhaustively or by sampling). Read the gluing argument and
   say exactly where it could fail (twisting conventions, the Schur complement, node tables whose two zero sets nest,
   tables with few places, E rules).
3. Press on definitions: rank versus distinct rows; whether "six of seven" is the right plane criterion (Radon); whether
   reading only the missing table is a scaffold.
4. Prior work: run `python3 -B scripts/track.py objects "<query>" --until 2026-12-17 --exclude SHARING-LINKS-20261217-001`
   with queries of your own in other words (Pfaffian, delta-matroid, free fermion, matchgate, split decomposition, tree
   metric, one-bit separation, four-point condition), and report any earlier study of the same object the study does
   not name in its preregistration (to be written at `research/SHARING-LINKS-20261217-001/preregistration.md`; it may
   appear while you work). Also say whether "missing tables are Pfaffian supports" or "projections of such constraint
   systems are representable delta-matroids" is known in the literature (matchgates, Kazda-Kolmogorov-Rolinek on even
   delta-matroids, Bouchet, Wenzel, fermionic Gaussian states).
5. Publication hold check: say whether anything here amounts to an efficient general method for SAT, factoring or
   breaking cryptography (it should not; say why).

Write your report to `research/SHARING-LINKS-20261217-001/referee-R1/report.md` using a shell heredoc (the file tool
may refuse that name), put your code under `referee-R1/`, and reply with a summary of under 400 words: for each claim
upheld, narrowed or overturned, with the evidence.
