# Referee R1: COUNT-ONCE-20261210-001 (faithful stages counted once: which shape wins?)

**Verdict: confirmed with fixes.**

- **Exact parts.** The census reproduces exactly with independent code: same totals and identical row tables at 4 to 8 names. The one-name formula is proved.
- **The ladder.** Its identity, base and stopping rule are correct as coded, and the identity holds exactly on whole enumerated levels.
- **A second estimator at 12 names.** A chain weighted to visit every knot count equally, anchored only on the exact base, reproduces the 12-name family within about 0.5 bits. Its one-name part matches the exact count.
- **My own ladders** reproduce 15 and 18 names. At 24, 27 and 30 names they come out at or near the records' highest seed, never below their median.
- **Two-name stages**, which the ladder cannot reach, are bounded 7 and 25 bits below the family at 12 and 18 names.

The reading "the family with no common name outnumbers one-name stages at every n from 12 to 30" holds. The fixes concern:
- the precision of the 24–30 values (the medians are low);
- the rate at which the lead grows;
- several sentences of finding.md;
- the frozen predictions, which the finding does not score.

Nothing imports the authors' modules. rladder_bank.py imports the archived gate (`growth.ModelBank.check`), as the brief allows.

## 1. The census

**Own code** (census.c, a pruned search in C, about 24 s at 8 names). It differs deliberately from census_shape.py:
- name 0 is fixed, not name n−1;
- triples are decided in colex order;
- a name is pruned as soon as its last triple is passed;
- τ is computed exactly, not capped;
- single-write is tested by one-at-a-time peeling.

| Names | Faithful, using every name | τ = 1 | τ = 2 | τ ≥ 3 | Single-write |
|---:|---:|---:|---:|---:|---:|
| 6 | 7,453 | 4,593 | 2,860 | 0 | 7,438 |
| 7 | 558,897 | 192,122 | 364,210 | 2,565 | 556,272 |
| 8 | 88,625,019 | 15,098,244 | 63,854,000 | 9,672,775 | 87,926,069 |

**Against the records:**
- Every total is identical.
- The row tables (knots, τ, busiest name, pair-joined, single-write) are identical at 4 to 8 names (census_compare.json).
- Shares at 8 names: 0.1704 / 0.7205 / 0.1091.
- Pair-joined by τ at 8 names: 14,930,020 / 40,894,770 / 4,195,800, identical.

**The 8-name spot check** became a full recount, so nothing was sampled.

**New at 8 names:**
- 87,926,069 stages are single-write. The other 698,950 (0.79%) hold a self-implying set, so P4's "under 4% at 8" holds.
- 35 stages have τ = 4 (8 knots, busiest name in 3, not pair-joined, single-write). The records' "τ = 3" at 8 names therefore means τ ≥ 3.

**The gate used below** (gate.c, all allowed states as bitsets):
- It recounts 6 names exhaustively over all 2^20 sets of triples (7,453 faithful, 7,438 single-write).
- It agreed with the archived gate on all 900 random stages tested at 9, 12 and 15 names.
- At 6 names, adds and removes join all 7,438 single-write stages, and the swap pieces of each level equal out/moves_6.json.

## 2. The one-name formula

**Proof.**
- Take a one-name stage with common name y. Its knots are (y,a,b) for the pairs of a set P of pairs on the other n−1 names, with every name in some pair.
- Read states with y = 0 (up to the global flip). Knot (y,a,b) then says "a or b is 1". So the allowed states are those whose 0-names other than y hold no pair of P.
- A knot (y,a,b): the 0-sets ∅, {a}, {b} give 11, 01 and 10 on (a,b). With the flip, these are its six words.
- A non-knot (y,a,b): {a,b} is an allowed 0-set, which adds 00, so all eight words show.
- A triple (a,b,c) without y: the 0-sets ∅, {a}, {b}, {c} and their flips give all eight words.
- So **every one-name stage using every name is faithful**, whatever P is.
- A stage has two common names {y,z} only when it is the n−2 knots (y,z,x). There is one such stage per pair, and it is counted twice.
- Inclusion–exclusion on idle names then gives N1(m) = n Σ_k (−1)^k C(n−1,k) C(C(n−1−k,2), m) − C(n,2)[m = n−2], valid for n ≥ 4 (at n = 3 it gives 0, not 1).

**Checks:**
- N1(m) equals the census's τ = 1 count at every m at 4 to 8 names.
- The totals n·g(n−1) − C(n,2), with g(k) = Σ_j (−1)^j C(k,j) 2^{C(k−j,2)}, give 4,593, 192,122 and 15,098,244.
- In log2 they give 58.57, 94.90, 140.17, 194.39, 257.58, 329.75 and 410.91 at 12 to 30 names, as recorded.
- Every one-name stage is single-write: the state with only y, a and b at 0 meets every other knot, so no knot is implied by the rest. This matters for point 4.

