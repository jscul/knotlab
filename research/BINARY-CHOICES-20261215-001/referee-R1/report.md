# Independent referee report R1: BINARY-CHOICES-20261215-001

**Verdict: upheld with fixes.** Every number I recomputed agrees exactly, and the general theorem of `binary.md` survived an exhaustive comparison with literal forward payments: 0 disagreements in about 238 million truth values inside its hypotheses. I also found none in about 1.7 billion more for widths below two and for three payers, where the theorem was not claimed. I found no Block. The fixes are four Narrowings and four Not-a-block items. Most of them scope summary sentences in `decision.md` and its "Final report as sent" to what the example shows.

The law paragraph of the brief agrees with the records: `words.py` (read, not imported) has the seed, the update rule and the weighting it describes, and `binary.md` (1) gives the same update for the original rule.

## Fixes

**F1. Narrowing** (claim 1, summary). `decision.md`, first paragraph: "The rule determines which questions growth can test. It may support remarkably few."
The theorem is about named payment sequences, that is about possibility. Free growth chooses no question, so it tests none. "Remarkably few" has no measure.
Proposed: "The rule determines which questions a named payment sequence can test. The pure odd rule, for example, tests only groups whose parity is left free."

**F2. Narrowing** (claim 6, summary). `decision.md` "Final report as sent": "Yet the chance of selecting any internal pair permitting that use fell from **13/60 to 11/140** under uniform eligible name then uniform legal partner."
Most of this fall comes from one fact. On copy the 22 internal names join the 34 outside names in one complete part, so the chance of drawing an internal pair at all falls from 11/28 to 3/20. Given an internal pair, the marked share falls only from 91/165 to 11/21. These two values appear in `pooling.md`, but the sent report leads with the diluted score.
Proposed addition after that sentence: "Most of this fall is the fall in the chance of drawing an internal pair at all, from 11/28 to 3/20; given an internal pair the marked share is 91/165 against 11/21."

**F3. Narrowing** (claim 6). `pooling.md` ("Only six particular living names affect whether an available choice can lead to this fixed success" in `decision.md`; "Protect the four names 9,15,10,11. Add the two other survivors of A, 8 and 12" in `pooling.md`).
The rule is exact for the registered suffix on both openings, and I checked it on every offer. It is a property of that suffix and not a general mechanism:
* I replaced the sixth payer 65 (local 15, group B) by another name outside the six. With 66 (B) or 76 (D) the rule moves with the replaced name: it is exact with the new six, and the outcome counts are identical (622/29/25/20 on clear, 1,226/109/105/100 on copy).
* With 70 (C) or 3 (an outside name) the rule fails. On clear, (59,70) and (59,3) are never offered, because those names are in different parts. On copy, the sixth payment (59,70) is refused after 1,040 of the 1,540 fifth choices, among them 360 of the 561 choices between two outside names, while the other 201 such choices finish. Outside names then decide the outcome.
Proposed, in `pooling.md` after the six-name sentence: "This is a property of the registered suffix: with the sixth payer 65 replaced by another B or D name the six move with it, but with a C or outside name, fifth pairs among outside names also decide whether the suffix can finish."

**F4. Narrowing** (claim 6, summary). `decision.md` second paragraph: "Once given the full menu, the original draw has no further dependence on the earlier input."
This holds by the definition of the weighting, since the draw is a function of the menu. The finding with content is that all 696 offers shared by the two menus have the same later outcome. I checked this under the match of clear name 27 to copy name 17.
Proposed: "The draw depends on the earlier input only through the menu, by the definition of the weighting; the finding is that all 696 offers shared by both menus have the same later outcome."

