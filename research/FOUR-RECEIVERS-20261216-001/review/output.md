# Independent check of ticket B (B544): the turnover test

This note checks `turnover.md` and `draw.md`, their code (`turnover.py`, `draw.py`) and result files (`turnover.json`, `draw.json`), and the coordinator's entrance files (`entrance.md` in both layers, `entrance_advice.md`, `entrance_check.py`, `entrance_check.json`), against the frozen `test.md`, the first test's notes with their independent check (`review/internal.md`), and the copy record with its decision (`../ANCESTRAL-USE-20261215-001/operation.md`, `decision.md`, "After the referee"). My code and results are under `replay/` with names starting `turn_`. They import none of the authors' modules, none of the earlier thread's files, and never `entrance_check.py`. They import the first test's independent law module `replay/four_law.py` (to rebuild the collected cut, and as one of two engines after it) and its reading of the ordinary rule `replay/four_ordinary.py`, after checking `four_law.py` against literal tables (`turn_check_small.py`). Every number of items (i) to (ix) of the blind replay was computed and saved before I opened the entrance files, the authors' notes or result files, or anything of the advisor's.

## Verdict: holds with fixes

**Every number of the authors' that I compared agrees exactly, and none of the fixes below is a Block.** An automated comparison matches 844 numbers and case counts of `turnover.json`, `draw.json` and `entrance_check.json` with my own results and finds no disagreement (`replay/turn_compare.json`); further numbers of the two notes were checked by hand from my files (listed below). Every registered prediction comes out as the author reports. Of the four registered controls, three hold and one fails exactly as the author says: one payment between a companion of U and a companion of P leaves descendant parts of 6, 6, 36 and 44, not the advisor's 6, 6, 6, 16, 22 and 36. I find 6, 6, 36, 44 with four different pairs of companion names and two independent engines. The authors' scripts reproduce their saved files: `turnover.py` and `draw.py`, run from copies by their stated commands, write files equal to the saved ones in every field except timing and memory; `entrance_check.py`, run from a copy, writes a file identical byte for byte.

**The proof of prediction 8 is complete for the class it states** (k intact issues of six in a state with full one-letter erasures, the across copy on every issue, no other payment among the 4k payments), and its clause (v) is right with the added hypothesis. Two of its sentences need narrowing: the lead states it for "any state ... and any sets Σ(x)" without its hypotheses (F1), and "the 4k payments in any order" covers, by the proof as written, only orders that keep each copy's own order; the rest needs the commutation of independent payments, which the proof does not cite (F2). The "proof" of the parts after one payment between companions proves the restriction on the lists and the two even sixes, but the parts of 36 and 44 are computed (F3). The lead does not say that the result depends on the supplied third payment of the copy (F4). The draw's "not blind after the output of U is read odd" is a fact about the frozen weighting and the supplied reading of U as well as the law, and `draw.md` does not say so (F5).

I confirm all three faults the author reports in the entrance files. The author missed two more of the coordinator's (C4, the scope of "withdrawn as empty", which the author's own Corollary 7 repeats; C5, the weighting behind "the draw designates the refused output more often") and one hazard of `entrance_check.py` (C6).

## Fixes

### To the author's notes

**F1. Narrowing: the scope of the proof in the lead** (`turnover.md`, lead paragraph).
Sentence: "The proof of prediction 8, in the form with an exterior, is complete for any state with full one-letter erasures and any sets Σ(x)."
Proposed: "The proof of prediction 8, in the form with an exterior, is complete for k intact issues of six in any state with full one-letter erasures and any sets Σ(x), for the across copy made on every issue with no other payment among its 4k payments (proof)."

**F2. Narrowing: "in any order"** (`turnover.md`, "Proof of prediction 8", statement of Theorem 5 and its proof).
Sentence: "Apply the across copy to every issue: the $4k$ payments in any order, with no other payment among them."
The four payments of one copy cannot be permuted freely: the third pays the first names of the first two new issues, so it must follow them. The proof applies Lemma 3 payment by payment, which covers any interleaving of different copies, and Lemma 4, which is proved for the frozen order of one copy only. An order that makes $(x_5,x_6)$ earlier inside a copy gives the same table, names matched by the payment that issued them, because the two payments are independent; that rests on `review/internal.md`, "Commutation", which the proof does not cite.
Proposed statement: "Apply the across copy to every issue: the $4k$ payments in any order in which each copy's third payment comes after its first two, with no other payment among them." Proposed sentence after "Apply Lemma 3 at each of the $4k$ payments, each of which pays two descendants of one issue.": "Lemma 3 allows any interleaving of different copies. Inside one copy Lemma 4 is proved for the frozen order; an order with $(x_5,x_6)$ earlier gives the same table, names matched by the payment that issued them, since independent payments commute (`review/internal.md`, "Commutation")."

