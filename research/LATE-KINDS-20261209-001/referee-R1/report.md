# Referee R1 report: LATE-KINDS-20261209-001

The harness refused the referee's write of this file, so the thread saved this report from its reply. The referee's scripts and outputs are in this folder; it committed nothing and edited no other file.

## Verdict: confirmed with fixes

Everything I re-derived with my own code matches the study:
- The reader is exact, and every stored kind list was reproduced set for set.
- The ρ values, held-pair denominators, slopes, generator counts, lasting shares, m\*, reach back and the stored causes all match.
- The frozen decision rule was applied as written.
- The finding's "self-similar against held by the first names is not separated" is honest.

The fixes are about wording and two design confounds, not the counts:
- **(i)** The title and lead say the rate is "set by how many times a set's age the stage has grown". The primary does not establish this, and its "nearer −0.68" verdict reverses under the read-clock scaffold and when any one of 5 histories is left out.
- **(ii)** "Bound to the start is excluded at both ratios" does not hold at r = 8.
- **(iii)** The tree-start arm cannot test late kinds free of the start, because its ratio thresholds lie inside the 203-name tree at every read.
- **(iv)** "Each needs knots reaching up to just below its own oldest name" is wrong as stated, and several quoted numbers come from the interim analysis.
- **(v)** The generator table's band labels are shifted by one factor of two.

## What I ran

I imported none of the study's modules. Each run had an 8 GB cap, one BLAS thread and at most 25 minutes, with one exception listed under "Could not check".

- **`ref_reader.py`, my own exact held-pin reader:**
  - It samples solutions with Glucose4 under fresh random phases.
  - It checks all apparent forced names and ties together, with one SAT query per round ("with a = 0, b = rel, some apparent relation is violated"), until that query is UNSAT.
  - It finds candidate triples by a random linear GF(2) projection of the columns to 64 bits.
  - It enumerates each candidate's words with blocking clauses, classes it by its missing words, and checks every 3- and 4-name part is free.
- **Other scripts:**
  - `compare.py`: compares my lists with the stored ones.
  - `ref_words20.py`: the 20-kind word check.
  - `ref_known150.py`: the 150-name known answer.
  - `ref_decision.py`, `ref_robust.py`, `ref_clock.py`: the decision and its robustness.
  - `ref_rest.py`, `ref_cause.py`: what a kind rests on.
  - `ref_readings.py`, `ref_wording.py`, `ref_selfsim.py`, `ref_tree.py`: the readings and the finding's quoted numbers.

## 1. The reader: confirmed exact

My reader read every held pin under both relations. Sets, classes and pair orientation match `out/read_big_A_<seed>.json` exactly, with nothing missed and nothing extra:

| History | 150 | 300 | 600 |
|---|---|---|---|
| seed 0 | 12 = 12 | 87 = 87 | 293 = 293 |
| seed 9 | | 10 = 10 | 54 = 54 |
| 7,000,004 (most kinds at 1,200: 5,009) | | 83 = 83 | 1,897 = 1,897 |
| 7,000,017 | | 145 = 145 | 1,084 = 1,084 |

At 1,200 I ran four reads, all exact matches:

| History | Pins read | Kinds (mine = study) | Late at r = 16 |
|---|---|---|---|
| seed 9 | random 300 held pins, seed 1209 | 4 = 4 | none |
| 7,000,004 | random 300 held pins, seed 1209 | 11 = 11 | none |
| seed 9 | all 3,997 held pins with both names ≥ 75 | 247 = 247 | 68 sets, 2 pinned parities (study: 2) |
| seed 0 | all 3,806 held pins with both names ≥ 75 | 1,460 = 1,460 | 214 sets, 10 pinned parities (study: 10) |

The last two reads re-read the primary's numerator at 1,200 in full for those two histories.

Why `read_pin` cannot miss or invent a kind under a read pin:
- Each forced and tied grouping is proved by SAT. Fixing a = 0 is sound because the global flip keeps every d_v.
- A forced parity is constant on every sampled state, so it always becomes a candidate.
- The hash is linear, then the columns are compared exactly.
- Every member triple is graded by its 32 words.
- Restricting to distinct free classes loses nothing, since a forced or tied name leaves a 3- or 4-name part constrained.
- `kind_of` demands the exact 24 words of one signed class, so it cannot list a non-kind.

