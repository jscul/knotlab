[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.35 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Model:** Opus 5.5 at max effort, standing in for Fable 5.2.

**What I read:** the hivemind; `brief.md`, `preregistration.md`, `engine3.py`, `grow3.py`, `grid_control.py`, `check_engine3.py` and its JSON (`all_ok: true`); the start of `match_referee.json`; my FLIP-MENU close answer; the referee's `r1_probe3.py` and `engine.py`; and G1's text and its 12-06 hyperbolic record in `docs/RESEARCH_GOALS.md`.

**What I ran:** nothing. Statuses below are **[code]** (read at the cited line), **[hand]** (worked by hand) or **[yours]** (your timing numbers, which have no file I could check).

## 1. The stop statistic

**Counterexamples [hand]:**
- **Flat on the increments, with a power law underneath.** Take m(n) = 0.85·log₂n + 0.15·n^¼. Its increments are 0.94, 0.96, 0.98, 1.00, 1.03, 1.06, so ρ = 1.10, which is your TF value. The n^¼ part overtakes the logarithm only near 8×10⁵ knots. With 0.8·log₂n + 0.4·n^¼ you get ρ = 1.25. No rule on increments at ≤ 25,600 separates these from a pure logarithm.
- **Rising, though logarithmic.** Take increments 0.85 − 0.43·2^(−0.39j): 0.42, 0.52, 0.60, 0.66, 0.70, 0.74. Then ρ = 1.53, yet the increments tend to 0.85, a logarithm.

**The first increment is a transient [yours].** Δ0 is the lowest increment on all three timing tapes (0.84, 0.73, 0.42), so it inflates ρ.
- With Δ0 dropped, the least-squares slope β of log₂Δ_j over j = 1..5 is −0.04 for FT, 0.003 for TF and 0.073 for TF with the pair draw.
- The pair-draw tape's verdict depends only on Δ0: rising by ρ (1.37), flat by β.
- From the scatter of each tape's increments, β's standard error per tape is about 0.02–0.05 [hand].

**The rule I'd use:**
- Per tape, flat if β(1..5) < 0.095. That equals log₂(1.3)/4, so it keeps the brief's dividing line at D = 10.6: any D ≤ 10 still reads rising. This is conservative for the stop and inclusive for the positive, which only sends the result to a referee.
- Report the pooled β over the 16 tapes with a tape-bootstrap 95% interval, and state that D = 4 (β = 0.25) lies outside it.
- Pre-register what happens if some increment is ≤ 0.
- Since the first counterexample passes any increment rule, **the group condition is what carries the stop**, so harden that (Q2).
- Run the 25,600 extension for the group test. Two more increments cannot reach the crossover in the counterexample, so they are a robustness check only.
- **[code] Fix before running:** `grow3.py` 107 builds the sizes with `range(8)`, so a 25,600 run records no measures at 25,600 unless you pass `--sizes`.

## 2. Large groups

**Counterexample [hand].** A growth with one end can leave pieces formed in its first ~100 births, joined to the rest only through the seed's 2-ball. A piece of ≥ 64 knots passes your rule at 6,400 and holds only 0.25% at 25,600. Your third group at R = 2 has 68 knots, against a 1% line of 64.01. In practice R = 2 is the binding condition: removing more knots splits off more.

**Proposal: count the share outside the largest group.**
- Define u(R) = 1 − top[0]/(K − removed): the share of the knots beyond the R-ball that lie outside its largest group. `grow3.py` 58–66 already writes `removed` and `top` [code].
- If the pieces are frozen, u falls about fourfold over two doublings. If they are branches of a tree-like growth, they keep their shares.
- **Rule for "several":** your count at 6,400, **and** u(3) at 6,400 ≥ ½·u(3) at 1,600, and also the count at 25,600 if that is run. Report u(R) and the second-largest share at every size.
- Make this a rule for "several", because the stop rests on it. Only report it for "one group", because a positive goes to a referee anyway.

**Degree bound [hand from the law; `engine3.py` 150–155].** The knot graph has degree at most 16 at cap three (eight names, each with at most two other holders) and 24 at cap four. So the R = 2 ball holds at most 257 knots and the R = 3 ball at most 3,857. The seed's neighbours are the oldest knots and fill up first, so read `removed` before reading 1% counts.

## 3. Ball ratios

**Rising D_r does not mean exponential balls [hand].** Z⁴ itself shows the same pattern:
- Its L1 balls are 9, 41, 129, 321, 681, 1289. The ratios are 4.56, 3.15, 2.49, 2.12, 1.89, and D_r = 2.19, 2.83, 3.17, 3.37, 3.50, rising toward 4.
- **So your positive fails on Z⁴:** the mean D_r over r = 1..3 is 2.73, against D = 4 from ρ = 2, which is outside ±1. Over r = 1..5 the ±25% band fails too.
- Grid3 passes, narrowly (2.20 against 3.08). So the positive can be met for D = 2 or 3 but not for the benchmark.

**FT's ratios exclude neither reading.** FT's agreeing ratio at r = 3 (2.67) lies between Z⁴'s L1 value (2.49) and L∞ value (2.73).
- **The answer to your reading:** no. At r ≤ 3 neither D = 4 nor exponential balls is excluded.

**A trap.** The non-agreeing r = 4, 5 at 6,400 give D_r = 3.90 and 3.99. They rose 7.7% and 10% over the last doubling, and every ratio still rising with size passes 4 at some size. Keep the agreeing filter and tighten it: your r = 3 still moved +3.1%. I'd require ≤ 2% change between 3,200 and 6,400 and ≤ 5% between 1,600 and 3,200.

**Recommendation:** take the ratios out of the decision cells. Report them pooled over tapes, beside Eden growth on Z³, Z⁴ and Z⁵ at the same size, and beside F and blind. At 6,400 sites a Z⁴ Eden cluster has radius about 10, and its mean steps apart is about 8–11 [hand], the same scale as FT's 10.35. Only the trend separates them.

## 4. Lemma T1

**The proof holds [hand], and the engine follows it [code, `engine3.py` 167–187].**
- All three cases are right, and so is the formula for c.
- "Only a T birth spending both names merges classes" is right under F or T and under T alone. Under any menu a merge needs both names spent with a ≠ b, and every F birth has a = b. The proof never uses the cap.

**Missed:**
1. **A second route to closing under F or T.** When exactly one name is spent and a = b, an F birth closes the other taken name (y → a + b = 0; line 177 sends ky to a⊕b).
   - T makes such F pairs: an exactly-one-spent T birth puts six one-holder names into class a, which can still hold a two-holder twin of x.
   - So under F or T, closing comes from T births spending both names (a whole class) and from F births spending one (one name). Split `closed` by route from `rec` (`src`, `spent`, `closed`).
2. **"Closed for good" holds only for menus that never take a class-0 name.** Under blind and Tn:
   - a taken closed name that stays available reopens with class e_k;
   - a closed name spent at its third holder sets e_k ≡ 0, so all six fresh names are born closed (lines 167 and 177) [code];
   - a = 0 ≠ b with both spent closes class b.

   The definition's sentence "No flip menu ever takes it again" is false for Tn. Restrict it to F, T and their unions. I added a dated note narrowing my own standing fact (a) in the hivemind.
3. **Not checked along the tapes:** that a both-spent birth with a ≠ b merges every occupied pair {u, u+a+b}. The current checks cover only c's change and z's closing.

## 5. The older half's share

**My 0.38 was wrong for births.** It was the older half's share of own names, and that is what you measured (0.38–0.39) [yours]. The named draw takes x uniformly among names with a partner, two-holder names included, and a two-holder name's origin is its older holder. So about 0.5 is what non-confinement predicts.

**Your definition does test the claim.** Two fixes:
- Prediction 7's upper bound of 0.55 equals TF's timing value. A window at 0.56 would "fail" while showing births skewed older. Make it one-sided (≥ 0.40), and say whether it is per tape or pooled.
- Add two sharper versions:
  - per birth, the share whose oldest holder (the smaller of the two origins) is in the older half; that is the knot the newborn is linked to;
  - the mean steps to the seed of knots born in (n/2, n] minus those born in (n/4, n/2], from `dist0`, which you already compute. This stays flat across doublings for a logarithm and grows under confinement.

**I now doubt "closing is the only route to confinement" under T alone [hand].** A name with nonzero class can lack a partner. For example, an own name of knot j has no partner once j's shared names are spent and the knots tied to j have no own names left.
- **Test:** at sampled births, sort each age decile's available names into three columns: closed, nonzero without a partner, and with a partner.
- The older half's share of x must equal its share of the names with a partner; that is exact for the draw's first stage.
- If confinement appears, see which column grew.

## 6. Scaffolds

- **Tn should be reported as a separate finding.** Without minimality, a closed name meets any y whose class has another name, and closed names meet each other once there are three (`engine3.py` 204–211 and 251–264) [code]. Taking a closed name then reopens it or, if it is spent, makes six closed fresh names (Q4, item 2). So the zero class drives Tn's growth.
  - A three-name "flip" whose z is closed is really a two-name flip with an irrelevant third name, so Tn is not a nearby variant of T.
  - Say instead: T's minimality is what keeps closed names out of the menu.
- **A witness variant you're missing:** draw y among x's partners in proportion to the size of class [x]+[y], so that every three-name flip containing x counts once. It is cheap, because `adj_names` already lists the partner classes.
- **Cap four** has 19–21 large groups at 1,600 against FT's 3 at cap three, so the cap may decide FT's groups verdict. **The pair draw** is a good test. **The even rule** is a formality: the same syndromes, and consistency is automatic.
- Pre-register how a scaffold verdict qualifies the stop. For example: an arm that reads rising with one group is a separate lead, not an overturn.

## 7. The readings

**They exclude each other as written; no case meets two.**

**A plausible case meets none.** FT flat with one group or mixed, its r = 3 ratio at 0.81 of r = 1's (2.67/3.31), and TF flat with several groups.
- The 0.85 rule fails on the 3-regular tree: its ratios 2.5, 2.2, 2.09 give 0.836, and the limit is 0.8. For a d-regular tree the limit is (d²−1)/(d²+1).
- The ratio at r = 1 measures degree, not growth.

**Simplify the hyperbolic reading.** The owner's reading is "one end with at least exponential step balls" (G1's text). With degree at most 16, flat increments already say that size grows exponentially in steps apart. So define the hyperbolic reading as flat plus one group, with the ratios reported.
- The blind draw will probably land in that cell [hand]. If it does, the cell means "like the blind draw", not "like a hyperbolic plane".
- An optional cheap separator is Gromov's four-point δ on sampled quadruples, divided by the diameter.

