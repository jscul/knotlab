[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $3.89 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Status.** I'm Opus 5.5 at max effort, standing in for Fable 5.2. I ran nothing. I read:
- `scan.md`, the preregistration, `grow.py`, the logs and `mixed.py`;
- `mixed6.jsonl`: 28 of 40 groups done, none separated;
- the referee's report;
- line 100 of all 32 one-sided tapes and of 8 W0 tapes;
- the count of `"distance": 0` lines in all 96 tapes.

The arithmetic is by hand. Everything below is `unverified` until checked.

## One block is worth nothing for G1, and it makes the obstruction sharper

- **It adds no cycles.** Each payment adds one knot and two links (`grow.py` 97). After P payments every rule's multigraph has exactly P independent cycles. One block only means those cycles share knots.
- **It is what a draw that reads nothing makes.**
  - At payment 100, every pair of names that have a partner is legal: in 14 of 16 tapes of {0,1,3,5,7} (s1: 79,401 = C(399,2)) and in 10 of 16 of {0,2,4,6,7}.
  - The other two {0,1,3,5,7} tapes lack only the 6 × 391 pairs across their one spent knot.
  - W0 allows 39–64% of its 83,028 pairs.
- **The extra memory goes unused.** These rules keep more than W0 only at spent knots, and their growth makes almost none: 0 at payment 100 in 30 of 32 tapes. A spent knot never regains a name, so that count covers the whole tape. Instead a knot's last name, or last two, freeze: that is the no-partner share.
- **The law pays within one link more often.**
  - Same-knot payments: 17.4 per 100 under W0 (11–25), against 4.7 and 5.6 under the one-sided rules. A uniform draw of pairs gives about 5, by hand.
  - Same knot or linked knots: 30% against 15–16%.
  - My reading, not checked: under W0 a knot left with two living names in one block can pay them only with each other. That is how its spent knots arise, with blocks of 2 and 6 places.

## A. Ranking

| # | Direction (goal) | Payoff | Concreteness | My odds | First step → stop |
|---|---|---|---|---|---|
| 1 | The law's menu read off its block tree, as a theorem (G1 obstruction, G18) | 2/3 | 3/3 | 0.5 that the rule is exact | Run prediction 3 on the 16 W0 tapes and the 2,678 five-payment states. Rule: a pair is legal exactly when, after it, no knot has one living name in a single block and every spent knot keeps three blocks or two even ones, minus the chain of two spent knots. Then grow two tapes per rule to 2,000 payments, timing one first. Compare step balls with births from uniform pairs; odds 0.8 that they grow exponentially under every rule. → Exact everywhere: write the proof. First mismatch: name the missing datum and stop. |
| 2 | Rough weave near closing weight 3.747 (G1, G17), run alongside 1 | 3/3 | 2/3 | 0.15 | FIFTH-JOIN's deferred #2: step balls about the seed against about grown roots at 3.748, on new tapes. → One quadratic band on held-out tapes: look for a reason for the weight that the law itself gives (it is now a scaffold, A457, and the referee will press that first). The readings stay apart: record the transition as a jump. |
| 3 | The note: free-fermion form, the one-parity theorem, the complement mechanism, and #1 (G1) | 1/3 for G1, 2/3 as a paper | 3/3 | — | Waits on BEYOND-EIGHT's line-by-line referee; draft once #1 settles. |
| 4 | Ordered knots (G1) | 3/3 if positive | 2/3 | 0.1 | With each knot's places in a cycle, every history becomes knots glued along names, with rings (the literature's ribbon graph). Theorem (a) rules out one-parity rules. Test rules fixed by count and runs of ones that pass K1–K3, on pairs with equal labelled blocks and different ring counts. → No separation through seven knots: G1 leaves laws that read only a table. |
| 5 | Mixed rules at seven knots (G1) | 3/3 if positive | 3/3 | ≤ 0.05 | Finish `mixed6`, redo it name for name, then stop. One of the 42, {0,2,4,6,7}, already grew tape for tape like the one-parity rule {0,2,4,6,7,8}. |

**Why this order.**
- #1 turns four studies into one theorem cheaply, and the note needs it.
- #2 is G1's one candidate whose law reads its meetings. Counting rules provably cannot do that for 46 of the 88.
- #4 is the last route left inside this family.

## B. Flagship or obstruction (one sentence for John)

An obstruction, not a flagship: a law built on one counting rule reads at most the tree of blocks its history makes (proved for 46 of the 88 knot rules, only scanned for the rest), and the six rules that keep more of that tree never make the knots where they keep it, so they grow with nearly every pair legal and read less than the law does.

## C. Checks against `scan.md`

1. **73–74**, "many more cycles": false. Every rule makes P cycles in P payments. Say "the same cycles, joined in one block".
2. **71–72 and 80–81**: the one-sided rules do read spent knots at 32 names, in the referee's states. In their own growth almost no spent knots exist, so add the menu counts above.
3. **67**, prediction 2: holds only vacuously for {0,2,4,6,7}, since no spent knot ever formed; {0,1,3,5,7} gives two cases. In substance it was tested on W0 alone.
4. **60–64 and 70–74**: add the same-knot share. `grow.py` 92 counts linked payments (distance 1) only, which hid the larger gap.
5. **44–47**: the mixed rules were compared by invariants (`mixed.py` 160–174, 209). Invariants can show a difference but never prove two tables equal. The referee's random pairs were compared name for name (`referee-R1/code/randgraph2.py` 74–79).
6. **78–80**: a spent knot is one mechanism, not the only one. Seven of the referee's eight random separations have no spent knot (`referee-R1/report.md` 131).
7. **65**: the control completed 5 to 20 payments; the 6th to 21st emptied the table (`grow_summary.log` 6–7).

Nothing here bears on SAT, factoring or cryptography. In the hivemind I added one consultation entry and one standing fact, both `unverified`.
