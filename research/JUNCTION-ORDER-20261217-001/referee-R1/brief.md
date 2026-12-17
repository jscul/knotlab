# Referee brief: JUNCTION-ORDER-20261217-001

You are the independent referee of a short study in the Prespatial Labs repository at /home/jscul/p-vs-np-contact-first.
Read AGENTS.md (standing rules, words) and the glossary of publication/knotlab/INTUITIONS.md first. You did not write
this study. Try to break its claims, with your own code where a claim is computed. Do not commit, do not edit any file
outside `research/JUNCTION-ORDER-20261217-001/referee-R1/`, and stop no other process. Cap every run with
`systemd-run --user --scope -q -p MemoryMax=8G ...` and keep each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B` (it has numpy).

## Records

- The study: `research/JUNCTION-ORDER-20261217-001/order.md` (claims), `preregistration.md` (predictions, with times),
  `bench/` (ring.py, order.py, order_m.py, same_table.py, pick24.py and their outputs ring.log, order20.jsonl,
  same_table.log, order24.jsonl).
- Its predecessor, already refereed: `research/SHARING-LINKS-20261217-001/` (decision.md, freefermion.md, fourgroups.md,
  bench/fflib.py with the glued-matrix construction, referee-R1/report.md and its code, which you may reuse, for instance
  referee-R1/countread.py for witness counts).
- The law: `research/COMBINE-AGAIN-20261215-001/words.py`.

## Claims to referee

1. With the all-ones skew matrix (every entry above the diagonal one) at every block of the block-and-rule tree, the glued
   matrix's block between the two sides of a pairing of a block of four rules has rank one at two pairings and rank two
   at the third, and the third is the pairing whose sides interleave in the order the block's places are listed; the
   three essentially different listing orders give three different such pairings. (Five histories and two draws at 20
   names; the 24-name survey extends it.)
2. A history whose block of four is a ring of rules and one whose block is a ring with a chord have the same missing table
   under a renaming of names (draws 3 and 4 of the SHARING-LINKS bench; (1,2),(3,9),(4,15) and (1,2),(9,10),(3,15)), and
   different witness counts under every renaming.
3. Witness ranks (exact rank over the rationals of the table of witness counts, the number of settings of the spent names
   that satisfy every rule, across each pairing) are as tabulated in order.md; in six of the seven 20-name states the
   strictly highest is the pairing of non-neighbours in the block multigraph's unique ring of four rules, and in the state
   (1,2),(3,9),(4,10), whose doubled link is the chord, that pairing is the strictly lowest.
4. The 24-name results as order.md states them (once that section is written; if it is absent when you start, check
   bench/order24.jsonl directly).
5. The algebra of "the sign as the cost of reordering": on four places with Pfaffian p − q + r, rank-one conditions
   q = r, p = −r, p = q; the all-ones matrix fails only the interleaved one.

## What to do

- Recompute claims 1 to 3 with code of your own (your own witness counts, your own block ranks, your own renaming test),
  and at least one state with a different random seed for the rule nodes' matrices.
- Press on the reading: is "the history's ring" well defined (a unique Hamiltonian cycle of the block multigraph) in every
  block of four that occurs at 20 and 24 names? Is there a K4 block, and what do witness ranks do there?
- Is witness rank the right law-native reading, or does something simpler in the law (for example the number of spent
  names cut by a pairing) predict the same ranks? Try to find the rule behind the numbers 6, 8, 10, 12.
- Check the claim "the table forgets the order" for an overstatement: does any function of the missing table alone single
  out one pairing in any state?
- Prior work: run `python3 -B scripts/track.py objects "<query>" --until 2026-12-17 --exclude JUNCTION-ORDER-20261217-001`
  with queries in other words (cyclic order, ring, Pfaffian sign, interleaving, witness count rank, junction order).
- Publication hold check.

Write your report to `research/JUNCTION-ORDER-20261217-001/referee-R1/report.md` with a shell heredoc, put your code under
`referee-R1/`, and reply with a summary under 400 words: each claim upheld, narrowed or overturned, with the evidence.
