# Referee report R1: GIVEN-BUSY-20261210-001 (what one name's word explains of a far set's wide facts)

(Saved by the thread: the harness refused the referee's own write; the text is the referee's reply, unchanged.)

**Verdict: confirmed with fixes.**

Every number I recomputed agrees exactly with the study's stored outputs: 25 names on 5 histories, 6 order points, 8 order points re-run by a third method, all 8 predictions and the stop rule (mixed). The measure is a fair reading. Four readings need fixing:

1. **"E₂ is 0 for every scanned name" is false on 2 of 1,602.** A_7000002's name 18 and A_7000004's name 61 each have E₂ = 0.193 bit, a share of 0.04.
2. **The deletion's law contrast is mostly a knot-count contrast.**
   - Over the 16 busiest old names, the D₄ share follows the deleted name's knots: Spearman 0.80, and 0.71 within law A alone.
   - The E₄ share does not follow knots (−0.07).
   - At matched knots the two laws agree: law A's A_15 (153 knots) has a D₄ share of 0.50 and the walk law's W_8000007 (144 knots) has 0.49.
   - D is also a net count: deleting a name's knots makes new hidden words as well as removing some.
3. **The excess for knots and age is small but consistent, not inconsistent.**
   - Within bins of i it is positive on all 16 histories.
   - At width five, the partial of E₅ with age given i is at least 0.3 on 12 of 16.
4. **The last-point E₂ sentence omits two of its three exceptions.**

The order comparison itself holds at matched i and at matched names (7). A test I ran after the freeze, on 2 histories, supports the study's main reading at the order level: an order of names chosen only by how fully S's word fixes them matches or beats the busy old order on E₂ (item 4).

## What I ran

All code is in `referee-R1/`. It imports none of explain.py, given.py, analyze_gb.py or windows.py. Every run used `.venv/bin/python` under `prlimit --as=8589934592` and `timeout 1200`, one process per history, at most four at once. The longest run took 480 s. The hashes of instrument.md, explain.py, analyze_gb.py and run.sh match frozen.sha256.

**ref_measure.py** is my own reader of the measure:
- **Stage:** the longest prefix of start plus accepted knots with at most 1,200 names; each knot allows the states where its names are not all equal.
- **S's words:** blocking-clause enumeration with glucose4. The authors use CaDiCaL with activation literals.
- **R(b):** found by testing each word of R with b assumed, not by enumerating under b.
- **Closures:** each C_m is built from scratch at its own width from all 2¹⁶ words, not cumulatively.
- **Measures:** i, E_m and D_m, plus a split of the deletion by words.

**ref_fixed_orders.py** is mine and was run after the freeze. It computes i for every name outside S, then builds orders of the names S's word fixes most. It finds R(b) by a third method: for each word w of R, it enumerates B's words allowed with w.

**ref_scan.py, ref_strata.py, ref_compare.py, ref_draws.py and ref_fixed_read.py** re-read `out/x_*.json` with my own ranks, partials (the textbook formula), interpolation and comparison. ref_draws.py also redoes the scan's seeded choice of names.

Outputs are in `runs/`: `m_*.json` (the measure), `o_T_14000002.json` (order points), `f_*.json` (orders by i) and `scan_reread.json`.

## 1. The measure

**Recomputed.** I recomputed 25 names:

| History | Rule | Names |
|---|---|---:|
| A_7000004 | law A | 8 |
| W_8000007 | walk law | 8 |
| T_14000002 | tree start | 6 |
| A_15 | law A | 2 |
| W_8000003 | walk law | 1 |

- They include each history's busiest name born before S, 14 names with i > 0.9 and 11 below it, down to i = 0.37.
- Every stored field agrees, with a largest absolute difference of 0.0: H₂–H₅, i, E₂–E₅, D₂–D₅, seen, |R| and |R without the name's knots|.
- On T_14000002 six order points also agree: busy old at 4 and 7 names; quiet old, busy young, near young and random at 7.
- My third method reproduces the busy old order's first 7 points on T_14000002 and A_7000004 exactly.

