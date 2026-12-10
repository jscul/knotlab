# Referee report R1: GENERATORS-FIXED-20261210-001

(Independent referee: a Claude Opus subagent. Its write of this file was refused by the harness; the thread saved its
returned report here verbatim. Its code and outputs are in this folder; it imported none of the authors' modules and ran
every job under `prlimit --as=8589934592` on one or two cores.)

## Verdict: confirmed with fixes, with one claim refuted

- **Holds:** the chain results (and my exact checks go further than the record); the census, G3 and R1 numbers, which reproduce exactly; and L1, L4 and L7.
- **Refuted:** "W(H) is faithful exactly when H is three-part" fails at 7 names. With it falls the conclusion that making names into parts "can only ever produce the count's own shape again".
- **Smaller errors:** the line's state count on L blocks is 3^(L+1) − 1, not 3^L − 1. The stream rate mixes two readings. "About one bit" does not survive quantification. "Nothing can be separate" is false on the draws.

**Required fixes**

1. **R2 is refuted.** Replace "W(H) faithful iff H three-part" with the exact criterion: W(H) with parts of s ≥ 2 names is faithful iff H is faithful and every name can be left free (proved in point 7). Report the 7-name counterexamples.
   - Drop "can only ever produce the count's own shape again" and "Repetition, not a new layer" as general claims.
   - Fix the classification row, and remove "W(H) on 7 names" from "not run".
   - A6 and T9 still hold, since they are stated at 6 names.
   - The committed instrument states equality only at 4 and 5 names, where it is true. So this corrects the draft; the thread should judge whether it needs a docs/CORRECTIONS.md entry.
2. **Line state count.** It is 3^(L+1) − 1 on L blocks: 26, 80, 242, 728, … at L = 2, 3, 4, 5. The pilot's own record shows 242 at 4 blocks. The wrong count is in the frozen, committed instrument (and in the brief), so log a correction with verdict Not a block.
3. **Stream rate.** "About one stream in 7,600 faithful templates over both draws" adds two different readings:
   - the pilot's 3,797 (L = 4, open ends, every name used);
   - the frozen run's 3,799 (endless chain, windows of three).

   Read the frozen way, the pilot's draws give 7,362 faithful templates, 40 carriers and one stream. Over both draw sequences that is 1 stream in 11,161 window-faithful templates (49 carriers), under the uniform template weighting.
4. **"The seed adds about one bit."** Quantify it or reword it. Under the count of states:
   - the stream's seed removes 1.76% of states (0.026 bits);
   - the line's seed, placed mid-stretch, removes a share that vanishes with the stretch (0.12% at 10 blocks, 5.6·10⁻⁶ at 20).

   Say "one written knot (one choice)" instead.
5. **"Nothing can be separate or far."** Names at most three steps apart rule out "far", not "separate". On the draws, about half the order-only crossing additions imply two knots that share no name. Among the additions that imply anything, 4–10% (on 21 and 27 names) have an implied set that splits into two or more groups.
6. **L7 wording.** "Faithful stages are the closed consistent sets" is right only if "consistent" means "contained in some faithful stage". A closed, satisfiable set need not be faithful (5-name example in point 1).
7. **L5/L6 scope.** Windows of width W read only triples spanning at most W blocks. The census also never reads backwards. The "every span" statements need the transfer-power argument: boolean powers of the transfer matrix are eventually periodic, so every span reduces to finitely many gap classes. L6's "copies of finitely many patterns" is exact for triples of bounded span; for unbounded spans the right statement is eventual periodicity of the gap classes.
8. **Words.**
   - "Octahedra" names the program's object K(2,2,2) with a three-dimensional word. Use the classical name at most once, marked as the literature's.
   - "Line" ("A line of copies", "all nine connected lines", "the 14 lines") is a spatial word for a program object. Use "fuse" as agreed with the advisor, or "copies each implying the next".
   - "All of it lies inside one whole" is undefined.
   - "15% to 23% bringing none" is the pooled share (22.6% at 21 names, 15.1% at 27). Say "pooled"; the per-draw ranges are 12–33% and 9–22%.
   - The title's "the structure is one knot of its three parts" holds only by part majority (or unanimity). Say so.
   - Unanimity gives the six mixed words on every three-part stage with a knot, by definition. Say it carries no information about the count.
   - "Distance" is unqualified throughout. Say once that it means blocks apart.
