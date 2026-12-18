[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.72 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

I found no counterexample to F1 or F2, and F2 can be made sharper. On the flip menu's own histories, the menu is exactly "two names with the same holders". So the growth arm's result is fixed in advance: STOP, 0 of 16. Before freezing, fix three things: a bug in `bench/flip.py` line 96, F3's definition of M0, and how much the stop claims to close. I read the code and tapes at the lines cited; all the algebra is by hand and unverified; nothing was run.

## 1. F1, F2 and inconsistency

**F1: no counterexample.** It holds wherever the odd system is consistent, and on histories it always is:
- **Why (by hand):** on any history from the seed (any cap, menu or rule), no nonempty set of knots holds every name an even number of times. Each knot in the set made 6 names (the seed made 8). Each of those needs a second holder in the set, and each born knot takes only 2 names. So the knot-by-name incidence has full row rank, and "every knot odd" always has solutions.
- **Does it matter?** Not for results: S's first clause (`preregistration.md` 28–30, 39–40) never fires on any state you run. Lines 43–44 can drop "wherever O is consistent".
- **The code gets it wrong (checked by reading).** `flip.py` 96 sets `consistent = 1 not in aug`. `reduce_basis` keys each vector by its highest bit (lines 34 and 38). The inconsistent row is the vector 1, whose key is 0; key 1 is a pivot on the lowest available name.
  - It wrongly reports "inconsistent" when the lowest available name's syndrome lies outside the span of the others'.
  - On the flip menu's own histories every syndrome class has two or more names, so it cannot fire there.
  - It can fire in E1 (an engine mismatch and F ≠ S) and in GS (a false "menu empty").
  - Fix: use `0 not in aug`, and assert consistency.

**F2: no counterexample.** I rechecked every case:
- **Two own names of one knot:** {k} is a new check, and the two names get a syndrome (e(v), 1) that no other name or knot has.
- **A twin pair spent together:** the two new columns are both 1 on the holders and the new knot k. Each has a 1 in the new knot's row, where every old column has 0. So the rank rises by exactly one and c is unchanged. The old checks extend uniquely, so e(k) = s(x).
- **Cap four:** twins at three holders stay available with a fresh coordinate, then are spent together. Twins are always spent both or neither, since they have the same holders.

**Corollary worth asserting.** Under I1 and I2, the equal-syndrome classes are exactly the holder classes of two or more names. You can assert these at every E3, G and G4 state:
- **(i)** The menu equals the same-holder classes.
- **(ii)** c = K − S/2 (at cap 3, c = 1 + the births on two one-holder names).
- **(iii)** Every hank has at most three knots at cap 3 (four at cap 4), as `grow.py` 83–95 measures hanks. So the largest hank's share is at most 3/101 ≈ 0.030. The blind tapes show 0.18–0.37 (checked: line 101 of each `cap3_blind_s*.jsonl`).
- **(iv)** The menu is never empty, because the newest knot always has six own names.

**Wording, lines 64–65 and 146–147.** "At cap two (the law) … every pair" holds only under the odd rule. Under W0, F is empty at the seed (your prediction 2).

## 2. F3 and GS

- **F3 as written needs its hypothesis, and the sketch never uses it.** Counterexample if some e(w) = 0:
  - A name y held by v and w has s(y) = e(v). It shares holder v with v's own names, so those names are not in M0. With X0 = {y} and M0 = 0, B = 4.
  - The birth on (an own name of v, y) gives e(k) = e(v). Then five births at d = 1 can pair v's remaining own names with k's fresh names. Five is more than 4.
- **Fix:** let M0 count every one-holder name whose class holds a name with a different holder set. That pool grows only when a birth takes an X0 name, by at most six. The two-holder names growth makes come in pairs with a fresh coordinate, so they never add to it. The bound then needs no hypothesis (a sketch). It is a one-word change in `flip.py` 231–244.
- **Such starts exist** (by hand; I did not check they are L1-legal). (1,2),(3,1),(2,15),(16,15) spends names whose holder sets sum to {4}, so e(4) = 0. Here B = 16, so this start need not break the bound. `grow_starts.py` 28 already records the hypothesis.
- **GS is not evidence about the flip menu.** By F2, every state the flip menu grows satisfies I1 and I2. History A of the worked case has e(1) = e(2), so the flip menu can never reach it.
  - Under A347 (`docs/ASSUMPTIONS.md` 7594–7595), that is not "possible under the law" if "a legal growth" means a history that reaches the start.
  - So GS only checks F3. Run it if F3 goes into the finding or the paper; otherwise drop it.
  - Prediction 6 should say "where the hypothesis holds", or use the new M0.

## 3. The stop and what to add

- **Keep the stop, and say that F2 fixes its outcome.** The flip menu's short share is exactly 0, and the blind cap-3 tapes are at 0.33–0.47 (checked). So the result is 0 of 16, with no tie possible.
  - Evidence class: "proof (F1, F2), checked by computation".
  - Prediction 4 becomes: any birth at d ≥ 1 is a defect to find, not a result.
- **Measures.** `legal_pairs_d_ge1` (`grow_flip.py` 103, 110) is already recorded; freeze it, and add assertions (i)–(iv).
- **J.** Keep it as frozen, and add per E1 state the flip-legal pairs whose two names have different holder sets, by d. On the menu's own histories that number is 0.
  - The finding should then say that F reads the joins only on tables it never grows. Otherwise a referee will read "reads the joins" and "only doubled links" as contradicting each other.
  - The worked case holds by hand. The checks are {0,1,2} and {0,3,4} in one history, and {0,1,4} and {0,2,3} in the other. Under O both tables have 2^28 − 2^26 = 201,326,592 missing words, not the W0 count of 190,576,656 (`referee-R1/report.md` 94).
- **The closure's scope is what a referee presses first.** The finding should list what is closed:
  - L1 at cap 2 (Theorem 4) and at cap ≥ 3 (complete menus).
  - F at cap ≥ 3, where it pairs only same-holder names; under W0 it is empty at the seed.
  - Counts, which are near-uniform.

  It should also name what is untested: flips of three names. Under O, flipping x, y and z together keeps the table exactly when their three syndromes sum to 0. At the first state that already allows a seed name with a fresh name of knot 1, at d = 1.

## 4. E2, the blind tapes, the cut at birth 12

- **E2 (`gen_hist4.py` 19–44): no defect.** By hand, under W0 a pair x, y is excluded whenever some holder of x (not of y), or a common holder, has no spent name. Pairs survive this only where every holder has a spent name.
  - In history A, a cross pair between knots 1 and 2 still fails. The words with available counts (0,0,0,1,1) and (0,1,1,1,1) are allowed, but (0,2,0,1,1) is missing.
  - I'd put "empty everywhere" nearer 0.85 than 0.7; that is a guess.
- **Blind tapes: no defect.** Blind mode builds no table (`grow2.py` 64) and draws by names only (133–135), so it does not depend on the rule. `summarize.py` 25–36 and 53 replay it and check the pairs and d.
- **Cut at birth 12: no defect.** The exact check tests F1 and the engine; F2 is tested at every state through S and the I1/I2 flags (`grow_flip.py` 109). Time the cut and fix it before freezing, rather than leaving "may be lowered".

## 5. Odds

- **Passing the stop:** ≤ 0.01, from a definition or code error only. My 0.2 is withdrawn. Its "For" case needed a two-holder name whose syndrome is some knot's vector, and I2 shows the flip menu's growth never makes one.
- **A G1 candidate from the flip menu:** ≤ 0.005.
  - At cap two, under O the menu is every pair, which is the blind draw itself; under W0 it never starts.
  - From other starts there is a bounded run of d ≥ 1 births, and those starts fail A347 anyway.
- **Flips of three names** are the one reading I can see that makes linked births from the seed. My guess (from memory) is that they keep attaching a new knot to both knots of an existing link. That is the literature's random 2-tree, whose distances grow like the logarithm of size, not like fourth-power balls. A G1 candidate ≤ 0.02; name it in the scope rather than holding the STOP for it.
- **J (reads the joins):** 0.97.

I added one consultation entry and one standing fact to the hivemind, plus a dated note on my THIRD-KNOT close entry withdrawing the 0.2. All are marked unverified, and I touched no other file. Nothing here bears on SAT, factoring or cryptography.

[saved: /tmp/advisor/20261218T082916Z-flip-menu.answer.md]
[hivemind entry committed]
