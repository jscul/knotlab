# Four pairs of eight names: the first prediction and the challenges before the freeze

**Setting.** Eight names \(1,\dots,8\) in four fixed pairs \(\{1,2\},\{3,4\},\{5,6\},\{7,8\}\). A pair is *odd* in a word when its two letters differ. Every payment issues six fresh names: the first issue is \(9..14\), the second \(15..20\), and so on. Prices are exact under the frozen weighting: a uniformly drawn eligible first name, then a uniformly drawn legal partner. The four tables of missing words:

**Checked independently** ([note](review/foundation.md)): holds with fixes, none a block, folded in below, from both passes of the check. Every count and price here was reproduced by separate code.
* **First pass.** Two wording fixes apply here, both marked where they apply: F4, the control's chance, and F6, the canonical knot test.
* **Second pass.** It superseded F4 by a sharper bound: with probability at least \(1/840\) the control's count never stops, already after three of its four pair payments. It also refined how "sign one" is read (F9).

| Table | Missing words | Size | In the class of [minimum](minimum.md)? |
| --- | --- | --- | --- |
| T0 | two or four odd pairs | 112 | yes; \(L_0\) is the 16 words with every pair even, and \(L_0=K\) |
| T1 | exactly two odd pairs | 96 | yes; \(L_1\) adds the 16 words with every pair odd, so \(\dim L_1=5\) and \(L_1\ne K=L_0\) |
| T2 | weight two or six, or every pair odd | 72 | no: its allowed even words number 56, not a power of two |
| T3 | every nonconstant even word | 126 | yes; \(L=\{0,\mathbf1\}=K\) |

All four are closed under complementing every letter, have full one-letter erasure, and pass the canonical knot test (`pairs.json`, `seeds`), as does every nonempty table of even missing words; the test does not tell these four tables apart (F6).

**Results.** All four frozen predictions held:

1. **The first prediction.** T0 and T1 agree on least words and offers but differ, and the decoder rebuilds T0 but not T1. The second-draw chance is \(5/22\) on T0 against \(365/1078\) on T1.
2. **The paid separation.** The cross \((5,7)\) followed by \((1,6)\) costs \(1/1848=1/(28\cdot66)\) on T0 and is refused on T1.
3. **The erasure.** Paying the pair \((1,2)\) and reading its issue with the four-payment odd test makes the two tables equal after the fifth payment. The price is \(1/11629094400\) on both.
4. **The control.** The four pair doubles cost \(1/201600\) on T2 and leave four separate mixed even sixes, with the count fixed at four on every continuation. The count already fails with probability at least \(1/840\), after any three of the four pair payments (§4).

## 1. The first prediction: equal least words and offers, different tables

* **Least words.** Both T0 and T1 have least weight two and the same 24 least words: every two-name word across two different pairs.
* **Offers.** All 28 pairs are offered on both. Each name has 7 partners, so each first payment costs \((1/8)(2/7)=1/28\).
* **The difference.** \(\mathrm T1\subset\mathrm T0\). The 16 words of the difference are exactly those with every pair odd, each of weight four.
* **The decoder at the start** (\(h=2\)) returns T0 on both inputs. It rebuilds T0 and fails on T1, as Proposition B1 of [minimum](minimum.md) requires: T1's \(K\) is \(L_0\).

**After one payment** (`pairs.json`, `cut_one`):

* **A payment inside a pair, \((1,2)\).** The least words and offers still agree at four, six and eight fresh names:

  | Fresh names | Least words | Offers | T0 missing | T1 missing |
  | --- | --- | --- | --- | --- |
  | 4 | 84 | 45 | 384 | 336 |
  | 6 | 162 | 66 | 1728 | 1488 |
  | 8 | 264 | 91 | 7104 | 6096 |

  The tables still differ. The decoder on T1 returns T0's table and fails (Theorem B3, \(L^*=L_1\)).
* **A payment between pairs, \((1,3)\).** The least words and offers part:

  | Fresh names | T0 least words | T1 least words | T0 offers | T1 offers | T0 missing | T1 missing |
  | --- | --- | --- | --- | --- | --- | --- |
  | 4 | 72 | 56 | 45 | 21 | 336 | 224 |
  | 6 | 132 | 108 | 66 | 34 | 1488 | 992 |
  | 8 | 208 | 176 | 91 | 51 | 6096 | 4064 |

  Here T1's table is the one reached from the class seed "odd sum on \(\{1,2,3,4\}\)", and the decoder rebuilds it.