**F3. Narrowing: what is proved about the parts after a payment between companions** (`turnover.md`, "The registered controls", paragraph "Why the U, P payment gives 6, 6, 36, 44 (proof, from the law)").
The paragraph proves that both fillings need lists $\sigma$ and $\sigma+1100$ in the collected six, hence $\sigma_U+\sigma_P=1$ and $\sigma_Q+\sigma_R=1$, and that $d_U=d_P=0$ in every missing word. It does not prove that the remaining 36 names are one part, that the 44 are one part, or that no pair joins them; those are computed, and the paragraph closes with "The computation agrees" without saying which part rests on which. The same holds for the Q case: that P's 22 descendants split off as 16 and 6 follows from $\sigma_P=0$ and Lemma 4 (at sign 0 the one-issue table is the companions with total 0 times the output mixed even), but "The rest is 15 + 15 + 6 + 22 = 58" is computed.
Proposed heading: "Why the U, P payment gives 6, 6, 36, 44 (the lists and the two even sixes proved from the law; the parts of 36 and 44 computed)". Proposed sentences after "So the outputs of U and P become two separate mixed even sixes.": "A name of either output can pay only with another name of the same output, since any other pair changes that output's parity. No pair joins the 36 with the 44: changing one of the 36 changes exactly one of $\sigma_U,\sigma_P$ in both fillings (a name of the new issue changes the letter of P's payer), and changing one of the 44 changes $\sigma_Q$ or $\sigma_R$, so the second word would need $\sigma_U+\sigma_P=0$, which no missing word allows after the payment. That each of the 36 and the 44 is one part is computed (two independent engines agree)." In the Q case, after "tied by $\sigma_U+\sigma_Q+\sigma_R=0$" add: "(that the 58 are one part is computed)".

**F4. Narrowing: the lead rests on the supplied third payment** (`turnover.md`, first sentence).
Sentence: "**After all 24 receiving names are spent, the restriction "U and P are never odd together" is still present on four new issues, and a paid reading still shows it.**"
With the other third payment in U's copy or in P's (the control of prediction 6), the outputs of U and P can be odd together and the reading U then P pays (computation, both engines); the totals over each issue's descendants keep the six lists in every case. So the restriction on the outputs is a fact about the copy as supplied, which the lead does not say. The lead also does not say that the outputs alone lose the even total.
Proposed: "**After all 24 receiving names are spent by the frozen copy, the restriction "U and P are never odd together" is still present on the four outputs, and a paid reading still shows it.** It rests on the supplied third payment of the copy: with the other choice in U's copy or in P's, the outputs of U and P can be odd together (computation), while the totals over each issue's 22 descendants keep the six collected lists in every case. On the outputs alone the even total is lost: one output alone can be odd."

**F5. Narrowing: the scope of "not blind after the output of U is read odd"** (`draw.md`, lead, and "Is the draw blind to the role?", paragraph beginning "What changed who can pay is the reading of U").
The 43/5 is the law's parts after the supplied reading of U, read through the frozen weighting. Just after the transfer, with no reading, the three outputs have one chance, 5/5684 each (computation). Under a weighting uniform over legal pairs they would also have one chance after the reading, since each output has its 15 inner pairs legal. Reading P's output instead of U's sets U's output apart in the same way (computation).
Proposed sentence at the end of that paragraph, and a shortened form in the lead: "So the second statement is about the law's parts after the supplied reading of U under the frozen weighting, not about the law alone: with no reading the three outputs have one chance, 5/5684 each, and under a weighting uniform over legal pairs they would have one chance after the reading too."

**F6. Not a block: the scope of "every record without rank names"** (`draw.md`, "What a describer without the matching learns from one draw").
Sentence: "So every record without rank names has the same distribution on both histories, and one draw, or any number of draws, cannot tell the second history from the first."
Proposed: "So every record from the collected cut on, without rank names, has the same distribution on both histories, and one draw, or any number of draws after the cut, cannot tell the second history from the first. (Before the cut the two histories differ as sequences even without rank names: payment 11 pays two names born together on one and names of two births on the other, `collection.md`, "What the order does change".)"

**F7. Not a block: "empty as written"** (`turnover.md`, Corollary 7).
Sentence: "The withdrawn sentence is empty as written."
The argument that follows is right for one set S of a separate part of intact issues, the frame of the first layer of `entrance.md`, and for one $\Sigma(x)$. But the note reads "allow" over all settings of the other names, and in that reading the sentence holds and is not empty: a set of lists passes unchanged through every further replacement exactly when it is closed under going below, and after one replacement the outputs' lists always are (Corollary 7 itself; the second replacement keeps the ten). With an exterior, the issues themselves can carry a union of lists closed under going below, which one copy then passes unchanged (supplied starts, `replay/turn_extra.json`, item h: for example $\Sigma(00)=\{00\}$, $\Sigma(11)=\{10\}$).
Proposed: "The withdrawn sentence is trivial in the frame in which it was written, one set S of a separate part of intact issues, or one $\Sigma(x)$: ... So only {0000} qualifies there. Read over all settings of the other names, as "allow" is read here, it holds and is not empty: a set of lists passes unchanged through every further replacement exactly when it is closed under going below, and after one replacement the outputs' lists always are."

**F8. Not a block: what this record adds to the known name** (`turnover.md`, Corollary 6).
After "(the literature's lower set, or downward closure)" add: "; what this record adds is that one fixed sequence of payments of the law, the copy, realizes exactly this closure on the parities the outputs can show, while the totals over the descendants keep the sets themselves".

**F9. Not a block: "keeps its total"** (`turnover.md`, "By the surviving companions", third bullet).
Sentence: "This follows from Lemma 3: such a payment acts on that issue's factor alone and keeps its total, and $d_U=1$ still forces $\sigma_U=1$."
A payment flips the parity of the total over the issue's living descendants ($c_j\to c_j+1$ in Lemma 3). Proposed: "This follows from Lemma 3: such a payment acts on that issue's factor alone; it changes the parity of the total over the issue's living descendants by one, which still fixes $\sigma_U$, and since the output is untouched, $d_U=1$ still forces $\sigma_U=1$."

