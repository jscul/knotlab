# Referee report R1 on JOINT-FUTURES-20261215-001

Independent referee, 2026-12-16. Every number below comes from my own code in `referee-R1/`, written from the definitions in the records; no module of the authors was imported. Probabilities are exact fractions.

## Verdict

**Upheld with fixes.** All three fixes are labelled **Not a block**. Claims 1 and 2, the ones `FOUR-RECEIVERS-20261216-001` stands on, hold in every exhaustive check I ran, and the proof in `products.md` is correct step by step. Claims 3 and 6 reproduce exactly. Claims 4 and 5 reproduce exactly as far as I checked them. That covers the 96 changes, the 120 pairs, "none sooner" in the registered class, and every price in the `choice.md` table and in `receipts.json`. I found no false statement. The fixes concern one ambiguous sentence in the final report, one "so" in the proof that rests on an unused hypothesis, and the fact that the length bound is far from attained at small size.

The law as the brief states it agrees with the records (`principle.md`, `products.md`, the seed in `controls.md`). I found no difference.

## Fixes

**F1. Not a block (claim 2, its summary).**
- **File:** `decision.md`, "Final report as sent".
- **Sentence:** "With N names in the original law, a difference under one matching can be exposed within **5N−4** payments."
- **Problem:** "A difference" reads as any difference between two starts. The six-name isolation control in `controls.md` has two different starts that no sequence separates, and `decision.md` itself says so. The theorem bounds differences in the sets of executable named sequences. It does not bound differences between the relations. The figure 5N−4 is also an upper bound that is not attained at small size (see F3).
- **Proposed wording:** "With N names in the original law, two starts whose sets of executable named sequences differ under one matching are told apart by some sequence of at most **5N−4** payments. This is an upper bound: on four names no pair needs more than ten."

**F2. Not a block (claim 1, the "at least three names" hypothesis).**
- **File:** `products.md`, "One payment".
- **Sentence:** "The starting arity of at least three persists, so an attempted payment succeeds exactly when H′≠∅."
- **Problem:** The arity does no work here. Every successor of every admissible table has full one-letter erasures and an allowed word, at any arity. I checked this on all 2,544,740 table and pair cases on five names (and on three and four) for q = 2, 4 and 6. So K1–K3 reduce to H′ ≠ ∅ with no use of "three". No other step of the proof uses the number of names either. On two names the conclusion also holds: the answers and the executable sequences give the same classes and inclusions, to length 5 at q = 4 (`extras.json`). Nothing is wrong, but the hypothesis "Start with at least three binary names" (`decision.md` Foundations, `principle.md`) is stated as if the proof needed it.
- **Proposed wording:** "The successor always has full one-letter erasures and an allowed word, so an attempted payment succeeds exactly when H′≠∅." Optionally add after the Standard statement: "The argument does not use the number of names; three is the size of the program's smallest knot, not a hypothesis of the proof."

**F3. Not a block (claim 2, the length bound).**
- **File:** `products.md`, "A bounded distinguishing sequence".
- **Sentence:** "This bounds the length of one witness."
- **Problem:** The bound is correct, and the text claims no more. Readers may still take it for the worst case, and it is not.
  - On four names at q = 4, exhaustive search shows the hardest ordered pairs need exactly **6** payments. The bound is 10. Of the 400,373 ordered pairs with answers not included, 400,336 have a witness of at most 4 payments. The remaining 37 have none of at most 5 (exhaustive) and one of exactly 6. The entire even and odd classes are among these 37.
  - The stated table never needs more than 8 at q = 4 or 12 at q = 6, if one picks the cheapest differing question. A difference on the whole required-even four always comes with one on a split into two required-even pairs.
  - A required-even pair can be done in q−1 payments: spend it, then ask one fresh singleton together with a free group of the other q−1 fresh names. That makes two pieces of odd size, the second row of the table. I checked this variant on every table and question at three and four names, and on 3,000 sampled five-name tables. With it the need drops to 6 at q = 4 and 10 at q = 6 on four names.
