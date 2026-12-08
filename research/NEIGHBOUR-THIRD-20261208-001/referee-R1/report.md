# Referee report R1 · NEIGHBOUR-THIRD-20261208-001 and OWN-OUTPUT-JOINS-20261208-001

The referee was an independent Claude Opus subagent at extra-high effort, working from [the brief](brief.md) and its own code. It ran the frozen simulator, the frozen census reader and the archived source loader only as black boxes. The harness did not let it write this file, so the thread saved its final report here in substance. Its scripts and outputs are in this folder. Every run was capped at 8 GiB on one core and took under three minutes. The frozen hashes match for both studies and for the running-closings reader.

## Verdicts

- **Neighbour third: confirmed with fixes.** Every count, ratio, bootstrap and test value recomputes, and the frozen-rule reading (pooled 0.705, inconclusive) stands. The fixes concern how the significance of the difference is reported, the new-credit count, one false reason, and an unrecorded deviation from the instrument.
- **Regrade: confirmed with fixes.** All 16 rows match. The referee's own solver confirms every cap-48 reading, the control and every cap-12 census reading. The fixes are to wording.

## A. Neighbour third

- **Band counts are exact** (`recount.json`). The bare lower gives 144/86 against 66/26, the after-ten tapes 286/217 against 144/89, and the pooled tapes 430/303 against 210/115. 11 of 12 tapes are below one for each draw.
  - Exactly one row is excluded per after-ten tape, the built join at birth 10.
  - The per-doubling table and the 1,100-name cap are exact.
  - The two-original class is 0.663.
  - There are 15 and 31 near-misses, and no depth two outside the built join.
  - There are no re-closings of the built pair (49, 52) on any tape.
  - A black-box census prefix reproduces the stored census exactly.
- **The draw matches the instrument** (`footprint.json`, `compare_stored.json`, `compare_prefixes.json`).
  - 25,316 of 25,317 neighbour old writes had two of their three pairs already sharing a knot. Under the uniform draw, 93% had only one.
  - The four regenerated uniform tapes equal the stored ones, and black-box prefixes reproduce stored tapes for both draws.
  - The archived births 4, 8 and 10 are not neighbour moves: their menus are {6, 7}, {7, 9} and {6, 47, 48} (`archived_menus.json`).
- **Significance** (`stats.json`).

  | Group | χ² | p | Other tests |
  |---|---|---|---|
  | Bare lower | 2.42 | 0.12 | Yates 0.15; Fisher 0.15; exact tape permutation 0.029; tape bootstrap 0.08 to 0.37 |
  | After ten | 1.60 | 0.21 | tape test 0.20 |
  | Pooled | 3.34 | 0.068 | stratified tape test 0.050 |

  - The frozen statistic was the tape bootstrap, which excludes zero on the bare lower. "Not significant at four tapes a side" holds only for the per-credit test, which was not frozen; the honest word is *borderline*.
  - The frozen decision reads the pooled level and is unaffected.
  - Filling the unfilled late band gives 0.76 to 0.78.
- **Per-offer figures and logging faults** (`offers.json`).
  - The stated figures reproduce, and both logging faults are confirmed.
  - Splitting windows by names gives 0.086 against 0.022.
  - Each neighbour tape spends 1,188 to 1,384 draws on repeats and empty menus, which never reach the offer log.
  - Past 300 names, three-original writes number 0 to 3 per tape when banded by names at the birth.
- **Fixes.**
  1. Report the significance as borderline, with both tests. Three entries in the decision state the difference as established.
  2. New credits are 21 up to 300 names under the neighbour draw itself, plus 16 at births 10 or earlier, which are the archived births.
  3. Record the instrument deviation: the tapes reach 1,106 to 1,170 names, not past 1,200. The twelve uniform tapes reach 1,167 to 1,206.
  4. Give the three-original writes as 0 to 3 per tape past 300 names, and state that "about 55" compares with the uniform bare tapes only.
  5. "It never links two names that share no knot" is false. Every neighbour write joins names that share a knot with a common name, so it can never join two parts that share no name.
  6. State that the re-closings of the built pair number zero, and state the per-offer numerator.

## B. Regrade

- **The rows reproduce.**
  - The 16 rows and the 15 writes match the census.
  - The cap-48 readings are the cap-12 readings: same panel, word and causes.
  - The failure sums reproduce: 76,456 failures, 71,740 of them not lost.
- **Independent SAT check** (`sat_check.json`; CaDiCaL with selector literals, z3 for the control and four rows).
  - All 14 cap-48 readings and the control pass.
  - All 15 cap-12 census readings pass, including birth 499. The cap-48 book does not contain the cap-12 one.
  - For each of the 14 words, only the two listed lower knots return the word, so these panels cannot carry depth two at any cap.
  - The advisor's panel at birth 978 has 12 of 64 assignments forbidden before the write.
- **Fixes.**
  1. "In 94% the word had no state before the write" is wrong. The class is "not lost by the write": the word was already forbidden before it, or still allowed after it.
  2. "The zero does not come from the cap" and "not an artefact of the cap of 12" should read "is not lifted by a cap of 48".
  3. The G18 row should use the instrument's licensed wording.

## Not checked

- other panels of the 15 writes;
- the split of causes between the operands;
- full regeneration of all tapes and censuses;
- the strict-calibration fields of the neighbour census;
- uniform after-ten per-offer figures, which have no offer log;
- the advisor's hivemind entries.
