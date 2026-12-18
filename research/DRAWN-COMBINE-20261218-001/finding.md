# Two drawn payments combine inside one part: a reading each leaves, both together refuse

**At the state just after the four-issue transfer (S), two payments the law can draw take away a paid reading that each
leaves in place.** In 15 of the 988 classes of pairs of payments inside the 88-name part (141 of the 9,316 configurations
of group pairs), a reader, readers in turn and single payments all pay after either payment alone and are refused after
both. The simplest case: pay a Q companion with a name of Q's output, and an R companion with a name of R's output. After
either one alone, U's output still reads odd; after both it is refused, and so is P's. Each payment has chance 1/17,052 at
S under the frozen weighting, and the second 1/12,870 after the first. The first two free draws at S make a pair of one of the 15
joint classes with chance 205,696/131,065,935 ≈ 0.0016 under that weighting (the simplest pair alone, 256/3,048,045).

Every joint effect at S is of the weak (conjunctive) form. Each payment removes a witness of the reading, and the
preparation's old restriction ("U and P never odd together") keeps the two witnesses apart. No list or parity vector is
removed by the pair that neither payment removes alone. The advisor's reason is right about crossings: no class with two
crossings has a joint effect. It fails as a reason for the state, because of the payments of a companion with a name of its
own issue's output.

On the seven-list preparation (the seed paid in four doubles, then the same transfer), the strong form appears. In 54
classes two crossings remove jointly a list neither removes alone: for example U's output paid with P's, then Q's with R's,
removes 0000. Under the frozen weighting the first two free draws there do this with chance ≈ 0.35. On a preparation with
no restriction beyond the total (all eight odd lists), only readers in turn combine, in 3 classes. With the within copy in
the transfer (wT), combination is commoner (about 0.025 at the first two free draws under the frozen weighting, against
0.0016), not absent as I had predicted: 936 of 2,788 classes, two crossings
included, because the within copy leaves inside each issue a restriction of the same either-or kind.

Evidence: exact computation by the author on supplied states, exhaustive over the classes, with short proofs; the stop was
seen in smoke tests before the freeze, so it is reported as seen, not tested. Upheld by an independent referee (see "After the referee").
[Preregistration](preregistration.md) · [Code](bench/search.py) · [Results](bench/out/) ·
[Advisor before the freeze](advisor_freeze_answer.md)

## The question and the stop

G19 asks what growth can discover about itself. Its Combination sub-goal (B509) asks whether two independently
established relationships produce a new distinction that requires both. DRAWN-CHOICE-20261218-001 showed one drawn choice
at S outlasting complete replacement. Parts never join (`FOUR-RECEIVERS-20261216-001/review/internal.md`), so combination
must happen inside one part. The stop is the ticket's: a joint effect of two drawn choices on a paid reading that neither
has alone (combination inside one part); or a proved reason none exists at S, with the result at a seven-list preparation.

## Definitions

