**Advisor answer for `HOLDER-LAW-20261201-001`** (Fable 5.2; all of it by hand or by reading, nothing run; the hivemind entry is added and nothing else was touched).

## Read in the record first

- **The law you ask for already exists.** Rule R (A230, A231) and rule Q (A235, A236) are holder-adding laws with engines and results. Rule Q's frozen wording is at `ONE-PARENT-REREAD-20261123-001A/preregistration.md` 47–48. Its line 39 states "A birth with a fresh distinction forbids no old word". Status: read; those studies are referee pending.
- **`growth_rule.py` cannot run it as written.** Lines 51–52 raise on a third holder, and lines 119–123 build meetings from twice-held distinctions only. Who meets whom through a thrice-held distinction is a supplied choice; Q's pre-registration reads groups "from full holdings". Status: read.
- **The current detector stops at 26 distinctions.** `ringbond.Stage` asserts `n <= 26` (line 47) and has no holder test, so `strict_blocks.bound_triples` works above two holders but cannot read a second layer's 27. Status: read.

## 1. Two forms

- **Form A: rule Q verbatim.** A one-parent birth takes its parent's loose distinction and one distinction its parent shares; fresh count max(D, 3 − i, 1). It was frozen on 23 November for a different question, so it is not tuned to this one. Run every choice of the shared distinction.
  - Supplied by hand: the restriction to one-parent births, which shared distinction, the lookahead, and meetings through distinctions with more than two holders.
- **Form B: Q under the arity floor.** This is A130's cut, `rival_growth.cut` 25–32: a join of three or more parents gets no fresh distinction. It composes two registered scaffolds and differs from A on one axis, whether a birth can forbid an old word.
  - Supplied by hand: the same as A, plus the allowance.
- **Serial reference: the co-knotted-pair rule.** The `TWO-STACK` referee already has its one-layer count from one founder (1,416 of 135,135 histories of six fresh proposals; `growth_notes.md` 41).
- Rule R is not worth a form: it acts at round 1 only (A230 history).

## 2. Lemmas, built cases, predictions, detector

**Lemmas for any law that gives every birth a fresh distinction (A, R, ordinary). Status: hand argument, unverified.**

- **F1.** A strict triple's word set and its needed laws are fixed at the round its newest read distinction is born. Later births each have a private fresh distinction, so they project away.
- **F2.** A birth is needed only if every one of its fresh distinctions is read. Otherwise its unread fresh distinction absorbs its law.
  - Free check on existing data: in each of `ONE-RULE`'s 122 archived hits the needed birth should have all its fresh distinctions among the nine read. The first hit does: birth (2,9,10), block [1,9,10].
- **F3, under Q.** A needed re-reading birth also has its parent's loose distinction read, and in every state that needs it the other two members of that block and of each fresh distinction's block are unequal. (Flip the loose input; the parent stays satisfied because the birth holds a second place of it.) So such a birth has at most two fresh distinctions.
- **F4.** "Every law needed" means every birth has all its fresh distinctions read. Total fresh distinctions are then at most 9 for one layer and between 15 and 27 for two (census starts hold at most 12). "At any round" becomes a finite list of stages, of at most 21 and 39 distinctions.

**Built cases to run. Status: by hand, unverified; each is a 512-word enumeration.**

- **G5: five knots, every law needed.** Knots (1,4,7), (2,5,8), (0,4,8), (0,5,7), (0,3,6) on blocks {0,1,2}, {3,4,5}, {6,7,8}.
  - It is a strict bound triple on an open stage: 0 is held three times and 1, 2, 3, 6 are loose.
  - Predicted 114 allowed states.
  - It matches the referee's five-law cover (`three_argument.md` 53).
  - It is a counterexample to "strict hits only on closed stages" once a third holder is allowed.
- **Two census starts reach G5 in one birth.**
  - The four-knot start without (0,3,6): a birth on the shared 0 with two fresh distinctions, 152 → 114 states.
  - The four-knot start without (0,4,8): a join of loose 4 and 8 that takes 0 with no fresh distinction, 162 → 114.
  - Neither Q nor R makes either birth. On both starts every live knot's loose distinctions go to joins, and each birth takes a distinction no parent of it holds (A245's kind).
- **C6: six knots, a needed birth of Q's shape.** Knots (0,3,6), (1,3,6), (1,4,8), (1,5,7), (2,4,8), (2,5,7), same blocks, predicted 130 states, every law needed. The birth (0,3,6), on two places of its parent plus one fresh, is needed. Its start holds 1 three times, so a two-holder start needs an earlier re-read first.

**Weighting.** Use the census (`forbid.census()`, 7,075 starts, one vote each). Report three denominators: all starts, starts funded at round 1, and starts on which the form differs from ordinary growth within the rounds read. Report "some choice" and "every choice" of the shared distinction apart.

**Predictions (unverified).**

| Form | One layer, every law needed | One layer, a birth needed, rounds ≤ 3 | Two layers |
| --- | --- | --- | --- |
| A | none at any round (weakly held); F4's list is the check | none expected, held more weakly | none |
| B | none (weak) | no hand instance | none |

- For B, the `STRICT-CLOSED` referee's "0 of 126 last rounds" covered two-holder targets only and does not carry over.
- A clean none under both would name the missing ingredient: a birth holding a shared distinction that none of its parents holds.

**Cheapest exact detector.**

- **One layer, every law needed:** run `strict_blocks.bound_triples` only on stages with at most nine fresh distinctions in all (at most 21 distinctions).
- **One layer, larger stages:** by F1 and F2, test only triples that contain all fresh distinctions of some birth, at that birth's round. Ask whether any of the 64 raw zero-majority words extends to an allowed state (a satisfiability call each; complement covers 111). No state table is needed.
- **Second layer:** look first for two strict bound triples of one roster sharing a block.
  - If the top is bound by the crossing triples themselves, four triples have twelve places among nine blocks, so some block is in two.
  - That is impossible at two holders (`holders.md` 3).
  - Its smallest known instance is the nine laws at one index of the 27-law carrier (`three_argument.md` 9–23, read not run).
- **Positive controls for the detector:** G5 and C6.

## 3. What would settle it

- **Cannot, every law needed (form A):** prove F1 and F2 (one paragraph each), list the stages F4 allows, and run the exact test on each. That is a theorem for all rounds on the census by finite computation.
- **Cannot, weaker criterion (a birth needed, other laws idle):** there is no finite reduction. It needs an invariant.
  - Under Q, a distinction gains a holder only at a birth that shares two distinctions with its parent.
  - The 27-law carrier has no two laws sharing two distinctions (`three_argument.md` 15).
  - The check is whether any of the 216 joint tables in `three_paired.json` has two laws sharing two distinctions.
- **Can:** a replayable history (start index, choices per round, stage, nine blocks) passing the top test with deletion witnesses. Milestones in order of cost:
  1. the controls pass the detector;
  2. a one-layer hit with a birth needed on a census start;
  3. two bound triples sharing a block on a grown stage;
  4. two layers.
- **Do not assume 24 knots is the least two-layer size.** The five-law cover used as the upper pattern, with five-law lower covers (25 laws), has the exact image by the referee's substitution argument. Whether every law is needed there is unknown.
- **A referee will press first:** the meeting convention above two holders, the denominators, and whether "needed" was read at the birth's own round.