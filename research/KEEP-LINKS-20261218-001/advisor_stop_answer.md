[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $6.61 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Status.** I'm Opus 5.5 at max effort, standing in for Fable 5.2 and 5.1, which are at their usage limit. I worked by hand and ran nothing. What I checked in the record:
- No knot rule in `bench/main_scan.jsonl` separates any group at three or four payments.
- 412 of the 422 non-knot rules pass at least one three-payment history, and the 387 that separate are all among them.
- `main_scan.err` line 14, `words.py` 152–171, and BEYOND-EIGHT `reduction/proof.md` 14–22.

Everything else here is `unverified`.

## For John

- **The stop rule fired.** Park #3 for symmetric knots.
- **The no-go is now a short theorem, and it covers more than you asked.** Take any rule whose missing words all have the same parity: symmetric or not, with any number of places. Under it, growth never reads which knots of a block are joined, at any size. That covers W0 and 46 of the 88 symmetric knot rules.
- **It also rules out my earlier crossing-sign idea in its free-fermion form.** One door is left in this family: rules whose missing words come in both parities. A cheap search decides whether it is open.

## A. The no-go

**Theorem (all sizes).** Suppose each knot's missing words all have one parity, p_v. Then the missing table is fixed by three things:
- the tree of blocks and cut knots;
- each knot's living names;
- which spent places of each knot lie in each of its blocks.

**Proof sketch.** This is BEYOND-EIGHT 14–22 with "constant" read as "an allowed word of the other parity".
1. If every knot takes a word of parity p_v, a setting exists exactly when the charges sum to zero. Every word of the right parity is allowed, so nothing else can fail.
2. Otherwise an odd number of knots take other-parity words. Pick one, v, at an end of the least subtree of a spanning tree that holds them all. The rest, an even number, lie in one component of G − v. Re-solve that component by parity alone, keeping v's links.
3. So a word is allowed exactly when either:
   - the charges sum to zero, or
   - some v has an allowed other-parity word that agrees with its living names and puts, on its places in each block, a number of ones whose parity matches that block's branch.

   That reads only the components of G − v and which of v's places go into each. ∎

By `words.py` 154–159 and 166, legality, the named-pair chance and the next table are functions of the table. So every later table is fixed by the same three things. The origins chance (lines 161–168) falls outside the theorem.

**Coverage.** 31 symmetric rules allow every odd count and 15 allow every even count: 46 of 88. That is 20 of the 35 rules that grow on all 26 three-payment histories, and 11 of the 15 that grow on all 180 four-payment ones.

**Why K2 is not the mechanism.**
- K2 means no two missing words differ in exactly one place. The theorem needs all missing words to have one parity, which is stronger.
- For symmetric rules, K2 is the general-factor class with no two allowed counts more than one apart (Lovász 1972; Cornuéjols 1988; recalled, not opened). Its structure theory allows obstructions that involve several knots at once.
- The other 42 knot rules ("mixed") miss counts of both parities. Under them a knot can be **bounded**: its allowed numbers of links switched on hold neither all the even nor all the odd values. Example: under {0,2,3,5,7}, a knot with one living name switched on and three links allows only {1,2}.
- With a bounded knot, step 2 fails, and two bounded knots could act together as a cut inside a block. For these 42 rules the no-go rests on the scan alone. My hand checks of two-hub blocks on four and five knots found no separation.

**Overstatements to avoid:**
- **"For symmetric knots":** proved for 46; checked only through four payments for the other 42.
- **"No knot rule separates what W0 merges":** the theorem keeps how many links a cut knot sends into each block, but W0 keeps only the parity of that number. Under {1,2,3,5,7}, which grows on all 180, a word with two links on can need both in one block, so the rule can tell one link from three. That is not wiring inside a block.
- **My own reason for prediction 6, "growth selects parity":** wrong. 15 mixed rules grow on all 26 three-payment histories.
- **"Never reads cycles":** growth does read which knots share a block.
- **Test (iv):** for the 46 rules the theorem proves your reading. Redo (iv) on pairs exchanged by a symmetry of the labelled tree only; it must give 0.

## B. Directions (all for G1)

| # | Direction | Payoff | Concreteness | First step → stop when |
|---|---|---|---|---|
| 1 | Settle the 42 mixed rules | 3/3 if one reads a cut inside a block, else 2/3 | 3/3 | Every 2-connected multigraph on up to 7 knots with 2(k−1) links, plus the law to six payments → a growing mixed rule separates equal-degree wirings (grow it under its own chances), or none does (write the no-go, park #3) |
| 2 | Ordered knots whose missing words take both parities | 3/3 | 2/3 | Rotation-invariant K2 rules on 4, 6 and 8 places, on blocks of 2–3 knots whose pairings trace different closed walks → a rule whose table reads the pairing and stays nonempty, or none |
| 3 | The note: free-fermion form plus this theorem | 1/3 for G1, 2/3 as a paper | 3/3 | Referee BEYOND-EIGHT, then one page for the theorem → refereed draft |
| 4 | More places | 1/3 | 3/3 | Only as a second axis of #1: the theorem holds at every number of places, so only mixed rules gain |
| 5 | Stop G1 work under this family | — | 3/3 | Only if #1 and #2's first step both find nothing |

On #1's first step: every block the law makes has 2(k−1) links on its k knots (by hand: each birth merges the blocks between its payers' knots and adds two links).

**Likelihood (my guesses):**
- #1 finds a separation: about 0.15.
- #2 finds one: about 0.1.
- This family yields a flagship G1 result: below 0.1 overall.
- #3 should stand; run it alongside #1, not instead of it.

**Why the crossing sign fails as a free-fermion knot.** Such a knot's allowed words all share one parity, so either:
- it allows that whole parity class, and the theorem makes it blind; or
- it misses some word of that class. That word and its neighbours, which differ from it in one place, are then all missing, which breaks K2.

So an order on a knot's places can reach growth only through a mixed rule. That is #2, not my earlier version.

If #1 and #2 both fail, the strongest G1 candidate in the record lies outside this family: the rough weave near closing weight 3.747 (`docs/RESEARCH_GOALS.md` 139), whose weight is set by hand.

## C. Predictions for #1, and what a referee would press first

**Freeze:**
1. For the 46 parity-class rules, equal-degree wirings of one block never get different tables, and (iv) on exchanged pairs gives 0. This is a theorem, so any difference is a bug.
2. For the mixed rules: no separation on these blocks or at five and six payments. This is a guess, about 0.85 likely.
3. If a mixed rule does separate, the first case has two bounded knots that cut the block in one wiring and not in the other.
4. Every W0-merged pair that a parity-class rule separates differs in how many links a cut knot sends into a block.

**A referee would press first on:**
- step 2 of the sketch: whether a knot with no living names still allows every word of its parity, and whether one exception always suffices;
- whether "different tables" means different under every renaming of names, not only renamings that send knots to knots;
- whether the search reaches blocks holding two bounded knots with three or more links each, which four payments barely do;
- whether growth is tested under the rule's own chances, not only on the law's histories.

Nothing here bears on SAT, factoring or cryptography. I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both `unverified`.