Twenty listed kinds (10 late, 7 earlier, 3 under two-step pins), checked directly by their 32 words with Minisat22, are all the kind. Their stored word counts before, after and on their own knots all re-derive equal.

The known answer at 150, redone with my own code, holds: 1,099 of 1,099 on 196 histories at that time; the study's final run gives 1,121 of 1,121 on 202. At 150, 10% of KIND-RATE's sets (124 of 1,223) have a pin that is not held. That includes 27 of the 355 sets with every name ≥ 10.

## 2. The decision: rule applied correctly; two statements overreach

I recomputed every denominator from the histories (no mismatch at r = 16, 8, 4). The slopes match exactly: −0.3714 (r = 16) and −0.2719 (r = 8) over 300–1,200, and −0.0903 and −0.2280 over 150–1,200.

- **At r = 16, the nearest reading is fragile:**
  - The point is nearer −0.68 than 0 by only 0.062.
  - Leaving out any one of seeds 8, 15, 7,000,003, 7,000,021 or 7,000,026 gives −0.29 to −0.34, which is nearer 0. The full leave-one-out range is −0.42 to −0.29.
  - Whether the interval excludes 0 depends on the bootstrap draw. Over 20 bootstrap seeds of 2,000 draws, the upper end runs from −0.038 to +0.022, and half the seeds exclude 0.
- **The read-clock scaffold reverses the r = 16 verdict.** On the big arm alone (as the primary uses), the births clock gives −0.25 (−0.57 to +0.13). That is nearest 0, and −0.68 is excluded. The study's births clock gives −0.24, also nearest 0, but it pools the small arm at 150 and 300 (`rows_at`).
- **r = 8 decides nothing:**
  - Its cells hold 8, 15 and 20 pinned parities on 4, 8 and 11 histories; at 300, two histories hold 6 of the 8.
  - Leave-one-out moves the slope from −0.39 to +0.07.
  - Whether −1 is excluded flips with the draw. The interim analysis gave (−1.0015, 1.148); the final gives (−0.967, 1.063). The only cause is that all bootstraps share one generator, and the pooled C bootstrap drew more numbers once the small arm finished. Over 20 bootstrap seeds the lower end runs from −1.008 to −0.940, so 15% of seeds do not exclude −1.
- **`boot` drops draws that have a zero cell without saying so**, and fits those draws on fewer sizes (24 and 28 of 2,000 at r = 8).
- **"Bound to the start is excluded" holds only for the three-point fit at r = 16** (lower ends −0.70 to −0.66):
  - A flat late count per history gives −0.91 to −0.95, not −1, because held pairs above N/r grow ×1.88 and ×1.92 per doubling.
  - The late count per history is 55 → 98 → 119, slowing from ×1.78 to ×1.21. The 600 → 1,200 step alone gives −0.66 (−1.05 to −0.23), which includes a flat count.
  - In the sense of what a kind depends on, the kinds are bound to the first names: every cause holds a knot on a name below 10.

## 3. What a kind rests on: computations confirmed; three statements wrong as stated

I checked 15 representatives with Minisat22:
- Law A: 3 late at 1,200 with reach back 0; 3 late at 1,200 with reach back > 0; 2 late at 600; 2 early; 1 with m\* = 0; 1 with the largest gap; 1 at 150.
- One late kind each from T and D at 1,200.

For all 15:
- The full stage gives the kind.
- The own-and-later verdict and its word count equal the stored ones.
- Reach back c is verified at its boundary: the kind holds at c and fails at c + 1. For reach back 0, the kind fails once every knot holding name 0 is deleted.
- m\* is verified at its boundary: the kind holds at m\* and fails at m\* − 1.
- The stored old-first cause is reproduced exactly (same knot count, names and last knot) by my reimplementation of the described procedure: CaDiCaL cores, their union, then one deletion pass with the oldest knot first.
- Checked with Minisat22, each such cause misses the kind's 8 words, and dropping any one of its 49 to 717 knots loses the kind. So each is deletion-minimal; one pass suffices because the property is monotone.

The two corollaries are theorems, because a knot set inside the stage has at least the stage's words:
- **"Reach back 0 ⇒ every cause holds a knot on name 0"** always holds. It holds on all 15, and the stored data contain no violation.
- **"Every cause holds a knot with oldest name in [m\* − 1, oldest name)"** holds only when m\* ≥ 1. It fails for m\* = 0: law A has 513 such representatives, all with oldest name ≤ 8, all standing on their own and later knots. One example is 7,000,008, set [0, 13, 22, 31, 46].