**F10. Not a block: "None of this is more than the renaming"** (`turnover.md`, "The second history, as a check of the code").
The list above it includes "the 16 named and family prices of the transfer", which the paragraph after it correctly says agree by computation and not by the renaming. Proposed: "None of this is more than the renaming, except the transfer's prices, which agree by computation (below)."

**F11. Not a block: who U is** (`turnover.md`, "By a route that avoids the output groups", last sentence).
Sentence: "Without rank names, a describer who makes this one payment with a companion of U learns from the parts which issue is never odd with U."
Proposed: add "U itself is picked out only by the preparation's mark (its two payers born together): the table is unchanged by exchanging U with P, and the same payment made with a companion of P shows U."

**F12. Not a block: the settings left by a reading** (`turnover.md`, "The verdicts of the readings follow").
Sentence: "After the output of U is read odd, the remaining settings have $d_U=1$, so $\sigma_U=1$ and $\kappa_U=0$".
U's output is spent by its reading. Proposed: "After the output of U is read odd, the settings of the other names left are those at which U's output admitted an odd word, so $\sigma_U=1$ and $\kappa_U=0$ there".

**F13. Not a block: the cited fact behind the family prices stands** (`draw.md`, "The price of the whole record", and `turnover.md`, transfer table).
Sentence: "the family is served again with probability one, which is cited from the issue-size study and not rechecked here."
The referee of that study narrowed the ordinary comparison and the rate at four fresh names, not this step, which it upheld: every part is served infinitely often because the product of the factors $1-T/(N+4i)$ is zero when every name is eligible (`../ISSUE-SIZE-20261216-001/referee-R1/report.md`, items 7 and "Independence in the recurrence"). Every name is eligible at every state of this ticket (computation, both engines). Proposed: append "; that study's referee upheld it under the condition that every name is eligible, which holds at every state here (computation)".

### To the coordinator (entrance files)

**C1. Not a block (a corrected hand value): the U, P companion payment** (`entrance.md`, "Controls registered here", row "One payment between a companion of U and a companion of P, with no reader | parts of 6, 6, 6, 16, 22 and 36"; `entrance_advice.md`, §2, row "One cross, a companion of U with one of P | parts 6, 6, 6, 16, 22, 36").
The law gives descendant parts of 6 (U's output), 6 (P's output), 36 (U's and P's remaining companions and the new issue) and 44 (Q's and R's descendants), for every pair of companion names tried (four by me, nine by the author), by two independent engines. Since `entrance_advice.md` is kept as received, add after the table in `entrance.md`: "The second row was wrong: the law gives 6, 6, 36 and 44 (turnover.md; independent check)." Nothing else in the entrance files rests on the wrong value: the purpose of the control (one payment between companions shows the role) holds with the corrected value, since after the U, P payment Q and R stay one part of 44 while after the U, Q payment P's descendants split off.

