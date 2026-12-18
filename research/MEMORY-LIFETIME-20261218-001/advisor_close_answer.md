[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $3.26 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

# MEMORY-LIFETIME and DRAWN-COMBINE at their close: next directions for G19

I read both findings, both referee reports, G19 and B506–B510, FIRST-USE, CHOOSE-A-PART, and the code at the lines cited below. Nothing was run. Two things are checked in the record: the 1/88 route chance (from the price rule) and how the urn share is computed. The rates in A are my own estimates and are unverified.

## A. Ranked directions

**What the ranking rests on** (my own estimate, unverified):
- A part with only parity restrictions has a kept set that is a coset, so it can never combine in the strong form. Strong combination needs a live guard.
- In a part of N names, a guard is made by a draw inside one class, with chance about 4/N per draw. A guard is touched with chance about 20/N per draw.
- So each part should hold a small, steady restriction that keeps being renewed. Growth makes, combines and forgets small restrictions, and remembers only how it divided its names.

| # | Direction (goal) | Payoff | Concreteness | First step → stop when | Odds |
|---|---|---|---|---|---|
| 1 | B510 from the seed, with strong combination as the event watched | 3 | 2 (first step 3) | Enumerate every free history from the seed to five draws, up to renaming. Get the full chance of a strong combination (72/24,035 counts one route only), which permissions it changes, and the draw that ends it. Then 16 free runs from the seed, recording per part the restriction beyond the parity form, guards made and ended per draw, and joint effects of nearby draws → restriction per part grows with N (renewal that builds up), or stays bounded while new guards keep coming (renewal that does not build up, which blocks B510's "increasingly rich") | new combinations at a steady rate 0.6; build-up 0.2; richer restrictions ≤ 0.1 |
| 2 | Memory beyond part sizes (B508) | 3 | 2 | Cheap start: fit the largest part's share against descendant names from `descendant_parts` in the existing 32 runs. Then take drawn outcomes with equal part sizes whose tables are not renamings (look first among the 12 distinct fixed states in `step1.json`). Compare their laws of the table up to renaming after k descendant draws, exactly for k ≤ 3, then by samples → the gap levels off above zero (memory of what was chosen, in law), or falls toward zero (memory is only the division into parts) | lasting difference 0.3 |
| 3 | One G19 paper | 3 | 2 | Write the lemma section now: the shrink theorem, the composition formula, the strong-form criterion, the urn, the parity-part moves. Place them against universal reduction, Pólya urns and synergy → freeze the claims after #1 and #2 | a paper 0.8; a positive B510 in it ≤ 0.1 |
| 4 | Not now: more preparations at S, a proof that pure moves join, the forgetting classifier | 1 | 3 | — | — |

**The urn difference is bookkeeping.**
- It needs the record's labels, and it holds for any choice that splits parts unequally.
- CHOOSE-A-PART already proved a result of this kind: part sizes share at least order n^0.3 log n bits with later payments.
- It would count as memory in G19's sense only if read on the table up to renaming, after every carrier is gone. Even then it remembers sizes, not what was chosen. #2 asks the second question.

**A flagship paper: not yet.** It needs three things first:
1. Every main result stated from the seed, with its chance. Combination has one route. Memory has none: DRAWN-CHOICE needs the hand-written state and a written spending, and under free draws its trace ends in about four descendant draws.
2. Memory measured on the table, not on labels.
3. B510 measured.

If #1 and #2 come out as I expect, the paper gives a clear picture with one negative result.

## B. For John

G19 has refereed finite examples of all four of its first questions (recognizing, using, remembering and combining) with the choices drawn by the law, though mostly on states we wrote by hand. Under free growth each restriction is forgotten within a few draws. What lasts is how the names were divided: a difference in odds under the frozen weighting, not something any single history shows for sure. Whether growth keeps making new restrictions faster than it forgets them (B510) decides whether there is a positive flagship result. I expect it renews them without building them up.

## C. Checks

**MEMORY-LIFETIME `finding.md`:**
- **26–27:** "the laws … never coincide" is proved only for starting parts, a record label (`analyze.py` 274–276). For the table itself, the only evidence is the referee's sample at 2,000 draws (418–419).
- **277–278:** "no single history shows its branch" is too strong: one history's share guesses the branch right with chance 0.77 (`referee-R1/report.md` 219–221). "Proves nothing about memory" still stands in the body. Cite CHOOSE-A-PART here.
- **343:** "no lasting memory under free growth" contradicts 416–420. This is the plain-words section John reads, so revise it in place.
- **284 and 346–347:** "about as fast as it settles them" was not measured. The 0.04 is the share of draws that leave no guard, and the checkpoints record no count of guards (`cont.py` 310–318).

**DRAWN-COMBINE `finding.md`:**
- **26:** "Not yet refereed" is out of date (371).
- **52 and 95:** "every reading pays at S" fails for 96 of the 247 sets read in turn (`referee-R1/report.md` 39–40, 168–170).
- **255–266:** the B509 claim should say "in its weak (conjunctive) reading". It should also say the strong form needs no hand-written step (382–386).
- **286–295:** add READ-THE-NEXT-SIX (387–390).

**What holds:**
- 72/24,035 = (1/88)(576/2,185), and 1/88 = (15/66)(6/120), from `smallstates.py` 29–33 with every pair legal (`report.md` 203). This is one route only.
- The urn means 44/92 and 58/92 are the right comparison (`analyze.py` 274–276).

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified. They need committing, staging only that file. Nothing here bears on SAT, factoring or cryptography.