- **Proposed addition after the sentence:** "It is not attained on four names: there, at q = 4, every difference has a witness of at most six payments and six are needed for 37 ordered pairs, including the entire even and odd classes."

## Claim 1: the two-filling identity, legality, offered pairs

**Exhaustive.** I checked every nonempty table with full one-letter erasures: 34 on three names, 742 on four and 254,474 on five. Each was checked with every payer pair, for q = 2, 4 and 6 (`check_claim1.py`, `claim1.json`).
- The definitional successor equals identity (1) in all cases. "Definitional" means joining with the incoming table (odd total or both constant words on 2+q names), then forgetting the payers.
- Every successor has full one-letter erasures and an allowed word.
- At q = 4 and 6, the payment passes K1–K3 exactly when two missing words differ on exactly that pair.
- At q = 2, identity (1) holds but legality is not the two-word criterion, as `products.md` says.
- At q = 3, legality equals the two-word criterion on all cases up to five names.

**Proof reading.** The identity uses three things:
- the incoming table;
- q even, so the all-one fresh word, like the all-zero one, admits three payer fillings;
- old full erasures.

Persistence of full erasures uses only identity (1) and old full erasures. The two-word criterion needs mixed fresh words of both parities (q ≥ 3). Neither step uses the number of names (F2).

## Claim 2: the two-way theorem

### Exhaustive checks

**The one-payment step (`check_onestep.py`, `onestep.json`, `q8_checks.json`).** For every admissible table, every payer pair and every registered successor question Q′, I compared two things. One is the literal answer of Q′ after the payment. The other is the literal answer, before the payment, of the question pulled back by the rule of `products.md`, re-implemented from the text in `theory.py`; an always-false pullback must give a false Q′.

| Names | q | Successor questions | Comparisons | Agree |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 4 | 122 | 12,444 | all |
| 3 | 6 | 2,886 | 294,372 | all |
| 3 | 8 | 95,358 | 9,726,516 | all |
| 4 | 4 | 579 | 2,577,708 | all |
| 4 | 6 | 16,139 | 71,850,828 | all |
| 5 | 4 | 2,886 | 734,411,964 | all |

At five names I fixed the pair (1, 2) and used all 254,474 tables, which covers every table and pair up to renaming. With one pair at four names I reproduce the authors' 429,618 comparisons and 418 nonempty successors exactly.

**The converse (`check_impl.py`, `impl_*.json`).** For every question I built the prescribed sequence from the `products.md` table, as re-implemented in `theory.py`. I ran it literally, on decision diagrams over the definitional payment, on every admissible table, and compared "the whole sequence can be carried out" with the brute-force answer.

| Names | q | Runs (tables × nonempty questions) | Agree | Longest sequence | Bound |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 4, 6, 8, 10 | 238 each | all | 4, 6, 8, 10 | 7, 11, 15, 19 |
| 4 | 4, 6, 8, 10 | 22,260 each | all | 10, 16, 22, 28 | 10, 16, 22, 28 |
| 5 | 4, 6 | 30,791,354 each | all | 10, 16 | 13, 21 |

- At four names and q = 4, both processing orders of the groups were run: last in, first out, and first in, first out.
- Every sequence has the stated length, and pulling the empty question back along it returns the question.
- The 33,498 structural requests equal 2 × (31 + 579 + 16,139). These are the question counts on four, six and eight names, which I reproduce.

**Literal executable sequences (`check_lang.py`, `lang_*.json`, `check_lang5.py`).** For every admissible table I enumerated every valid named sequence up to the stated length and executed it payment by payment. I then compared these sets over all ordered pairs of tables under the identity matching.

| Names | q | Length ≤ | Sequences per table | Answer classes | Equal answers, unequal sets | Answers included, sets not |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 4 | 5 | 1,270,744 | 12 | 0 | 0 |
| 3 | 6 | 4 | 367,357 | 12 | 0 | 0 |
| 3 | 8 | 3 | 11,452 | 12 | 0 | 0 |
| 4 | 4 | 4 | 116,017 | 211 | 0 | 0 |
| 4 | 6 | 3 | 11,263 | 211 | 0 | 0 |
| 5 | 4 | 2 | 221 | 62,589 | 0 | not run |