9. **The gun picture.** A gun builds its stream in an empty medium. Here the medium is supplied and already holds every inclusion Mono(copy_k) ⊆ Mono(seed). Either qualify "This is the fixed structure's counterpart of a gun's stream" in the same sentence, or call it a carrier of one written choice.
10. **Bootstrap link.** Pasch completion is not K(2,2,2)-bootstrap percolation. That rule adds a triple when the other seven are present; Pasch completion adds four triples from four. The exact classical object is the Pasch configuration and its trade (design theory). Bootstrap percolation and weak saturation are an analogy at most. This wording is in the instrument and the hivemind, not the finding.
11. **Claims the record can upgrade** (all verified exactly here):
    - The stream needs its seed for every copy on the two-way endless chain, not only on 5 or 6 blocks.
    - The stream implies nothing else and loses no word at any span.
    - On the endless line exactly three implied triples need the seed: the joining triples next to it.
    - On the line and on all nine carriers, the seed is itself implied by its products. The stream's copies do not imply its seed.

## Numbered points

### 1. L1, L4, L7: all correct

**L1.** The states of S + t are the states of S outside Mono(t), so u is implied iff Mono(u) ⊆ Mono(t). Writing the implied triples removes no state. Every other triple keeps a one-colour word, so by the flip it keeps both, and with the hypothesis it keeps all six mixed words. Nit: the "implies iff Mono(u) ⊆ Mono(t)" part does not need the order-only hypothesis; only the faithfulness of S + t plus the implied knots needs it.

**L4.** Checked by hand, and by enumeration at (2,2,2), (2,2,3), (2,3,3), (3,3,3), (2,3,4), (2,2,5), (3,3,4) and (4,4,4) (`lemmas_check.py`).
- The state counts are 18, 26, 34, 42, 50, 74, 58 and 90, equal to 2(2^p+2^q+2^r−3) every time.
- Every stage is faithful, every knot is implied by the others, and no triple can be added.

The case of three names in one part, which the record left to enumeration, has a short proof. Take x, x′, x″ in X with |X| ≥ 3. Any state with Y mixed has X and Z uniform, so (x, x′, x″) is one-colour there. Adding it removes every such state, so (x, y, y′) loses its words with y ≠ y′. This needs |Y| ≥ 2.

**L7.** The proof is correct by hand. Checks:
- 5,330 closed subsets of random faithful stages on 6 and 7 names: all faithful.
- 166 intersections: all faithful.

Counterexample to the wording: K = {(0,1,2), (0,3,4), (1,2,4), (1,3,4), (2,3,4)} on 5 names is closed and satisfiable (10 states) but not faithful. Names 3 and 4 always differ, and three knots show only four words (`l7_example.py`).

"Every crossing addition to a three-part stage is order-only" is correct: on a split, non-crossing triples always show eight words, so the closure adds only crossing triples.

### 2. L5/L6: the endless chain read from windows

**Exact when every block state extends both ways?** Yes, for triples inside the stretch read. The census recursion is exact going forward: after step 0 it depends only on the block states reachable at block k, r_{k+1} = r_k·M.

**Decided once the window set repeats?** Yes for triples inside windows, no for triples spanning more blocks, and the census never reads backwards.

I decided every span through gap classes of M^d (`chainlib.py`, `chains_check.py`).

**Stream** (index 5, period 2; its transfer graph is not aperiodic):
- The bare chain is faithful at every span (9,796 gap-class triples).
- The seed implies exactly (y_k, w_{k+1}, x_{k+2}) for k ≥ 0 and nothing else, among 492,003 triples covering every gap class within ±36 blocks.
- No mixed word is lost on any triple, backwards included.

**Line** (index 3, period 2):
- Faithful at every span.
- The seed implies exactly the block triples t_k (k ≥ 1) and the joining triples (a_k,b_k,b_{k+1}), (a_k,c_k,a_{k+1}), (b_k,c_k,c_{k+1}) (k ≥ 0).
- Nothing is implied backwards and no word is lost.

**Census templates:**
- All 3,799 window-faithful templates are faithful at every span.
- The 9 carriers, on 6-block stretches: faithful, no word lost, and nothing implied that spans more than two blocks.
- A sample of 60 templates (2,547 seeds, 5-block stretches): no order-only seed implies a triple spanning four or more blocks. 24 seeds lose a mixed word on a long-span triple, which windows cannot see; none of them is a carrier.

L6 is right in substance. It is the classical finite-state fact (Lind and Marcus 1995). Its scope should be stated as in fix 7.

### 3. The stream: confirmed, beyond what is claimed

- Faithful at every span.
- Exactly one copy (y_k, w_{k+1}, x_{k+2}) for each k ≥ 0, and nothing else at any span.
- No word lost anywhere.
- The copies share no name.
- Each copy needs the seed on the two-way endless chain (`removal_endless.py`, exact). Chain plus all other copies (infinitely many) without the seed never implies copy k, for k = 0…5. The engine was checked against the seed's own implications (`removal_sanity.py`).
- The copies do not imply the seed.
- The copies are not nested: chain plus copy k does not imply copy k+1, for k = 0, 1, 2.

