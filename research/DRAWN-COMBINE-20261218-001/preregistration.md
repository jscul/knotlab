# Preregistration: can two drawn choices combine inside one part?

Ticket `DRAWN-COMBINE-20261218-001` (G19, Combination sub-goal B509). Written before any evidence run.

**What was run before the freeze.**
1. `bench/search.py setup <prep>` for the four states below: the table, its renamings, the every-mixed-word check and the
   classes of configurations. These are state facts; no configuration was paid (`bench/out/setup_<prep>.json`).
2. `bench/predict.py <prep>`: the issue-level model's predictions for every class, with no payment of the law
   (`bench/out/model_predictions_<prep>.json`).
3. The issue-level sets of the two transfer states, and a build of the two further preparations with their lists. These
   are state facts.
4. A timing pilot on 10 classes, and three smoke tests of the code paths. Their outputs were discarded unread.

**Disclosure: the stop was seen before the freeze, so it is not a test.** The smoke tests exercised the confirmation code on
classes 192, 911 and 197 of S, all three predicted positive by the model. The code reported that the engine had found
effects there of all three reading kinds; no number was read. So the stop's first clause at S is **seen, not tested**. What
the run tests is the registered detail: which classes, how many, of which kind, the controls, and the two further
preparations, none of which was paid before the freeze.

## The question and the stop

G19 asks what growth can discover about itself. Its Combination sub-goal (B509) asks whether two independently established
relationships produce a new distinction that requires both. DRAWN-CHOICE-20261218-001 showed one drawn choice, at the state
just after the four-issue transfer, outlasting complete replacement. Parts never join (`FOUR-RECEIVERS-20261216-001/
review/internal.md`, "Parts never join"), so combination must happen inside one part.

**Stop (the ticket's).** A joint effect of two drawn choices on a paid reading that neither has alone (combination inside
one part); or a proved reason none exists at this state, together with the result at a seven-list preparation. On the
advisor's advice the seven-list preparation is run either way (below).

## Words and definitions

* An **issue** is, as in the records, the six fresh names one payment issues.
* **The law** is the exact missing-word update `bench/words.py`, a byte-for-byte copy of `COMBINE-AGAIN-20261215-001/
  words.py` (sha256 `d17e5805…3bde`). It is reached through `bench/state.py`, a copy of `DRAWN-CHOICE-20261218-001/bench/
  state.py` (sha256 `7940cba2…1525`). Nothing is imported from FOUR-RECEIVERS, and its `entrance_check.py` is never
  imported or run.