**Coverage.** The check that equal answers give equal sequences was exhaustive to length 5 (three names, q = 4), 4 (four names, q = 4) and 2 (five names, q = 4). Pairwise inclusion at five names was **not run** (6.5 × 10¹⁰ ordered pairs). Converse differences were exhaustive at every length, through the prescribed sequences.

**Different answers, no witness inside the bound.** None exists at three, four or five names.
- Every ordered pair with answers not included has a witness within the bound: one of the prescribed sequences, run literally.
- Three names: the longest needed witness is 3 at q = 4 (exact) and at most 5 at q = 6.
- Four names, q = 4: the longest needed witness is exactly 6 against a bound of 10.

**A capped follow-up (`check_deep.py`).** This followed whole classes of equal answers further. It found no menu disagreement in 200,000 followed prefixes (three names, length 6) or in 20,000 (four names, length 4). Both runs hit their cap, so this is a censored reading and adds nothing beyond the table above.

### The proof, step by step

| Step | Hypotheses used |
| --- | --- |
| (1) and its legality reading | incoming table; q even; old full erasures; q ≥ 3 for the two-word criterion |
| Mixing condition (2) | counting only. Mixed groups have a nonempty old part; required-even groups have even size, so they contain both constants |
| Union of required old words is one product, sign (3) | identity (1); every D_j nonempty; one exterior and one sign choice throughout |
| Forced even sign on an even-sized merged group | q even (Σ\|D_j\| even); required-even groups have even size |
| Implementation table | q even (size-q and size-(q−2) pieces are even); q ≥ 4 (the size-(q−2) free group has two or more names); q ≥ 3 suffices for the free rows |
| Two-way statement | one fixed matching, extended slot by slot to each issue; nonempty starting missing set (for the empty question) |

Neither full erasures beyond (1) nor the number of names is used.

**The middle cases.**
- **Pieces table.** Two pieces, one of odd and one of even size: 00 and the unit vector at the odd piece are excluded, and both parities remain. Two even pieces: only 00 is excluded. With three or more pieces each parity keeps at least two vectors. All three are handled correctly.
- **Merged group.** "W free unless row two and every mixed group required even" covers both no mixed groups and some free mixed group.

**Termination.** The pair (sum of squared required-even sizes, sum of free sizes) decreases lexicographically at every row.
- A split replaces n² by 4 + (n−2)²; the difference is 4n − 8 > 0.
- Removing a required-even pair lowers the first entry by 4.
- Each free step lowers the second entry and leaves the first alone.

The recursion therefore ends, and my implementation terminates at the stated length on every input.

**Are the required-even groups needed?** Yes (`need_even.json`).
- Without them the answers give 6 classes on three names instead of 12, 44 on four instead of 211, and 3,847 on five instead of 62,589.
- On three names the 12 classes are exactly the 12 classes of executable sequences (q = 4, length 5).
- The entire even and odd classes on four names agree on every free question but are separated by the 10-payment sequence, and also by a 6-payment one.

**Is the bound attained?**
- It is attained by single prescribed sequences: the whole required-even group of size N, for even N.
- As the shortest distinguishing length it is not attained at three or four names (F3).
- The lower bound "fewer than N/2 cannot distinguish" is correct but loose: the true minimum at four names, q = 4, is 6.

## Claim 3

This claim reproduces (`check_controls.py`, `controls.json`).

**Prices.** Equal named sequence sets give equal menus after every prefix, stops included, so every named price under the stated weighting is equal. Equal answers gave equal sets in every check.

**The simultaneity example.** I compared 0000, 1100, 0011, 1111 missing against the first three:
- **Questions:** 9 against 5 of the 31 questions are true. There are 4 differences, all with two groups, and every single group agrees.
- **Weighting:** I enumerated the first two payments of the free draw exactly (uniform eligible first name, then uniform legal partner).
- **Event:** both second payers come from the first birth.
- **Result:** probability **3/4 against 1** at q = 6 and 2/3 against 1 at q = 4, equal to q/(q+2).