**The discriminator.** Observe only whether both payers of the second draw belong to the issue of the first draw, with six fresh names. Sum over every first draw, within pairs and between pairs, and over every second draw.

* **No stops.** Every first payment leaves a legal payment.
* **Every pair inside the first issue is legal** after every first payment on both tables.
* **T0.** After any first payment there are 12 eligible names, all 66 pairs are offered, and each name has 11 partners. The chance is \(15\cdot(1/12)(2/11)=5/22\).
* **T1, first payment inside a pair** (4 of the 28 first draws). The same as T0: chance \(5/22\).
* **T1, first payment between pairs** (24 of the 28). There are 12 eligible names but only 34 offers: the 15 inside the issue, 12 between the issue and the two survivors of the paid pairs, the pair of those survivors, and the 6 pairs among the four untouched names. Each issue name has 7 partners. The chance is \(15\cdot(1/12)(2/7)=5/14\).
* **Totals.** \(P_{\rm T0}=5/22=245/1078\) and \(P_{\rm T1}=\tfrac4{28}\cdot\tfrac5{22}+\tfrac{24}{28}\cdot\tfrac5{14}=365/1078\).

So this one binary observation, with no older marks, has different chances under the two laws, a difference of \(120/1078\).

*Why.* After paying \(1\) with \(3\), the T1 table requires both of these: an odd sum on the four untouched names, and the parity of the issue equal to the sum on the two survivors \(2,4\). The issue can change its parity only together with one of \(2,4\). The T0 table allows more (Theorem B3 of [minimum](minimum.md), absorption).

## 2. The paid separation: \((5,7)\), then \((1,6)\)

| Step | Pair | T0: eligible, offers, partners, price | T1: eligible, offers, partners, price |
| --- | --- | --- | --- |
| 1 | \((5,7)\) | 8, 28, \(7,7\), \(1/28\) | 8, 28, \(7,7\), \(1/28\) |
| 2 | \((1,6)\) | 12, 66, \(11,11\), \(1/66\) | 12, 34, \(3,7\), **refused** |

Total: T0 \(1/1848=1/(28\cdot66)\); T1 \(0\). The frozen prediction held exactly.

*Proof of the refusal.* After the cross \((5,7)\), a word \((s,y)\) is missing on T1 exactly when \(y\) is mixed and both fillings of \((x_5,x_7)\) of parity \(1+|y|\) leave exactly two odd pairs. Count \(b\), the number of odd pairs among the first two, and \(u=x_6+x_8\).

* **Odd \(y\):** the fillings \(00\) and \(11\) give \(b+u=2\) and \(b+(2-u)=2\). So \(u=1\) and \(b=1\).
* **Even \(y\):** the fillings \(10\) and \(01\) give \(b+(1-x_6)+x_8=2\) and \(b+x_6+(1-x_8)=2\). So \(x_6=x_8\) and \(b=1\).

Every missing word therefore has exactly one odd pair among the first two (`after_cross_odd_count_of_first_two_pairs` is \([1]\) for T1 and \([1,2]\) for T0). Paying \(1\) with \(6\) needs two missing words differing exactly on \(\{1,6\}\). Changing name \(1\) changes \(b\) by one, so no such pair exists.

## 3. The erasure: the whole pair \((1,2)\), then the four-payment odd test on its issue

The record is \((1,2)\), \((9,10)\), \((11,12)\), \((13,15)\), \((14,21)\). It pays the pair, then doubles the issue \(9..14\) twice, then spends its fifth name with the first of the first new issue and its sixth with the first of the second.

| After step | Pair | Price on both tables | Eligible, offers before | T0 missing | T1 missing | Least weight (count), both |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | \((1,2)\) | \(1/28\) | 8, 28 | 1728 | 1488 | 3 (162) |
| 2 | \((9,10)\) | \(1/66\) | 12, 66 | 25728 | 22272 | 4 (1044) |
| 3 | \((11,12)\) | \(1/120\) | 16, 120 | 364992 | 319872 | 5 (6534) |
| 4 | \((13,15)\) | \(1/190\) | 20, 190 | 4553280 | 4106880 | 6 (32130) |
| 5 | \((14,21)\) | \(1/276\) | 24, 276 | 41515200 | **41515200, equal tables** | 7 (97200) |