**Fix the calibration:**
- F must read "several" on 13 or more tapes, so the STOP cell can be reached on a known tree.
- Add grid4, which must rise and pass the positive: the benchmark must be able to reach it.
- Report blind's cell.
- Grid2 and grid3 (ρ = 4.21 and 2.46) sit far from the threshold, so they don't test the classifier near D = 4–10.
- Also specify what "its" ratios means when both arms have one group, and whether ratios are per tape or pooled.

## 8. Odds

| | Drafted rules | With my changes |
|---|---|---|
| FT flat on 13+ | 0.85 | 0.9 |
| TF flat on 13+ | 0.7 | 0.85 |
| FT several groups on 13+ | 0.35 | 0.3 |
| TF several groups on 13+ | 0.9 | 0.85 |
| STOP | 0.2 | 0.2 |
| Hyperbolic reading | 0.02 | 0.05 |
| Positive | ≤ 0.01 (it cannot fire at D = 4) | 0.02 |
| Both pair-draw arms flat | 0.1 | 0.3 |
| Both Tn arms one group | 0.75 | 0.75 |
| F several groups (13+); blind one group (13+) | 0.85; 0.8 | same |
| grid4 passes the drafted positive | ≤ 0.05 | n/a |

The most probable outcome under the drafted rules is "no fixed D at these sizes; ends undecided", at about 0.4.

**Bottom line:** nothing in Q1–Q8 bears on SAT, factoring or cryptography. I added one consultation entry and the dated note to `docs/ADVISOR_HIVEMIND.md`, both marked unverified, and touched no other file.

[saved: /tmp/advisor/20261218T101733Z-three-flip.answer.md]
[hivemind entry committed]