Examples (share = E_m/H_m and D₄/H₄):

| History | Name | Knots | i | E₄ share | E₅ share | D₄ share |
|---|---:|---:|---:|---:|---:|---:|
| A_7000004 | 0 (busiest old) | 106 | 0.977 | 0.618 | 0.69 | 0.134 |
| A_7000004 | 272 | 10 | 0.419 | 0.065 | 0.23 | 0.003 |
| W_8000007 | 2 (busiest old) | 144 | 0.993 | 0.420 | 0.62 | 0.494 |
| W_8000007 | 54 | 16 | 0.557 | 0.000 | 0.19 | 0.044 |
| T_14000002 | 3 (busiest old) | 112 | 0.950 | 0.590 | 0.75 | 0.390 |
| T_14000002 | 880 | 3 | 0.468 | 0.029 | 0.31 | 0.000 |

**Checks.**
- For every recomputed name and every m from 2 to 5, R ⊆ ∪_b C_m(R(b)) ⊆ C_m(R) holds as sets, so 0 ≤ E_m ≤ H_m.
- The explained words lying inside R number 0 for every name: E counts only words outside R.
- 0 ≤ E_m ≤ H_m also holds on all 1,602 stored names.
- C₂(R) is all 2¹⁶ words on all five histories, so the pairs are blind unheld.
- R is closed under complement, and for every single name R(1) is exactly the complement of R(0). So for one name i = log₂(|R|/|R(0)|), and i > 0.9 means fewer than 7% of S's words allow both values of the name.
- Redone from the stage, the scan's seeded choice of names matches the stored lists on A_7000004, W_8000007, T_14000002 and A_15 (230 to 301 one-step names).

**Is the union form fair? Yes, with three cautions.** A word w lies in ∪_b C_m(R(b)) exactly when some word b of B makes every joint part T ∪ B accept (w|T, b), for T any m names of S. So E_m(B) is the bits of C_m(R) refused by parts made of m names of S together with all of B, read one word of B at a time. That is a clean reading of "what m-name parts see once B's word is known", and it cannot count facts that holding makes up.

- **(a) The measure has no direction.**
  - i and E_m come from the joint words, and i is symmetric in S and B.
  - For a name with i near 1, holding it is close to holding a one-bit function of S's own word.
  - Nothing in the measure says that S reads the name rather than the name reading S, so the title's "its reading of single old names" picks a direction the measure does not give.
  - Only the deletion is one-sided.
- **(b) E_m goes to H_m whenever B's word comes to fix S's word.**
  - If each R(b) is one word, the union is R.
  - At high i every order's E₄ share nears 1 whatever its names; here that happens at 4 to 5 bits.
  - The study's matched-i reads handle this, and E₂ is the read that still separates the orders.
- **(c) E_m is not monotone in m, and E₄ alone misses names that explain at five names.**
  - All 13 nearly fixed scanned names with an E₄ share under 0.1 explain 0.48 to 0.69 of S's facts beyond five-name parts.
  - For example, A_15's name 8 (recomputed) has i 0.978, an E₄ share of 0.02 and an E₅ share of 0.66.
  - Over the 243 nearly fixed names the median E₅ share is 0.74, against 0.40 for E₄.
  - "Four names as the main width" is a scaffold, and item 2 depends on it.

## 2. The scan's claims

**Recomputed with my own code from `out/x_*.json`, every stated number agrees.**
- **Busiest old name:** E₄ share 0.256 to 0.740, at least 0.30 on 15 of 16, median 0.53; i 0.835 to 1.000.
- **Spearman of E₄ with i:** 0.777 to 0.969, median 0.937.
- **Partials given i:** with knots −0.047 to 0.310 (median 0.148; at least 0.3 on 1); with age −0.038 to 0.424 (median 0.178; at least 0.3 on 1). Both are below 0.15 on 6 histories.
- **Nearly fixed names:** 243 of them, median share 0.399, against 1,359 others at 0.032. They are 95.5% old, with a median of 50 knots, and 229 are among the top one-step names.
- **Rank of the busiest old name by E₄:** first on 6, in the top three on 12, and 13th and 14th on two. The top name is always old (names 1 to 42, with 49 to 310 knots).
- **Spearman of E₄ with D₄:** 0.52 to 0.85.