Wrong as stated:
- **"Each needs knots reaching up to just below its own oldest name."**
  - Under law A, with oldest name ≥ 10, m\*/oldest has median 0.98, 5th percentile 0.81 and minimum 0.09.
  - For late kinds the gap between oldest name and m\* reaches 53 (7,000,032, set [211, 262, 334, 381, 502], m\* = 158). 15% of late law-A representatives have a gap above 4.
- **Reach back 0 is not universal.**
  - Among late big-arm law-A representatives, 215 have reach back 0, 66 have 1 and 11 have 2. The largest reach back is 4 under law A and 8 under W.
  - 804 of 6,308 law-A causes (13%) hold no knot on name 0.
  - The true, sharper bound: every late kind (all big arms) fails once the knots holding names 0–2 are deleted.
- **The finding's rest table uses interim figures:**

| Quantity | Finding (interim) | Final reads |
|---|---|---|
| Reach back 0, law A / T / W / D | 63% / 97% / 66% / 51% | 65% / 98% / 64% / 56% (3,178/4,865; 1,059/1,083; 183/286; 374/665) |
| Law-A representatives | "2,900" | 4,865 |
| Sets on names ≥ 10 standing on own knots | "0 of 39,000" | 0 of 44,301 |

Confirmed:
- No set with oldest name ≥ 10 stands on its own and later knots: 0 of 44,301 (law A), 16,123 (T), 398 (W) and 4,011 (D).
- 2,863 of 15,758 sets at 1,200 do stand on their own knots; all have oldest name 0–3 (one has 8).
- Every cause holds a knot on a name below 10.
- Cause sizes grow at fixed band.
- For carried kinds, cause medians are equal across the doubling (50/50, 81/81, 128/130), though only 60%, 39% and 21% are equal in exact size.

## 4. The readings

- **Generator table:** my recount equals the study's. The study's "new" (no N-set of the pinned parity was a kind at N/2) counts 2, 10 and 24 pinned parities as new that were present at N/2 on another set. Of the 119 late (r = 16) pinned parities at 1,200, 69 are new by the study's rule and 61 were absent at 600.
- **Lasting, 600 → 1,200:** 97.3% of all sets and 99.6% of late sets last. Of sets readable at 600, 78% are new at 1,200 (96% of late ones).
- **Gate:** refusal of old offers rises with the oldest name's age.
  - Big law-A arm, pooled: 88.1% when the oldest band is ≥ 4, against 70.7% when it is ≤ 1.
  - The big tally has no epoch, but within an epoch the gradient holds: +5 to +20 points in the small law-A arm at epochs 5–8, −14 at epoch 4, and +17 to +29 in T, W and D at epochs 9–10.
  - Reading (c1), that the gate refuses offers that would knot later names, is not supported: the gate refuses offers touching old names more.
- **Pin-read rates by the younger pin name's band** recompute equal (for example, 1,200, band 4: 196 of 16,734 = 11.7‰).
- **The arms are coded as the instrument says:**
  - T: my own regeneration of the tree start equals the stored start for all 12 seeds. Replayed through the archived gate (`bad_fan`, the only check a fresh birth meets), no tree birth is refused, so law A can grow this start.
  - D: the old third is a uniform member of a uniform distinct held pair, so its law is partners(x)/2P, the walk law's resting law. A small-stage simulation matches.
  - W: walk law, stop 1/2.
- **T has two confounds:**
  - N/16 and N/8 lie inside the 203 tree names at every read. Every late T pinned parity (10, 52, 116 at r = 16; 2, 17, 16 at r = 8) holds a tree name in each of its late sets, and 27 of the 116 at 1,200 have a late set wholly on tree names.
  - T's "150" read is the 203-name, 201-knot tree itself: `late_read.prefix` returns the whole start when the start already exceeds N names.
- **Knots per name** are nearly self-similar on all 32 big histories, as the finding says. By N/(v + 1) band, from 150 to 1,200: [2, 4): 7.9 to 6.9; [4, 8): 14.2 to 11.6; [8, 16): 19.0 to 17.7.

## 5. Fixes