* **Before every step** the menus of the two tables are identical, with every pair legal. The price is \(1/11629094400\) on both.
* **Inclusion and least words.** T1's table lies inside T0's at every step, and the least words agree at every step.
* **Equality.** The two tables become equal only at step 5.
* **Pieces.** The pair \(\{1,2\}\) keeps only sign \(0\): it is locked. The six untouched names keep both signs, so the count is \(6\).

*Why it erases.* Reverse the five payments from single names.

1. **The last two issues.** They merge into \(\{14,21\}\) and \(\{13,15\}\).
2. **The third and second issues.** These then merge into \(\{11,12,14\}\) and \(\{9,10,13\}\). Both lie wholly inside the first issue, and both have odd size.
3. **The first issue.** At its merge there are exactly two inside cells, both odd and both with labels \(\{0,1\}\). By Lemma 3 of [minimum](minimum.md) (case \(o=2\)), the label of \(\{1,2\}\) can only be \(0\).
4. **The tables agree.** On words with pair \(\{1,2\}\) even, "two or four odd pairs" and "exactly two odd pairs" are the same condition on the other three pairs.

In the terms of Theorem B3, the locked cell gives \(L_1\cap Y=L_0=K\). The decoder therefore rebuilds T1's table at this cut as well. That rests on the theorem; at 28 names and \(h=7\) the decoder was not run by enumeration. With four fresh names the same lock needs only three payments, \((1,2),(9,10),(11,13)\). There the two tables (2016 words) coincide, and the decoder, run by enumeration, rebuilds them ([minimum](minimum.md)).

## 4. The control for arbitrary supplied starts: T2 against T3

**At the start.**

* T2 and T3 have the same 28 least words (every two-name word) and all 28 offers.
* They differ on 54 words, with \(\mathrm T2\subset\mathrm T3\).
* T2 lies outside the class. The decoder at the start returns T3 on both and fails on T2.
* On the pair cells, the only viable tuple of T2 is \(1111\), every pair opposite. T3 admits all seven even nonzero tuples.

**The four doubles** \((1,2),(3,4),(5,6),(7,8)\):

| Step | Pair | T2: eligible, offers, partners, price | T3: eligible, offers, partners, price |
| --- | --- | --- | --- |
| 1 | \((1,2)\) | 8, 28, \(7,7\), \(1/28\) | 8, 28, \(7,7\), \(1/28\) |
| 2 | \((3,4)\) | 12, 30, \(5,5\), \(1/30\) | 12, 66, \(11,11\), \(1/66\) |
| 3 | \((5,6)\) | 16, 36, \(3,3\), \(1/24\) | 16, 120, \(15,15\), \(1/120\) |
| 4 | \((7,8)\) | 20, 46, \(1,1\), \(1/10\) | 20, 190, \(19,19\), \(1/190\) |

* **Prices.** T2: \(1/(28\cdot30\cdot24\cdot10)=1/201600\), as predicted. The same record on T3 costs \(1/42134400\).
* **Any order.** Each of the 24 orders of the four doubles has the same price on T2, so arrival by any of them has total chance \(1/8400\).
* **Least weights.** After 0 to 4 doubles they are \(2,3,4,7,8\) on T2 and \(2,3,4,5,6\) on T3. T2 leaves the formula \(2+r\) after the third double.

**After the four doubles** (checked: `T2_is_four_separate_mixed_even_sixes`):

* **T2's table.** It is exactly the product of four mixed even sixes: on each issue, the words with two or four ones.
* **T2's offers.** All 60 of them lie inside one six.
* **T3's table.** It is the union, over its seven viable tuples, of the matching products: mixed even on an issue for a pair labelled \(1\), odd on an issue for a pair labelled \(0\). It has 276 offers, 216 of them across sixes.
* **The difference.** T3 contains the product with pairs one and two opposite and pairs three and four equal. T2 misses that product entirely.

**The count stays at four on every continuation** (proof):

