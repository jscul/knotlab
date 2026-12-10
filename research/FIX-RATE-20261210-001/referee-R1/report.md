# Referee report R1: FIX-RATE-20261210-001

(Saved by the thread: the harness refused the referee's own write; the text is the referee's reply, unchanged.)

**Verdict: confirmed with fixes.**

My own reader reproduces every stored number I recomputed exactly, the frozen rule and all eight predictions are scored correctly, and the bisection is right. The headline "this belongs to the stage" holds only for **i(F4)** at matched S-bits. **How much of S's facts F4's word explains** at matched S-bits depends on the order. Half of the γ clause is decided by the final stage alone. Some counts, ranges and wording need fixing. None of this changes the frozen rule's outputs: law A "the stage's", walk law "mixed".

(The harness refused my write to `referee-R1/report.md`, so this reply is the report.)

## What I ran

My code is in `/home/jscul/p-vs-np-contact-first/research/FIX-RATE-20261210-001/referee-R1/`. It imports none of fixrate.py, analyze_fr.py, explain.py or windows.py. reorder.py is imported only to regenerate orders by the stored seed rule.

- **`r1_reader.py`:**
  - The stage is the longest prefix of start + accepted with at most 1,200 names; each knot allows the states where its three names are not all equal.
  - Solver: Glucose 4 (the authors use CaDiCaL).
  - The joint words of S and B are enumerated once, by depth-first splitting with model reuse, with no blocking clauses. R, R_B and each R(b) are read off that one table.
  - C_k is built from per-part lookup tables over all 2¹⁶ words.
- **Run scripts and readers of stored outputs:** `check1.py`, `check_f4.py`, `control4.py` and `lowt.py` are run scripts. `stored_scan.py`, `stored_scan2.py` and `lowt_summary.py` read the stored outputs.
- **Results:** `c1_*.json`, `f4_*.json`, `lowt_*.json`, `control4.log` and `lowt_summary.txt`.
- **Limits:** every run used `.venv/bin/python` under `prlimit --as=8589934592` and `timeout 1200`, at most two processes at once; the longest run took 520 s. The hashes of all seven frozen files match frozen.sha256.

## 1. The reads

Each pair below is mine / stored.

| | S's bits | H₄ | i(F4) | E₄(F4) |
|---|---|---|---|---|
| **A_7000005** final | 4.1608 / 4.1608 | 4.1608 / same | 3.7708 / same | 3.8232 / same |
| law ½ (609 knots) | 2.0931 / same | 2.0931 / same | 3.4958 / same | 1.7019 / same |
| peeling 1 ½ (2,762) | 2.2038 / same | 2.2038 / same | 3.5774 / same | 1.3661 / same |
| **A_7000008** final | 4.2186 | 4.2186 | 3.9910 | 2.9787 (all same) |
| law ½ (818) | 2.1103 | 2.1103 | 3.9753 | 1.6164 (same) |
| peeling 1 ½ (2,847) | 2.1248 | 2.1248 | 3.8837 | 1.3026 (same) |
| **W_8000011** final | 3.6077 | 2.8317 | 3.4150 | 2.1187 (same) |
| law ½ (923) | 1.8065 | 1.3611 | 3.1201 | 1.0651 (same) |
| peeling 1 ½ (2,501) | 1.8218 | 1.3454 | 2.6405 | 0.8709 (same) |

- **Single-name i.** It matches all stored top names to the last digit.
- **F4 by exact i.** On those 3 histories I read exact i for every name 0–199 outside S plus 60 later names drawn with a fixed seed (244 names each). F4 is the exact top four on all 3.
  - F4′ is the exact ranks 5–8 on 2 of them.
  - On A_7000005 the exact ranks 7–8 are names 75 (0.9604) and 25 (0.9581), not 42 and 48: the 64-word candidate step missed them. So F4′ is "ranks 5–8 among the sampled candidates".
- **Flip pairs** match: 652/12,134, 486/11,634 and 1,248/20,730.
- **Regenerated re-readings.** With the stored seed rule, both peelings and the pair rule reproduce the stored ½-length S-bits on all 13 histories I regenerated. The pair rule deadlocks on A_7000012, as stored.
- **E is in the union form** (fixrate.py 163–177): E_m = log₂|C_m(R)| − log₂|∪_b C_m(R(b))|.
- **i is the support information:** log₂|R| + log₂|R_B| − log₂Σ_b|R(b)|.
  - The single-name form log₂|R| − log₂|R(x=0)| equals it, because flipping every name preserves the knots, so |R(x=0)| = |R(x=1)|.
  - My joint-table reader gets identical values.
  - Also R ⊆ ∪_b C_m(R(b)) ⊆ C_m(R), so 0 ≤ E_m ≤ H_m.