### 4. The line

- "Block i+1 one-colour forces block i one-colour, opposite": confirmed. The only predecessor of 000 is 111, and vice versa.
- **The state count is wrong.** Brute force and transfer counting give 3^(L+1) − 1 for L = 2…10.
- "Implies every later block triple and nothing backwards": confirmed at every span.
- "A sequence of K(2,2,2)s": confirmed for the closure. On blocks i and i+1, the closure is the complete three-part stage on {a_i,c_{i+1}}, {b_i,a_{i+1}}, {c_i,b_{i+1}}. The implied set alone is not.
- "Most implied triples are held by the others": confirmed. On the endless chain, 16 of 19 tested are held; only the three joining triples between blocks 0 and 1 need the seed, and the seed is held by its products.

### 5. The census (G1): reproduced exactly

Own code (`census_ref.py`), with the drawing rule retyped and my own reading.

| Seed 101, 20,000 draws | Count |
| --- | --- |
| Distinct templates | 14,689 |
| Extending both ways | 10,785 |
| Faithful on windows of three (all also faithful at every span) | 3,799 |
| Carrying | 9 |

- Every carrier repeats with period one, from block 1 (from block 2 for one template).
- Checked on 6-block stretches (22 carrying seeds): all faithful, no word lost, nothing implied backwards.
- Each carrier's implied set is one group reaching the last block, and every carrier is three-part.
- There are no streams.
- Most implied triples are held by the others, and the seed is held by its products.

### 6. Under the count (G3): reproduced exactly on all 250 draws

Own enumeration, own structural test, own Pasch closure and own near-half counts (`g3lib.py`, `g3_run.py`, `g3_compare.py`, `g3_summary.json`).

**Agreement with the record:**
- All 250 records of mk_21 and mk_27 agree exactly: states, structural and order-only counts, the full histograms, and the crossing counts.
- All 145 records of pasch_21 and pasch_27 agree exactly.
- Every draw is faithful.

**Numbers in the finding, all confirmed:**