**Fix:** "E₂ is 0 for every scanned name on every history" is false on 2 of 1,602. A_7000002's name 18 and A_7000004's name 61 each reach E₂ = 0.193 bit, a share of 0.04. Both hold knots with two names of S; I recomputed name 61 myself.

**Is "the old busy names matter mostly as the names S's word fixes most" supported? Yes for "mostly".** The excess beyond i is small but consistent.

For the claim:
- The reverse partial, E₄ with i given knots, is 0.45 to 0.88 (median 0.79): i carries much that knots do not.
- On the names drawn with equal weight alone (40 one-step and 20 farther per history), the partials are near 0: knots median 0.03, age median 0.09.
- The 11 nearly fixed young scanned names (11 to 35 knots) explain a median 0.36, against 0.40 for the old ones.
- Under equal weight over all names (my i for all 1,184 names outside S), the nearly fixed names are still old and busy:
  - T_14000002: 25 nearly fixed, 20 of them old, median 36 knots.
  - A_7000004: 24 nearly fixed, 22 old, median 40.5 knots.
  - For comparison, old names are 8% of all names, and the median name has 4 to 5 knots.

Against "inconsistent":
- **Within bins of i 0.1 wide, knots and age order E₄ positively on every history.** The stratified Spearman has a median of 0.23 for each, and its lowest values are 0.00 for knots and 0.05 for age.
- **Within the nearly fixed names (8 to 22 per history)** the partials given i have a median of 0.31 for knots (at least 0.3 on 8) and 0.35 for age (at least 0.3 on 10). These are noisy: W_8000007 gives −0.45 and −0.36.
- **At width five the partials are larger.**
  - Spearman of E₅ with i is 0.93 to 0.98.
  - E₅ with knots given i: median 0.32, at least 0.3 on 8, below 0.15 on 3.
  - E₅ with age given i: median 0.40, at least 0.3 on 12, below 0.15 on 1.
  - Both are below 0.15 on only 1 history.
- **A caution on size.** With Spearman to i at 0.94 to 0.96, i leaves only 4% to 12% of the rank variance. A partial of 0.3 to 0.4 is then 1% to 2% of the whole. "Little" is fair in that sense, but the sign is steady.

**Name the weighting.** The finding's figures for nearly fixed names pool the scan's mix:
- 229 of the 640 top one-step names are nearly fixed;
- 13 of the 640 equal-weight one-step names are;
- 0 of the 320 farther names are.

The equal-weight counts above support the claim on 2 histories; the finding should say which weighting each figure uses.

**Counterexamples.**
- A few names with i under 0.5 explain more than 0.1, such as A_6's name 91 (i 0.34, share 0.28) and W_8000003's name 193 (i 0.44, share 0.24). They are modest.
- The 13 nearly fixed names that explain little at four names explain a lot at five names (1c).
- I found no nearly fixed name that explains little at both widths.

## 3. The deletion

**D₄ for the busiest old name**, recomputed on five histories, with a split by words of S's hidden words beyond four-name parts (the words of C₄(R) outside R):

| History | Rule | Knots | D₄ share (bits) | E₄ share | Hidden words | Made allowed by deletion | Still refused | New hidden words | D₅ (bits) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A_7000004 | law A | 106 | 0.134 | 0.618 | 37,580 | 2,094 (6%) | 35,486 | 17,352 | −0.53 |
| A_15 | law A | 153 | 0.501 | 0.478 | 60,756 | 12,988 (21%) | 47,768 | 0 | +1.43 |
| T_14000002 | tree start | 112 | 0.390 | 0.590 | 39,996 | 4,918 (12%) | 35,078 | 23,798 | −2.01 |
| W_8000007 | walk law | 144 | 0.494 | 0.420 | 51,636 | 13,220 (26%) | 38,416 | 6,734 | +0.35 |
| W_8000003 | walk law | 293 | 0.829 | 0.740 | 40,814 | 27,498 (67%) | 13,316 | 4,742 | +0.73 |