**C2. Narrowing: sentences on one setting of the companions** (`entrance.md`, "The table after the transfer is already fixed", third bullet: "At one setting of the companions with totals κ, the outputs show the lists s − κ for the collected lists s that are odd wherever κ is. These are at most six and all of one total parity. Where every κ is even they are the collected six."; "Prediction 8, restated with an exterior": "and at one setting of the companions with totals κ the outputs show exactly the lists s − κ ..."; `entrance_advice.md`, §1: "with every κ even they show exactly the collected six").
Insert "in which every companion group is mixed" after "At one setting of the companions" in each. At a setting with a constant companion group nothing is missing, so the outputs show no list (the author's five-payment counterexample, reproduced by me from the seed: `replay/turn_extra.json`, item g).

**C3. Not a block: the reason for prediction 7's prices** (`entrance.md`, "What changes", item 1: "That follows from the commutation and is certain."; "Revised before the run", Prediction 7: "So every table, every verdict and every price counted from the cut on is the first's under that exchange.").
The frozen order U, P, Q, R is by rank name; on the second history it corresponds, under the exchange, to the first history's order U, Q, P, R, a different schedule. The tables agree by commutation; the transfer's prices agree because every payment lies in one complete part whose size does not depend on the issue paid (computation: all 16 prices equal on the two histories, `replay/turn_extra.json`, item a). The advisor had flagged this (`entrance_advice.md`, §5, "Prices follow only from complete menus"). Proposed: "So every table and every verdict counted from the cut on, and every price counted from the state after the transfer on, is the first's under that exchange. The transfer's own prices agree by computation, since the exchange takes the frozen order on the second history to the order U, Q, P, R on the first."

**C4. Not a block: "withdrawn as empty"** (`entrance.md`, "Its two consequences are replaced": "The sentence "a restriction passes through any number of replacements exactly when" is withdrawn as empty: no Σ(x) other than the all-even list alone is closed under going below"; `entrance_advice.md`, §5: ""Passes exactly when" is empty as written").
As F7: trivial for one set of a separate part or one Σ(x); true and not empty when "allow" is read over all settings of the other names, which is this revision's own reading. Proposed: "... is trivial in the frame in which it was written (one set for a separate part, where only the all-even list is closed under going below). Read over all settings of the other names, it holds: the lists below Σ(x) pass unchanged through every further replacement."

**C5. Narrowing: the weighting behind "more often"** (`entrance.md`, "The free draw: two readings, both computed", last paragraph: "If that holds, the draw designates the output on which the reader will be refused more often than either other output, because the reading of U has changed who can pay.").
As F5. Proposed: append "under the frozen weighting, which draws a name with few legal partners into its own pairs more often; under a weighting uniform over legal pairs the three designations would keep one chance."

**C6. Not a block: importing `entrance_check.py` rewrites its result** (`entrance_check.py` has no guard on its top-level code, so any import rewrites the hash-bound `entrance_check.json`). Its numbers are right (a copy run from `/tmp` writes an identical file). Proposed: a line in the revision of `entrance.md` or in `replay/README.md`: "Run `entrance_check.py` only as a script, never import it; a copy may be run elsewhere."

## Numbers side by side

All numbers of this check are computations unless marked; "both engines" means `four_law.py` on the whole population and my composite engine (the requirement moved back to the cut over classes of whole births, composed through the collected lists), which agree at every payment where both ran.

### Predictions of `entrance.md`, as revised

| # | Prediction | Author | This check |
|---:|---|---|---|
| 1 | All sixteen payments legal | 16 of 16 | 16 of 16, legal by the definition and by the two-words criterion; prices 1/3772, 1/4482, 1/5208, 1/5950, 1/6708, ..., 1/16102, as the author's table |
| 2 | Ten output lists; readable sets none, one, five pairs other than UP | 10; 10 | 10 lists: 0000, 0001, 0010, 0011, 0100, 0101, 0110, 1000, 1001, 1010 (both engines, and composed from literal one-issue tables); smallest sets never odd together UP, UQR, PQR |
| 3 | Each output passes alone | 4 of 4 | 4 of 4; 1/17052, 1/18018, 1/19000, 1/19998; product 1/116,740,640,448,432,000 |
| 4 | U then P refused at the last trial; U then Q, U then R pay; U, Q, R refused at the third | payment 8, (536, 615); payment 12, (584, 639) | the same pairs and payments, degrees 11 and 5 at both refusals; U, R, Q refused at Q's trial (unregistered) |
| 5 | Totals over the 22 descendants are the six lists | the six | the six; at eight supporting exteriors the actual state's table on the 22 equals the literal one-issue table on all 4,194,304 words |
| 6 | Within choice in U, P, Q, R: 14, 14, 12, 12 lists; U, P odd together only for U, P; totals six; U then P pays only for U, P | as predicted; vectors 7,040, 7,040, 6,528, 6,528 | the same lists, counts, vectors, totals and verdicts |
| 7 | Second history = first under the exchange | every compared number equal; transfer prices by computation | lists, totals, part of 88, transfer prices and seven readings equal under the exchange (engine C only); the transfer prices are a computation (C3) |
| 8 | Proof with an exterior | proved, one sentence narrowed | complete for its stated class with F1, F2; clause (v) needs its hypothesis (five-payment counterexample reproduced) |
| — | Second replacement: ten lists, 46 triples; "passes exactly when" empty | 10; 46; proved | 10 lists; 46 triples (composite engine, exhaustive); all 16 further payments legal at 1/17052 ... 1/33222; "empty" only in the frame of a separate part (F7, C4) |

### Registered controls

| Check | Predicted | Author | This check |
|---|---|---|---|
| Part holding the outputs after the transfer | 88 among 392 | 88, a separate factor | 88 among 392, a complete menu (degree 87), both engines |
| Parts after U's output read odd | 6, 16, 16, 22, 44 | held | 6 (P's output), 16 (P's companions), 16 (U's companions), 22 (the reader's remainder), 44 (Q and R), 408 names, every part a complete menu |
| P's output with R's | refused | held | refused (5 and 43 partners, different parts); also P's with Q's refused |
| Q's output with R's | offered | held, 1/8772 | offered |
| Named pair inside P's output; inside Q's | 1/1020; 1/8772 | held | 1/1020; 1/8772; inside R's 1/8772 |
| One payment between companions of U and P | 6, 6, 6, 16, 22, 36 | failed: 6, 6, 36, 44 | 6, 6, 36, 44 with (490, 514), (501, 525), (496, 525), (490, 520), both engines; outputs then allow 0000, 0001, 0010 |
| The same with Q | 6, 6, 6, 16, 58 | held | 6, 6, 6, 16, 58 with four pairs, both engines; outputs allow 0000, 0001 |
| (unregistered) the same with R | — | 6, 6, 6, 16, 58 | the same; outputs allow 0000, 0010 |
| Free draw at the collected cut (advisor) | 15/3772 each; 304/328 outside; 216/3772 across; 15/3772 a double of U; refused exactly for P; 45/3772, one third refused | all hold | all hold; 3,620 legal pairs, chances sum to 1 |

### Frozen predictions of `test.md`

| Frozen item | Author | This check |
|---|---|---|
| Entrance (collection worked, roles fixed) | held (the gate) | the cut rebuilt from the seed: the receivers one complete part of 24 among 328, lists 0000, 0011, 0101, 0110, 1001, 1010, 5,418,000 missing words; 68 words checked from the seed by the system of rules |
| All four transfers work on both histories, no outcome-dependent choice | held | 16 of 16 on the first (both engines) and on the second (engine C); every schedule written before any table |
| Every receiver name spent before a read | held | 24 of 24 |
| Support on one joint exterior at each source sign | held, 8 of 8 | 8 of 8, each table equal to the literal one-issue table on every word; 800 sampled whole words agree with the system of rules from the seed |
| The old bit as the total over the new descendants | held | the six lists, exactly |
| Each output passes the odd test | held | held |
| The two readings and a control | held | U then P refused; U then Q pays; U then R pays |
| Live final pair refused on one side only, reversed on changing P to Q | held, by the renaming | (536, 615) refused after U then P, both alive; (560, 615) pays after U then Q; the second history reverses (engine C); this is the renaming, as the author says |
| Marks identify the same roles once | held, the renaming | agrees |
| Two uses on copies, not a read undone | held | P's reader pays on a fresh copy and is refused after U's on one copy |
| With origins pooled, an exchange of P and Q identifies the laws | held (node identity) | not recomputed as a node identity; the lists, prices and readings of the second history equal the first's under the exchange (engine C) |
| Last-birth control | held, the renaming; 866,767,861/245,682,715,446 and 3,075,896,389/908,697,821,850 | the same two chances, from 269 and 304 classes; difference 1,509,788,269/10,554,472,976,775 |
| Alternative explanations | run | the ordinary rule refuses at the same steps as the author's; see "The simplest explanation" |
| Free draw (designation, failures, prescription, kind) | computed | every chance, verdict and price of `draw.md` reproduced; see "The free draw" |

### The numbers of `turnover.md` and `draw.md`

`replay/turn_compare.py` matches, with no disagreement: the 16 transfer rows (pair, legality, eligible count, degrees, named, origin and family prices) and the three products; every number of "The table after the transfer" (lists, 5,376 vectors, 21 pairs, 10,972,037,895,634,800,000,000,000 missing words, the lists at each κ and the five sets left, 292 weight vectors); the eight supporting exteriors; all nine readings payment by payment, with verdicts, refusals and products; the parts and offers after U's reading; the twelve companion payments I ran against the author's matching cases (the author's 27 are in `turnover.json`); prediction 6 lists, totals, verdicts and named products; the second replacement's 16 prices, product, lists and 46 triples; the overlapping cases of "the surviving companions" and the readers on C (named product 1/12,211,780,481,570,026,108,954,647,244,800,000); the ordinary rule's refusals and its sixteen prices from the cut (the output payment (469, 470) at 1/170 against the law's 1/5950); the last-birth chances; the menu exchanges after 0 to 4 payments of U's reader (P with Q and P with R break at the fourth, Q with R never); the counterexample; every class, prescription and record price of `draw.md` from the cut and from the seed; and `entrance_check.json`'s one-issue tables and compositions. Checked separately (`replay/turn_extra2.json`): the vectors 7,040 and 6,528 under the within choice; the totals over each first output's descendants after the second replacement (the ten lists); every part a complete menu after U's reading; the family prices 1/8,290,650,262,422,528,000 and 1/2,288,219,472,428,617,728,000 of the draw's second reading.

There is no number of the author's or of the entrance files that I could not reproduce. Not compared: the author's "5 distinct remaining tables by weight vector" (true by the class argument: the table left on the companions depends on the output list only through its sets of totals, five of them; not computed), the origin and family products of the second replacement and of prediction 6's readings, and the second history's companion payments and draw (not run).

## The three faults the author reports

1. **The U, P companion payment.** The author is right, and the corrected value 6, 6, 36, 44 is right (above). The hand value is the advisor's, adopted by the coordinator. Nothing else rests on it (C1).
2. **The sentences on one setting of the companions.** The author is right: at a setting with a constant companion group nothing is missing. The correction ("in which every companion group is mixed") is right; with it, the statement is clause (v) of Theorem 5, which is proved. I reproduced the five-payment counterexample from the seed by the requirement moved backwards on single words: at the exterior 3, 4 = 1 and 5–8 = 0 the sign set is {1}; with the first untouched five constant and κ = 0 no output word is missing, and with it mixed even the output shows exactly the list 1. The same omission is in `entrance_advice.md`, §1. `entrance_check.py` works with the pairs (κ, d), so it is unaffected; Corollary 6 uses the corrected form and treats unmixed settings (C2).
3. **The reason for prediction 7's prices over the transfer.** The author is right: the frozen order is by rank name, the exchange takes it to the first history's U, Q, P, R, and the prices agree by computation only. The corrected statement is right; the readings after the transfer are carried by the renaming, since the two states after the transfer are one table under it. The advisor had said so before the run, and the revision did not take it in (C3).

Faults the author missed in the entrance files: C4 (which the author's Corollary 7 repeats as F7), C5, and the import hazard C6. I found no wrong number in `entrance_check.py`.

## The proofs, step by step

**Fact 0.** Both cases are complete: a single differing letter lies either in the other names (same issued word) or in the issued word (then the two issued words have opposite parities and all four payer fillings are missing, two of which differ at one letter). The seed has erasures since its missing words all have even weight. Correct.

**Fact 1.** At birth: every even filling of the payers differs from every odd one at one letter, so the missing fillings lie in {00, 11} or in {01, 10}, which gives the three cases; on six letters every odd word is mixed. Persistence under a payment that spends no name of the issue: the section at $(s',z)$ is empty for constant $z$, otherwise the intersection of two sections each of the three kinds. Correct. It needs the issue to be born at a payment of a state with full erasures, which the definition of "intact" includes.

**Fact 2.** First claim: proved by replacing one issue's word at a time, using Fact 1 at the section of that issue. Second claim: **proved, from the first claim and Fact 1** (if σ and σ' differ only at issue i, the first claim puts both mixed classes of issue i into one section). Correct and complete.

**Lemma 3.** The proof uses only that the two classes of each issue have different totals (so each word of another issue fixes its sign) and that the two fillings of one payment have the same parity (so they fix the same sign of the paid issue). It uses no groups. So it holds when a class is empty, with one issue, when the payers lie in different groups of one issue's descendants, and when they are the last living names of a group. It says nothing about a payment that uses a name outside $D_j$, and no later step applies it to one: the parts after a payment between companions are argued directly from the update. The tests pay an output's names with names born to the test itself; those births are in $D_j'$, since the lemma adds every issued word to the paid issue's set, so they are descendants in its sense. Correct.

**Lemma 4.** I checked each of the four payments: the case split is complete at each (π(A) = 0 or 1 at the first; π(B) = 0 or 1 at the second; π(t) = 1, or π(t) = 0 with c = 0 or 1 at the third; the fourth reads t only through its parity). The result equals my literal tables on every one of the 4,194,304 words at each sign (`replay/turn_onefamily.json`, "formula_disagreements": 0), with 837,000 and 1,729,800 missing words. The within choice is not proved in the note; it is computed (literal tables here; by composition in `entrance_check.py`), and the note says "computation" where it uses it. The copy record proves the within row at one exterior (`operation.md`).

**Theorem 5.** Orders: see F2. Clause (i): the final table is nonempty when some Σ(x) is, and a missing word pulls back through every payment; correct. Clause (ii): Lemma 3 at every payment with Lemma 4 for each factor; correct. Clause (iii), both directions: every output list of a missing word at x lies below its σ, because at sign 0 the output is even; and every list d below some σ ∈ Σ(x) is supported by one word, built from one word of each one-issue class with the required output parity, all of which are nonempty. Correct. Clause (iv): κ + d = σ in every word; correct. Clause (v): with every companion group mixed, d = σ + κ, which needs σ ≥ κ; correct with the hypothesis, false without it (above). Extreme cases: an issue never odd in Σ(x) has its output even at x; one always odd has its output free; Σ(x) with one member is covered; an exterior that supports nothing gives an empty table at x and vacuous clauses; issues of a size other than six are excluded by the statement ("intact issues of six"), though not by the lead (F1).

**Corollaries 6 and 7.** Corollary 6 is proved: the outputs are intact issues after the copy, the state keeps full erasures, and clause (v) gives Σ'(x, w), empty when a group of w is not mixed. The count 46 = 1 + 5·9 is proved by the per-issue triples and agrees with my exhaustive count. Corollary 7's induction is right, since going below distributes over unions. "The withdrawn sentence is empty as written": see F7.

**"The verdicts of the readings follow."** The selection by a completed reading is used correctly for the second and the third reading on one copy: the refereed statement applies to any state with full erasures and an intact six, and after U's reading the projection onto the other names is exactly the settings at which U's output admitted an odd word; after Q's reading, the same again. The verdicts follow. Wording: F12.

**The parts after one payment between companions.** The argument proves the restriction on the lists (U and P: σ ∈ {0101, 0110, 1001, 1010}; U and Q: σ ∈ {0000, 0011, 1001, 1010}) and that the two outputs concerned are even in every missing word, hence separate sixes. It does not prove the other parts; the note calls the whole paragraph a proof (F3).

**The proof of prediction 8 is complete** for its stated class, with F1 and F2.

## Breaking the theorem at the smallest sizes

I built supplied starts, not states reached from the seed: k intact sixes, with or without an exterior of two names, whose missing words are exactly the words with every six mixed and sign list in Σ(x). Such a table has full one-letter erasures exactly when no two members of one Σ(x) differ at exactly one issue and adjacent exterior settings share no list; all 742 valid assignments for k = 2 with an exterior, all 6 sets for k = 2 and all 34 for k = 3 pass the literal check, and invalid ones fail (`replay/turn_starts.json`). For each start I computed the exact table after the copies by the requirement moved backwards over every class tuple of the whole state, with no composition assumed (all issues in one block, the base table the supplied one), and compared it with the composition of the literal one-issue tables (`replay/turn_theorem.py`).

- k = 2, every Σ, every combination of across, within and no copy on the two sixes: 48 cases.
- k = 2 with an exterior, across on both, every valid assignment: 742 cases.
- k = 3, every Σ, the first six copied across, the second across or within, the third untouched: 68 cases.
- k = 3, all three copied across, one Σ of each kind up to exchanges of issues: 6 cases (262,144 class tuples each).

No disagreement in 864 cases. The final table is nonempty in every case, so every payment is legal. In every case with all sixes copied, the outputs allow exactly the lists below Σ(x) at every exterior (with the output free at either sign under the within choice) and the totals are exactly Σ(x). The class lemma held on random representatives (0 violations). This tests the composition on the starts it can have, not every reached state.

## The simplest explanation

**By counting.** The author adopted the ordinary rule with links given the actual roster and parts, and considered counts alone. That gives the alternative its best chance short of handing it the answer: given the actual parts just before P's last trial, any complete-part rule refuses the trial, but only because those parts already hold the law's answer. My run of the first test's independent reading of the rule (`replay/turn_ordinary.json`, `replay/turn_extra.json`, item f) agrees with the author's: from the parts after the transfer it refuses the first reader's third payment, (511, 585) for U's output, which the law pays at 1/19000, and so for every reading; from the law's parts after U's reading it refuses each reader's third payment ((535, 609), (559, 609), (583, 609)), which the law pays; without splitting it pays everything, P's trial included; from the parts at the cut it pays all sixteen transfer payments at prices that differ from payment 3. So the rule does not reproduce the refusal. No sentence of the author's says more than that this rule fails ("a failure of this rule only").

**By the companions.** "The outputs allow" quantifies over all missing words of the whole table, that is over every setting of the 64 companions and of the rest. The ten lists are a projection: at one setting of the companions (every group mixed) the outputs show at most six lists, all of one total parity, and the six collected lists live in the totals over each issue's 22 descendants, companions included. So the restriction on the outputs is a fact about the outputs together with the companions; the companions' totals alone show the same ten lists. The refusal survives one companion spent first inside one issue: I paid (490, 496) and (501, 502) inside U's companions, (514, 520) inside P's, (538, 549) inside Q's; in every case U's reader pays and P's last trial is refused (both engines; the author's four cases agree). A payment of a companion of U with one of P or of Q makes U's own reader refused at its fourth payment, since U's output can no longer be odd; one of P with Q does the same to U; one of Q with R leaves U then P refused and makes U then Q refused (`replay/turn_companions.json`).

**By a path that avoids the outputs.** One payment between a companion of U and a companion of another issue never pays a name of any output and shows which issue is never odd with U: with P, the outputs of U and P become even sixes of their own and Q, R stay one part of 44; with Q or R, P's 22 descendants split off as 16 and 6 with sign 0 (above). So the outputs are not the only names that hold the restriction, as the author says.

## Wording

**(a) Transfer of a choice.** No sentence of `turnover.md` or `draw.md` claims one; both state that none is claimed.

**(b) Supplied choices.** Each is recorded as a scaffold by the author. Which other choice was run: the copy's third payment, the within choice in each copy one at a time (it changes the outputs' restriction, F4); the order U, P, Q, R, the orders U, Q, R, P (last-birth control) and, through the second history, U, Q, P, R (the table is the same by commutation; the prices agree by computation); the fourth birth as output, the third new issue C as the read six (it admits an odd word at either sign); the test, no other reader run; R as control, Q plays the same part in U then Q; the first history, the second run as a check of the code; the companion names, every kind of pairing. The lead rests on the third payment without saying so (F4).

