# Referee report R1: LAYER-SCALE-20261209-001

The harness refused the referee's write of this file, so the thread saved this report from its reply. The referee's scripts and outputs are in this folder; it committed nothing and edited no other file.

**Verdict: confirmed with fixes.**

The census reproduces exactly with my own code. So do the known answers, the explicit-pin and positive controls, the five matched controls I recomputed, the middle search and Part 2's windows. On all 19 law-A histories with a set and the 3 with the most kinds, every set, every event and every test-B result is the same as the study's. The same holds on the walk-law history 8,000,340 and on the 5 matched-control histories, including 7,000,104. No set of the form has a two-kind cover. "27 of 28 events pass neither test A nor test B" is right, and test B's cap of 400 pairs changes nothing.

The fixes concern the reading:
- The headline comparison with the matched control is not like for like. Once it is, "as often under pins that are not a kind's" is not shown.
- The excluded width-2 family does occur at this scale.
- The 28 events count some single facts several times, moved through kinds.
- A plain widening of test B explains three more events.

The main conclusions still stand. No set of the form is two kinds in a row. The form occurs under pins that are not a kind's, and on a history that holds no kind.

## Fixes

1. **"It forms as often under pins that are not a kind's" (the title, and the table's "events per pin pair") compares two different kinds of pin pair.**
   - Of the census's 8,656 pin pairs under law A, 3,458 share a name and 5,198 are disjoint. I recounted them from the stored kinds with my own reading of the instrument's rule. They agree with the study's tallies on all 146 law-A and 41 walk-law histories.
   - 27 of the 28 events are on shared pins. The disjoint pins give one event in 5,198.
   - The matched control draws only shared pins, so its 0.31% has to be set against the census's shared-pin rate, not its rate over all pins.
   - Like for like, the census gives 27 events on 3,458 shared pin pairs (0.78%; 25 pin pairs with an event, 0.72%). The control gives 5 events on the 1,593 pin pairs that have a state (0.31%; 4 pin pairs with an event, 0.25%).
   - That is about 2.5 to 2.9 times higher. Fisher's exact test gives p = 0.06 for events and p = 0.04 for pin pairs with an event.
   - Restricting the census to shared pins whose four names are all below 40 (the control's name band) gives 12 of 1,716 (0.70%; p = 0.08). So the gap does not come from which names the pins use.
   - Against histories that hold no kind, the gap is clearer: 1 event on 1,196 pin pairs (0.08%; p = 0.006).
   - The comparison that best supports the finding is on the same histories. On the control's 40 holding histories, the census's shared pins give 2 events on 878 pin pairs (0.23%), against the control's 0.25%. Those 40 histories (the first in seed order) carry fewer census events than the other 106, which have 25 events on 2,580 shared pin pairs.
   - What the data show:
     - The form occurs under shared pins that are no kind's pin and lie inside no listed kind. I checked this for all four holding histories with a control event.
     - It also occurs on a history that holds no kind at any read: 7,000,104. My own exhaustive read finds no kind there at 150 names.
     - Whether it is as frequent per pin pair is not settled. The rates are equal on the same 40 histories, but on only 2 and 5 events. Across the sample the control's rate is about 2.5 times lower, and on histories with no kind it is lower still.
   - The fix: replace the table's rates with the shared-pin rates and the same-history comparison, and drop "as often" from the title and the summary. "Not a layer above the kind" can stand as "it does not need a kind's pin, or a kind on the stage".

2. **The excluded width-2 family is not empty at scale, and the finding never says it was excluded.**
   - The instrument excludes "a ~ b and x ~ y force w ~ z" on disjoint pins. Its grounds are that the two-pin referee found none on 418 disjoint pin pairs at read 200.
   - On the 22 law-A histories I read, the two-pin referee's own enumeration (rewritten here) finds 4 six-name sets of this family on 3 histories. Each was read word by word, and every part is free:
     - 7,000,249: {1, 13, 25, 59, 61, 81} and {1, 13, 25, 61, 64, 81}, where 25 = 59 (or 25 = 64) and 1 = 13 force 61 ~ 81;
     - 7,000,251: {20, 27, 35, 44, 70, 112};
     - 7,000,079: {21, 26, 33, 44, 58, 75}.
   - All four pass test B trivially, because the parity holds a pin's own pair.
   - Apart from this family, that enumeration finds exactly the census's sets on every history. So the class-level enumeration drops nothing else.
   - The fix: state the exclusion in the finding's census and in "Not shown", and say the family occurs (at least 4 sets on 3 of the 22 histories read).

3. **The 28 events are not 28 distinct facts.** Grouped by shared parity within each history, law A's 28 events hold 23 distinct forced parities.
   - **7,000,123.** The three events are 0 = 17 with 0 ≠ 27, 0 = 17 with 0 ≠ 28, and 0 = 17 with 21 ≠ 42. All three force {0, 15, 21, 67}.
     - Under 0 = 17, the kinds {0, 17, 21, 27, 42} and {0, 17, 21, 28, 42} make the three second pins equivalent. I checked this with exact forced spaces, signs included.
     - So two of the three events are the third, composed with a kind.
     - The census's one disjoint-pin set, {0, 15, 17, 21, 42, 67}, is one of these copies.
   - **7,000,105.** Under 11 = 15, the kinds {0, 11, 14, 15, 19} and {0, 11, 15, 19, 36} make 11 = 14 and 11 = 36 equivalent. So its five events are three facts.
   - **7,000,249.** The two events share the parity {13, 65, 69, 102}, but I did not find a pin exchange there.
   - Tests A and B do not look for this kind of composition: an event moved to another pin by a kind that holds under the first pin.
   - The fix: report distinct parities beside events, and say that some events are one fact moved through kinds.

4. **"Without composition the tests can see" should name the tests, and one plain widening of test B explains more.**
   - My own tests reproduce the study's on all 28 law-A events: 0 by the span test, 0 by test A, and 1 by test B (the pair (9, 30) on 7,000,280, the 137th pair tried).
   - I let test B combine the facts of all pairs tied under both pins: the union of their single-pin spaces, together with the ties under both pins. It then explains 3 more events:
     - 7,000,105 with 11 = 15 and 11 ≠ 32;
     - 7,000,212 with 45 = 97 and 27 ≠ 45;
     - 7,000,325 with 5 ≠ 13 and 5 ≠ 21.
   - So 24 of 28 events, not 27, are free of compositions through pairs both pins tie.
   - A weaker check keeps one pin and replaces the other by a pair the two pins tie. It factors 10 of the 28 events. In every second step I read (nine), the set is not of the form. So these are not compositions of named units, and I do not count them against the finding.
   - The fix: name test A and test B wherever "the tests can see" appears, and add the union result.

5. **Test B's cap is not material, and the finding should say so.**
   - Three events had more than 400 available pairs: 472 on 7,000,074, 523 on 7,000,105 and 763 on 7,000,134. I ran test B on every pair for all three.
   - I did the same for the no-kind control event (488 pairs, 7,000,104).
   - No pair passes on any of them. Replace "only the first 400 were tried" with this result.

6. **Wording.**
   - "Rarely, and later, it forms wholly on names past 100" and "why the walk law forms it so rarely" need their weighting. For example: "on 4 of the 16 stored histories by read 600, all law A, within 100-name windows", and "1 of 41 holding histories in the rate sample".
   - "Window 0 … keeps gaining them" is true on 13 of 16. But W_s1 loses both of its sets and gains two new ones, and A_s10 loses two.
   - Test A as coded does not check that the two pins force the kind's pair to the kind's own sign. This is harmless here: no native event passes test A, and in the positive control the kind fires with its own sign. Any reuse of the test should add the check.

## What I checked

All of my code is new, and it uses Glucose 4 and Minisat 22 where the study uses CaDiCaL. I imported none of the study's modules. I regrew the histories with the frozen growers and read the stored rows and histories as data. I imported TWO-PINS's `build.py` only to build the positive control's stage. The frozen hashes check.

- **Forced spaces.** My method samples states, then proves the whole complement in one call per round. As a spot check against direct SAT on 7,000,348, I tested 1,800 random parities of 2 to 4 names under random pins. 430 of them were forced, and there was no disagreement.
- **The census (item 1).**
  - Histories:
    - all 19 law-A histories with a set;
    - 7,000,017, 7,000,289 and 7,000,268, which have the most kinds (88, 57 and 36);
    - 7,000,249 (41 kinds, with sets) is among the 19;
    - the walk-law history 8,000,340.
  - Name and knot counts match the stored reads, and every listed kind re-reads as a kind.
  - Per history, these are identical to the study's:
    - the pin pairs;
    - the four-class parities;
    - the 84 law-A sets and 5 walk-law sets;
    - the grouping into 28 + 1 events.
  - I read every set word by word and read every part directly: 396 readings, all of the form and all with every part free.
  - The two-pin referee's enumeration finds nothing further apart from the width-2 family (fix 2). No seven- or eight-name set exists on these histories.
- **The middle search (item 2).**
  - I ran an exhaustive search over every pair of five-name sets that cover S with their added names (one or two) lying in both. It grades kinds by their own words and uses no kind list.
  - None of 22 sets from 9 histories (at least one per event) has a cover.
  - The kinds holding four names of S agree with the stored list.
  - My exhaustive read of 7,000,006 gives its 13 stored kinds.
- **Tests (item 2).** I ran them on all 28 law-A events, the walk-law event and the 6 matched-control events. The results are as in fixes 3 to 5.
- **Controls (item 3).**
  - **Matched controls.** The draws reproduce with the same pin pairs and events:

    | History | Sets | Events |
    |---|---:|---:|
    | 7,000,104 | 25 | 1 |
    | 7,000,006 | 8 | 1 |
    | 7,000,070 | 5 | 2 |
    | 7,000,020 | 1 | 1 |
    | 7,000,066 | 1 | 1 |

    None of these events passes test A, test B or the widened test B.
  - **Positive control.**
    - The built stage reads 4 kinds exhaustively and has 48 pin pairs.
    - The census finds the seven-name set, with middle {4}.
    - Test A passes with the kind's own sign, and test B passes at its first pair too.
  - **Explicit-pin control.** It gives {21, 23, 44, 51, 52, 76} and {21, 23, 44, 51, 64, 76} in one event.
  - **Known answers.**
    - Law-A seed 0 at read 200 gives exactly {2, 5, 9, 29, 38, 59} and {3, 12, 25, 31, 52, 58}.
    - Seed 2 gives exactly {12, 17, 37, 39, 114, 134}.
- **First names (item 4).**
  - At read 600, windows 50 to 500 on law-A seeds 0, 9, 16 and 2 give exactly the study's sets, with the same class and pin.
    - Window 50 holds 7 sets on seed 0, 5 on seed 9 and 6 on seed 16.
    - Window 150 on seed 2 holds the one set {150, 158, 187, 207, 217}.
    - Every other window is empty.
  - Window 0 on seed 16 gives the study's 18 sets at read 400 and 42 at read 600: 24 gained and none lost.
- **Reading and scoring (item 5).**
  - These check:
    - the tallies by number of pinned pairs;
    - the name range: every set lies within names 0 to 146 and holds a name of 44 or more;
    - the 13 of 16 window-0 gains, and the 135 on seed 6.
  - Every row of the predictions table is scored correctly.

## What I could not check

- I read 22 of the 146 law-A histories. Of the 127 law-A histories with no set, I checked only the 3 with the most kinds.
- I did not regrow walk-law histories other than 8,000,340.
- I did not recompute the matched controls on the other 35 holding and 29 no-kind law-A histories, or on the walk-law ones.
- I did not recompute Part 2 at read 400, or on the other 12 stored histories.
- I did not check compositions beyond those named above:
  - chains through wider facts;
  - kinds of parts of a stage that are not kinds of the whole;
  - the closed causes of the events.
- My brute-force run over every six-name superset on the walk-law history was too slow, and I stopped it. The two-pin referee's enumeration covers the same question for six names and more.

## Files

Everything is in this folder.

- **Scripts:**
  - `rlib.py`: forced spaces, reader and kind grading
  - `rcensus.py`: the census and the tests
  - `rrefmethod.py`: the two-pin referee's enumeration
  - `rmiddle.py`: the exhaustive cover search
  - `rfirst.py`: the window and full-stage kind reader
  - `rpositive.py`, `rexplicit.py`: the positive control, the explicit-pin control and the known answers
  - `selftest.py`, `compare.py`, `rsummary.py`
- **Outputs, in `out/`:**
  - the census: `census_A_g1.json`, `census_A_g2.json`, `census_A_g3.json`, `census_walk_nb.json`, with their logs
  - the matched controls: `matched_A2.json`, with its log
  - the enumeration: `refmethod_a.json`, `refmethod_b.json`, `refmethod_c.json`, `refmethod_w.json`
  - the middle search: `middle_*.json`
  - the other controls: `positive.json`, `explicit_known.json`
  - the first names: `first_*.json`
  - the full kind reads: `kinds_7000104.json`, `kinds_7000006.json`
  - checks and tallies: `selftest_7000348.log`, `compare.log`, `summary.json`