The finding's medians by rule are right:

| Rule | Deletion removes | Holding explains |
|---|---:|---:|
| Law A | 0.20 | 0.59 |
| Arm D | 0.41 | 0.48 |
| Tree start | 0.42 | 0.42 |
| Walk law | 0.67 | 0.50 |

But the reading "under law A the set reads the name and the facts run along other routes too; under the walk law they run through its knots" is not fair as it stands.

**The deletion share follows the deleted name's knots, not the law.**
- Over the 16 busiest old names, Spearman of the D₄ share with knots is 0.80 (0.71 within law A), and with the name's share of the stage's knots 0.79.
- The E₄ share's Spearman with knots is −0.07.
- The walk law's busiest old names hold 144 to 293 knots; law A's hold 88 to 153.
- At matched knots the laws agree: A_15 (law A, 153 knots) and W_8000007 (walk law, 144) have D₄ shares of 0.50 and 0.49, and their deletions free 21% and 26% of S's hidden words.

**D is a net count, with the same kind of mixing for which the pilot measure was dropped.**
- Deletion turns some hidden words into allowed words and keeps the rest refused.
- It also makes new hidden words: 17,352 on A_7000004 and 23,798 on T_14000002.
- It can raise the bits beyond five-name parts: D₅ is −0.53 and −2.01 on those two histories.
- In bits the share is driven largely by R's growth; on T_14000002, R grows from 964 to 6,660 words.
- By words, even the walk-law name on W_8000007 frees only a quarter of S's hidden words; three quarters stay refused.

**"Routes" and "run through" are the language of paths,** which the program has not built, and the record read no route.

A fair wording: "Deleting the busiest old name's knots removes a share of S's facts beyond four-name parts that rises with the name's knots (Spearman 0.80 over 16 histories); the walk law's busiest names hold more knots. Where the name holds about 100 knots or fewer, most of what holding its word explains survives the deletion. D counts removed and newly made hidden words together." Give the split by words beside the bits.

## 4. The orders and the cap

**Recomputed from `out/x_*.json`; the frozen values agree.**
- **At i = 1 bit**, the E₄ shares are: busy old 0.539, quiet old 0.189, busy young 0.217, near young 0.223, random 0.089. Busy old beats near young by at least 0.15 on 12 of 16 histories, and by more than 0 on 16 of 16.
- **At 2 bits**, busy old has 0.804 against 0.576 to 0.601 for the other joined orders; random has 0.533, reached on 12 histories.
- **After the freeze, at 3, 4 and 5 bits:**
  - E₄ shares are 0.81 to 0.93, 0.92 to 0.97 and 0.97 to 0.99.
  - Busy old's E₂ shares are 0.133, 0.361 and 0.561.
  - The others' E₂ shares are 0 to 0.012 at 3 and 4 bits, and 0.088 to 0.186 at 5 bits, which they reach on only 3, 9 and 10 histories.

**Fix, the count of points.** Busy old holds 9 to 14 names. The other orders hold 7, except busy young on 1 history and near young on 2 (T_14000002 and A_7000000), which hold 8. "Every other order stops at 7" should say "at 7 or 8".

**Fix, the last-point sentence.** "E₂ 0 to 0.35, except near young on T_14000002 at 0.72" omits busy young on T_14000002 (0.49) and near young on A_7000000 (0.37), both at 8 names. The other joined orders' E₄ at the last point, 0.76 to 1.00, is right.

**Does the E₂ contrast survive at matched i? Yes.** Busy old minus each joined order, paired on histories where both reach the bits:

| Bits | Median E₂ gap | Histories where busy old is higher |
|---:|---:|---|
| 3 | 0.13 | 14 of 16, against each of quiet old, busy young and near young |
| 4 | 0.25 to 0.31 | 13 of 14, 14 of 15 and 15 of 16 |
| 5 | 0.24 to 0.42 | 3 of 3, 9 of 9 and 10 of 10 |