**(c) "Still present", "preserved".** The lead names the outputs and the totals separately and does not overstate the registered reading, except that it does not say the outputs alone lose the even total (F4). "The old bit as the total over the new descendants: preserved" names its names.

**(d) Known mathematics.** The lower set is named once and marked as the literature's; the line on what this record adds is missing (F8).

**(e) The items concerning both histories.** Each is marked as holding by the renaming. The author's statement that the transfer's prices agree by computation and not by the renaming is right; the one inconsistency is F10. Nothing else is claimed by the renaming that is only a computation: the readings, parts and companion payments after the transfer are carried by the renaming of one table, which the commutation proves and the node identity checks.

**(f) Marks.** Every "held", "failed", "proved" and "not run" I checked matches its sentence. The two deviations (permissions compared between readings on one history; the last-birth control with copies in the order U, Q, R, P) are recorded with their reasons, and each frozen item is still answered. The unregistered checks (the U, R companion payment, the reading U, P, R, the companion doubles and readers on C, the five-payment counterexample) are listed as checks only, and no summary sentence rests on one as if registered.

## The free draw

Every chance, verdict and price of `draw.md` agrees with mine (`replay/turn_readings.json`, `ix_first` and `ix_second_at_collected_cut`): after the transfer and U's reading, 4,776 legal pairs with chances summing to 1, P's output designated with 1/68 and Q's or R's with 5/2924, the prescription refused for P at (536, 615) and paying for Q and R at 1/1,186,261,876,800 named after the draw; at the collected cut, 3,620 legal pairs, each designation 15/3772, the prescription refused exactly for P and paying for Q and R at 1/35,731,776,960 after U's reading at 1/931,650,126,825,600. The whole-record prices from the cut and from the seed agree exactly (preparation 4.0003 × 10⁻²⁶⁴, transfer 7.0993 × 10⁻⁶⁴ named). I also computed the draw just after the transfer, before any reading: each output is designated with 5/5684 (7,172 legal pairs).

