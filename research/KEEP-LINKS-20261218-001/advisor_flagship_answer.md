[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $6.11 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Status.** I'm Opus 5.5 at max effort, standing in for Fable 5.2 and 5.1, which are at their usage limit. Everything below was worked out by hand from the files named; I ran nothing. Points marked "(record)" were checked in a file. Everything else is `unverified`, including every "never", "always" and "none".

## For John

**This is an obstruction, not a flagship yet, and it is a precise one.**
- Under this law, growth reads only the missing table.
- The table sees each block of knots as one complete junction. It keeps each knot's living names and its link parity in the block, but never which knots of the block are joined.
- Every cycle the history makes lies inside a block, so growth never reads a cycle it makes.

Today's results make one solid note. A flagship for G1 needs a law whose growth reads its own cycles. #3 is the cheap, decisive test of whether this family of laws has one.

## 1. Ratings

The literature below is recalled, not opened.

| Result | What a reader outside the program would say | Rating |
|---|---|---|
| Free-fermion form; exchange as corollary | Gluing Pfaffian supports along a tree is standard (matchgates; parity stops cancellation), and exchange then follows from Bouchet. What's new is that these missing tables are representable even delta-matroids. That rests on BEYOND-EIGHT's normal form, which has had no line-by-line referee. The family is narrow, and membership was already decidable in linear time. | Solid note, once that referee is done |
| One-bit separations: a tree of complete junctions | The shape split decompositions predict. ARITY-TEST already had these splits. The lemma for all states is unproved, and the result rests on A679 | Internal |
| One ring per block of four; the sign; witness ranks | Each knot adds two links to earlier knots, so the meeting pattern is two spanning trees. The sign is Kasteleyn's crossing sign, the four-state form is the Holant-to-spin conversion, and the ranks are connection-matrix ranks | Internal; good guide material |
| Growth blind to a block's wiring | Half is a check of the code; half is BEYOND-EIGHT plus the referee's mechanism | Internal, but decisive for G1 |
| Pair counts falling 64-fold per link | A high-temperature expansion. Counting the spent names reads the history's record back | Internal |

## 2. My pick: #3, with its first step reframed

My earlier ranking put #1 first because its first step was cheap, and that step has done its job.
- **#1:** what remains is near-certain, and it can only give a reader's ruler for a meeting pattern the law grew without seeing it (payoff 1, about 0.9 likely). Finish prediction 6 and the closed formula as a section of the note; no new study.
- **#3:** the only route that changes what growth reads. Payoff is 3 if a knot rule that keeps growing also keeps its links; I'd guess 0.2–0.3 likely. A negative result is worth about 2 on its own: a no-go for every symmetric knot.

**Reduction (by hand).** Take a rule fixed by the set W ⊆ {0,…,8} of allowed numbers of ones. A living word is allowed exactly when some on/off setting of the spent names puts every knot's count in W.
- So the table depends on the history only through each knot's number of living names and D, the set of vectors giving each knot's count of on-links.
- The scan therefore runs on short vectors, one entry per knot, not on words.

**First step.** It grows nothing under a new law; John can decide whether it counts as starting #3. For every W, on every multigraph the law makes through 24 names, record:
- (i) whether the seed has a legal pair;
- (ii) whether the table stays nonempty after each payment;
- (iii) whether two multigraphs with the same reduced tree and the same link counts per knot get different tables;
- (iv) where (iii) holds, whether a pair's legality or chance depends on whether its two knots are linked. In draw 3, compare knot 1 with knot 3 against knot 2 with knot 3; under the law's own rule these two are equal.

Report the knot rules separately from the rest.

**Stop condition:**
- If no knot rule has (ii) through three payments together with (iii), park #3 for symmetric knots and prove the no-go.
- If one has (ii) through (iv), grow it.

**Predictions to freeze**
1. There are 88 knot rules (W meets every {k, k+1} and W is not everything). Of these, 85 have a legal pair at the seed.
2. After one payment the table is nonempty exactly when the missing numbers include two that differ by two. That holds for 48 of the 88.
3. The law's rule, computed from D, gives the same tables as `words.py` in the seven 20-name states.
4. D differs between draws 3 and 4:
   - Draw 4, relabelled (01 01 02 02 13 23), always has d0 + d3 = d1 + d2.
   - Draw 3 (01 01 02 03 12 23) contains (1,0,0,1).
   - Only draw 4 contains (2,0,2,0).
5. The non-knot rules {1}, {2} and {4} separate the two draws. Rule {1} sees each linked pair of knots: draw 3 has five, draw 4 has four. The odd rule, the even rule and the law's own rule do not separate them.
6. **A guess:** no knot rule that passes (ii) separates them.
   - The knot test leaves each knot's allowed numbers of on-links dense: never two missing in a row. That is the literature's "gaps of one" class of general factors (Cornuéjols).
   - Every case I tried by hand was decided by parity, and a block hides parity's wiring.
   - In short: growth selects parity, and parity forgets wiring.

If prediction 6 holds, the next rule to try is a knot whose places carry an order. Names shared by two such knots form the literature's rotation system, which is a closed two-fold weave, and the crossing sign is what would read it. The meeting pattern already has 2(R−1) links on R knots. That is the link density of the literature's quadrangulations, whose uniform random versions have fourth-power step balls. This is an intuition, not evidence.

## 3. The obstruction as a theorem

It is worth stating, but not as "a law that reads only its table cannot read what the table forgets", which is a tautology. Proposed statement for the eight-name law:

- **(i)** Legal pairs, the chance of each named pair, (1/a+1/b)/n, and the next table are functions of the missing table (record: `words.py` 154–159 and 166).
- **(ii)** The table is fixed, up to renaming, by BEYOND-EIGHT's reduced tree, with each knot's living names and its link parity in each block.
- **(iii)** So two histories whose reduced trees agree under a renaming have the same futures under it at every later payment. Which knots of a block are joined, how often, the block's rings and its bond distances never change a legal pair, a chance or a table.

The proof rests on the BEYOND-EIGHT referee already carried as a side job. It does not rest on A679.

**Overstatements to avoid, with counterexamples:**
- **"No order reaches growth":** the table singles out a pairing by the sizes of its sides and keeps each knot's link count (referee, fix 1). Say "which knots of a block are joined" instead.
- **"The law reads nothing else":** `words.py` 161–168 reads `issue()` (which payment issued each name) to compute the slots and the origins chance (record). Either state the theorem for the named-pair chance only, or prove the issue partition is a function of the table.
- **"The table forgets the meeting pattern":** at 24 names, the 55 block-of-four histories fall into 5 table classes (referee).
- **"Every cycle is invisible":** that some knots form a block is visible; which cycles they form is not.
- **"Separations build only trees":** that depends on a reading (A679) and a lemma that is unproved; keep it out of the theorem.

Nothing here bears on SAT, factoring or cryptography.

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked `unverified`.
