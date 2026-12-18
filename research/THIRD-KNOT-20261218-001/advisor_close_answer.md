[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.27 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

This is all my own reasoning. Nothing was run. I read the code and logs at the lines cited, did every derivation by hand, and treat each claim as unverified until the thread checks it.

## A. Ranked directions (the odds are mine)

**1. Grow with a "flip menu" under the odd rule.** Payoff 2, Concreteness 3 · G1.
- **The rule (a scaffold).** x and y may meet when flipping both leaves the table unchanged and flipping either alone does not.
  - It is a yes/no reading of the same kind as the law's own update, which is a "for all" on the missing table (`words.py` 58–63).
  - It needs no weight. The named draw runs on it, and the spent names stay quantified away.
- **Why it is cheap.** Under the odd rule {1,3,5,7}, which is a knot rule, the allowed words form one coset. The flip menu is then exactly "equal, nonzero parities under every check" (the literature's syndrome). That is linear algebra at any size, with no diagrams.
- **A worked case.** In the referee's reading-2 pair it pairs born knots {1,2},{3,4} in one history and {1,4},{2,3} in the other. In each case those are the knot pairs with no shared spent name, at d = 2. So it reads the joins.
- **First step.**
  - Confirm that equivalence against the exact table on the 2,112 states through four births (`variant.py` reads the rule from `KNOT_W`, line 21).
  - Check whether W0's constant rows make the menu empty.
  - Then grow 16 tapes to 100 births against the blind draw.
- **Stop:** short-cycle share above the blind draw on fewer than 13 of 16 tapes (all births, as frozen; report births with d ≥ 1 as well). Then park the third holder for G1.
- **For:** a birth on one two-holder name and one one-holder name y gives the new knot the parities of y's first holder. The two knots are linked, so pairs across them are legal at d = 1.
- **Against:** names of the same knot always match (d = 0).
- **Odds:** it reads the joins 0.95; it passes the stop 0.2; a G1 candidate at most 0.03.

**2. Write G1's obstruction as one paper, alongside #1 rather than before it.** Payoff 2, Concreteness 3 · G1.
- Contents: the note, plus a third-holder section with Lemma A (stated for histories), Lemma B, the identity in C1, the bounds in C2 and C3, and #1's outcome. That outcome decides the paper's main sentence.
- Leave SELVAGE-WALK out. It is a different family, and my fourth-power bound for it is unverified.
- **Stop:** the referee finds a Block, or John declines.

**3. Leave G1 for G19, line B544.** Payoff 2, Concreteness 2.
- `FOUR-RECEIVERS-20261216-001/turnover.md` reports its turnover test, but I found no `decision.md`, so the study is unfinished. I did not check whether a thread holds it.
- G6, not surveyed: c counts parity relations the whole holds and no knot does. It is 1 under the law and grows with T here, so it may be worth trying as a G6 measure.

**4. Prove the finding's menu account.** Payoff 1, Concreteness 3.
- Under the odd rule it takes a few lines: the menu is complete at c ≥ 2 and follows the parity rule at c = 1, provided the checks are independent on the available names.
- Under W0 the constant rows break it, as the referee's systems show.

**5. Not worth doing.**
- The author's pick: it cannot start (C1).
- Weighting pairs by missing-word pairs: blind at growth sizes (C2).
- Full-state counts: every pair is within a factor 33/32 of every other (C3).
- Caps of four or more: c ≥ (K + 2)/3, so the menu fills even faster.

**On a draw that reads more than the menu without a hand-set weight:** no count does it, because both natural counts are provably close to uniform. A different yes/no reading does (#1). It changes the law's menu, so it is a scaffold.

## B. For John

G1 has hit the same wall three ways: with two holders per name the table cannot see which knots inside a hank are joined (a theorem); with three it can, but the menu is complete once any name has two holders, so growth is as blind as a draw that ignores the table; and the rough weave lacks the push its shells need. One cheap yes/no reading is left; if it is blind too, the knot-and-table family is closed for G1, and the obstruction belongs in one paper.

## C. Checks against `finding.md`

**C1. Lines 251–254, 290, 295–297: the one-check rule can never fire.**
- A birth adds a holder to two distinct live names and makes six one-holder names (`bench/variant.py` 325–338). So T + 2S = 2(K − 1), where T counts two-holder names, S spent names and K knots.
- Hence c = 1 + T/2 + (S − rank) ≥ 1 + T/2. One check means no name has two holders.
- At the proposed start (1,2),(3,1),(2,3), names 1–3 are spent and the other 23 names have one holder each.
- A birth on one two-holder name and one one-holder name keeps c fixed, but only at c ≥ 2. Every birth from c = 1 makes T = 2.
- This agrees with `bench/out/parity_code4.jsonl` 7–16: c = 1 only at 0, 3 and 4 births.

**C2. Lines 291 and 300–301, and the referee at 346–348.**
- A pair's weight is 2^(L−1) − A + A_e/2. Here A counts the allowed words, and A_e counts those still allowed after flipping both names.
- So pairs differ by at most a factor 1 + a/(1 − 2a), where a = A/2^L ≈ 2^−c.
- Against `referee-R1/out/press.txt` 3–4: the bounds are 1.588 and 1.690, against recorded ratios of 1.549 and 1.597. Both recorded ranges lie inside the bounds.
- At 100 births, 36–49 spent names (line 205) give T = 102–128, so c ≥ 52 and the count draw is blind.

**C3. Line 280.** Each full state gets 32 + [x = y] fresh completions, so every pair's weight lies between 32Z and 33Z, at any cap.

**C4. Line 177 says nothing.** In that state all six pairs of knots are linked.
- At tape 9 (lines 196–198), the drop to 0.552 from 0.783 (216/391 against 198/253) shifts mass to births within one knot: 0.45 against 0.22.

**C5. Lines 246 and 295 say "one bit per name".** At one check every available name has one holder, so it is one bit per knot, as line 186 says.

**C6. Lines 7–9, 172 and 244.** On histories, "two or more checks" means that some name has two holders or the spent names' holder sets are dependent. The text should say so.

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified, and edited nothing else. Nothing here bears on SAT, factoring or cryptography.