**F5. Not a block** (claim 3, literature). `decision.md` Foundations: "[One-dimensional branching reachability] is known mathematics. Here the rules on group sizes arise from the actual binary allowed relation. The proof includes its own termination argument."
The comparison is apt. Deciding whether one (type, size) is attained reduces to finitely many reachability queries in one-dimensional branching vector addition systems:
* Types are control states and the size is the counter.
* A mixed child's contribution n_j - |D_j| >= 1 is "subtract |D_j|+1, then add 1", which is enabled exactly when n_j >= |D_j|+1.
* A branching sums the contributions and adds 2. A nullary production is an axiom at zero followed by +2.
* The exact side conditions on wholly fresh children are positive facts ("size k <= q of type t is attained") that only enable productions. They are settled by an outer iteration from the empty set, of at most 3(q-1) rounds.
The cited paper (Göller, Haase, Lazić, Totzke, ICALP 2016) states P-completeness of reachability in dimension one. So **termination of the membership decision** follows from known results. The citation does not give the description by finitely many progressions, or the constant C, or any bound on finding C. Those rest on the study's own pumping argument, so "No practical cost bound for finding C is claimed" stands. Status: reasoned by me; the advisor's independent reading agrees (see Advisor).
Proposed: "Deciding whether a given size and sign type is attainable reduces to finitely many reachability queries in one-dimensional branching vector addition systems once the exact-size side conditions are settled by an outer iteration, so termination of that decision is known; the description by progressions and the linear constant C come from our own pumping argument."

**F6. Not a block** (claim 1, hypotheses). `binary.md`, opening: "Fix a binary relation on two input slots and q≥2 ordered fresh slots".
Neither half of the theorem needs q >= 2, provided "legal" means "the successor missing list is nonempty":
* The pullback (2)-(3) held without exception for every profile at q = 1 and q = 0, at every possible length on three to five names (four and five at q = 0; below).
* The generated families matched the realised questions exactly there too. The two total profiles at q = 1 give every free size; each one-sided profile gives one required pair; q = 0 gives a pair of the sign f takes.
q >= 2 is used only so that the number of living names never falls, which makes each successor admissible again (`binary.md`: "since arity never decreases, a pair pays exactly when the candidate H′ is nonempty", and "a total list of size N≥3"). The review's case reproduces: at q = 1, on three names that miss the even class, every payment is legal and leaves two names. The construction's name count (n-2+q names for n-2+q places) holds for every q.
Likewise "two hidden payers" is the studied case, not a needed hypothesis: with three payers the comparison also showed no disagreement (below). With one payer a required letter on one name would enter, which is outside the family of questions.
Proposed: one sentence after the standard statement: "The pullback and the generated families hold for any q ≥ 0 and any number k ≥ 2 of payers when legality means a nonempty successor; q ≥ 2 keeps the number of living names from falling, so that every successor is admissible again."

**F7. Not a block** (claim 4). `decision.md`: "Pure parity tests fewer questions than the original rule."
At the same even width q ≥ 4 this is a strict inclusion: free groups only, against free groups plus even-required groups of even size. At q = 2 the original rule's table tests only even pairs: 10 families on four names, against 15 for pure parity. Proposed: "At the same even width q ≥ 4, pure parity tests strictly fewer questions than the original rule."

