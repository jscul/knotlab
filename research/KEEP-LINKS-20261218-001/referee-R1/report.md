# Independent referee report R1: KEEP-LINKS-20261218-001

**Verdict: claims 1, 2 and 4 upheld. Claim 3 upheld as computed, including at 28 names and under every renaming.
Its reading fails one size past, so this is a Block on the no-go and on the decision to park #3 for symmetric knots.
Claim 5's reading holds through 24 names, but its example is wrong, and it fails at 32 names.**

All code is my own (`referee-R1/code/`) and imports nothing from `bench/`. It uses three engines that agree wherever
they overlap:

- a word-level engine, words.py's `pay` generalised to any W (`words_engine.py`);
- a count-level engine built on D (`eng.py`);
- an incremental count-level engine with no D (`nogo5.py`, `reach_growth.pay_count`).

The law itself (words.py, through fflib) is used only as the reference for W0.

## Summary

- **Claim 1 upheld, and beyond W0.** I checked tables and legal pairs on every state through three payments for 10
  rules: W0, odd, {0,2,3,5,7}, {1,2,4,6,7}, {1,3,4,6,8}, and the non-knots {1}, {2}, {0,1,3,4,6}, {1,2,5,6} and
  {0,4,8}.
  - On 12 four-payment states I checked the tables of three rules at word level (24 names). That makes 242 word-level
    checks with 0 mismatches (`claim1_depth3.log`, `claim1_depth4.log`).
  - W0 against words.py: 31 states (all through three payments, plus the draws), 0 mismatches.
  - The reduction is also exact by construction: a spent name is a place in exactly two knots, and W only counts.
- **Claim 2 upheld** (`preds_check.log`): 88 knot rules; 85 with a legal pair at the seed (the three without are
  {1..7}, {0..7} and {1..8}); 48 nonempty after one payment, exactly the "two missing counts differ by two" rules; the
  D facts for draws 3 and 4; {1}, {2} and {4} separate the draws under every renaming, while odd, even and W0 do not.
  Two small points:
  - "Only draw 4 contains (2,0,2,0)" depends on the labels. Draw 3 contains it after swapping its two knots of five
    living names.
  - "Rule {1} sees each linked pair" is not tested by `preds.py`. Under {1} all six pairs of knots are legal in both
    draws.
- **Claim 3 upheld as computed, and extended** (`nogo_d4.log`, `nogo_d5.log`).
  - My own enumeration has 203 states through four payments (1+1+3+18+180), all legal and growing under W0.
  - It finds the same 8 groups, under knot renamings and under every renaming of names (an exact canonical form: merge
    knots whose names are interchangeable in the table, then permute the merged classes).
  - No knot rule separates any group. 412 non-knot rules grow through three payments, and 387 of them separate under
    either kind of renaming.
  - One size past (five payments, 28 names): all 2,678 histories are legal under W0. They give 247 wirings and 45 W0
    groups with more than one wiring. Again no knot rule separates any group, under every renaming.
- **Claim 4 upheld**: 40 knot rules grow on some three-payment history, 35 on all, 35 on some four-payment history and 15
  on all 180. At five payments, 35 grow on some and 9 on all 2,678.
  - Note: the study's "26 three-payment histories" are 18 distinct ones plus the 8 draws, which repeat issuer
    sequences.
  - Note: `scan.md` says "211 states"; the scan has 227 (203 plus 24 draw prefixes).
- **The no-go's reading fails at 28 names (main finding).** This is set out below.
- **Publication hold:** nothing here bears on SAT, factoring or cryptography. It is a census of symmetric eight-place
  rules on small histories.

## Main finding: six growing knot rules keep which knot joined which, where the law forgets

The frozen test (iii) compares the W tables of two wirings up to any renaming, chosen independently of the renaming that
matches their W0 tables. Two histories that differ only by which of two equal knots a later knot joined are the same
multigraph up to renaming, so (iii) cannot see the difference. That difference is exactly the wiring JUNCTION-ORDER says
W0 forgets.

The right test is the law's own: two histories whose missing tables are equal name for name have identical futures under
the law. I ran three tests of this kind:

- **Labeled:** same payment count, same living counts per knot, equal W0 tables word for word; are the W tables equal?
- **Automorphism:** does every renaming of knots that fixes the W0 table also fix the W table?
- **Twins:** does W split names that W0 cannot tell apart?

Results:

- **Through 24 names: nothing.** No knot rule fails any of the three tests (36 labeled groups, 42 wirings).
- **At 28 names: 10 labeled groups are separated** (`list5.log`, `nogo_d5/summary.json`). They are separated by exactly
  six knot rules, and only by them:
  - {0,1,3,5,7} = odd ∪ {0}
  - {1,3,5,7,8} = odd ∪ {8}
  - {0,2,4,6,7}
  - {0,2,4,6,7,8}
  - {1,2,4,6,8}
  - {0,1,2,4,6,8}