* **The four states** (each a supplied state; each is a sample tested by being possible under the law, A347: every payment
  to it is legal, checked three ways). Each is followed by the across transfer of its four issues in the order U, P, Q, R.
  The descendants are 88 names in sixteen groups: per issue, the untouched five of A ("A5"), the untouched five of B
  ("B5"), the third issue C and the output D. Group *4i + j* is issue *i* of U, P, Q, R and kind *j* of A5, B5, C, D.
  * **S**: DRAWN-CHOICE's state. The 80 payments to the collected cut, then the transfer: 392 names, six lists (even total
    less 1100 and 1111, "U and P never odd together"). The table on the 88 is every mixed word of its 5,376 parity vectors
    (exact count). 128 renamings, 988 classes.
  * **wT**: S with the transfer made with the within copy (a scaffold test). The table is not every mixed word of its
    vectors (exact count). Renamings used: the lineage exchanges U↔P and Q↔R, by proof (Lemma 3, one factor per issue, the
    six lists symmetric under them). The code asserts that each keeps the parity vectors and the degrees, and that all 204
    within-group transpositions are renamings. 2,788 classes.
  * **seven**: the seed paid in four doubles (1,2), (3,4), (5,6), (7,8) (FOUR-RECEIVERS `reorder.py`,
    `four_doubles_of_the_seed`): one part of 24 with seven lists (even total less 1111), no exterior. Then the transfer:
    88 names, every mixed word of 6,400 vectors, 384 renamings, 282 classes. The advisor's suggestion, in place of the
    64-payment "eighth" schedule.
  * **odd**: the opening's five payments (FOUR-RECEIVERS `collection.md`, "After the opening"): one part of 24 with all
    eight lists of odd total, so no restriction beyond the total. Then the transfer: 92 names, every mixed word of 10,240
    vectors, 384 renamings, 282 classes. A lawful stand-in for "no old restriction" (the advisor's suggestion): four intact
    issues in one part reach all eight lists only at odd total.
* **The frozen weighting**: a uniformly drawn eligible first name, then a uniformly drawn legal partner. A legal pair has
  chance (1/e)(1/d_i + 1/d_j) > 0 and an illegal pair 0, so "drawn with positive chance" means "legal".
* **Two drawn choices** are two pairs a, b of names living at the state, with no name in common, each legal there (each
  can be drawn alone), and b legal after a. By commutation (`review/internal.md`, "Commutation"), b is legal after a
  exactly when a is legal after b, and the two orders give one table with each issued name matched to its payment. The
  four states compared are S, S_a, S_b and S_ab (a then b).
  * "Neither" is itself an outcome of two draws: two draws in an exterior part leave every reading of the 88-part as it
    was (the table is a product over parts; exterior control below). So each of the four states has positive chance as the
    outcome of two draws at S.
* **The paid readings** are on the items living in all four states, the names not paid by a or b:
  1. **the reader** (the four-payment odd test) on each intact six of the descendants not touched by a or b (the four third
     issues C and the four outputs D). It completes exactly when the six admits an odd word (refereed,
     `ANCESTRAL-USE-20261215-001/decision.md`, "After the referee").
  2. **readers in turn on one copy** on a set of such sixes. By the same record, a completed reading leaves exactly the
     settings at which its six admitted an odd word, so this completes exactly when some missing word has every six of the
     set odd. All sets are read (sets of at most three in wT).
  3. **a single payment** of two such names: legal or refused.

  In the search the verdicts are read from the exact table: the parity projection of the missing words on the sixes, and
  the menu. They are confirmed as paid verdicts by the actual payments:
  * every reader at S_ab in every class (in the run; `words.solo` itself asserts the criterion);
  * at all four states, every joint effect on a reader, on a single payment and on a set of at most three sixes read in
    turn (larger sets from the table only);
  * the five-payment test as a second reader on every reader with a joint effect.
* **A joint effect** of a and b on a reading r: r(S_a) = r(S) and r(S_b) = r(S), but r(S_ab) ≠ r(S). The search records
  whether every reading pays before any payment, and every reading that is refused at one state and paid at a later one
  ("monotone violations"). If neither occurs, a joint effect is a reading that pays after either payment alone and is
  refused after both. Its **polarity** is therefore a refusal: on items common to all four states, kept sets only shrink.
* **Weak and strong form** (the advisor's distinction). The **kept set** of a state after payments is the set of the
  preparation state's group-parity vectors to which its missing words pull back through the payments. Each missing word
  after a payment comes from two missing words before it: the two payer fillings of parity 1 + π(the issued six).
  * A **joint removal** is a kept set after both that is smaller than the intersection of the two kept sets after each
    alone. The same is defined for the lists.
  * A joint effect without joint removal is **conjunctive** (weak): each payment removes one witness of the reading, and
    no witness survives both. A joint effect with joint removal is **interactive** (strong).
* **Up to the renamings the state allows.**
  * A transposition of two descendants is a renaming of S exactly when both lie in one group. This holds for all 200 such
    pairs (`setup_S.json`).
  * Where the table is every mixed word of its vectors, the group-level renamings are the permutations of groups keeping
    sizes and vectors: 128 at S, as DRAWN-CHOICE found.
  * A renaming carries a configuration, its four states and its readings onto the renamed ones. So a joint effect is a
    property of a **class**: an orbit of unordered pairs of group pairs (a group pair may be one group twice, for a pair
    inside a group).
  * One representative per class takes the lowest names (b avoids a's names). A second representative, the image under
    one renaming with the highest names, is a control.
* **A crossing** is a payment whose two payers have different issues of origin (the advisor's word). Origin is a fact of
  the record, not of the table: a U companion with a name of P's output is a renaming of a U companion with a name of U's
  own output (DRAWN-CHOICE step 1). So every claim about crossings is tested on each class member whose two payments both
  cross, with the kept sets carried by the renaming.
* **The lists** are the sign lists (σ_U, σ_P, σ_Q, σ_R) of the totals over each issue's descendants. At S they are 0000,
  0011, 0101, 0110, 1001 and 1010.

### How this notion compares with the prior records', and which way each points

| Record | Its notion | Polarity | This one |
|---|---|---|---|
| COMBINE-CHOICES-20261212-001 | earlier choices combined under a designed preference | — | no preference: both payments are draws of the law with positive chance |
| JOINT-PAYMENT-20261215-001 | two tests can each complete, but combining them needs one common setting | a refusal of the joint test | the same separate-versus-joint witness shape, with the two conditions now two drawn payments instead of two readings |
| TWO-CHOICES-20261215-001 | two partner choices each matter to one later meeting (vary one, the other fixed) | either | stronger: neither payment alone changes the reading |
| COMBINE-AGAIN-20261215-001 | over the alternative outcomes C, O of two choices on prescribed histories, one cross is offered exactly on OO (`decision.md` 3, 11) | a permission that needs both | an AND of the same logical kind, pointing the other way: a refusal that needs both, with "drawn" and "not drawn" as the alternatives, at one state of the law |

**What is claimed new.** A reader refused after both is not by itself new: one draw can already refuse U's reader (a P
companion with P's output, or any crossing that uses a U companion). The registered claim is about the pair. Neither payment
alone refuses that reading, both together do, and for each joint class the run records whether its kept set and its lists
after both are left by any single payment. Example: class 911's list set 0011 alone is left by no single payment, by the
model.

## The advisor's reason, and the issue-level model

**Composition (derivation, checked by the engine on every class).**
* On the descendant part the missing words are every mixed word whose group-parity vector lies in V.
* Pay x in group g and y in group h, g ≠ h. A word after is missing exactly when its issued six is mixed and both payer
  fillings of parity 1 + π(six) were missing.
* The two fillings flip both payers. So both v and v + e_g + e_h must lie in V, and g less x and h less y must be mixed.
  Conversely every such v is reached, with the issued six's parity free.
* So the kept set is V ∩ (V + e_g + e_h). Inside one group it is V (Lemma 3 of `turnover.md`, groups as blocks).
* Two payments on disjoint names keep V ∩ (V + f_a) ∩ (V + f_b) ∩ (V + f_a + f_b). This set is empty exactly when b is
  illegal after a; the check is made unconditionally.
* The advisor's formula is the projection of this to the lists.

**The advisor's argument** (`DRAWN-CHOICE-20261218-001/advisor_close_answer.md`, A, #2).
* At the lineage level the two missing even lists, 1100 and 1111, differ by 0011.
* So one crossing can leave only these list sets: L; L ∩ (L + 1100); L ∩ (L + 1010) = L ∩ (L + 1001); and
  L ∩ (L + 0110) = L ∩ (L + 0101).
* Any two of these are nested or empty together. So two legal crossings either act independently or make the second
  illegal.

I expect this to hold for crossings, and its conclusion "no joint effect at this state" to fail, for two reasons.
1. Not every drawn class is a crossing. A companion paired with a name of its own issue's output keeps every list with that
   issue odd and no other (DRAWN-CHOICE step 1, 384 pairs). The lists are also not a sufficient statistic: the readers need
   the companions' total κ_X and the output's sign d_X of each issue.
2. "Acting independently" does not exclude a joint effect on a reading. A reading pays when some list allows its six odd.
   It is lost jointly when its witnesses lie in L_a less L_b and in L_b less L_a.

The advisor (before the freeze, by hand) agrees, and adds that at S *every* joint effect must be conjunctive: whenever b is
legal after a, the fourth term removes nothing. Registered: no joint removal at S, at the group level or the lineage level.

**The issue-level model** (`bench/model.py`, a hand derivation written as code).
* Write Ω for the set of vectors (κ_X, d_X) over the four issues. At S, Ω is the 21 vectors with (κ_X, d_X) ≠ (1, 1) and
  σ = κ + d in L (Theorem 5 and Lemma 4 of `turnover.md`; the state gives exactly these 21).
* A payment between groups maps Ω to Ω ∩ (Ω + f), where f is the sum of the payers' coordinates (κ_X for a companion,
  d_X for an output). A payment of two companions of one issue, or inside a group, keeps Ω.
* An output reader pays when some ω has d_X = 1. A third issue's reader pays whenever Ω is nonempty. A single payment is
  legal when Ω ∩ (Ω + f) is nonempty. Readers in turn pay when one ω has every output of the set odd.

Its predictions (`bench/out/model_predictions_<prep>.json`):

| | S (six lists) | seven (even less 1111) | odd (all eight odd lists) |
|---|---|---|---|
| classes / configurations | 988 / 9,316 | 282 / 9,316 | 282 / 9,316 |
| second payment illegal | 316 classes | 57 | 57 |
| classes with a joint effect (configurations) | **15 (141)** | **69 (3,318)** | **3 (54)** |
| … on a reader / readers in turn / a single payment | 15 / 15 / 15 | 48 / 48 / 69 | **0 / 3 / 0** |
| joint classes with a two-crossing member | **0** of 448 classes that have one | 54 of 106 | 0 of 106 |
| classes with a joint removal (strong form) | **0** | **54**, all with a two-crossing member | 0 |
| every joint class has a payment of a companion with a name of its own issue's output | yes, always a Q or R companion | no | yes |

* **At S, class 911.** Pay a Q companion with a name of Q's output, then an R companion with a name of R's output. Each
  alone fixes its issue's sign odd, leaving the lists 0011, 0110, 1010 (resp. 0011, 0101, 1001). So U's output can still
  read odd (1010, resp. 1001). Together they leave 0011 alone, and U's and P's outputs can no longer read odd.
  * The old restriction does the combining. With σ_Q = σ_R = 1 the even total forces σ_U = σ_P, and "U and P never odd
    together" forces both even.
  * The other joint classes at S pair a payment that ties U and P (or fixes σ_U odd) with a Q- or R-inside payment, and
    fix the other of Q and R even. Example, class 192: a U companion with U's output, and a Q companion with Q's output,
    leave 1010 only.
* **At seven, the strong form** (the advisor's example). U's output paid with P's output, then Q's with R's, leaves 0101,
  0110, 1001, 1010. That removes 0000, which neither payment removes alone. The single payment P.D × R.D is legal after
  either alone and refused after both.
* **At odd**, only readers in turn of two outputs combine. Example: U companion with U's output, and P companion with P's
  output, fix σ_U = σ_P = 1; the odd total then forbids Q's and R's outputs odd together.

## The search

For each class representative, at each state:
* pay a at the state, b at the state, b after a and a after b (`law.step`, every competitor counted, prices recorded);
* at each of the four states, record every reading of the three kinds, the kept set, the lists and the descendant parts;
* pay the actual reader on every common six after both.

Then:
* **joint effects** of each kind, monotone violations, and whether every reading pays before any payment;
* **composition**: the kept sets equal V ∩ (V + f), and V ∩ (V + f_a) ∩ (V + f_b) ∩ (V + f_a + f_b) after both, empty
  exactly when b is illegal;
* **the advisor's lineage claim** on every two-crossing member: the lists after both equal L_a ∩ L_b, and L_a and L_b are
  nested, or b is illegal;
* **joint removal** at the group level and at the lineage level, and for each joint class whether its kept set and lists
  after both are left by any single payment;
* **commutation**: b then a gives the same readings, and the same parity projection on the sixes and on both issued sixes;
* **the model scored** on every reading at every state of every class.

Then come the paid confirmation (`readers`) and the second representative of every class (`control`). Last is the exact
chance, under the frozen weighting, that the first two free draws at the state make a configuration with a joint effect
(`chance`): a sum over every ordered pair of group pairs, with its name counts and its two prices. wT is searched for
readings only (its table is not of the every-mixed-word form, so kept sets and the model do not apply).

## Controls and scaffold tests

| Case | What it tests | Prediction |
|---|---|---|
| Second representative of every class (the image under U↔P, Q↔R and A5↔B5 in every issue where that is a renaming, else the renaming moving most groups; highest names) | that the result is a property of classes | the image readings and joint effects in every class |
| b then a | the order of the two payments | the same readings in every class |
| One payment in the 88-part and one in an exterior part (one exterior part of each size, three 88-part payments) | that payments in different parts cannot combine, and "neither" as an outcome | no reading of the 88-part changes (proof: parts never join; the table is a product) |
| wT | the across copy, a supplied scaffold | **no joint effect on any reading**. There every (κ_X, d_X) occurs at its sign (96 issue-level vectors, 16 per list; computed from the state), so an inside payment fixes no sign and no output is ever fixed even |
| seven | the old restriction replaced by the seed's own (even less 1111); the advisor's strong form | as in the model's column |
| odd | no restriction beyond the total | as in the model's column: only readers in turn combine |

Not searched: pairs inside one exterior part (the question is about the descendants of U, P, Q, R); payments on names
issued by the other drawn payment (they are not independently established); three or more payments.

## Predictions

| # | Prediction | Advisor | Mine |
|---|---|---|---|
| 1 | Composition holds in every class of S, seven and odd, after both payments unconditionally | 0.97 | 0.95 |
| 2 | On every two-crossing member at S, the lists after both are L_a ∩ L_b with L_a, L_b nested, or b is illegal | 0.97 | 0.95 |
| 3 | No class of S with a two-crossing member has a joint effect | 0.95 | 0.9 |
| 4 | At S exactly 15 classes (141 configurations) have a joint effect, each on all three kinds of reading, each with a Q or R companion paid with a name of its own issue's output | 0.88 | 0.85 |
| 5 | The model agrees with the engine on every reading at every state of every class of S; 316 classes have b illegal | 0.85 | 0.85 |
| 6 | No monotone violation; every reading pays before any payment | 0.97 | 0.9 |
| 7 | Commutation in every class | 0.98 | 0.97 |
| 8 | Every joint effect confirmed by the paid readings; every reader at S_ab agrees with the criterion; the five-payment test agrees | 0.9 | 0.9 |
| 9 | Second representatives agree in every class | 0.96 | 0.95 |
| 10 | Exterior control: no change | 0.99 | 0.98 |
| 11 | wT: no joint effect | 0.92 | 0.75 |
| 12 | S: no joint removal at the group or lineage level (every joint effect conjunctive) | 0.95 | 0.95 |
| 13 | S: class 911's kept set and lists after both are left by no single payment | — | 0.85 |
| 14 | seven: the model's column holds (69 classes, 3,318 configurations; 54 with a joint removal); the advisor's example, with P.D × R.D legal after either alone and refused after both | 0.85 (a joint removal seen by a single payment) | 0.75 |
| 15 | odd: the model's column holds (3 classes, readers in turn only) | — | 0.75 |
| Stop | A joint effect at S | 0.97 (seen in the smoke tests) | seen, not tested |

## Evidence class and limits

This is exact computation on supplied states, exhaustive over the classes of pairs of payments inside the descendant part,
with short proofs. The two payments are draws of the law. The states at which they are drawn (preparation and transfer) are
supplied. It is not a sample of free growth; the chance computed is that of the first two draws at the state, under the
frozen weighting.

## Compute

Timed first: building S takes 0.8 s, a payment 0.01 s, and ten classes with every reading 3.3 s (374 MB). The paid readers
at S_ab add about a second per class. Plan:
* S: 988 classes in eight chunks, one process each, run in parallel;
* seven and odd: 282 classes each, in four chunks each;
* wT: 2,788 classes in eight chunks.

Then readers, control and chance per state. Every process runs under `systemd-run --user --scope -q -p MemoryMax=8G`. Each
is expected under ten minutes, and nothing needs registering in `docs/LONG_RUNNING.md`. A readers run that exceeds an hour
is cut to a prefix of the classes, and the cut is recorded.

## Advisor consultation

Consulted once before the freeze: Opus 5.5 at max effort, standing in for Fable 5.2. Question at
`/tmp/advisor/20261218T172229Z-drawn-combine.question.md`, copied to `advisor_freeze_question.md`; answer copied to
`advisor_freeze_answer.md`. The advisor added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`,
committed by its worker.

**Adopted.**
* The weak and strong forms, with "no joint removal at S" registered (12).
* The polarity column of the comparison table.
* The sentence that "neither" is an outcome of two draws.
* The claim of newness restricted to the pair, with a check that no single payment leaves the table after both (13).
* The seven-list preparation run either way, from the seed paid in four doubles, with the model's counts registered (14).
* The odd-total stand-in for "no restriction" (15).
* The composition check after both made unconditional, with "empty exactly when b is illegal".
* The nested-lists test for two-crossing members.
* Assertions that the lineage exchanges keep wT's parity vectors and degrees.
* The paid readers after both moved into the chunked run, for memory.
* The stop marked "seen, not tested".

**Checked before adopting.**
* The four-doubles record: `reorder.json` gives lists 0000, 0011, 0101, 0110, 1001, 1010, 1100, one part, every issue
  mixed. The rebuild here gives the same, with every payment legal.
* The opening record: `collection.md` 108; the rebuild gives one part of 24 with the eight odd lists.
* The model's counts: the advisor's hand count of 15 classes and 141 configurations agrees with `predict.py`.

**Not adopted:** nothing.

## Freeze

The sha256 of this file and of `bench/search.py`, `bench/model.py`, `bench/predict.py`, `bench/seven.py`,
`bench/state.py` and `bench/words.py`, with the time, go in `bench/out/FROZEN.txt`. Any change after it is a recorded
deviation.