**At matched names (7):**
- Median E₂ shares are busy old 0.57, quiet old 0.00, busy young 0.05, near young 0.10 and random 0.00.
- Busy old is higher than each other order on 16 of 16.
- At 7 names, busy old's i nearly equals near young's (median difference −0.01, busy old higher on 7 of 16) and busy young's (+0.14, higher on 9 of 16). The comparison there is matched in names and nearly in i, and the contrast holds.

**What neither match controls is the number of B's words.**
- At 7 names busy old has a median of 44 words, against 124 for near young.
- Each busy old name is nearly fixed by S, so B's word is nearly a function of S's word, and its pieces R(b) are few and nearly disjoint. The other orders' pieces are many and overlap.
- At matched i the mean piece size, |R|/2^i, is the same, so the contrast is between few disjoint pieces and many overlapping ones. That is the "fixed most" property again, not age or knots as such.
- The cap of 128 words is fair as a cap. But the last-point contrast (prediction 7) compares unmatched i (busy old 6.3 bits against 4.5 to 5.1) and unmatched names. It scores as frozen, but the reading should rest on the matched-i and 7-name reads.

**Test after the freeze (mine, not the study's design): orders by how fully S's word fixes each name.** I computed i for every name outside S, then added names in order of decreasing i while B had at most 128 words:
- **fixed any:** all names outside S;
- **fixed young:** names born after S;
- **fixed quiet:** names with at most 20 knots, any age.

E₂ share at matched i (linear between points), at 7 names, and at each order's last point:

| History | Order | E₂ at 3 bits | 4 | 5 | 6 | At 7 names: i, words, E₂ | Last point: names, i, E₂ |
|---|---|---:|---:|---:|---:|---|---|
| T_14000002 | fixed any | 0.00 | 0.22 | 0.42 | 0.87 | 5.14, 38, 0.48 | 12, 6.72, 0.96 |
| | fixed young | 0.02 | 0.20 | 0.50 | 0.66 | 5.94, 84, 0.65 | 8, 6.28, 0.75 |
| | fixed quiet | 0.01 | 0.08 | 0.25 | 0.65 | 5.71, 72, 0.51 | 8, 6.06, 0.68 |
| | busy old (study) | 0.25 | 0.29 | 0.46 | 0.71 | 5.15, 40, 0.47 | 12, 6.38, 0.91 |
| | busy young | 0.03 | 0.19 | 0.35 | 0.48 | 5.62, 82, 0.41 | 8, 6.06, 0.49 |
| | near young | 0.03 | 0.07 | 0.17 | 0.66 | 5.68, 98, 0.38 | 8, 6.06, 0.71 |
| A_7000004 | fixed any | 0.21 | 0.42 | 0.62 | 0.74 | 5.65, 54, 0.68 | 12, 6.65, 0.83 |
| | fixed young | 0.02 | 0.07 | 0.14 | – | 5.92, 94, 0.39 | 7, 5.92, 0.39 |
| | fixed quiet | 0.07 | 0.11 | 0.28 | 0.55 | 5.59, 70, 0.48 | 8, 6.20, 0.58 |
| | busy old (study) | 0.21 | 0.41 | 0.52 | 0.82 | 5.37, 54, 0.55 | 13, 6.44, 0.88 |
| | quiet old | 0.00 | 0.15 | 0.33 | – | 5.19, 126, 0.35 | 7, 5.19, 0.35 |
| | busy young | 0.00 | 0.01 | 0.11 | – | 5.18, 124, 0.14 | 7, 5.18, 0.14 |
| | near young | 0.00 | 0.00 | 0.03 | – | 5.14, 116, 0.04 | 7, 5.14, 0.04 |

- **Fixed any matches or beats busy old on both histories.** On A_7000004 its names are mostly old but include name 91, which has 17 knots.
- **Fixed young and fixed quiet beat the study's young and near orders,** and on T_14000002 they reach busy old's level at 5 to 6 bits.
- **On A_7000004 they fall below busy old.** But their names are also less fully fixed: i of 0.88 to 0.92 each, against 0.93 to 0.99 for the busy old names.
- **Reading:** at the order level, E₂ at matched total i follows how fully S's word fixes each added name. Age and knots matter mostly through that.
- **Limits:** 2 histories, run after the freeze, widths 2 and 4 only.

## 5. The reading and the scoring

**Scoring.** I rescored all eight predictions independently, and all agree:

| # | Result | Held |
|---|---|---|
| 1 | seen 0 for 0.956 of names; all 71 names with seen > 0 hold a knot with two names of S | yes |
| 2 | share in 0.25–0.85 on 16; at least 0.30 on 15 | yes |
| 3 | 0.968 of 708 names | yes |
| 4 | 16 histories | yes |
| 5 | 1 history | no |
| 6 | 14 histories | yes |
| 7 | busy old 0.824; random 0 | yes |
| 8 | 12 of 16 | yes |

- The stop rule is **mixed**: "continue" needs prediction 5, which holds on 1 history against 10 needed; "stop" needs both partials below 0.15 on 10, and they are on 6.
- analyze_gb.py's rule matches the instrument's, and no history has H₄ = 0.
- The busiest old name's lowest share, 0.256 on T_14000001, sits just inside prediction 2's band.

**Overclaims.**
- **Title.** "A far set's wide facts are largely its reading of single old names" claims a direction (1a). "Largely" rests on a median 0.53 share for the best single old name. Suggested title: "One old name that a far set's word nearly fixes makes about half of the set's facts beyond four-name parts visible to four-name parts with it; how much a name explains follows how fully the set's word fixes it."
- **"E₂ is 0 for every scanned name":** there are 2 exceptions (item 2).
- **"A small, inconsistent excess for knots and age":** the excess is small but positive on every history within bins of i, and larger at width five (item 2). Report width five beside four, since the claim depends on the four-name scaffold.
- **The deletion reading:** see item 3.
- **"So, the direction's question":**
  - "S's own facts beyond four-name parts are all explained" happens at about 6.3 bits fixed, where E₄ nears 1 for any order (1b).
  - The informative point is E₂: about four fifths for busy old against little for the study's other orders at the cap.
  - Add that names chosen only by how fully S's word fixes them do as well (item 4).
- **Weighting:** "95% of the nearly fixed names are older than S" and "the 243 … explain a median 0.40" pool the scan's mix (40 names top by knots per history, then equal-weight draws). Name that weighting, or give the equal-weight counts (item 2).

**Wording.**
- "Knot" only, with no "junction": good.
- **"One step" and "one-step names":** the glossary allows "step" only as a named kind. Write "names one step apart from S" (steps apart counts co-knotted pairs) or "names sharing a knot with S".
- **"Run along other routes" and "run through its knots":** path language; replace as in item 3.
- **"Far set" and "farther":** "far" is a distance word. Say once what it counts (steps apart, or birth order), or replace it.
- **History labels** (A_15, T_14000002, W_8000007) appear without saying they are seeds of the late-kinds study's stored histories under each rule. Say so once.
- No unweighted "typical", "rare" or "likely" appears. "Mostly" and "largely" rest on the scanned mix.

## What I could not check

- I recomputed 25 of the 1,602 scanned names, on 5 of the 16 histories. For the rest I rely on the stored outputs, which my reader matched exactly everywhere I compared.
- I recomputed order points on T_14000002 (6 points) and the busy old order's first 7 points on T_14000002 and A_7000004. Every other order value I re-read from `out/*.json` without recomputing it.
- The orders by i ran on 2 histories, at E₂ and E₄ only.
- I did not rerun the pilot (given.py, `pilot/`) or check the instrument's statements from before the freeze (the 905 s timing, the W_8000000 values). I did not check the advisor's hand-computed bounds for the pilot histories.
- Whether S reads the name or the name reads S cannot be decided with these reads (1a).