1. **Title and "clock set by birth" overclaim.**
   - **Evidence:**
     - The primary does not separate the readings.
     - The read clock (big arm, r = 16: −0.25, −0.57 to +0.13) and leaving out any one of 5 histories reverse "nearer −0.68".
     - The finding's own pin-read table shows the rate at fixed band k rising with size from 150 to 1,200: ×2.0 (k = 2), ×3.4 (k = 3), ×6.3 (k = 4), ×3.1 (k = 5). That contradicts "depends little on the size itself".
     - That table bands the pin's younger name, while the title speaks of "a set's age".
   - **Fix:**
     - Retitle: "The five-name kind keeps forming as a history grows, on old names and later ones; every instance on names 10 and up rests on older names' knots (held pins, these growers)".
     - Replace the lead's rate passage with: "Per pin read, the rate rises steeply with the younger pin name's age ratio N/(s + 1) (about 60-fold from k = 0 to 6 at 1,200) and, at a fixed ratio, also rises with size (2- to 6-fold from 150 to 1,200 for k = 2 to 5). Whether the late rate per held pair holds or thins with size is not decided: the primary's nearer reading changes with one history left out and under the read clock."
     - Rename the section "Why the first names: rate by age ratio" and mark it as a reading.
2. **"Bound to the start is excluded at both ratios."**
   - **Evidence:** §2 (r = 8 depends on the draw; a flat count is −0.91 to −0.95; the last doubling includes it).
   - **Fix:** "Bound to the start (−1) is excluded at r = 16 by the 300–1,200 fit (lower end −0.70 to −0.66 over bootstrap seeds); at r = 8 the interval (−0.97 to +1.06) is too wide to decide, and whether it excludes −1 depends on the draw. The late count per history keeps rising (55, 98, 119) but slows; the 600 → 1,200 step alone does not exclude a flat count. In the other sense the kinds are bound to the first names: every cause holds a knot on a name below 10."
   - Score "the interval excludes 0 at r = 16" as undetermined (upper end −0.04 to +0.02 across seeds), not failed.
   - Give each bootstrap its own seeded generator, report zero-cell draws, and call r = 8 uninformative.
3. **"Not the start" is confounded by the tree's names.**
   - **Evidence:** §4.
   - **Fix:** "Under another start, a 200-birth tree on names 0–202, the kind also keeps forming and rests on the first names (reach back 0 for 98%, every cause on a name below 10). This arm cannot test late kinds free of the start at these ratios: N/16 and N/8 lie inside the tree at every read, and every late T pinned parity holds a tree name (27 of 116 at 1,200 wholly on tree names). T's 150 read is the 203-name tree itself."
   - In "The scaffolds": the reliance on the first names holds under both starts; the late rate's level and slope are not separated from the start by T. Drop "So the start sets the rate's level and timing, not whether the kind recurs or what it rests on".
4. **Reach back and m\* wording; stale numbers.**
   - **Evidence:** §3.
   - **Fix:**
     - Lead: "every one fails once the knots holding names 0, 1 and 2 are deleted (most already without name 0's), and typically needs knots holding names just below its own oldest name (median m\*/oldest 0.95 to 1; 5% below 0.81)".
     - Under the table: "When m\* ≥ 1, every cause holds a knot whose oldest name lies in [m\* − 1, oldest name); sets with m\* = 0 (oldest name ≤ 8) stand on their own and later knots".
     - Replace "across the whole age range older than itself" with "at both ends of the older range: on name 0 when reach back is 0, and just below its oldest name when m\* is near it".
     - Update to 65 / 98 / 64 / 56%, 4,865, and 0 of 44,301 / 16,123 / 398 / 4,011.
5. **The generator table's band labels are shifted.**
   - **Evidence:** the band is ⌊log₂(N/oldest)⌋. Band 4 is [N/32, N/16], band 3 is (N/16, N/8], band 2 is (N/8, N/4]. The row labelled "N/16 to N/8" (55, 120, 155 | 125) is band 4. The late-new count is 58 + 10 + 1 (oldest name exactly 75) = 69.
   - **Fix:** relabel the rows "10 to N/32", "N/32 to N/16", "N/16 to N/8", "N/8 to N/4", and add band 1 (1 new at 600). Change "names 150 and up, 35 of 36" to "names above 150, 35 of 36 (48 of 50 with name 150)".