1. **No cross payment is ever legal.** T2's table stays a product of the four pieces' good sets, each of sign \(1\). Two missing words differing in one name of each of two pieces would put a word of sign \(1\) and a word of sign \(0\) in the same piece's good set of sign \(1\).
2. **No piece ever loses a sign.** Each piece is at sign one in every missing word, since \(1111\) is the only viable tuple, and every legal continuation has a nonempty table. So each piece keeps sign \(1\) (F9: sign one in every missing word, not merely in some). By Lemma 3 of [minimum](minimum.md), a cell whose labels include \(1\) has both labels, so each piece also keeps a witness of sign \(0\) forever. This is exactly what the frozen challenge asks to check. Right after the doubles, both signs are confirmed directly on all four pieces (`pieces`).
3. **The count never stops.** The pieces never merge and stay flexible, so the count is exactly \(4>h=2\) forever.
4. **The rival is never refuted.** A payment preserves inclusion, so every record of the T2 draw is legal on T3, and T3 is never refuted by a refusal.
5. **The tables differ forever.** On every continuation the rival's table contains the nonempty product of sign \(1\) on pieces one and two with sign \(0\) on pieces three and four, which the actual table misses.

So once the four doubles have occurred, the count never reaches \(d=h\) and the tables never agree, on every continuation.

**The chance of failure is at least \(1/840\)** (F4, superseded by the second pass). Take any three of the four pair payments, in any order, as the first three draws. Each of these 24 orders costs \(1/20160\), and each leaves least weight \(7=2+3+2\) against \(2+r=5\) (`outside.json`, `control`). The least weight rises at least one per payment, and the count is at least two plus the excess ([minimum](minimum.md), Lemma 8 and Proposition C4). So \(d\ge4>2\) on every continuation. Directly: the two unpaid names have only each other as partner, and once paid that pair is at sign one in every missing word. So with probability at least \(24/20160=1/840\), the conclusion of the agreement count fails for this supplied start. The first pass gave \(1/8400\), which counts the four pair payments as the first four draws.

**What is not claimed.** The two laws on records are not equal. At the four-sixes cut T2 offers 60 pairs and T3 276. A T3 record can therefore contain a payment across sixes, which T2 never makes, so the records' chances differ. The control shows only this: the T2 draw never produces a record that T3 refuses, and its count never certifies agreement.

## Pilot assertions confirmed

The pilot `compare.py` (`controls`) asserted the following, and my code reproduces each without importing it:

* The four table sizes, the canonical knot test on each, and all 28 offers at the start.
* Equal least words with different tables in each comparison.
* Every pair inside the first issue legal after each first payment.
* The chances \(5/22\) and \(365/1078\).
* The prices \(1/1848\) against \(0\), \(1/11629094400\) with equal end tables, and \(1/201600\) ending at the product of four sixes inside T3's table.
* The cut-one sizes listed in §1.

The pilot's `(8, 34)` label for T1 records the partner count plus one with the offer count, not the eligible count, which is 12.

## Assumptions and scaffolds

* **Supplied starts.** The four tables are frozen supplied starts. Each is tested by being possible under the law; they are samples, not draws.
* **Supplied schedules.** The prescribed pairs are frozen supplied schedules: \((5,7),(1,6)\), the five-payment erasure and the four doubles. Each one's price under the frozen weighting is stated; these are prices of the exact consecutive schedule, not of arrival by any route. The exceptions are the any-order totals: \(1/8400\) for the four doubles, and \(1/840\) for any three of them as the first three draws.
* **Names and issue sizes.** Names are numbered by birth, and the slots of an issue in order. This is a convention with no effect on any table or price. Six fresh names per payment is frozen ("the original six output rule"). The rows at four and eight fresh names only confirm the pilot.

## Deviations

None.

## Files

* `pairs.py`, `diagrams.py`; output `pairs.json`. Command, about 3 seconds:
  ```sh
  cd /home/jscul/p-vs-np-contact-first && prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/pairs.py > research/FOUR-RECEIVERS-20261216-001/pairs.json
  ```
* The bound \(1/840\) of §4 is computed in `outside.json` (`control`), from `outside.py` ([minimum](minimum.md), Files).
* Explicit word sets check the decision diagrams on every first and second step of the discriminator, on the separation, and on the four T2 prices.