## Claim 6 and the other controls

All of the following reproduce (`controls.json`, `grown.json`, `extras.json`).

**q = 2.**
- {010, 100} and {010} both have an empty menu and differ only on the free question on names 1 and 2.
- The q = 2 description holds on all four-name tables to length 3: 192,178 cases, no exception.
- I first got exceptions here. My code had used the q ≥ 4 legality test at q = 2. Corrected to the definitional test, the exceptions vanish. This was my error, not the authors'.

**q = 3.**
- The even and odd triples have equal registered answers.
- The tape (1,2), (3,4), (5,6), (7,8), (9,13) costs 1/3 · 1/6 · 1/10 · 1/6 · 2/21 = **1/11340** at even entrance, and its last payment is refused at odd entrance.

**Pure odd law.**
- The entire even and odd classes on four names have equal sequence sets: every valid sequence is executable, to length 4 (q = 4) and 3 (q = 6).
- They differ on the required-even questions.

**Enlarged constant sections.**
- One-payment updates are identical to the main table on every admissible table up to five names, at q = 4 and 6.
- All missing words of the enlarged table are even.

**Even and odd classes on four names.**
- 31 against 27 questions are true. The four failures are the whole required-even group and the three splits into two required-even pairs, and every free question is true at both.
- The 10- and 16-payment tapes of `boundaries.json` reproduce every price, ending 1/77 and 1/672 against 0.

**Six-name isolation.**
- All 579 answers are equal.
- The only legal pair is (1, 2), and the successors are identical.
- The sequence sets are equal to length 3.

**Grown interchange.**
- The 20-name table matches the stated description exactly: 428,544 missing words.
- There are **11,200** free and **5,252** even-required differences over **1,048,555** sets, and the table by size is identical to the authors'. Each count vector was checked on a second representative.
- The first discrepancy has counts (1,3,0,1).
- Prices: 1/190, 1/276, 1/378; then the last pair is refused with 340 offers on one route and costs 1/496 on the other; the total is **1/9,831,870,720**.

## Claim 4: one intact issue

Reproduced to length 7 (`check_transmission.py`, `transmission_d6.json`, `transmission_d7.json`). I took every internal sequence up to length 7, one representative per renaming inside each origin: 99,753 sequences at q = 4 and 1,233,524 at q = 6.
- No sequence is executable at even and refused at odd.
- No response is yes at even and no at odd.
- The latest birth always contains every mixed even word.
- The only output sets are 6 or 14 words at q = 4, and **30 or 62** at q = 6.
- Through length 4 at q = 6: 168 set positive, 9 copy, 18 refused at even. These are the "195 prior schedules" of `choice.md`.
- The counts of `entrances.json` reproduce exactly at q = 4, 6 and 8, including the strengthening counts (12/19, 435/511, 17,290/18,467).
- The readers (q = 4, 6, 8, and the four-payment reader at q = 6) behave as stated.
- After the first payment at width four there are 12 and 28 missing words.

**Not checked:** the "disjoint outside payment sequence" paragraph.

## Claim 5: copy or clear with the same final parents

Reproduced (`check_choice.py`, `choice.json`, `check_prices.py`, `prices.json`, `origin_table.json`).

**Control.** The control clears at both entrances with exactly the 30 mixed even words. Its **96** one-partner changes give 30 clear, 30 set, 36 refused at even, and **no copy**.

**Witness pair.**
- The (9,13) history clears: 30 and 30 words.
- The (13,19) history copies: 30 words at even, 62 at odd.
- On the clearing history, 19–24 has an odd word exactly at the odd entrance.

**Census, the class searched.**
- Internal tapes on one intact six.
- Full turnover: all six names spent.
- Lengths 3 to 7.
- One tape per list of origin pairs, names used in order inside each origin.
- **No** pruning by the mixed-survivor argument: every tape was simulated.
- Rivals change one partner at one nonfinal payment and keep either payer. The replacement is a name already born, not original, unused through the end of the clearing tape, and of a different origin from the replaced partner. The suffix is identical.

