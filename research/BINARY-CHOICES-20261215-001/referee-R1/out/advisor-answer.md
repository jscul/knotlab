# The advisor's answer to the referee's question

The question is [advisor-question.md](advisor-question.md). The answer below is a colleague's view to check, not a result: the referee's report says which of its claims were checked and how, and the consultation is logged in the [shared advisor file](../../../../docs/ADVISOR_HIVEMIND.md) under 16 December 2026.

**Short answer.** Your reduction holds for the membership of one (type, size), but it yields neither the description by progressions nor C. I found no gap in the CN claim. q ≥ 2 is needed only for arity, and "two payers" is the studied case, since any k ≥ 2 works. Nothing was run; everything below is by hand unless marked.

## 1. Known mathematics

**The reduction holds for membership. Status: reasoned.**
- **Threshold.** From a mixed child of size n_j, subtract |D_j|+1 in unit steps, add 1, add the children, add 2. The subtraction is enabled exactly when n_j ≥ |D_j|+1, because the counter cannot go below zero. A production with no mixed child is an axiom at zero followed by +2.
- **Guards.** Each guard is a positive fact "(σ, k) is attained" and only enables productions. The iteration from the empty set is therefore exact: every derivation it finds is a derivation of the full system, and at stabilisation its sets are closed under every production. I found no failing case; one would need a guard that disables something.

**What does not follow. Status: reasoned; what the paper contains is a guess (not opened, from memory).**
- **"Reduces to", not "is an instance of".** It is up to 3(q−1) rounds of up to 3(q−1) queries.
- **Input measure.** Polynomial time is in n written in unary and in the production list. Your abstract list is short (50 and 456 in `out/productions.json`), but computing it enumerates the labelled patterns, whose number outgrows any polynomial in the 2^q entries of the profile.
- **Encoding.** From memory, P-completeness is for unary updates; with binary updates the problem is PSPACE-complete (Figueira, Lazić, Leroux, Mazowiecki, Sutre, ICALP 2017). Confirm the model before F5 states it.
- **Periodic shape and C.** A reachability decision gives neither. I cannot name a place where ultimate periodicity is stated for branching systems.
- **Tree size.** In general a polynomial decision cannot exhibit a tree: k doublings followed by a unit countdown give a system with k+3 control states whose least derivation of (c, 0) has 2^k nodes.
- **Parikh fails as stated for q ≥ 3.** It applies directly only for q ≤ 2, where every mixed link adds 2−|D_j| ≥ 0. At q ≥ 3 a single mixed child on three slots is larger than its parent (`binary.md` 67), so a grammar must carry an unbounded deficit. The only bound on that excess I can derive comes from the pumping certificates themselves.

**Linear derivation size.** For a unary grammar it is elementary and needs no pumping, since every node adds at least zero letters. That argument does not transfer here, because a mixed link can lower the size. The bound holds by the pumping of `binary.md`; I know no citation for it (guess).

**Sentences touched.**
- `binary.md` 3: "There is a terminating procedure…" is known for membership.
- `binary.md` 75: "For each type the attained sizes thus form a finite union…" is not covered by the citation.
- `decision.md` 15: "No practical cost bound for finding C is claimed" stands.
- `decision.md` 17: "The proof includes its own termination argument" stands.

F5 should say the citation bounds neither C nor the cost of finding it.

## 2. The CN claim

**No gap found. Status: reasoned (each step of `binary.md` 69–81 re-derived).**
- **Your feared case is excluded by definition.** Line 75 takes the least base "For each type, step g≤B_4 and residue modulo g", so n ≡ n_0 mod g and n ≥ n_0.
- **C does not need least bases.** At the closure test the union equals the attained set, so every size is a kept root point or lies in a kept progression.
- **The arithmetic holds.** A repetition adds exactly b nodes, and n = n_0+kg ≥ 2+k.
- **No dependence on N.** Side witnesses derive sizes ≤ q, are fixed trees, and are counted in a and b; each copy is paid again, which b counts.
- **Your data are consistent (checked in `out/productions.json`).** The even type costs 3+4k at size 2+2k for q = 4 and 5+8k for q = 6. On the asymmetric rule the even pair costs 6, then 5+2k from size 3. These minima are over derivations with every group ≤ 40.

**One wording point (Not a block).** Line 77, "or consistently choose one in each large tree", terminates only if the chosen repeat has a deepest upper node. If instead the largest-step repeat is chosen (root against a size-two end), then on pure odd at q = 2 the kept progressions are n+(n−2)ℕ. Every size m with m−2 prime stays uncovered, so the test never closes.

**Two sharpenings (reasoned).**
- A required-type group has only required-type mixed children (`core.py` 225–226). So two types occur on mixed links under a required root, and B_2 = 2+2q and B_3 can replace B_3 and B_4.
- If f is defined at two fresh words differing in one letter, every free size n ≥ 2 is attained with exactly n−1 payments. Otherwise no group above size two is attained.

No bound on the least bases exists in the record, so C has no explicit bound in q.

**Sentences touched.** `binary.md` 75, 77 and 81; `decision.md` 15: "At fixed rule some distinguishing sequence has length at most CN…".

## 3. Hypotheses

**q ≥ 2. Status: reasoned.** I found no counterexample at q = 1 or q = 0 under "nonempty successor", for the pullback or for the generated families. Your stored run (checked in `out/extra_qsmall.json`) covers the pullback only at lengths ≤ 2 for q = 1 and single payments for q = 0 (`extra.py` 51–52). The family half is not run at q ≤ 1.

Predictions for that run:
- Profiles (0,1) and (1,0): every free size and no required group.
- Each of the four one-sided profiles: one required pair.
- q = 0: pairs of the sign f gives.

q ≥ 2 is used in two places:
- `binary.md` 18: "since arity never decreases, a pair pays exactly when the candidate H′ is nonempty".
- `binary.md` 63: "a total list of size N≥3, including a size-two group occupying all but one name".

Line 94 ("since q≥2") needs only q ≥ 1, and is false at q = 0. For F6: the construction's name count holds for every q; what q ≥ 2 buys is that each successor list is admissible again.

**Three payers: yes. Status: reasoned; the update for general k is in the record (`WHY-EIGHT-20261215-001/composition.md` 3 and 11).** Precisely: B_y has an independent complement and lies inside the independent H_s. So B_y takes exactly one end of every edge of the connected cube, hence is a parity class, and H_s equals it by maximality. Everything after (1) uses only that.

For k ≥ 2 payers, replace 2 by k in (4) and in B_s; arity then needs q ≥ k. With one payer, a required letter on a single name enters, outside the family of questions. So "at least two" is the needed hypothesis. This touches `binary.md` 97 and `decision.md` 3.

## Checks worth running

1. The `families` mode at q = 1 and q = 0, against the predictions above.
2. Two payments at q = 0 on four and five names, and length 3 at q = 1 on five names.
3. Three payers by literal joins with eight payer words, for the 7 and 35 profiles, on four and five names.
4. Assert that no production with a required result has a free mixed child, over all profiles at q = 2 and q = 3.
5. Assert that the free sizes are all sizes or only two, and which one from f alone.

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both `unverified`.
