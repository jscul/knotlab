# Referee report R1: FIVE-LEAST-20261209-001

The harness refused the referee's write of this file, so the thread saved this report from its reply. The referee checked the finding as revised while it worked (with the "Least inside" link, the exact bounds and "12 to 19 names").

**Verdict: confirmed with fixes.**

I recomputed all the main numbers with my own code, and they hold:
- **Least sizes:** 10 names for eq_same, 11 for eq_opp and neq.
- **Fewest ordered knots on those sizes:** 13, 14 and 14.
- **Attachability** of every fewest-knot ordered stage.
- **The classes:** the three signed classes are the whole of the kind.
- **The native sets I sampled:** 31 of the 219.
- **The short-history counts:** 3,200 histories regrown, and the aggregate tallies match exactly.
- **The 30 sets the sample found, and their causes.**

None of the fixes below changes a headline number. Fixes 1 to 3 correct statements that are false or misleading as written. The rest are wording, weighting or a missing citation.

## Fixes

1. **"Why most stages have no order" is false on 11 names as written.** The finding says the unordered 11-name stages, like the 22 on 10 names, "have a knot that shares no pair with the rest". That holds on 10 names: all 22 have a lone knot. On 11 names it does not:

   | Unordered 11-name cell | Unordered stages | With a lone knot |
   |---|---:|---:|
   | eq_opp | 1,178 | 908 |
   | neq | 1,015 | 739 |
   | eq_same (cut cell) | 4,798 | 3,884 |

   The others split into pieces of two or more knots each, for example 5 + 12 or 4 + 13 knots. The true statement is that these stages "fall into pieces that share no pair". That is what `check.py`'s `pair_joined` tests.

   I confirmed with my own order search that the 10 joined stages (6 eq_same, 4 neq) have no order.

2. **"On 12 names … the fewest knots found there is 16" is wrong as a fewest** (the "Past the least size" bullet, and the prediction row "A 12-name ordered stage with fewer knots than on 11").
   - Any 11-name stage with an unused twelfth name is a 12-name stage, so 12-name stages with 13 knots exist trivially.
   - My encoding also found a 12-name eq_opp stage that uses all 12 names with 13 knots: (0,1,11), (0,2,9), (0,2,10), (0,3,10), (1,7,8), (2,6,11), (2,8,10), (3,4,5), (3,5,11), (3,8,10), (4,5,6), (4,7,10), (5,9,11).
   - I checked it by brute force: it is faithful and holds eq_opp on (0, 1). It has no pair-rule order and falls into pieces.

   The 16 is an artefact of where the capped enumeration stopped. The fewest on 12 names is at most 13. The lead's "The other two classes need 11 names and 14 knots" must therefore be scoped: 14 is the fewest ordered knots **on 11 names**. An ordered 12-name stage with 13 knots is not ruled out.
   - The authors did not run this.
   - My two runs enumerating every 12-name stage with at most 13 knots and every name used (eq_opp and neq, full symmetry clauses) found nothing in about 19 minutes each and were stopped, so they settle nothing.
   - For eq_same I can add one result: every 11-name stage with at most 12 knots and every name used is unordered. There are 894 such stages (77 up to renaming), so 13 is also the fewest ordered knots for eq_same on 11 names.

3. **"Nothing on these stages forces the three-name exclusive-or by itself, so the kind is not a copy of a knot" gives the wrong reason.**
   - No faithful stage can force a three-name exclusive-or, because that triple would keep only 4 words. Every part of the kind is free by definition anyway.
   - The real difference from the lift: put d_i = x_i ⊕ a. The lift's six names miss the words whose three distinctions are all equal (a knot's not-all-equal fact, 2 of 8 patterns). Here, given the sign, d_1 ⊕ d_2 ⊕ d_3 is fixed, a parity that rules out 4 of the 8 patterns.
   - Please state it that way.

4. **Counts "under the symmetry clauses" need their weighting named, and the counts up to renaming given.** My orbit counts:

   | Cell | Under the clauses | Up to renaming | Ordered (clauses / renaming) | (0, 1) held | A pair knotted with both 0 and 1 |
   |---|---:|---:|---:|---:|---:|
   | eq_same, 10 names | 32 | 16 | 10 / 5 | — | — |
   | eq_opp, 11 names | 7,040 | 2,471 | 5,862 / 2,035 | 2,412 (34%) / 1,396 of 2,471 orbits (56%) | — |
   | neq, 11 names | 7,197 | 3,549 | 6,182 / 3,070 | — | 7,182 / 3,534 |

   - For the eq_opp 11-name fewest-knot ordered stages, 2 of 6 orbits are attachable on every held pair.
   - Scoring of the "(0, 1) held on at least 90%" row stays "fails" under either weighting. But a fraction of lex-reduced stages is neither a fraction of labelled stages nor of stages up to renaming, so say which one is quoted.