- These are parity with an exception at one end only: they are the reversal-asymmetric relatives of W0 = odd ∪ {0, 8}.
  All six grow on every history through five payments, as W0 does (`grow6.log`).
- In all 10 groups the knot the wiring passes through is a knot with no living names: the seed, or knot 1.

**Example** (`verify_example.log`), in the law's names:

- A pays (1,2), (3,4), (5,6), (7,9), (8,15).
- B pays (1,2), (3,4), (5,6), (7,15), (8,9).

So in A knot 4 joined knot 1 and knot 5 joined knot 2; in B the other way round.

- **W0:** words.py returns the same decision-diagram node for A and B, and the same menu. Word level agrees: equal
  tables, 51,894,000 missing words each.
- **W = {0,1,3,5,7}:** the word-level tables differ (both have 89,602,656 missing words). The count tables differ at 648
  of 12,348 count vectors. The D-based and incremental engines agree.

**It reaches growth** (`reach_growth.log`, `iv_example.log`). Pay two names of knot 1 in both histories (32 names). The
renaming 4↔5 still fixes the W0 table. Under {0,2,4,6,7} and under {1,2,4,6,8}:

- the linked pair (1,4) is legal and the unlinked pair (1,5) is not, and likewise (2,5) against (2,4);
- paying (1,5) leaves an empty table.

Under {0,1,3,5,7}, the readings (legal pairs, partners per name, n) differ after one more payment in 8 of 15 continuations
and after two more in 184 of 315. Under W0 they differ in 0 of 15 and 0 of 315.

So these rules meet the preregistration's GO branch ("if one has (ii) to (iv), grow it") under the law's own reading of
equality:

- (ii): they grow on every history through five payments;
- (iii): their tables keep apart histories W0 merges name for name;
- (iv): linked and unlinked pairs that a renaming fixing W0's table exchanges get different legality.

**Mechanism** (`mech.log`; an exact check at one count vector, c = (0,1,2,1,1,2)).

- The odd rule rejects c in both A and B: the parity part forgets the wiring.
- W0 allows c in A only with every seed link off, and in B only with every seed link on.
- {0,1,3,5,7} keeps the all-off case only, so it allows A and rejects B. {1,3,5,7,8} does the opposite.

In the form of JUNCTION-ORDER's referee (acc = ½·**1**^⊗8 − ½·**χ**^⊗8 + **δ0**^⊗8 + **δ1**^⊗8), each one-sided odd rule
drops one of the two constant terms. The constant terms act at a knot whose count is pinned, such as a knot with no
living names.

- **Intuition, not evidence:** W0's two constant words are exchanged by reversing every letter. This symmetry makes the
  two exceptions cover the two complementary wirings, so their union forgets which one occurred. A rule without the
  pair keeps it.
- **Cheapest test:** done here at one vector. A proof would show that, at a knot with no living names, the δ0 and δ1
  witnesses of the two wirings are exchanged.