**F8. Not a block** (claim 3, termination). `binary.md`, "The size decision terminates": "(extract all the indicated repeats, or consistently choose one in each large tree)".
The decision closes only if the chosen repeat has a deepest upper node, so that its step is at most B_4. A different consistent choice can fail. Take the pure odd rule at q = 2 and keep, for each large tree, the repeat between the root and a size-two descendant of the same type. That leaves the progressions n + (n-2)k. Every size m with m-2 a prime above 12 is then covered only by its own tree, so no finite batch is closed. (This counterexample is the advisor's; I checked it by hand.)
Proposed: "or consistently choose, in each large tree, one indicated repeat, that is one whose upper node is deepest, so that its step is at most B_4".

## What I checked and how

All code is my own, written from the definitions in `binary.md`, the brief and the records. It imports none of the authors' modules. Probabilities use exact rationals. Every run used an 8 GiB address cap and took under four minutes on one core, after a timed pilot.

### Claim 1: the backward decision against literal forward execution, exhaustive

`core.forward` is the literal existential join: (s,y) is missing afterwards exactly when no payer filling p has (s,p) allowed before and (p,y) allowed by the rule. It does not use (1). Across 30 random small states per rule it agrees with a separate word-by-word implementation. `core.pull` is the theorem's step: carry wholly old groups, merge payers and mixed groups into W, apply (2)-(3) over all unused bits and wholly fresh signs, and take the union of signs. `core.evaluate` tests containment of the whole product literally, at some exterior and some choice of free signs.

For every admissible start (every nonempty missing list with full one-letter erasures: 34 on three names, 742 on four, 254,474 on five) and every named sequence, I compared "all payments legal" with the truth of the pulled-back question. An empty list stays empty, so legality of all payments is the same as a nonempty final list.

| Rule | q | Names, max length | Sequences | Comparisons | Disagreements |
|---|---:|---|---:|---:|---:|
| original | 4 | 3, ≤4 / 4, ≤3 / 5, ≤2 | 23,343 / 2,616 / 220 | 793,662 / 1,941,072 / 55,984,280 | 0 |
| original | 6 | 3, ≤3 / 4, ≤2 / 5, ≤1 | 3,531 / 174 / 10 | 120,054 / 129,108 / 2,544,740 | 0 |
| pure odd | 4 | 3, ≤4 / 4, ≤3 / 5, ≤2 | 23,343 / 2,616 / 220 | 793,662 / 1,941,072 / 55,984,280 | 0 |
| pure odd | 2 | 3, ≤6 / 4, ≤5 | 1,092 / 9,330 | 37,128 / 6,922,860 | 0 |
| asymmetric (below), ordered payer pairs | 4 | 3, ≤4 / 4, ≤3 | 368,046 / 20,532 | 12,513,564 / 15,234,744 | 0 |
| all 35 profiles | 2 | 3, ≤5 / 4, ≤4 | 67,095 | 40,789,350 | 0 |
| all 743 profiles | 3 | 3, ≤3 / 4, ≤2 | 198,381 | 41,463,858 | 0 |
| original, seeded sample (seed 20261216) | 6 | 4, length 3 / 3, length 4 | 1,000 / 1,000 sampled | 742,000 / 34,000 | 0 |
| outside the hypothesis: all 7 profiles q=1 | 1 | 3, ≤2 / 4, ≤3 / 5, ≤4 (every possible length) | 3,346 | 766,186,316 | 0 |
| outside the hypothesis: all 3 profiles q=0 | 0 | 4, ≤2 / 5, ≤2 (every possible length) | 156 | 30,563,592 | 0 |
| outside the hypothesis: three payers (see hypotheses) | 3, 4 | 4, ≤3 / 4, ≤2 / 5, ≤2 | 66,636 | 886,809,512 | 0 |

The asymmetric rule comes from a greedy random sign profile with a fixed seed (`check_theorem.random_rule(4, 2)`). It has f = (0,1,1,−,1,0,0,1,−,−,0,1,0,1,1,0) (index bit j = fresh slot j) and one extra missing payer word 01 at y = 3 and 11 at y = 8. So it is symmetric neither in its fresh slots nor in its payer slots. With either payer order it gives identical missing lists on all 742 starts, as `binary.md` says. Full one-letter erasures held on every state I checked (all states up to length 2 for three and four names, length 1 for five). The exhaustive rows inside the hypotheses hold 237,193,434 truth values, and the sampled row adds 776,000. An earlier shorter run at q <= 1 (132,465,206 values, also 0 disagreements) is superseded by the rows above. **Extent: no disagreement anywhere in the table.**

The constructive half was checked by enumerating every named sequence up to the stated length on four names (three for width 3) and collecting the distinct pulled-back questions. Every realised group has a generated type and size (necessity). Every generated family whose least derivation needs at most L payments was realised, and no other family was. Its shortest realising sequence has exactly the least number of derivation nodes. This held for the original rule at widths 2, 3, 4 and 6, for pure odd at widths 2 and 4, and for the asymmetric rule. Families needing more payments than L are censored, for example the two-even-pairs family and the even four under the original rule at width 4, which need 6 and 7 payments.

**Reading the proof, hypothesis by hypothesis.**
* *Binary letters.* The step to (1) uses binary letters through the fact that, among the four payer fillings, a set that meets every one-letter pair and contains no one-letter pair is a full parity class. The parity-class form of every question rests on this. Without binary letters the questions would not even be stated in this form. Not tested.
* *Full one-letter erasures of the rule.* These are used for "B_y meets every one-letter pair" and for the alternation of adjacent signs. Counterexample without them (`extra.py nok2`): a q = 2 rule allowing only payer word 00 at fresh word 00. On the 742 four-name starts, the predicate of each of the six single payments equals none of the 61 questions and is not always false.
* *Full one-letter erasures of the state.* These are used in (1) (at most one parity class missing at one exterior), in the necessity of (2) (one b across all wholly fresh fillings) and in the preservation step. Admissibility guarantees them.
* *At least two fresh names.* See F6. Needed only for admissibility of successors.
* *Two payers.* With k payers, a set that contains no one-letter pair and whose complement contains none is a full parity class of the k-letter cube, so (1) and (2)-(3) carry over with W = payers plus the old parts (`kpayers.py`). This was tested at k = 3: all 743 profiles at q = 3 on four names up to length 3, 21 profiles at q = 4 (pure odd plus 20 sampled, seed 20261216) up to length 2, and 30 sampled profiles on five names up to length 2. That is 886,809,512 comparisons with 0 disagreements. At k = 1, groups of size one would enter.
* *Necessity of (2) and the middle case.* The proof holds all D letters at zero, so the wholly fresh fillings share one old setting. It then toggles one D letter at a time, which covers the case where wholly fresh fillings are not connected by one-letter changes. The exhaustive check includes such patterns at widths 3 and 4.

### Claims 2 and 3

* **Example.** At q = 4 with 00xy → x+y, 11xy → 1+x+y, every fresh word of both kinds is missing for some start after one payment. The "even class on the first two fresh letters" question holds on the successors of 0 of the 742 four-name starts. With agreeing offsets it holds on 418, and its pullback is a free pair.
* **Smallest case needing a larger intermediate group.**
  * None exists at q = 2. I checked all 35 profiles, and (4) proves it.
  * At q = 3, 16 of the 743 profiles need one, and the smallest requested size is 2.
  * Example: the odd-or-constant table at width 3, profile (−,0,0,1,0,1,1,0). The even pair {1,2} on three names is implemented by (1,2),(4,5),(6,7). Its pullback chain is {6,7} free → {4,5,6} free (the whole first issue) → {1,2} even. Literal forward payments agree with the even-pair question on all 34 three-name starts.
  * All 9 sequences of length ≤ 3 that implement it pass through a three-name group. With every group capped at size 2 the even pair is not generated.
  * The original rule at q = 4 and q = 6 needs the same: the even pair takes at least 3 and 5 payments. The review's example reproduces exactly: missing counts 2, 8, 28, 84 against 2, 6, 12, 0.
* **Termination reading.** Termination does not come from a quantity that decreases along the decision. The B_s lemma is an induction on the number of types present, which drops by one below a deepest occurrence of the root type, and it bounds a root with no "positive repeat" by B_3 (q = 4: 42; q = 6: 86). Pumping then puts every larger attained size in a progression of step ≤ B_4. So finitely many certificates describe the whole set. The decision enumerates trees and stops at the first candidate closed under all productions; a closed candidate built only from certified sizes equals the least set. Negative answers are read from that closed set. The procedure is guaranteed to halt but carries no bound on when. I found no gap. The exact side conditions are never pumped through, as the proof says.
* **Linear bound on exhaustive data.** I computed least derivation sizes, in payments, for every type and size up to 30, with all groups capped at 40. The largest payments-per-size ratios are 1.97 (original q = 4, even groups need 2n−1), 3.9 (original q = 6, 4n−3), 3.0 (asymmetric) and 0.97 (pure odd, n−1).
  The table below gives, for each separated pair of starts, the least number of payments that separates them. Language classes are counted from all generated families.

  | Rule | Names | Language classes | Largest least separation (payments) |
  |---|---:|---:|---:|
  | original q=4 | 3 | 12 | 3 |
  | original q=4 | 4 | 211 | 6 |
  | original q=6 | 4 | 211 | 10 |
  | pure odd q=4 | 4 | 44 | 3 |
  | asymmetric q=4 | 4 | 285 | 6 |

  All are within a linear bound. The single pair at 6 (original q = 4) and at 10 (q = 6) is the whole even class against the whole odd class on four names, which pure parity cannot separate at all, as `binary.md` says. These separations rely on the productions, which were validated above. The brute-force enumeration reaches length 3–4 only.

### Claim 4

* `direct.json`: `cases` = 6,994,834. Recomputed as 35 × 61 × 742 + 304 × 742 + 4 × 1,747 × 742 = 6,994,834. These are one-step comparisons on four-name starts, as `controls.md` says.
* `small` has exactly 35 keys, each with 61 questions. Their `laws` add up to 742.
* `constant.json`: 1, 10, 15, 35, 40 attainable questions on 1, 16, 10, 4, 4 profiles.
* My own count: q = 2 has 35 alternating partial sign profiles (1 + 8 + 16 + 8 + 2 by domain size).
* The 742 proper four-letter tables, read as incoming rules, realise all 35 profiles. The unrestricted table's profile is among them.
* My own closure under one payment, using my pullback and all relabellings of the four slots, gives the same distribution and the same count for each of the 35 profiles.
* The equivalence used: two incoming tables are one behaviour exactly when they have the same sign profile. The same profile gives the same successor on every admissible start by (1). Different profiles are separated by a start missing one full payer class at one exterior.

### Claims 5 and 6: both preparations rebuilt from the seed

I wrote my own decision diagram (`bdd.py`) over missing words and paid every step literally from the eight-name seed. The steps are (1,2), the seven payments of either history, then (51,52),(53,54),(55,56),(57,63). Menus are computed pair by pair through actual payment legality. A one-pass menu, used only for the later prices, agreed with the pairwise menu on both openings and on up to three later states for each of ten sampled fifth pairs (seed 1).

* **Prefix prices from the seed**: 1/3750610588477432410931200000 (clear) and 1/1515996799862578180498391040000 (copy). Both agree.
* **Menu at the free fifth draw**: 56 eligible names on both openings. Clear has complete parts of 34, 16 and 6 (696 offers); copy has one complete part of 56 (1,540 offers).
* **Internal table**:
  * From the two pure missing classes on one six, every one of the 231 pairs was run through the literal suffix.
  * 61 succeed at both entrances. Of the 96 new offers, 60 succeed, 12 spend a sixth payer, 12 spend a seventh payer and 12 are refused at the final living pair.
  * The pairs offered at both entrances split 29/25/20 into spent sixth, spent seventh and final refusal.
  * The rows by origin agree with every row of `transfer.md`'s table.
  * Each internal outcome on the actual 56-name openings equals the local table's entry for that entrance (135 of 135 on clear, 231 of 231 on copy). In all 25 and 105 "spent seventh only" cases the sixth payment is legal.
* **Probabilities** (exact, every competitor included):

  | Quantity | Clear | Copy |
  |---|---:|---:|
  | marked (odd-entrance success) | 13/60 | 11/140 |
  | marked given internal | 91/165 | 11/21 |
  | internal pair drawn | 11/28 | 3/20 |
  | can finish, all offers | 173/210 | 613/770 |

  The counts are 622 against 1,226 finishing, 29/109 spent sixth, 25/105 spent seventh and 20/100 final refusals.
* **Shared offers**: under 27 ↔ 17, all 696 clear offers are offered on copy, and all 696 have the same outcome. There are 844 new offers.
* **Six names**: the rule "finishes iff the pair avoids {58,59,60,61,62,65} or is (58,62)" holds on every offer of both openings. For the test by changing a name outside the six, see F3.
* **Actual completion prices**:
  * I recomputed, with literal menus at each of the six later steps, the price of every one of the authors' 36 and 97 representative fifth pairs.
  * I rebuilt the groups by birth origins and spent-payer class: the group sizes match.
  * Up to two further members of each group were sampled (seed 20261216) and priced individually; all equal their representative.
  * The totals are 59/26752048299325440000 and 27619035099999997253/24815903498568606528773028705945600000, which agree with `pooling.json` exactly.
  * This part uses the authors' grouping, verified on a sample. It is not a full pair-by-pair sum.

### Check 5: the summary sentences, the example's chosen parts, and the literature

Chosen by hand: the opening payment, both seven-payment histories, the four preparatory payments, the six-payment suffix, the reference names and the mark. Only the fifth draw is free, and the records say so ("The rest of that example still has chosen roles"; Scaffolds line). The registered suffix never reads the transferred parity: its outcome is fixed by spent names and the count of A payers. So the transferred answer acts only through the menu, as F2 and F4 state. The comparison with one-dimensional branching reachability is apt (F5). I know of no earlier statement of the pullback characterisation itself. The termination is known in substance (F5).

## Advisor

I made one consultation, ticket 20261216T221051Z-referee-binary-choices. The question is copied to `out/advisor-question.md` and the answer to `out/advisor-answer.md`. I used and checked it as follows:
* *Literature (F5).* The advisor agreed that the reduction holds for membership, and pointed out that it gives neither the progressions nor C. I checked this by reasoning: a membership decision is a yes/no answer per size and carries no certificates. I narrowed F5 accordingly. I relied only on what the cited page's abstract says (P-completeness in dimension one), not on the advisor's recollection of other papers.
* *CN claim.* The advisor found no gap. I re-derived the same steps and agree. Its wording point became F8, after I checked the counterexample by hand.
* *Its sharpening.* A required-type result never has a free mixed child, so two types suffice below a required root. I checked this on all 7,296 productions of all profiles at q = 2 and 3: no exception.
* *Hypotheses (F6).* The advisor said my first run at q <= 1 covered too few lengths and not the constructive half. I reran both at every possible length (`extra.py qsmall2`); its predictions for the families at q = 1 and q = 0 hold exactly. It also said "two payers" is the studied case; I tested three payers (`kpayers.py`), with 0 disagreements. It also said the construction's name count holds for every q, and I corrected F6 accordingly.

The advisor recorded its own entry in the shared hivemind file. I did not edit that file.

## Not checked

* Sequences longer than in the table. In particular, four names at width 6 beyond length 2 and five names beyond length 2 were not run exhaustively; width 6 at length 3 on four names and at length 4 on three names were run only as seeded samples. The constructive half is censored at the stated lengths.
* Ternary letters; four or more payers; at width 4 and 6, incoming tables other than the listed rules and sampled profiles.
* The completion prices were checked on representatives plus a seeded sample of two per group, not on every one of the 2,236 fifth choices.
* The permanent-parts rival's prices (47/20807148677253120000, 13/2825080679641651200000) were not run.
* Unbounded sizes (the B_s lemma, the pumping step and the closure test) were checked by reading the proof, not by computation.

## How to rerun

From the repository root (`r=research/BINARY-CHOICES-20261215-001/referee-R1`):

~~~sh
p="prlimit --as=8589934592 .venv/bin/python -B"
for c in orig4 orig6 odd4 odd2 asym4; do $p $r/check_theorem.py $c > $r/out/theorem_$c.json; done   # about 7 min in total
for m in profiles qsmall qsmall2 nok2 families examples sampled; do $p $r/extra.py $m > $r/out/extra_$m.json; done  # about 6 min
$p $r/productions.py > $r/out/productions.json        # 5 s
$p $r/recount.py > $r/out/recount.json                # 1 s
$p $r/opening.py > $r/out/opening.json                # 18 s
$p $r/completion.py clear > $r/out/completion_clear.json; $p $r/completion.py copy > $r/out/completion_copy.json   # 12 s, 45 s
$p $r/completion.py variants > $r/out/six_name_variants.json
$p $r/kpayers.py > $r/out/kpayers.json                  # about 3 min
~~~

`core.py` holds the definitions (rules, profiles, starts, literal forward step, the theorem's pullback, literal question test). `bdd.py` is the decision diagram for the 56-name openings. Outputs are in `out/`.