| | 21 names | 27 names |
| --- | --- | --- |
| Structural crossing additions on three-part draws | 0 of 15,407 | 0 of 54,979 |
| Pooled mean implied per crossing addition | 6.60 | 11.96 |
| Median over draws of that mean | 6.32 | 11.39 |
| Pooled share implying nothing | 22.6% | 15.1% |
| Largest implied set | 112 (42% of unwritten crossing) | 193 (32%) |
| Draws not three-part: share order-only | 0.113 | 0.091 |
| Draws not three-part: mean implied | 2.77 | 3.59 |
| Pasch completion share, pooled | 61.6% | 52.5% |
| Pasch completion share, per draw | 43–94% | 31–81% |
| Near-complete halves, draws | 1.02 | 1.15 |
| Near-complete halves, random sets (authors' seed and mine agree) | 1.37 | 1.60 |
| Median ratio, draws to random | 0.73 | 0.70 |
| Draws below the random mean | 55 of 56 | 89 of 89 |
| Draws below it by two standard deviations | 51 | 88 |

- The single-name stages imply nothing.
- No three-part draw holds a complete Pasch half (145 draws).
- Steps apart: at most 2 on 211 of 250 draws, 3 on the other 39 (100 + 111 and 25 + 14). This is exactly as claimed.
- Name-disjoint implied knots and multi-group implied sets do occur (`disjoint_check.py`, three three-part draws at each size), which is why fix 5 is needed.

### 7. One layer up (R1) and W(H) (R2)

**R1 is confirmed.** On 111 three-part draws my readings match top_*.jsonl on every draw. Majority gives exactly the six mixed words on 94 of 111, and elsewhere a one-colour word in at most 0.19% of states. Unanimity gives six words on all; parity gives eight on all. 24 density sets agree with density_*.jsonl.

**R2: the census is reproduced at 6 names or fewer.**

| Names | Faithful, using every name | Three-part | W(H) faithful |
| --- | --- | --- | --- |
| 4 | 11 | 6 | 6 |
| 5 | 195 | 100 | 100 |
| 6 | 7,453 | 3,505 | 3,505 |

Brute force on 2n names agrees with the criterion below on every stage at 4 and 5 names and on 215 sampled stages at 6.

**Theorem (by hand, checked).** For parts of s ≥ 2 names, W(H) is faithful iff H is faithful and every name x can be left free: some assignment of the other names makes every knot avoiding x not-all-equal, and makes the other two names of every knot through x unequal.
- (⇐) The lifted states of H, plus the states with P_x free and the other parts uniform, give every triple its words.
- (⇒) Restricting the states of W(H) to one name per part gives exactly H's states. A state with P_x mixed forces every pair of x's knot-partners to differ.

Three-part implies every name can be left free; the converse fails.

**Counterexamples on 7 names.** Verified with numpy and, independently, in pure Python (`w_verify_pure.py`):
- H = {(0,2,5), (0,3,4), (1,4,5), (3,5,6)}: faithful (36 states), not three-part, and W(H) on 14 names is faithful (228 states).
- The consecutive triples on a ring of 7 names, {(i, i+1, i+2) mod 7}: faithful (28 states), not three-part, W(H) faithful (84 states). The same ring on 8 and 10 names behaves the same way.
- In a seeded random sample (`w_search7.py`: uniform random sets of 4 to 16 of the 35 triples, kept when faithful and using every name), 71 of 1,144 faithful stages on 7 names are like this.

The advisor's hivemind entry had already stated this "left free" criterion.

### 8. Reading, novelty and words

- **"The medium holds the far facts" is fair.**
- **"About one bit" is not fair as a measure** (`seed_bits.py`; fix 4).
- **The gun:** see fix 9. Each copy being brought by the source directly is true, and now verified on the endless chain.

**Novelty.**
- L5, L6 and the window recursion are classical one-dimensional subshift-of-finite-type and transfer-graph facts.
- L7 is a Scott information system (Scott 1982), once consistency is defined as in fix 6.
- W(H) is the classical blow-up. I did not search the literature for the "left free" criterion.
- Pasch completion is the Pasch trade, not K(2,2,2)-bootstrap percolation (fix 10).
- Against the program's prior work (FOLD, SHIFT-LOCK, COMMON-FOLD: carried facts on periodic not-all-equal bases, mostly through ties), the additions here are:
  - a medium with no ties (faithful);
  - knots as the carried facts, read through Mono inclusion;
  - a census of one-dimensional templates;
  - the removal classifier.
- Cite COMMON-FOLD beside FOLD and SHIFT-LOCK.

**Words:** see fix 8.

### 9. Scored predictions

My scores agree with the finding's table on every row.

| # | Outcome | Evidence |
| --- | --- | --- |
| A1 | Holds | 0 of 54,979 |
| A2 | Holds on the authors' reading | 6.3 and 11.4. Under the other reading (mean over all unwritten triples, all draws) it would fail at 0.72 and 2.25; the frozen text is ambiguous. |
| A3 | Holds | 42% and 32% |
| A4 | Fails | about 0.7 of random |
| A5 | Fails | 62% and 53% |
| A6 | Holds | 0 of 3,948 |
| A7 | Holds | 3/10/10 and 8/10/10; draws 127 of 145, not above |
| T1 | Fails | 0.24% |
| T2 | Fails | |
| T3 | Holds | |
| T4 | Holds | 9 of 9 |
| T5 | Holds | the stream now on the endless chain |
| T6 | Holds | 11.95 against 3.59 |
| T7 | Holds | |
| T8 | Holds | 55/56 and 89/89 |
| T9 | Holds | at 6 names only; fails at 7 |
| T10 | Fails as written | 7 of 10 sets but 2 of 10; "none at 1.5 times" holds |

## What I could not check

- The towers paragraph (TAKE-UP Theorem 3, T7^h, ONE-HELD's file).
- L2.
- The pilot's L = 4 reading itself. I re-read the same draws the frozen way instead.
- Long-span implications on all 3,799 templates (60 sampled).
- A literature search for the W(H) criterion and the Pasch-trade closure.

## Files

All in this folder:
- **Chains:** chainlib.py, chains_check.py/.json, removal_endless.py/.json, removal_sanity.py, line_misc.py, line_brute.py, seed_bits.py/.json.
- **Census:** census_ref.py, census_101.jsonl, census_pilot3.jsonl, classify_carriers.py, carriers_check.py, carriers_L6.json, window_miss.py, window_miss_test.json.
- **G3:** g3lib.py, g3_run.py, g3_21_*.jsonl, g3_27_*.jsonl, g3_compare.py, g3_summary.json, complete_halves.py, disjoint_check.py.
- **R1:** r1_check.py/.json.
- **W(H):** wlib.py, w_census.py, w_census_4/5/6.json, w_cyclic.py, w_search7.py/.json, w_verify_pure.py.
- **Lemmas:** lemmas_check.py/.json, l7_example.py.