6. **Reach attribution.**
   - **Evidence:** D/A at (1,200, 16) is 0.60 (0.31 to 0.97), which excludes 1; D has none at r = 8 at 1,200.
   - **Fix:** "The walk's locality lowers it most (W/A 0.15); weighting by knots alone also lowers it at 1,200 (D/A 0.60, 0.31 to 0.97; none at r = 8)."
7. **Read-clock scaffold line.**
   - **Evidence:** "stays excluded by the point values" is not an exclusion, and the study's births clock pools the small arm.
   - **Fix:** "Under the births clock (big law-A histories, as the primary) the slope is −0.25 (−0.57 to +0.13) at r = 16 and −0.36 (−1.11 to +1.08) at r = 8: nearest self-similar at r = 16 with −0.68 excluded. The N/r verdict 'nearer −0.68' is about the read clock, not the model."
8. **"The held pins carry the result at every size."**
   - **Evidence:**
     - Zero hits in 48,000 sampled two-step pins only bounds two-step late pinned parities below 21, 49 and 111 at 300, 600 and 1,200 (rule of three). Held pins give 55, 98 and 119.
     - At 150, two-step pins add 18 to 149.
     - KIND-RATE puts 10% of sets on pins that are not held.
   - **Fix:** say held pins carry most of the result at 150; from 300 up the two-step samples bound their late pinned parities only loosely (below about 21, 49 and 111). Add this to "Not shown".
9. **Non-kind word counts.**
   - **Evidence:** a forced parity that is not a kind misses at least the kind's 8 words, so it has at most 22 words. At 1,200 under law A, 54% have 22 words and 41% have 18–20; none is "short" of a kind.
   - **Fix:** "one flip-pair of words more constrained than a kind (22 words) or two to three pairs more (18 to 20)".
10. **Gate figures.**
    - **Evidence:** pooled refusal of old offers whose names all lie in the older half is 97.3% (A), 96.4% (D), 95.0% (T) and 92.9% (W); W at band 1, epoch 10 is 89.6%. For offers holding a name from the younger half it is 68–78%.
    - **Fix:** replace "95% to 100%" with these figures, and note that the big law-A tally has no epoch while within-epoch arms agree at epochs 5–10.
11. **The "Does it keep forming?" table mixes populations.**
    - **Evidence:** 210 histories at 150 and 300, 32 at 600 and 1,200, while the decision uses only the big arm.
    - **Fix:** add the big-arm ρ at 150 and 300: 11.8 and 16.3 (r = 16), 3.9 and 3.3 (r = 8).
12. **Cautions.**
    - The r = 16 threshold at 300 (name 19) lies inside the "first names (< 39)" by the instrument's own reason for dropping 150.
    - The pin-read cells at 150 for k = 4–6 rest on 1,360, 298 and 64 pin reads.

## Prediction scoring

I agree with the finding's outcome column, with these exceptions and caveats:
- **"Thread: interval excludes 0 at r = 16":** undetermined, not failed. It depends on the draw; 10 of 20 bootstrap seeds exclude 0.
- **"Thread: nearest −0.68":** holds as frozen (by 0.062), but reverses with one history left out and under the read clock.
- **"Advisor: T/A in [0.5, 2]":** fails (2.5), but it is confounded (fix 3) and was made for the 20-birth tree.
- **"Advisor: median reach back 0":** holds (65% of law-A representatives have reach back 0; 74% of late big-arm ones).

## Could not check

- **Full reads at 1,200:** I did not do a complete all-pin re-read at 1,200. I ran two random 300-pin samples and complete late-pin (≥ 75) reads on seeds 0 and 9; the other 30 big histories at 1,200 rest on the code argument and the matches at 300 and 600.
- **Arms not re-read:** I did not re-read the T, W, D or small law-A arms with my reader. I checked them only from stored data, plus one T and one D cause.
- **Causes:** I did not check the young-first causes or least causes.
- **Pre-freeze statistics:** I did not check the pre-freeze "share of a band's knots whose three pairs are each held again", or the non-kind word counts by band beyond the 1,200 law-A total.
- **Versions checked against:** `finding.md` as of 13:30 PT and `analysis.json` written at 13:27.
- **Compute-limit breach:** my first trial read (seed 0, reads 150 and 300, about 2 minutes) ran without a BLAS thread limit and used about 10 threads. Every later run used one thread, with at most two processes at a time.