- **"Blind at the cut, not blind after U's output is read odd."** The second is a joint fact: the law's parts after the supplied reading of U (P's output a separate six, Q's and R's in a part of 44), the frozen weighting (a name with few legal partners is drawn into its own pairs more often), and the reading itself (with no reading the draw is blind; reading P's output instead sets U's apart). A weighting uniform over legal pairs would make it blind again. `draw.md` names the reading but not the weighting's part (F5).
- **The describer without the matching.** Consistent with the first test, except for the unscoped "every record without rank names" (F6).
- **The kind.** "A route prepared by hand with one freely drawn payment in it" is right, and its price is given exactly.
- **The family prices.** The cited fact stands for this use (F13).

## Hypotheses carried from the baseline

`turnover.md` states the three fixes of the first test's check (the baseline's class of growth; the hypothesis of the rule for the issue set apart; "exactly four kinds" conditional) and says none is used as a premise. That is so: the proof uses only the law and the collected lists, which are computed, and the claim that the table holds an unordered pair is a computation. The author says nothing about four issues going beyond the baseline, so there is nothing further to carry. `entrance.md` states the same three fixes.

## What I checked and how

- **The law and the engines.** Literal tables on the seed and after two payments (126, 1,920, 27,900 words; legality by the definition equals the two-words criterion on every pair). `four_law.py` against literal tables on 104 states of 24 random legal schedules (q = 6 and 4, up to 20 names, seed 20261216): missing words, every pair's legality, degrees, eligible counts and parts all equal. My backward evaluator against literal tables on 22,020,096 words, and the system of rules from the seed on 1,920 sampled words, with no disagreement (`replay/turn_check_small.json`). The composite engine against the literal one-issue tables at all five stages of both copies and both signs (counts and degrees, `replay/turn_onefamily.json`). The joined-lineage evaluation against the brute-force evaluation on ten tables; the class lemma on random representatives of every class tuple of six blocks, 0 violations (`replay/turn_lemma.json`).
- **Exhaustive:** the one-issue tables on every word; the actual state's table on each issue's 22 descendants at eight exteriors (4,194,304 words each), by the requirement moved back to the cut; every class tuple of every block in every state; every legal pair of the whole population in the free draws; the sign lists by two engines.
- **Sampled:** 800 whole words of 392 names (100 per supporting exterior: 40 missing, 40 one letter away, 20 random, seed 20261216) and one supporting word for each of the ten output lists after the transfer (96 payments from the seed) and after the second replacement (112), checked from the original eight by the system of rules; 68 words at the cut likewise.
- **The authors' scripts:** `turnover.py` and `draw.py` copied to `/tmp/turn-check/rerun/` with the first test's modules copied and the other studies' folders linked, run by their stated commands: every field equal to the saved files except `compute` timings, peak memory and the two "seconds" fields of the last-birth control. `entrance_check.py` copied and run from `/tmp/turn-check/rerun/ec/`: identical byte for byte. Case counts match the serialized keys: 16 transfer rows, 9 readings, 27 companion cases (9 for each pairing), 8 exteriors, 4 within controls, 16 second-replacement rows, 13 ordinary-rule entries, 12 entries on the companions, 269 and 304 last-birth classes.

