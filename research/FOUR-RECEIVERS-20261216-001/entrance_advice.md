# The advisor's answer on the entrance note, as received

**Status.** Kept as received on 16 December 2026, before any payment of the turnover test was made. It answers a question from the coordinator on [the entrance note](entrance.md) as first written. Everything in it was worked by hand by the advisor and is unverified unless marked. What was checked afterwards, and how, is recorded in [the revision of the entrance note](entrance.md#revised-before-the-run) and in the hivemind's entry for this consultation. "Ticket A" is the first test, [the collection on four intact issues](collection.md).


Everything below is by hand and `unverified` unless marked; nothing was run. I added one consultation entry and one standing fact to the hivemind.

**Checked in the record:** the collected lists (`collect.json` 433–440, 5299–5306); all 160 preparation states `complete`; the update and price in `words.py` 54–66 and 166; `control.py` 211–221 replays your third order but stores only its lists. **Not opened:** `read.json`, `reorder.*`, `challenges.*`.

## 1. The composition

**Claim: predictions 2 and 8 cannot fail if ticket A's lists stand, and the count is ten (1 + 4 + 5).** I am sure of the argument; the weak spot is the word "allow".

A payment inside one issue's descendants leaves every other letter alone and flips that issue's total parity. So its two fillings always belong to the same collected list, and the update acts on each list separately. The table after the turnover is the union, over the six lists, of the products of the copy's one-issue tables. This holds whatever P's exterior contains, and for any S. I re-derived the copy's table from the update.

Write κ for the total parity of an issue's 16 companions and d for its output's sign. The table is: every group mixed, κ + d equal to the old sign, κ and d never both odd, old signs among the six.

The smallest ways the ten lists go wrong:

- **Too few at one exterior.** The ten appear only over all companion settings. At one setting the outputs show at most six lists, all of one total parity; with every κ even they show exactly the collected six.
- **A companion constraint does bind the outputs.** They are not a part of their own; expect one part of 88 at 392 names.
- **The guard released.** Payments inside the issues cannot do it, because the totals keep the six lists. Only a wrong ticket A list changes the count.

Prediction 8's first sentence is right, and it is the downward closure (lower set, hereditary family). Each sign passes through "zero stays zero, one may fall to zero", and doing that twice equals doing it once. Such a family is fixed by its minimal excluded sets, here UP, UQR and PQR.

| Compute | Predicted |
|---|---|
| Parity vectors of the 16 groups | 5,376 (21 pairs (κ, d) × 256) |
| The same over outputs only; companions' totals only; κ + d | ten; the same ten; the six |
| `by_weights` on the four outputs | 292 weight vectors, 5 distinct remainders |
| Second replacement | 46 settings, outputs still ten |

## 2. Is the outcome fixed?

**Yes, entirely; the run checks the code and ticket A.** Sure. I confirm fourteen and twelve for prediction 6.

Odd readers in sequence pay on a set of issues exactly when the set lies below a collected list. So at collection they already saw only these ten sets, and prediction 4 is ticket A's reading again.

What the ten lists do not hold is still in the parts. These outcomes follow from the table, not from the lists, and are the better controls:

| Test, first history | Predicted |
|---|---|
| After U's output is read odd | parts 6 (P's output), 16, 16, 22, 44; P's output crossed with R's refused, Q's with R's offered; first double of P's output 1/1020, of Q's 1/8772 |
| One cross, a companion of U with one of P | parts 6, 6, 6, 16, 22, 36 |
| The same with Q | parts 6, 6, 6, 16, 58 |
| Within choice on the copy of U, P, Q, R | 14, 14, 12, 12 lists; totals still the six |
| Outputs of U, Q, then R read | third refused |

**Run first** the 16-group parity vectors, which decide predictions 2, 5 and 8 at once. Then run the companion cross: one payment, no output and no reader, and it shows the role. It is the frozen "path that avoids these output groups", and it means the outputs are not the only carrier.

I see no test inside the frozen stop with an open outcome. The open question nearby is whether any unread schedule inside one issue makes an output hold the sign exactly; ticket A's exact carrier, the conversion, needed three odd tests.

## 3. "A difference of naming only"

**Right for every table from payment 16 on; too strong for the histories and for the draw.** Fairly sure; one print settles it.

- **Order is visible without rank names.** Payment 11 pays co-born names on one history and names of two births on the other.
- **Tables commute; prices need not.** The fourth S,T cross releases the two remnant pairs whatever V has done. With V's doubles after all four crosses (your third order), payments 15 and 16 should cost 1/928 and 1/1122, against 1/1056 and 1/1258. That is 37/29 times the registered chance over payments 11–16.
- **The registered orders tie for a local reason.** Both double V before the fourth cross. Of the 15 interleavings, ten have the registered chance, four have 37/33 times it, and one has 37/29 times it.

Check: print `r3.rows[14:16]` in `control.py`. It is worth one line: the frozen draw does not prefer either registered order, and does prefer V's doubles last.

## 4. The free draw

**Least ambiguous reading:** one global draw at the collected cut, all 328 names competing. It designates X when both names lie in X, for X among P, Q, R. Then apply one prescription written only in "U" and "the target": read U, then finish the reader on the target.

Compute on one history:

- **Each designation:** 15/3772 for P, Q and R alike.
- **The failures:** outside the part 304/328, a cross 216/3772, a double of U 15/3772, the third issue R 15/3772.
- **The prescription after each designation:** its verdict and price; refused exactly for P.
- **Without the target's rank:** 45/3772 to designate, one third of it refused, equal on both histories.

Overreadings:

- "The free draw identifies the rival." It does so only with the target's rank name, which is the matching.
- "The draw designates the excluded issue." The draw is blind to the role.
- "Before its answer is known" taken as "before it is fixed". It is fixed at V's doubles.

It is a route prepared by hand with one free draw at its end.

## 5. `entrance.md`

- **Prediction 2.** "Allow" is undefined once the outputs are not a part. "The even total is not carried" contradicts prediction 5: the totals carry it, each companion setting fixes the outputs' total parity, and its readable part (no three odd together) survives.
- **Prediction 6, last sentence.** Under the within choice the totals still hold the six lists. What is released is P's output from P's total, and U's copy matters as much as P's.
- **Prediction 7 and "certain".** This is certain for tables and verdicts. Prices follow only from complete menus (point 3).
- **Prediction 8, consequences.** The second replacement does not start from a part of intact issues, so it needs the form with an exterior. "Passes exactly when" is empty as written: no separate part has a list set closed under going below, except the all-even list alone.
- **The one-history statement.** The collected table is unchanged by exchanging U with P. It holds an unordered pair, and calling one of them U uses the mark of co-born payers. "Carried to the outputs" should not read as "moved", since the companions hold the same restriction.