5. **The stalled histories are vacuous.** In all 3,200 histories I regrew, every stalled history stopped after 3 births on 4 names: 1,325 law-A histories and 91 walk-law histories. They cannot hold any five-name set.
   - "No stalled history holds the kind" is true, but it carries no information.
   - The stalled-row 95% bounds in `analysis.json` should be dropped or marked as vacuous.

6. **Two smaller wording fixes in Leg 3.**
   - **"Unread"** is a sticky rule, not "more than 10⁶ states at that read". A read is unread when the write-order state list passed 10⁶ after any write up to it. For example, walk seed 3,000,010 has 917,200 states at birth 60 and is still unread.
   - **Names at the birth-60 read.** Under law A it is about 25 names (mean 25.4, range 15 to 36, over the 577 growing histories of seeds 2,000,000 to 2,000,999), not "about 30". The 14 histories that hold the kind have 24 to 32. About 31 is right for the walk law.

7. **"Grow it from one knot in 13 writes."** In the pair-rule order this is the start knot plus 12 writes. It is 13 writes as an attached pattern on an entrance pair. Say which is meant.

8. **Known mathematics: cite once.** I am recalling this from memory, not from a reference, so please verify it before citing. Every Boolean relation that is closed under the global flip is primitive-positive definable from not-all-equal (Post's lattice, co-clone IN2; Böhler, Reith, Schnoor and Vollmer, "Bases for Boolean co-clones", 2005, give NAE³ as its base). If so, the existence of some stage whose five names read the kind (faithfulness not required) is classical. What the study adds is faithfulness, the least size, growability and attachability. This is not a block.

9. **`analysis.json` `sets_per_100_births`** divides only by histories that hold a set. The finding now says so. The corrected values over all census histories are 4.85 for law A (212 sets over 4,374 births on 8 histories) and 0.177 for the walk law (7 over 3,965 on 8). Replace them or remove the field.

10. **Exact least causes for the sample's 30 sets** (this fills part of the "Not shown" line). Searching every induced sub-stage up to 12 names:
    - No set has a cause on 11 names or fewer.
    - The eq_same set on seed 2,006,939 has a least cause of exactly 12 names.
    - Each of the other 29 needs at least 13.

    This confirms and strengthens "no least stage inside".

## What I checked (own code; nothing imported from the authors' modules)

1. **The classes** (`ref_classes.py`, `classes.json`).
   - **The kind is exactly the three classes.** Over all 65,535 nonempty flip-closed word sets on five names, the sets satisfying "a sign of some ordered pair makes x ⊕ y ⊕ z a function of (a, b), and every four-name part is free" are exactly the 40 images of the three classes: 10 eq_same, 10 eq_opp, 20 neq. No image belongs to two classes, and every such set has 24 words.
   - **"Exactly 24 words" is the kind with every part free.** For each class, among the flip-closed subsets of its 24 words, only the full set has every four-name part free.
   - **The reader cannot skip a kind set.** Each class's word set is a reader candidate only through its own pair. So `kind_sets` caching a candidate as "other" cannot hide a kind set met through another pair.

2. **The least stages** (`ref_enc.py`, `ref_stages.py`). My encoding is the explicit-state formulation written independently: identical clause counts without symmetry clauses (6,044 at 9 names, 16,492 at 10). I used CaDiCaL 1.9.5 (the authors used 1.5.3) and my own lex-leader on the outside names only.
   - **Nulls without symmetry clauses:** eq_same is unsatisfiable on 5 to 9 names. eq_opp and neq are unsatisfiable on 5 to 9 names, and on 10 names in 145 s and 306 s.
   - **Nulls on 10 names with outside-only clauses:** eq_opp and neq are unsatisfiable.
   - **Smaller sizes follow:** an unused name extends any stage faithfully, so a null at n covers every smaller size.
   - **Satisfiable cells:** eq_same 10, eq_opp 11 and neq 11.
   - **Complete eq_same 10-name enumeration:** 192 stages, which are exactly the authors' 16 orbits. All are brute-force faithful with eq_same on (0, 1).
   - **Fewest knots:**
     - eq_same, 10 names: of 60 stages with at most 12 knots, none is ordered; 13-knot ordered stages exist.
     - eq_opp, 11 names: 36 stages with at most 13 knots (4 orbits), none ordered.
     - neq, 11 names: 15 stages with at most 13 knots (3 orbits), none ordered.
     - Both 11-name sets of orbits equal the authors' 13-knot orbits.
     - 14-knot ordered stages exist (fix 2 gives the scope).

3. **Orders and attachability** (`ref_common.py`, `ref_attach.py`). I searched for pair-rule orders myself, using a brute-force gate; every order I found also passes the archived `growth.faithful` at every prefix. For all 35 fewest-knot ordered stages the authors list (6 eq_same 10; 19 eq_opp 11; 7 neq 11; 3 eq_same 11):
   - class, faithfulness and an order are confirmed;
   - my attachability search over all name pairs (the PARITY-ATTACH definition) gives exactly the authors' attachable held pairs, and no pair that no knot holds is attachable.

   I also checked the joined-but-unordered stages, the forced spaces (eq_same 10: all 0; eq_opp 11: 7,029 / 4 / 7 for 0 / 1 / 3 dimensions; neq: 6,965 / 232; eq_same 11: 9,902 / 98), the {2, 3, 4, 9} anatomy (missing exactly 0011, 0101, 1010, 1100 on all 32, with (0, 1, 9) in all 32), and the two 14-name controls by brute force (eq_same on (1, 10); eq_opp on (12, 13); both faithful).

4. **Symmetry.** The lex-leader clauses are sound: they are adjacent swaps that keep the class, with x ≤ σx, and the least labelled stage of each orbit satisfies them. My independently broken enumeration gives the same 16 eq_same orbits. With my weaker clauses, the 13-knot slices of eq_opp and neq give the same orbits as theirs.

5. **Native sets** (`ref_native.py`). I recomputed 31 sets: all 7 walk-law sets and 24 law-A sets (7 per class plus each class's earliest). Class, pair, completing birth (by bisection, then checked at m − 1 and m), names then, missing count and births to read 200 all agree. That includes birth 118 (eq_same), 150 (eq_opp), 230 (neq) and the walk law's 180.

6. **Sample** (`ref_sample.py`). I regrew the histories with the same growers and seeds. My states are built name by name from the whole stage; my reader finds candidates from the GF(2) null space and classifies each set by its full projection over all labellings.
   - **Exact match:** law-A jobs 2,000,000, 2,003,000 and 2,006,000 (3,000 histories) and walk jobs 3,000,000 and 3,000,100 (200 histories) match the authors' tallies exactly in every field: stalled, read, with the kind, other candidates and unread.
   - **State lists:** my name-by-name state lists equal the write-order lists at every read under the cap.
   - **Stored found histories:** all 14 (42 reads) match in names, states, sets, class, pair orientation and other candidates.
   - **Extended reads:** 30 of the 33 walk-law histories left unread at birth 60 in my 200 could be read with up to 6 × 10⁶ states. None holds the kind.
   - **The reader is exact:** the prefilter is a necessary condition, so it never drops a set; each candidate is then checked on all states; both neq orientations are tested; and tied names fall into the same column bucket.

7. **Causes** (`ref_causes.py`). For all 60 deletion-minimal causes, I checked that each is a subset of its read stage, keeps the same words, and is deletion-minimal. Knot and name counts match. Three fail the archived gate. The range is 12 to 19 names over both deletion orders (12 to 18 for the smaller of each pair). Fix 10 gives the least induced causes.

8. **Predictions.** The current scoring is right, apart from the 12-name row (fix 2). The weighting must be named for the fractional rows (fix 4). The two-sided interval (1/722 to 1/236), the 0.11 chance and the "about a fifth" bound all recompute.

## What I could not check

- Whether an ordered 12-name stage with 13 knots or fewer exists for eq_opp or neq. My two capped runs were stopped with no stage written.
- The law-A jobs other than the three I reran (7,000 histories). I compared them only through their 14 stored found histories. The walk-law jobs beyond the first 200 histories.
- The 188 native sets I did not recompute.
- Proof certificates for the nulls. My checks add a second solver version and independent code, but share the explicit-state formulation. Every stage found was checked by brute force.
- The recurrence theorem (taken as refereed) and the advisor's 10⁻¹⁴ estimate, which is still unverified.

## My files

All in this folder:
- **Scripts:** `ref_common.py`, `ref_classes.py`, `ref_enc.py`, `ref_stages.py`, `ref_attach.py`, `ref_orbits.py`, `ref_structure.py`, `ref_controls.py`, `ref_native.py`, `ref_sample.py`, `ref_causes.py`, `ref_joined.py`, `ref_pieces.py`, `ref_misc.py`.
- **Outputs:** `classes.json`, and `out/*` (nulls, enumerations, orbit counts, attachability, native recomputation, regrown samples, causes, pieces, structure).

Every run was capped at 8 GB with `prlimit`, used one core, and lasted under 20 minutes, with at most three running at once. I edited nothing outside `referee-R1/` and committed nothing.