**Off the law's wirings, the same pattern** (`rand_s13.log`, `rand2_s31.log`, `rand2_s32.log`, `rand2_s22.log`). I made
random connected multigraphs of 3 to 6 knots, each with eight places, and paired them by switching two links (which keeps
every knot's living count).

- **Same blocks:** among pairs with equal W0 tables and the same labeled blocks (each knot's number of links in each
  block), no knot rule separated a pair: 1,843 + 709 + 734 + 65 pairs.
- **Different blocks:** pairs where W0 merges different blocks were 8 (5, 2, and 1 in a partial run). Every one was
  separated, only by one-sided rules: {0,1,3,5,7} and {1,3,5,7,8} always, and all six where a knot had no living names.
- Seven of these 8 have no knot without living names (for example, living counts 2, 2, 5, 3). A knot's count is also
  pinned when all its living names are off, or all on.

Conjecture, supported by this evidence and not proved: every knot rule's table, name for name, is a function of the
labeled blocks. W0 is coarser at pinned knots, and the one-sided rules are not.

**Side observation for the caller.** In the example, W0's table is the same for blocks {0,1,4}, {0,2,5}, {0,3} and for
{0,2,4}, {0,1,5}, {0,3}. So "the W0 table keeps the blocks" (the advisor's answer; JUNCTION-ORDER) needs "after
eliminating knots with no living names". Please check this against BEYOND-EIGHT's reduction, which may already say so. I
have not checked its proof.

## Claim 5 (iv)

`iv_check.log`, through four payments: 3,532 instances in 26 knot rules, the same 26 as the study.

- **The reading "confounded" holds.** In none of the 3,532 does a renaming that fixes the W0 table map the linked pair
  to the unlinked one.
- **The example given for it is wrong.** "Each knot's number of links" cannot separate the pairs: equal living counts
  force equal link counts.
- **What separates them:** in 3,252 instances the unlinked pair lies in two different blocks. In 280 it lies in one
  block, and W0's table separates it by finer block data.
- **At 32 names the reading fails** (the example above).
- The scan tests legality only. Chance is not compared directly.

## Pressing on the reading

- **Is "knot rule" the right class?**
  - K1–K3 on one rule's eight places is the program's test applied to the rule. For a rule that only counts, it is
    exactly "no two neighbouring counts missing". The class is right, but it is not uniform.
  - The two parity rules provably forget everything but connectedness. In the literature's terms, fix the links outside
    a spanning tree, then set each tree link from the leaves up; only a total parity remains.
  - W0's paired family is BEYOND-EIGHT's theorem.
  - The six one-sided rules keep wiring at pinned knots.
  - Rules with two allowed counts in the middle (such as {0,2,3,5,7}) are not explained by anything here.
  - The advisor's mechanism ("no two missing in a row, so growth behaves like parity") is right about the parity part and
    misses the constant exceptions, which are where wiring enters.
  - There is no proof of the general no-go, because it is false in the labeled form.
- **Is the test bed fair?** For the histories, yes. Every sequence of payments through five is legal and growing under
  W0 (180/180 and 2,678/2,678), so the bed holds every history any rule of this shape can make. The comparison is not
  fair. Test (iii) lets the W renaming differ from the W0 renaming, and it was frozen before the first labeled
  difference could occur (28 names).
- **Recommended test** for any later scan: equivariant comparison. Require W to be fixed by every renaming that fixes the
  W0 table, and compare labeled tables across histories with equal W0 tables.

## Prior work

I ran `track.py objects --until 2026-12-18 --exclude KEEP-LINKS-20261218-001` for: symmetric rule scan, allowed
weights, general factor, rule family, law comparison, allowed counts of ones, knot rule.

- **BEYOND-EIGHT-20261215-001:**
  - Its positive family is even, or odd with both constant words, at even arities 4 to 10. It is reversal-invariant,
    and its reduction is why W0 forgets.
  - It has a 43-law census of reversal-invariant laws that pass erasure, and a sign control between even and odd seeds
    (`limits.md`).
  - The six rules found here lie outside its family, consistent with its theorem.
- **SAME-LAW-ODDS-20261215-001:** 43 fixed rules, with anonymous separation through four payments.
- **BARE-NAMES-20261110-001:** 1,024 one-bit count laws of degree four.
- `scan.md` cites none of these. The 88-rule scan at eight places is new as a census.

## Fixes for the study

1. **Headline and "What it means":** replace "No symmetric knot keeps the wiring its law forgets" with the scoped
   statement. Through 24 names, no knot rule keeps any wiring W0 merges, by every test. Through 28 names, no knot rule
   separates W0-merged wirings of different shape. From 28 names, six one-sided knot rules keep which knot joined which,
   and from 32 names this reaches legality. Do not park #3 for symmetric knots. Log this in `docs/CORRECTIONS.md`: Block
   on the no-go.
2. **(iv):** replace the parenthetical with block membership, and note that the reading fails at 32 names.
3. **Small fixes:** 227 states, not 211. The 18 distinct three-payment histories. The label dependence of "only draw 4
   contains (2,0,2,0)". "{1} sees each linked pair" is untested.
4. **Add a scaffold entry:** test (iii)'s independent renaming.

## Files (all under `referee-R1/`)

- Engines: `code/eng.py`, `code/words_engine.py`.
- Claim 1: `code/check_claim1.py`, `claim1_depth3.log`, `claim1_depth4.log`.
- Claim 2: `code/preds_check.py`, `preds_check.log`.
- Claims 3 and 4: `code/nogo.py`, `nogo_d4.log`, `nogo_d4/`, `code/nogo5.py`, `nogo_d5.log`, `nogo_d5/summary.json`.
- Labeled separations: `code/list5.py`, `list5.log`.
- The example and its mechanism: `code/verify_example.py`, `verify_example.log`, `code/mech.py`, `mech.log`.
- Reaching growth: `code/reach_growth.py`, `reach_growth.log`, `code/iv_example.py`, `iv_example.log`.
- Growth of the six rules: `code/grow6.py`, `grow6.log`.
- (iv): `code/iv_check.py`, `iv_check.log`.
- Random multigraphs: `code/randgraph.py`, `code/randgraph2.py`, `rand_s13.log`, `rand2_pilot.log`, `rand2_s31.log`,
  `rand2_s32.log`, `rand2_s22.log` (partial).
- Every run was capped with systemd-run (MemoryMax 4 to 8G). One early small run of `iv_example.py` was not capped; it
  was redone under the cap with a lighter engine, and the results are the same.