## 2. Matched S-bits

- **The bisection is right.** It finds the shortest prefix with S's bits ≥ t·final. The prefix one knot shorter is below target in every case checked: law 2.0678 < 2.0804 ≤ 2.0931; peeling 2.0206 < 2.0804 ≤ 2.2038; A_7000008 and W_8000011 the same way.
- **"S's bits never fall along an order" is right.** Adding a knot only removes allowed states. A name of S absent from a prefix is unconstrained, so counting it free is consistent.
- **The comparison is fair for i(F4), not for the share F4 explains.** At ½ the law's prefix holds 17–33% of the stage's knots, the peelings 80–94% and the pair rule 57–83%. ("80% to 93%" in finding.md is true of the medians only.)
  - Within a history, across orders at matched ½, i(F4) does not follow the knot share: Spearman −0.03, 38 of 69 pairs of orders.
  - The share E₄(F4)/H₄ does follow it: the order holding fewer knots explains more on 62 of 69 pairs (Spearman −0.83, within-history centred).
  - Matched S-bits therefore compares parts of the stage, and the explained share is a property of the part.

## 3. Is "it belongs to the stage" forced?

**The i(F4) agreement is not forced by the cap, but it is looser and tilted below ½.**
- **At ½ it sits near the cap.** i(F4) is within 0.03–0.49 bit (median 0.23) of its cap log₂|R_B| in every order, so agreement within ±0.18 says little on its own.
- **The discriminating test is lower bits.** I read every order at t = ⅛ and ¼ on all 12 law-A histories and on W_8000011. Below, the difference is the law's i(F4) minus the re-readings' median, and the spread is max − min over all orders:

| t | room under the cap (law) | difference | law higher | spread |
|---|---|---|---|---|
| ⅛ (≈0.5 bit) | 0.35–1.1 bit | median +0.14 (−0.27 to +0.33) | 10 of 12 | median 0.31, max 0.47 |
| ¼ | | median +0.08 (−0.17 to +0.27) | 9 of 12 | median 0.22, max 0.45 |

- **So, substantive but approximate.** i(F4) as a function of S's bits is approximately order-free, a real property of these stages, with a law-higher tilt at low bits (10 of 12, two-sided sign test p ≈ 0.04).
- **No identity forces it.** At R full (600 names), re-readings have i(F4) from 0 to 2.10, so i is not a function of S's bits there. A stage that ties F4 to S through knots carrying no S-bits would separate the orders.

**The explained share is order-dependent at every t below the final stage.**

| | t = ⅛ | ¼ | ½ | ¾ |
|---|---|---|---|---|
| Law's share above the re-readings' median | 12 of 12, median +0.35 | 12 of 12, median +0.24 | 12 of 12, median +0.12 (+0.07 to +0.19) | 11 of 12, median +0.02 |

- At ½ the law's share is above *both* peelings on 12 of 12. The pair rule is above both peelings on 10 of 11.
- The share converges at the end because the final stage is common to every order.
- finding.md's own table shows this (E₄ at ½: 1.72 against 1.56) under the heading "the orders agree".

**γ is largely fixed by the final stage.**
- Write e = E₄/H₄ and a = H₄(½)/H₄(final). Then γ = (e_f − e_h·a)/(1 − a) ≥ (e_f − a)/(1 − a), since e_h ≤ 1.
- That bound alone is ≥ 0.8 in every order on 6 of 12 law-A histories (A_7000005, 06, 12, 17, 18, 19) and 2 of 6 walk-law ones. There "γ ≥ 0.8 in the law's order and in the re-readings" holds whatever the order.
- Elsewhere γ differs between orders only through the ½ point. The re-readings' larger γ (median 1.04–1.27) mirrors their smaller share at ½: the order effect above, not agreement.
- The clause cannot flag that effect in the direction it occurs. It even fails the law's order on A_7000009 because that order explains more early (0.95 of H₄ at ½).

## 4. γ above 1, ρ₄, F4′