## 3. The ladder

**Identity and code.**
- Counting the pairs (T, T+t) from both sides gives N(m)(N−m)a(m) = N(m+1)(m+1)r(m+1) exactly, for even averages over whole levels.
- Here removable means "not implied by the rest, and leaving no name bare". A knot that is not implied can be removed and the stage stays faithful.
- ladder.py does this correctly:
  - add_share tests uniform unwritten triples with the archived gate (prefix m is correct);
  - removable_share uses the SAT implied-knot test plus the bare-name test;
  - the logN update matches the identity.
- The base n!/(6^{n/3}(n/3)!) is exact (15,400 at 12 names).
- Stopping 15 bits under the best level drops under 2^−13 of the family.
- Minor: each level is seeded with seed + m, so the three seeds reuse random streams at shifted levels. They are not fully independent streams.

**Exact checks on whole levels:**
- **12 names, level 5, enumerated** (ex_level.c): 32,501,700 stages and 3,326,400 (stage, removable knot) pairs. This equals 15,400 × 216 × a(4) with a(4) = 1.
- **9 names:** valid adds from level 4 = 8,685,180 = removable pairs at level 5.
- **7 names:** 267,890 both ways.

**The first rung, exact at every size.**
- Every set of n/3+1 triples that covers all names is faithful. This was enumerated at 9 and 12 names.
- For larger n, such a set splits into parts on disjoint names. Each part has at most 4 knots, every part shape already occurs at 12 names, and a stage is faithful exactly when each part is.
- So N(n/3+1) = Σ_j (−1)^j C(n,j) C(C(n−j,3), n/3+1) exactly.
- The records' error on this one rung (first_rung_exact.json), by size:

| Names | Records' error, bits |
|---:|---|
| 12 | −0.02, −0.28, −0.02 |
| 15 | +0.19, −0.25, +0.11 |
| 18 | +0.30, +0.02, −0.01 |
| 21 | +0.12, +0.23, +0.35 |
| 24 | −0.18, +0.23, +0.57 |
| 27 | +0.99, +0.90, +0.82 |
| 30 | +0.69, +2.10, +0.52 |

- The rung where few knots are removable carries up to 2 bits by itself. It could be replaced by the formula.