## What I did not check

- Arrival at these states by any route other than the exact schedules (not run; the prices are lower bounds).
- The second history beyond lists, totals, parts, transfer prices, seven readings and the last-birth chance: its companion payments, prediction 6 and the draw were not run, and the node identities were not recomputed.
- The theorem on states reached from the seed other than this one (its tests used supplied starts), on more than three issues, or with issues of other sizes.
- The origin and family products of the second replacement and of prediction 6's readings; the author's "5 distinct remaining tables by weight vector" (argued, not computed).
- The canonical knot check of anything here; the advisor's open question (a schedule inside one issue that makes an output hold the sign exactly).
- Runs over ten minutes (the theorem tests took 14 and 19 minutes) were not registered in the long-running register, which this check may not edit.

## Assumptions and scaffolds

- **Default: the schedules** are those of the brief and `test.md`: each issue's four copy payments consecutive, issues in the order U, P, Q, R; the reader $(x_1,x_2)$, $(x_3,x_4)$, $(x_5,a_1)$, trial $(x_6,b_1)$; the second replacement in the same order.
- **Default: the free draw's second reading** is computed both at the collected cut before the transfer (as `draw.md`) and after the transfer before any reading; the drawn pair is the reader's first double and the other names follow in increasing order (by symmetry within a birth any drawn pair gives the same prices).
- **Default: the classes of the free draw** partition every legal pair: inside one output; one name in each of two outputs; inside one issue's other descendants; across two issues' descendants, not both outputs; the rest of the population.
- **Scaffold: the companion names** (first names of A, B and C, four pairings for each pair of issues) and the companion payments made before the readings (eight, chosen here).
- **Scaffold: supplied starts** in the theorem tests, not reached from the seed.
- **Scaffold: the ordinary rule** as read by the first test's check, handed the law's parts at the cut, after the transfer and after U's reading.
- **Proved and checked as code: the class lemma** (`review/internal.md`); every block table was also computed at random representatives.
- **Proved here: the composition through the collected lists.** The extension variables of different issues are independent, so the requirement moved back to the cut splits by issue; this is the content of Lemma 3, used as the design of my composite engine and checked against `four_law.py`, which assumes nothing of it.

## Deviations from the frozen files

None in the frozen files. Prediction 7 was checked on the second history with one engine only, which the brief allows as a check of the code.

## Advisor

Not consulted. Every point needed here was settled by computation or proof. After the blind replay I read `entrance_advice.md` and checked each of its claims used above: every value holds except the U, P companion parts (C1); its §1 sentence on one setting needs mixed companion groups (C2); its §5 caveat on prices was right (C3); its "empty as written" holds only in the frame of a separate part (C4).

## Rerunning

From the repository root, each under the memory cap. `turn_cut.py` first; `turn_compare.py` last. All but four take under five minutes; `turn_readings.py` about eight, `turn_companions.py` about eighteen, `turn_theorem.py a` about fourteen and `turn_theorem.py b 0 1 2 3 4 5` about twenty-four.

```sh
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_check_small.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_cut.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_onefamily.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_transfer.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_readings.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_variants.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_companions.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_ordinary.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_lemma.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_starts.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_theorem.py a
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_theorem.py b 0 1 2 3 4 5
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_extra.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_extra2.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/turn_compare.py
```