**Census, results.**
- Origin tapes: 1, 21, 428, 10,459 and 315,384. The multiplicities equal the authors' to the last digit.
- Clear tapes: 0, 0, 0, 30 and 1,578.
- None of the tapes the authors skipped clears, so the pruning is harmless.
- Distinct rival origin lists: 180 at six (**0 copy**) and 18,364 at seven (6,220 clear, 5,133 refused, 6,891 set, **120 copy**). The copies stand for 1,742,601,600 named comparisons.
- No inversion occurs at any length.

**Prices.**
- **Receipt:** all 66 scheduled entries and 6 preparation entries of `receipts.json` reproduce exactly from menus recomputed in full.
- **Fifth payment:** the two choices tie at 1/504 (negative opening) and 1/378 (positive).
- **Final trial:** it is legal only on positive copy, at **1/1326**.
- **Origin cells:** every `choice.md` cell reproduces (1/21, 1/14, 4/63, 2/21; 1/346478099968, 1/15460693248, 1/84117116160, 1/14019519360), with ratios 874/39 and 437/117 at the negative opening and 6 and 1 at the positive.
- **Whole records:** the origin record from the seed is **1/2387791938520468480**, and the named seed-to-trial record is 1/1515996799862578180498391040000.

**Not checked:** the permanent-parts rival, and `seven.md`'s focused-verification counts as such; I checked their outcomes by full simulation instead.

## The summary sentences of `decision.md`

Apart from F1, no sentence says more than is proved or computed.

**Known result (a note, not a defect).** The shape of the theorem is the classical one for deterministic systems, where each payment fails or succeeds. That is the setting of distinguishing experiments in E. F. Moore, "Gedanken-experiments on sequential machines" (Automata Studies, 1956), whose bound on experiment length is also linear in size. The pull of a question over one payment is a weakest precondition. What this study adds is the explicit family of product questions with free or required-even groups, closed under the pull and each realized by one fixed sequence of payments. I know of no source for that.

## Not checked or not run

- **Not run:**
  - pairwise inclusion on five names;
  - sequence sets beyond the lengths above;
  - the one-payment step at q ≥ 8 beyond three names.

  A value of q is covered only as far as it appears in the tables above (q = 4, 6, 8, 10).
- **Not checked:**
  - the outside-sequence paragraph of `transmission.md`;
  - the permanent-parts comparisons;
  - the `review/` and `replay/` scripts, which I read but did not rerun.
- **Advisor:** not consulted.

## Files and how to rerun

All files are in `referee-R1/`. Run from it with `prlimit --as=8589934592 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B <script> > <output>`, on one core.

| Script | Output | Time, peak |
| --- | --- | --- |
| `check_claim1.py` | `claim1.json` | 101 s, 0.6 GB |
| `check_onestep.py` | `onestep.json` | 31 s, 1.1 GB |
| `check_lang.py a`, `b`, `c`, `d`, and `check_lang5.py` | `lang_*.json` | up to 111 s |
| `check_impl.py n3`, `n4q4`, `n4q6`, `n5all 4`, `n5all 6` | `impl_*.json` | up to 734 s, 1.7 GB |
| `check_q8.py` | `q8_checks.json` | 12 s |
| `check_shortest.py` (validation sample seed 7) | `shortest.json` | 351 s |
| `bound_table.py`, `need_even.py` | `bound_table.json`, `need_even.json` | seconds |
| `check_controls.py` | `controls.json` | 76 s, 5.5 GB |
| `check_grown.py` | `grown.json` | 1 s |
| `check_transmission.py 6` / `7` | `transmission_d6.json` / `transmission_d7.json` | 13 s / 240 s |
| `check_choice.py 7` | `choice.json` | 391 s, 7.7 GB (near the cap) |
| `check_prices.py`, `origin_table.py` | `prices.json`, `origin_table.json` | 53 s |
| `check_extras.py` | `extras.json` | 251 s |
| `check_deep.py` | `deep_pilot_*.json` | capped |

The libraries are `rlaw.py`, `lang.py`, `bdd.py` and `blaw.py`. `theory.py` is the authors' construction, re-implemented from their text so it could be tested.