**The 7- and 8-name validation** (against my census's single-write counts, level by level):
- **7 names:** within ±0.48 bits at every level. Total 19.06 against 19.085.
- **8 names:** total 26.56 against 26.39. The 26.40 quoted is all stages; the ladder counts single-write ones.
  - At 4–10 knots it runs 0.0 to +0.68 bits above the whole level. That is +0.5 to +1.2 above the level's two-name part, so "follows the two-name stages within 0.7 bits" holds only against the whole level.
  - From 11 knots, after it switches to one-name stages, it runs −0.76 to −1.88.
  - Its error is therefore not of one sign.

**A second estimator at 12 names** (muca.py).
- A chain over knot counts by adds, removals and swaps, weighted so every count is visited equally (the literature's Wang–Landau/multicanonical method). It is anchored only on N(4) = 15,400.
- Run 1: window 4–40 knots, 128M production steps, 24 passages between the ends. Run 2: window 4–34, 143M steps, 61 passages. So it crosses between families.
- **Exact checks:**
  - Level 5: 24.91 and 24.97 against 24.954.
  - Where one-name stages are most of the level, (one-name share) × N(m) against the exact N1(m) is +0.14 to +0.21 bits (run 1, 26–40 knots) and −0.42 to −0.48 (run 2, 27–34 knots).
- **Totals at 12 names, single-write** (run 1 / run 2):

| Class | Run 1 | Run 2 |
|---|---:|---:|
| τ ≥ 3 | 67.32 | 67.39 |
| τ = 2 | 60.10 | 60.20 |
| τ = 1 | 58.77 | 58.12 (exact 58.57) |

- **Level by level, its τ ≥ 3 part matches my ladder within 0.03–0.23 bits.** Examples: 64.84 / 64.92 at 18 knots, 53.64 / 53.72 at 28, 48.18 / 48.21 at 30. This includes levels where one-name stages are most of the level and the ladder samples none.
- So at 12 names the ladder sizes the τ ≥ 3 part of each level correctly. The N1 flags (T6) mark a family that is not the whole level, not a wrong count.

**My own ladders** (rladder.py: own swap chain and own gate; rladder_bank.py: same chain with the archived gate):

| Names | Records, three seeds | Referee | One-name, exact |
|---:|---|---|---:|
| 12 | 66.51, 66.76, 67.07 | 67.42, 67.52, 67.36 (burn 20,000, 300 samples every 200 swaps, add share over every unwritten triple); 67.43 with the archived gate; second estimator 67.32 and 67.39 | 58.57 |
| 15 | 110.09, 109.04, 108.76 | 109.73 | 94.90 |
| 18 | 161.65, 160.86, 160.43 | 160.43, 161.25, 160.40 (burn 10,000, 200 samples every 150 swaps, 80 add tests) | 140.17 |
| 24 | 282.69, 282.67, 288.67 | 288.29, 287.08, 287.69 (archived gate, about 2.5× the records' swaps and add tests) | 257.58 |
| 27 | 353.83, 370.31, 365.10 | 367.63 (its first rung is −1.48 against the exact count, so about 369.1 corrected) | 329.75 |
| 30 | 449.22, 442.47, 442.43 | 455.66 | 410.91 |

Peak knot counts, referee against records:
- 12 names: 18 (records 17–18);
- 18 names: 38–41 (40–44);
- 24 names: 77–80 (62, 63, 82);
- 27 names: 109 (103–108);
- 30 names: 134 (122–134).

**What the seed spread at 24–30 says about precision.**
- **It is not one-level sampling noise.** It builds up over the long run of levels near the peak where a(m) is 0.02–0.05 and swap acceptance is 2–5%. There each level's chain replaces only about as many knots as the stage holds, so the stage and its estimates carry over from level to level and their errors add up.
- **Where the bits come from.** In the records, the levels after a(m) first falls below 0.06 hold 6–13 bits of the family at 24 names, 20–32 at 27 and 29–39 at 30. That is where the seeds part, and the first rung adds up to 2 bits.
- **So a single record is good to roughly ±5–10 bits at 24–30, not ±1.**
- **More sampling moved the estimates up, not down.**
  - My three 24-name runs agree within 1.2 bits, about 5 bits above the records' two low seeds and within 1.6 of the highest.
  - At 27 I sit between the records' two upper seeds.
  - At 30 I sit 6.4 bits above the highest record.
  - At 12 the second estimator sits 0.3–0.9 above the records.
- **This does not threaten the reading.** Every run, the records' and mine, leads the exact one-name count by at least 24 bits at 24–30 names. It does mean the medians understate the lead, and the 24–30 trend cannot be read to better than about 10 bits.

## 4. What the ladder can miss

**Two-name stages.** I counted them directly with a ladder confined to R01: stages whose every knot holds name 0 or name 1.
- The identity is exact in R01, because R01 is closed under removals and under adds of such triples. Its base is (n−3)!!·(2^{(n−2)/2} − 2), and I checked every base shape is faithful.
- **Validation:**
  - At 8 names: 22.76 against the exact 22.81 (census_two.c), within 0.07 bits at every level.
  - At 12 and 18 names the chain passes by itself from two-name into one-name stages. At high levels it meets the exact count of one-name stages on name 0 or 1 within 0.1–0.4 bits at 12 and 0.1–0.5 at 18, after 40–90 rungs. This is also a strong check of the ladder method at 18.
- **Result:**
  - R01's two-name part is 2^54.3–54.5 at 12 and 2^126.7–128.5 at 18.
  - Every two-name stage lies in some such pool, so all two-name stages number at most C(n,2) times that: ≤ 2^60.6 at 12 (the second estimator measures 2^60.1) and ≤ 2^135.7 at 18.
  - That is 7 and 25 bits below the family.
  - At 12 names two-name stages outnumber one-name stages (60.1 against 58.6). At 18 the bound is below the one-name count.
- A guessed larger construction (names 0 and 1 each knotted with pairs across one split of the rest) is mostly not faithful (two_bipartite.json).

**One-name stages plus extras** are two-name stages inside R01, so they are counted above.

**Stages holding a self-implying set** are not counted above 8 names (0.20%, 0.47% and 0.79% at 6, 7 and 8). All of them have τ ≥ 2, because one-name stages are single-write. So they can only add to the side with no common name. They cannot reverse the comparison, but they could change which shape wins, and nothing here measures them.

**Other τ ≥ 3 families the chain never enters** are seen only at 12 names, by the second estimator. Any such family also has no common name. My own count-once chain (adds and removals, same law as sampler.py) gives:
- **From one-name starts at 12 and 15 names** (four seeds each), it leaves the one-name stages within 2,000–88,000 steps. It settles at mean 18.2–18.3 and 28.5–28.8 knots, the ladder's peaks.
- **From one-name starts at 18 names**, two of three seeds left within 200,000–341,000 steps. Their second halves were 99–100% τ ≥ 3 at mean 41.1–41.6 knots. One seed did not leave in 2M steps.
- **From sparse starts** it settles at 18.2–18.3 (12 names), 28.4 (15) and 42.2 (18).
- So "never leaves" (finding, at 16 and 20 names) describes run length; at 12–18 names the one-name stages are not a closed trap.

**The authors' post-hoc two-name runs** use a single start shape. I did not rerun them; the R01 counts replace them at 12 and 18.

## 5. The reading

**Supported to 30 names.**
- One-name stages are most of the faithful stages only at 4 to 6 names. They are 34% at 7 and 17% at 8.
- At 12 names, checked exactly at both ends by the second estimator, they rank third: τ ≥ 3 is 2^67.3, two-name 2^60.1, one-name 2^58.6.
- From 12 to 30 names the family with no common name leads by 8.8 to 44.8 bits on my runs (8.2 to 35.3 on the records' medians).
- The lead grows, but not by "about a bit per name": the records' medians give 1.4 bits per name by least squares (about 2 from 12 to 21), and my better-sampled values give about 2.0 from 12 to 30.
- The finding's observation that log2 of the family sits close to C(n,2) weakens accordingly. The excess grows from +1.4 at 12 to +12 at 24, +17 at 27 and +21 at 30 on my runs (+0.8 to +14 on the records).

**Large n.** Nothing here decides sizes far beyond 30, and the finding says so.
- The intersecting-families analogy (Balogh, Das, Delcourt, Liu, Sharifzadeh 2015, on counting intersecting families; cited from memory) does not carry over directly. Faithful stages need not be intersecting (n/3 disjoint knots are faithful), and the winning family has τ ≥ 4 or 5.
- If log2 of the family keeps outgrowing C(n,2), as it does to 30, the one-name share tends to 0, not 1, against P7b. That is an extrapolation of estimates.
- No proved lower bound exceeds the one-name count; the advisor's 2^{n²/3} is below it.

**Fixes to finding.md.**
1. **Title and "dominate only at small sizes":** one-name stages are a minority from 7 names, not "beyond 8".
2. **"τ ≥ 4 at almost every level" is false at 12 names.** There, 52% of the records' samples have τ = 3 (and 1.6% τ = 2). It is true from 15 names: τ ≥ 4 in 96% at 15, 99.9% at 18, and all samples from 21. My reads at 18 show τ ≥ 5 at the peak.
3. **"Outnumbered by 2⁸ to 2³²":** the medians give 2⁸ to 2³⁵ (35.3 at 27).
4. **The 24–30 values:** say they are lower estimates good to about 10 bits; better-sampled runs give 287–288 at 24, 367.6 at 27 and 455.7 at 30. Replace the sampled first rung with the exact formula (errors up to 2.1 bits).
5. **The lead grows** at 1.4 (medians) to 2 (better sampled) bits per name, not about 1.
6. **8-name validation:** the ladder ran up to 0.68 bits above the whole level before its switch, and the total should be compared with 26.39 (single-write).
7. **8-name census column "τ = 3"** should read τ ≥ 3 (35 stages have τ = 4).
8. **"Two-name stages do not form a separate trap":** cite a direct count instead of one start shape, and add that two-name stages outnumber one-name stages at 12 names.
9. **"Never leaves"** (16 and 20 names) is a run-length statement. At 12–15 names the chain leaves within thousands of steps, and at 18 two of three seeds left.
10. **Score the frozen predictions:**
    - T1 holds.
    - T2 holds (Spearman 0.93, higher with the better-sampled values).
    - T3 fails: spreads 1.33, 1.22, 6.0, 16.5 and 6.8 bits at 15, 18, 24, 27 and 30.
    - T4 fails at 24 on the records (0.109); the better-sampled peaks give 0.134–0.150 at 24–30.
    - T5 holds loosely (0.181 → 0.183 from 27 to 30 on the records).
    - T6 fails at 12 and 15 (16 and 10 flags); by the second estimator these mark a family that is not the whole level, not a wrong count.
    - P5 holds (131.6 knots, busiest share 0.158).
    - P5b fails: 128.5 against 131.6, a 2.4% difference.
    - P6 and P7c fail at every size; P7's minimum-then-rise is not seen to 30; P7b is not supported to 30.
11. **Words:**
    - "graph(s)" appears four times in finding.md; the glossary allows a classical name at most once. Suggested: "sets of pairs on k names with no idle name (the literature's graphs)".
    - "star" appears once, marked as the literature's; "hub" does not appear.
    - I found no words from a space of two or three dimensions in finding.md or instrument.md.

## Could not check

- **21 names:** I ran no ladder there.
- **24 to 30 names:** three, one and one runs, better sampled than the records but not converged. Whether more sampling raises them further is unknown.
- **Whole levels above 12 names:** no estimator sees them. Other τ ≥ 3 families and stages holding a self-implying set are uncounted above 8 names; both could only add to the side with no common name.
- **Not rerun:** the authors' 30-name global sampler (P5) and their post-hoc two-name runs. I read them from the records.
- **Sizes far beyond 30:** nothing measured here bears on them.

*Saved by the thread from the referee's reply (its own write of this file was refused).*