The full definitions are in the [preregistration](preregistration.md#words-and-definitions). In short:

* **An issue** is, as in the records, the six fresh names one payment issues. **The law** is the exact missing-word update
  (`bench/words.py`, a byte-for-byte copy of `COMBINE-AGAIN-20261215-001/words.py`).
* **The frozen weighting**: a uniformly drawn eligible first name, then a uniformly drawn legal partner. A pair has positive
  chance exactly when it is legal.
* **Two drawn choices** a, b: two pairs of names with no name in common, each legal at the state, b legal after a. The
  four states compared are S, S_a, S_b, S_ab. "Neither" is itself an outcome of two draws (two draws in an exterior part
  change no reading of the 88-part; checked).
* **The paid readings**, on items living in all four states: the four-payment reader on each intact six (the four third
  issues C and the four outputs D); readers in turn on one copy on a set of them; a single payment of two names.
* **A joint effect**: a reading that pays after either payment alone and is refused after both. Since every single reading pays
  at S (96 of the 247 sets read in turn are refused there) and none is ever regained (checked), this is the only form. Its polarity is a refusal.
* **Weak and strong form.** The kept set of a state is the set of parity vectors over the sixteen groups, at the state
  before the payments, to which its missing words pull back. A **joint removal** is a kept set after both smaller than the
  intersection of the two after each alone (and likewise for the lists). A joint effect is **strong** when there is a
  joint removal and **weak** (conjunctive) when there is not.
* **Classes.** A renaming carries a configuration and its readings onto the renamed ones, so a joint effect is a property
  of a class: an orbit of unordered pairs of group pairs under the renamings of the state (128 at S). There are 988
  classes at S. One representative per class takes the lowest names; a second, the image under a renaming with the
  highest names, is a control.
* **A crossing** is a payment whose payers have different issues of origin (the advisor's word). Origin is a fact of the
  record, not of the table, so claims about crossings are tested on every class member whose two payments both cross.

## The frozen design, and deviations

Frozen at 2026-12-18T18:01:01Z (`bench/out/FROZEN.txt`: preregistration, `search.py`, `model.py`, `predict.py`,
`seven.py`, `state.py`, `words.py`). The advisor was consulted once before the freeze
([question](advisor_freeze_question.md), [answer](advisor_freeze_answer.md)); what I adopted is listed in the
preregistration. Before the freeze I had run the classes, the model's predictions and three smoke tests. The smoke tests
showed that the engine found effects in classes 192, 911 and 197, so the stop at S is **seen, not tested**.

**Deviations after the freeze.** No frozen file was changed.
1. **Compute.** The first launch ran sixteen processes at once. On this shared machine that brought the free memory down
   to about 1 GB, so I stopped my own seven and odd chunks after about ten minutes, before they wrote anything, and ran
   them again after S had finished. Later I stopped two odd chunks for the same reason and ran them again. No output of a
   stopped process was read or used.
2. **Added analyses**, reading frozen outputs or using frozen functions only:
   * `bench/strong_chance.py`: the chance of a strong-form configuration in the first two draws
     (`bench/out/chance_strong_seven.json`);
   * `bench/wt_confirm.py`: a paid confirmation of every tenth wT class with a reader effect (`bench/out/wt_confirm.json`);
   * the frozen `chance` phase run on wT (`bench/out/chance_wT.json`), which the preregistration did not list.
3. **The seven confirmations in subsets.** The frozen `readers` phase for seven, run as one process, reached its 8 GB cap
   after 34 minutes without writing anything, so I stopped it and ran the same phase on six subsets of the joint classes
   (class number mod 6), one process each (`bench/readers_chunk.py`, which calls the frozen function unchanged).
4. **A reporting script**, `bench/report.py`.

## Results at S

All numbers are exact (`bench/out/search_S.json`, `readers_S.json`, `chance_S.json`, `control_S.json`, `parts_S.json`).

| Quantity | Result |
|---|---|
| Classes / configurations of group pairs | 988 / 9,316 (renamings: 128; the table on the 88 is every mixed word of its 5,376 vectors, exact count) |
| b illegal after a | 316 classes; legal in 672 |
| Every single reading pays at S (96 of 247 sets read in turn do not); no reading is ever regained | yes; 0 monotone violations |
| **Classes with a joint effect** | **15 (141 configurations)**, each on all three kinds of reading |
| Paid confirmation at all four states | 18 reader effects (and the five-payment test agrees on each), 3,180 single payments, 108 sets read in turn (32 larger sets read from the table only): every one pays after either alone and is refused after both |
| Every reader after both, in every class, as a paid verdict | 4,192 readers, all agree with the table |
| Composition, V ∩ (V + f_a) ∩ (V + f_b) ∩ (V + f_a + f_b) | holds in every class, empty exactly when b is illegal |
| Commutation (b then a) | the same readings in every class |
| The issue-level model | agrees with the engine on every reading at every state of every class |
| Second representatives | agree in every class |
| One payment in an exterior part | changes no reading of the 88-part, alone or after a payment inside it |
| Classes with a two-crossing member | 448 (4,656 members); **none has a joint effect**; on every member the lists after both are the intersection, and the two list sets are nested |
| Joint removal, group or lineage level | **none in any class**: every joint effect is weak |
| A joint class whose kept set or lists after both one payment alone leaves | none: the table after both is new in each of the 15 |
| First two free draws make a joint configuration (frozen weighting) | 205,696/131,065,935 ≈ 0.00157. The first draw lies in the 88-part with chance 11/49; both draws lie in it, with the second legal, with chance ≈ 0.0457 |

### The fifteen classes, in two families

| Family | First payment (class kinds) | Second payment | Lists after a; after b; after both | Refused after both (paid after either alone) |
|---|---|---|---|---|
| **Q and R** (3 classes, 9 configurations: 911, 913, 973) | a Q companion (A5, B5 or C) with a name of Q's output | an R companion with a name of R's output | 0011, 0110, 1010; 0011, 0101, 1001; **0011** | U's and P's output readers; 676 single payments among U's and P's descendants; 30, 14, 6 sets read in turn |
| **U–P with Q** (12 classes, 132 configurations) | a U companion with a name of U's output (A5 or C), a U–P companion crossing (A5–A5, A5–C, C–C), or U's output with P's | a Q companion (A5 or C) with a name of Q's output | 1001, 1010 or 0101, 0110, 1001, 1010; 0011, 0110, 1010; **1010** or **0110, 1010** | R's output reader; the 96 single payments of an R companion with a name of R's output; 1 to 15 sets read in turn |

Under the renamings, Q and R may be exchanged and so may U and P (and A5 with B5), so each family also covers its images.

**Class 911, in full.** a = (538, 555), the first name of Q's A5 with the first of Q's output. b = (562, 579), the same in
R.

| | S | after a | after b | after both |
|---|---|---|---|---|
| Lists (σ_U σ_P σ_Q σ_R) | the six | 0011, 0110, 1010 | 0011, 0101, 1001 | **0011** |
| Descendant parts | 88 | 66, 26 | 66, 26 | 26, 26, 16, 16, 6, 6 |
| U's output reader (507–512) | pays, 1/116,740,640,448,432,000 | pays, 1/41,138,907,617,808,000 | pays, the same | **refused** at its fourth payment |
| P's output reader (531–536) | pays | pays | pays | **refused** at its fourth payment |
| Five-payment test on each | pays | pays | pays | refused at its fifth payment |
| The single payment (490, 507), a U companion with a name of U's output | legal, 1/17,052 | legal, 1/12,870 | legal, 1/12,870 | **refused** |
| Chance of the drawn payments (frozen weighting) | a and b: 1/17,052 each | b: 1/12,870 | a: 1/12,870 | — |

After both, U's and P's outputs are two separate mixed even sixes.

**Why (proof, from the composition).** A payment of a companion of X with a name of X's own output flips κ_X and d_X
together. The copy's one-issue table allows (κ, d) = (0, 0) at σ_X = 0, and (1, 0), (0, 1) at σ_X = 1. Flipping both maps
(1, 0) to (0, 1) but (0, 0) to (1, 1), which is never allowed, so only σ_X = 1 survives (DRAWN-CHOICE step 1).
* After a, σ_Q = 1; after b, σ_R = 1; after both, both are 1.
* The six lists say exactly that σ_U and σ_P are not both odd, and that one of them is odd exactly when σ_Q ≠ σ_R: on the
  lineage level, (σ_U or σ_P) = σ_Q + σ_R.
* So after both, σ_U = σ_P = 0. Then (κ_U, d_U) = (0, 0), and U's output admits no odd word: its reader is refused.
* After a alone, the list 1010 keeps d_U = 1 possible; after b alone, 1001 does.

The kept set after both is exactly the intersection of the two after each (no joint removal), and no single payment leaves
the list set {0011}.

## The advisor's reason: right for crossings, not a reason for the state

The advisor's argument (`DRAWN-CHOICE-20261218-001/advisor_close_answer.md`, A, #2) was this. Two crossings compose as
L ∩ (L + a) ∩ (L + b) ∩ (L + a + b). The two missing even lists, 1100 and 1111, differ by 0011. So any two legal crossings
either act independently or make the second illegal, and there is no joint effect at the lineage level.

* **The composition is proved and checked.** For a payment of x in group g and y in group h, g ≠ h, the kept set is
  V ∩ (V + e_g + e_h): the two payer fillings flip both payers, and the remainders must be mixed. Inside a group it is V
  (Lemma 3 of `turnover.md`). Two payments on disjoint names give the four-term intersection. The engine agrees in all
  988 classes, for each payment alone and for both, including the 316 in which the intersection is empty and b is
  illegal.
* **The claim holds for crossings** (proof and computation). The list sets one crossing can leave are L; L ∩ (L + 1100);
  L ∩ (L + 1010) = L ∩ (L + 1001); and L ∩ (L + 0110) = L ∩ (L + 0101). Any two are nested, or their intersection with the
  fourth term is empty. On all 4,656 two-crossing members the lists after both equal the intersection, the two are nested,
  and no class with such a member has a joint effect, on any reading.
* **It is not a reason for the state, for two reasons.**
  1. *Not every drawn class is a crossing.* The 384 payments of a companion with a name of its own issue's output change
     the lists (σ_X = 1 only), and the lists are not a sufficient statistic: the readers need (κ_X, d_X). Every joint class
     contains a payment of a Q or R companion with a name of its own issue's output. (In U and P "own issue" is not
     renaming-invariant, since U's output may be exchanged with P's alone.)
  2. *Acting independently does not exclude a joint effect on a reading.* At S every joint effect is an intersection with
     no joint removal. The reading is lost because its witnesses lie in L_a less L_b (1010) and in L_b less L_a (1001).
     "No list removed jointly" was true; "no joint effect" was not.

The advisor reached the same conclusion by hand before the freeze, and added that at S whenever b is legal after a, the
fourth term removes nothing. That held: 0 joint removals in 988 classes.

## The further preparations

| | **seven**: seed paid in four doubles, then the transfer (even lists less 1111; 88 names, no exterior) | **odd**: the opening's five payments, then the transfer (all eight odd lists; 92 names) |
|---|---|---|
| Renamings / classes | 384 / 282 | 384 / 282 |
| b illegal after a | 57 classes | 57 |
| Classes with a joint effect (configurations) | **69 (3,318)** | **3 (54)** |
| … on a reader / readers in turn / a single payment | 48 / 48 / 69 | **0 / 3 / 0** |
| Strong form (joint removal) | **54 classes (2,688 configurations), every one two crossings**; 33 of them also lose a reader jointly | none |
| Weak form | 15 classes (630 configurations) | 3 |
| Composition, commutation, model, second representatives, paid readers after both | all hold (1,392 readers) | all hold (1,392 readers) |
| Paid confirmation of the joint effects at all four states | all 69 classes: 51 readers (the five-payment test agrees on each), 49,892 single payments, 305 sets read in turn (90 larger from the table only) | 12 sets read in turn (16 larger from the table only) |
| First two free draws make a joint configuration (frozen weighting) | 4,596,210,860/10,225,129,343 ≈ **0.45**; strong form 24,864,148/71,504,401 ≈ **0.35** | 384/43,355 ≈ 0.0089 |

* **Seven, the strong form.** Class 281: U's output paid with P's (51, 75), then Q's with R's (99, 123). The lists are
  0000, 0101, 0110, 1001, 1010, 1100 after the first and 0000, 0011, 0101, 0110, 1001, 1010 after the second. After both
  they are **0101, 0110, 1001, 1010**: 0000 is removed, though neither payment removes it alone. The 100 single payments
  of a U or P output name with a Q or R output name are legal after either alone and refused after both. The descendants
  end in six parts of 16. Here the missing list 1111 is alone, so the advisor's argument (two missing lists differing by
  0011) does not apply, and two crossings remove the list 1111 + a + b jointly (the advisor's prediction; held).
* **Odd, no restriction beyond the total.** Class 109: a U companion with a name of U's output, and a P companion with a
  name of P's output, fix σ_U = σ_P = 1. The odd total then forces σ_Q + σ_R = 1, so Q's and R's outputs read odd one at a
  time but not in turn on one copy. No single reader and no single payment combines: with one parity condition on four
  issues, two fixed signs leave the other two tied but each free.

## With the within copy in the transfer (wT)

The registered prediction (no joint effect, mine 0.75, the advisor's 0.92) **failed**.

| Quantity | wT (`bench/out/search_wT.json.gz`; readings from the table) |
|---|---|
| Classes / configurations (lineage exchanges only as renamings; all 204 within-group transpositions are renamings) | 2,788 / 9,316 |
| b illegal after a | 528 classes |
| Every reading pays before; monotone violations | yes; 0 |
| **Classes with a joint effect** | **936 (3,076 configurations)**: 648 on a reader (always the output D or the six B, never C), 706 on readers in turn, 886 on single payments |
| Of them, two crossings | 470 of the 780 legal two-crossing classes (1,620 configurations) |
| With no payer in the four-name group A4 and no group shared by the two payments | 201 classes (688 configurations), 123 of them two crossings |
| Paid confirmation (added after the freeze, `bench/wt_confirm.py`): every tenth class with a reader effect | 65 classes, 72 readers: every one pays after either payment alone and is refused after both |
| First two free draws make a joint configuration (frozen weighting) | 315,809,600/12,483,892,827 ≈ **0.025**, sixteen times S's |

Example, class 1281: U's B with P's B (495, 519), then U's C with P's C (501, 525). After both, U's and P's outputs can no
longer read odd. After either alone they can.

**Why the prediction failed.** I had reasoned at the issue level: there every (κ_X, d_X) occurs at its sign, so an inside
payment fixes no sign. But the within table is not every mixed word of its group-parity vectors (exact count), and the
issue level is not a sufficient statistic there. Rederiving the copy's one-issue table with the within third payment, as
in Lemma 4, gives the condition "c = 0 or A4 mixed", and the either-or guard "a″ + c = 1, or B even, or d = 0" among the
group parities (a″ is the parity of A4). So each issue carries its own restriction of the either-or kind, and pairs of
payments can divide its excluded cases between them, as the old restriction does across issues at S. This derivation is by
hand from the update rule and was not checked separately; the search is the evidence. The model was never registered for
wT, and the prediction rested on a reading of the issue level that does not apply there.

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | Composition in every class of S, seven and odd, after both unconditionally | **held** |
| 2 | On every two-crossing member at S, lists after both = L_a ∩ L_b, nested, or b illegal | **held** (4,656 members) |
| 3 | No class of S with a two-crossing member has a joint effect | **held** (0 of 448) |
| 4 | 15 classes, 141 configurations at S, each on all three kinds, each with a Q or R companion paid with its own output | **held** |
| 5 | The model agrees everywhere at S; 316 classes with b illegal | **held** |
| 6 | No monotone violation; every reading pays before | **held** (S, seven, odd) |
| 7 | Commutation | **held** (every class of S, seven, odd) |
| 8 | Paid confirmation; readers after both agree; five-payment test agrees | **held** at S, seven and odd (wT: a sample of 72 readers, added) |
| 9 | Second representatives agree | **held** (S, seven, odd) |
| 10 | Exterior control | **held** |
| 11 | wT: no joint effect | **failed**: 936 classes (above) |
| 12 | S: no joint removal (every joint effect weak) | **held** |
| 13 | S: class 911's table after both is left by no single payment | **held**, and for all 15 joint classes |
| 14 | seven: 69 classes, 3,318 configurations, 54 strong; the advisor's example | **held** |
| 15 | odd: 3 classes, readers in turn only | **held** |
| Stop | a joint effect at S | **reached** (seen before the freeze, not a test) |

## The stop verdict

**Combination inside one part, a finite case of B509: the ticket's first clause.** At S two payments the law can draw,
each legal and of positive chance, take away paid readings that each leaves in place. The two payments act in different
issues' descendants inside one part, and the reading they combine on is a third issue's output. At S the combination is
of the weak form. The strong form (a list removed by the pair alone) appears at the seven-list preparation, where two
crossings do it.

## What it means for G19 (B509), in plain words

The law can draw two moves, each of which leaves a question open, and together they settle it. At the state after the
transfer, one move fixes Q's sign odd, and another fixes R's. Each alone still lets U's newest group read odd. Both
together forbid it, because the earlier restriction says U or P is odd exactly when Q and R differ. So the restriction
the preparation left acts as the rule that combines the two moves. Neither move carries the result; it appears only when
both have been made, and no single move leaves the same table. That is B509's "a new distinction that requires both" in its weak (conjunctive) reading,
under the unchanged law, inside one part, with both inputs drawn by the law. The strong reading, a possibility both remove
that neither removes alone, appears at the seven-list state and, by the referee's computation, after three free doubles
of the seed: it needs no hand-written step.

The case is narrow in three ways.
* At S it is a conjunction: the pair removes nothing that one of them does not remove; the reading is lost because its
  two witnesses are each removed by one.
* The state at which the moves are drawn is supplied, and the old restriction that does the combining comes from the
  supplied preparation. Where only the total is restricted (odd), only readers in turn combine.
* Which restriction does the combining depends on supplied steps. With the within copy in the transfer, each issue's own
  table does it, and combination is commoner under the frozen weighting.
* Under the frozen weighting the first two free draws at S combine with chance about 0.0016. With the within copy the
  chance is about 0.025. At the seven-list state it is about 0.45, about 0.35 of it in the strong form.

Whether a combined result can be used again (B510) is not tested here.

## What is supplied, and the scaffolds

| Scaffold | Tested by | About the model or the scaffold? |
|---|---|---|
| The preparation (80 payments to the collected cut; the six lists) | replaced by two other lawful preparations: seven lists (the seed's own restriction) and all eight odd lists | **the kind of joint effect is about the preparation**: weak at six lists, strong at seven, readers in turn only at odd. The existence of some combination is not about one preparation (all three have one) |
| The across copy in the transfer | wT | **not needed for combination**: with the within copy there is far more of it (936 classes against 15), through a restriction inside each issue. The shape of the result (which readings combine, through which restriction) is about the copy |
| The two drawn payments | exhaustive over the classes; second representatives; both orders | about the law: every class of the state, not a chosen pair |
| The readings (four-payment reader; readers in turn; single payments) | five-payment test as a second reader; paid confirmation of every joint effect | about the model: a joint effect shows on all three kinds at S |
| The weighting | the chance computed under the frozen weighting only | joint effects depend only on legality; chances are about the frozen weighting |
| The exterior | proof (parts never join) and a control | not a scaffold of the result |
| The representatives (lowest names) | second representatives (images, highest names) | not a scaffold: classes |

## What this adds to the prior records

* **READ-THE-NEXT-SIX-20261212-001** already has the joint-permission criterion, of which the composition formula is a case,
  and three requests any two of which succeed together while the third is then refused, the single-payment form found
  here. What this adds: an exhaustive, drawn and priced classification at stated states, with the weak and strong forms
  told apart (the referee).
* **JOINT-PAYMENT-20261215-001** had the same separate-versus-joint witness shape, with two readings as the two
  conditions. Here the two conditions are two drawn payments, and the readings are what they combine on.
* **TWO-CHOICES-20261215-001** had two choices that each matter to one later meeting. Here neither matters alone.
* **COMBINE-AGAIN-20261215-001** had an AND over the alternative outcomes of two prescribed choices, a permission that
  needs both. Here it is a refusal that needs both, and both payments are draws of the law at one state.
* **COMBINE-CHOICES-20261212-001** combined choices under a designed preference. Here there is no preference.
* What is new is that combination happens with both inputs drawn by the law at one state, exhaustively classified. At S it
  is weak, and the strong form exists at the seven-list state.

## Intuitions (not evidence)

* **The restriction is an XOR read by an OR.** At S the six lists are exactly the vectors with (σ_U or σ_P) = σ_Q + σ_R
  and σ_U σ_P = 0. Each drawn inside payment fixes one input of the sum (σ_Q = 1, σ_R = 1), and only fixing both fixes the
  output. This is the literature's synergy: in the partial-information decomposition of Williams and Beer (2010), an XOR's
  output carries no information about either input alone and one bit about both. The cheapest test is the one run here:
  with all eight odd lists (no XOR beyond the total) the single readers no longer combine.
* **A joint refusal of the weak kind is a smallest excluded set divided between the payments and the reader** (the
  advisor's remark). The lower set of the six lists has smallest excluded sets UP, UQR and PQR (`turnover.md`). Q's and
  R's payments supply Q and R, and the reader supplies U (or P): UQR (or PQR). That is the Q-and-R family exactly. In the
  other family the first payment supplies U (or one of U and P), Q's payment supplies Q, and R's reader supplies R.
* **The strong form needs the pair's combined flip to reach a list neither flip reaches.** Two crossings with flips a, b
  remove jointly the lists m + a + b, m missing, that are not already removed by a or b. At S the two missing lists differ
  by 0011, and for every pair of crossings that stays legal, m + a + b falls among lists already removed by a or by b. At
  seven the single missing list 1111 is carried by 1100 + 0011 to 0000, which neither removes alone.

## Publication hold

Nothing here bears on SAT, factoring or cryptography.

## For the orchestrator

* **Correction to consider.** The advisor's hand claim at the DRAWN-CHOICE close ("by hand there is none at the lineage
  level … any two legal crossings either act independently or make the second illegal"), and the 0.3 odds that rested
  on it, are narrowed. The claim holds for crossings and fails as a reason for S: there are 15 joint classes there,
  through payments that are not crossings.
  * The claim is in `DRAWN-CHOICE-20261218-001/advisor_close_answer.md` (A, #2), in this ticket's objective, and in the odds
    reported to John at the DRAWN-CHOICE close.
  * My verdict: **Narrowing, not a block.** The advisor withdrew it itself before this freeze.
* **A registered prediction failed**: with the within copy in the transfer, combination does not disappear; it is far
  commoner (936 classes). So the result is not tied to the across copy; only its shape is.
* **The stop was seen before the freeze** (the smoke tests; preregistration, first paragraph). A referee should treat the
  stop at S as seen, and the registered detail (classes, counts, kinds, controls, seven, odd, wT) as tested.
* **Assumptions to record** (I may not write outside this folder):
  * the reading of a joint effect as presence against absence, on the items common to all four states;
  * the three kinds of paid reading;
  * the weak/strong distinction;
  * the two new preparations, as scaffolds.
* **Hivemind.** The advisor's entry for this consultation and its standing fact were committed by its worker. The
  caller's check is not yet added: every prediction of the advisor's held except one, "wT: no joint effect" (its odds
  0.92), which failed (936 classes).
* The chunk files `bench/out/run_*.json` and `search_wT.json` were compressed with gzip (`.json.gz`); `merge` reads the
  uncompressed chunks, so decompress them first to rerun it.

## Files, compute and reproduction

* The setup and the model: `bench/search.py setup <prep>` → `out/setup_<prep>.json`; `bench/predict.py <prep>` →
  `out/model_predictions_<prep>.json`.
* The search: `bench/search.py run <prep> I N` → `out/run_<prep>_I.json`. S took eight chunks of 778–1,023 s each
  (peak 4.8 GB); seven and odd took four chunks each, of 354–740 s; wT took eight chunks of 77–95 s.
* The merges: `out/search_<prep>.json`.
* The paid confirmations: `out/readers_<prep>.json` (S 550 s; seven in seven subsets of 425–1,091 s,
  `bench/readers_chunk.py`; wT sample `out/wt_confirm.json`).
* The chances: `out/chance_<prep>.json` and `out/chance_strong_seven.json`.
* The controls: `out/control_<prep>.json` and `out/parts_S.json`.
* Every process ran under `systemd-run --user --scope -q -p MemoryMax=8G`.
* Code reused was copied, never imported from FOUR-RECEIVERS, and `entrance_check.py` was never imported or run.

```sh
B=research/DRAWN-COMBINE-20261218-001/bench; R="systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B"
for p in S wT seven odd; do $R $B/search.py setup $p; done
for p in S seven odd; do .venv/bin/python -B $B/predict.py $p; done
for i in $(seq 0 7); do $R $B/search.py run S $i 8; $R $B/search.py run wT $i 8; done
for p in seven odd; do for i in 0 1 2 3; do $R $B/search.py run $p $i 4; done; done
for p in S wT seven odd; do $R $B/search.py merge $p; done
for p in S seven odd; do for ph in readers chance control; do $R $B/search.py $ph $p; done; done
$R $B/search.py parts S; $R $B/search.py chance wT          # chance wT: added after the freeze
$R $B/strong_chance.py seven; $R $B/wt_confirm.py           # added after the freeze
```
(`merge` reads `run_<prep>_*.json`; decompress the `.json.gz` chunks first. The seven confirmations were run as
`bench/readers_chunk.py seven I 6` for I = 1..5 and `seven 0 12`, `seven 6 12`, then `readers_chunk.py seven combine`.)

## After the referee

[Referee report](referee-R1/report.md): **upheld, no Block.** With its own code (importing only the law `words.py`, checked
against literal tables on 50 states) the referee rebuilt S, the seven-list state, the all-odd state and wT, and computed all
9,316 pairs of payments at each state, not one per class: every count and chance of the finding matches, with no mismatch
against the study's rows (15 of 988 classes and 141 configurations at S; 205,696/131,065,935; 54 strong classes at the
seven-list state; 936 classes under wT). Paid replays of the simplest class with its prices, of all 141 joint
configurations at S and of 40 non-joint ones agree with the tables. Where the text above differs, this section holds.

- **The weak form is conjunction.** At S the table after both payments is always the intersection of the two tables after
  each, wherever the second stays legal. The refusal needs both payments, but nothing comes from the pair beyond
  conjunction through the old restriction: B509 in its weak reading. The strong form, at the seven-list state, is the
  stronger case.
- **The strong form needs no supplied state.** The referee's added computation: at the cut before the transfer nothing
  combines, so the weak form at S needs both the preparation and the transfer. But after three free doubles of the seed
  (chance 1/88 under the frozen weighting) all 6,912 combining configurations are strong, and the next two free draws
  combine with chance 576/2,185; so a five-draw free history from the seed combines in the strong form with chance at
  least 72/24,035 under the frozen weighting (one route counted).
- **Prior work.** READ-THE-NEXT-SIX-20261212-001 already has the joint-permission criterion, of which the composition
  formula is a case, and three requests any two of which succeed together while the third is then refused, which is the
  single-payment form found here; ONE-HIDDEN-SUM and CHANGING-ODDS are related. What is new is an exhaustive, drawn and
  priced classification at stated states, with the weak and strong forms told apart.
- **Wording.** "Every reading pays at S" fails for readers in turn: 96 of 247 sets are refused at S. "Two exterior draws"
  does not apply at the seven-list state, which has no exterior.