- **The reads are right.** γ > 1 exactly when ρ₄ shrinks from ½ to the end, and ρ₄ = H₄ − E₄(F4).
- **"Not these four names in particular" is supported, and is stronger than stated.**
  - The single-name i of ranks 4 and 5 differ by 0.0005–0.014 bit under law A.
  - Run through the frozen rule (from stored fields), F4′ says "yes" in both orders on 12 of 12 law-A histories. The two law-A failures are a choice among near-ties.
  - On the walk law, F4′ gives "yes" in both orders on 4 of 6, which is "the stage's" at its threshold. So "mixed" depends on the choice.
  - On W_8000014, F4′ holds names 205 and 353, which are not yet born at the law's ½ prefix, so they are dropped and i = 1.34.
- **"The names S's word fixes most" is too narrow.** Read on the final stage, one seeded draw of four old names with equal weight on names 0–99 (29, 57, 47, 73) explains:

| History | F4 | Four drawn old names | Four lowest-i old names |
|---|---|---|---|
| A_7000005 | 0.92 | 0.79 | 0.34 |
| A_7000008 | 0.71 | 0.77 | 0.36 |
| W_8000011 | 0.75 | 0.70 | 0.23 |

  The share tracks i(B). The accurate wording is "old names S's word nearly fixes", which many names are.

## 5. Reading, scoring, wording

- **Scoring is right.**
  - P0 32/35 and P1 26/28 held; P2 12, P3 10, P4 5 (missed), P5 12, P6 11, P7 10.
  - Rule: law A, both orders "yes" on 10, so the stage's. Walk law: both 3, law 4, re-readings 4, so mixed.
  - P0 is not independent: the order-free study re-read some of these same stages (its runner log lists A_7000005, 06, 08). The instrument does say P0 "repeats" that study.
- **The erasure toy's formulas check by hand.** |R(0)| = |R(1)| = 3^k and |R(0)∩R(1)| = 2^k, which gives i = log₂(2 − (2/3)^k) and S's bits = −log₂(2(3/4)^k − 2^−k). Every pair is full, so H₂ = S's bits. Each R(b) is a product of pair sets, so E₂ = H₂.
- **Fixes to finding.md:**
  1. "as F4 does on 9" should read 10: F4's final share is ≥ 0.8 on 10 of 12 and fails only on A_7000008 (0.71) and A_7000022 (0.79).
  2. "names 0 to 86 under law A, with F4′ from 2 to 78" is wrong.
     - F4 spans names 0–99 (A_7000021 holds 99), and F4′ spans 1–188.
     - F4′ holds names born after S on two law-A histories (120 on A_7000018, 188 on A_7000019), so young names in F4′ are not a walk-law feature.
  3. In the name-size table, the re-readings' i(F4) at 150 and 300 names ("0", "0.37") are medians of 1 and 2 reads out of 35. The rest are unread (R full), so these cells should say "not read".
  4. "within −0.18 to +0.09" is the law's value minus the re-readings' median; say so.
  5. ρ₄/H₄ runs from 0.02, not 0.03 (A_7000017 at ¾).
  6. "S's word fixes 3.05 of F4's 4 bits": F4's word takes 10–16 words, so the cap is 3.32–4.0. Write "of at most 4 bits" or give the cap.
  7. "With shrinking gains" holds strictly on 9 of 12 law-A histories, not on every one.
  8. "rarely" (the erasure check) must name its weighting: flip pairs counted with equal weight.
  9. "Name grid": the guide uses "grid" for a drawn space. I suggest "the name sizes".
- **The headline and "So" paragraph should be narrowed.**
  - "the same in every order that reaches those bits" → "in the three re-readings read, for i(F4)".
  - "nearly all its later facts …, the stage's" → the late-gain share is largely the final stage's share (0.71–0.97), and the share explained at matched bits is higher in the law's order on 12 of 12.
  - finding.md is uncommitted, so these are fixes before commit. Any that already reached a report go in docs/CORRECTIONS.md (Narrowing; not a block).

**Could not check:**
- The re-order laws themselves; I used the copied code only.
- E₂, E₃, H₅–H₈ and the stored t = ¾ reads, which I did not recompute.
- F4's exact selection on 15 of the 18 histories.
- The walk law at t = ⅛ and ¼, except W_8000011.
- The pair-rule deadlocks on W_8000017 and W_8000019 (not regenerated).
- Whether any of this holds for another set S, since there is one S per history.
