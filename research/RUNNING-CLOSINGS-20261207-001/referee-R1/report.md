# Referee report R1 · RUNNING-CLOSINGS-20261207-001

The referee was an independent Claude Opus subagent working at extra-high effort, from [the brief](brief.md) and with its own code. It ran the frozen reader only as a black box. The harness did not let it write this file, so the thread saved its final report here. Its scripts, results and logs are in this folder. Each run was capped at 8 GiB on one core and took under 20 minutes.

## Verdict: confirmed with fixes

The band counts, the reproduction, the 44 sampled credits and the frozen decision rule all hold. The fixes concern wording and disclosure. None changes the pooled ratio or the decision.

## Claims

**1. Band counts: confirmed** (`recount.py`, `recount.json`).
- Pooled over the twelve 47-original tapes, the counts are 1,150, 210 and 115, a ratio of 0.548.
- Depth-one re-closings: 614, 137 and 85 (0.62). Depth-one new closings: 528, 73 and 30 (0.41).
- By the number of original operands:

  | Original operands | Counts | Ratio |
  |---|---|---|
  | two | 813, 129, 76 | 0.59 |
  | one | 286, 65, 35 | 0.54 |
  | none | 51, 16, 4 | 0.25 |
- All per-tape rows match, and the ratio is below one on 11 of 12 tapes.
- All eight depth-two credits are birth 10 of the after-ten tapes.
- The other figures check: 15 demotions, coverage from 84.5% to 96.0%, and the split of the strict sample.

**2. Reproduction: confirmed.**
- The frozen hashes match.
- A black-box rerun of the frozen census on `run_47_s4_b3000` reproduces every credited record (80), every old-write row (1,844) and every window, apart from the seconds (`compare_repro.json`).
- `archived_check.py`, run as a black box, reproduces all ten archived closings (`archived_check_blackbox.log`).

**3a. Sampled credits: 44 of 44 pass** (`spotcheck.py`, seed 20261209, with the referee's own CaDiCaL stage).
- The sample is stratified by band and class: 10 at 300 names or fewer, 19 at 300–600 and 15 at 600–1,200.
- Every write matches the tape.
- Every panel is full before the write and loses exactly the word and its complement after it.
- Every proper projection stays allowed.
- Each listed cause returns the word, and there are at least 2^d causes, 2^(d−1) on each side.

**3b. Uncredited late writes: no missed credit found** (`missed.py`, seed 20261210, three tapes).
- The search used up to 48 supports per name, lower-knot variants and propagation of later supports. In total it checked 40 distinct uncredited writes on three upper-born names past 300 names and found no credited reading.
- All 12 positive controls were found.
- Almost every candidate fails because the word was already excluded before the write.

**4. Decision rule: met.**
- Pooled 0.548 is at most 0.7, with 11 of 12 tapes below one.
- A bootstrap over tapes gives these ranges:

  | Tapes | 95% range |
  |---|---|
  | all twelve | 0.44 to 0.68 |
  | bare lower | 0.32 to 0.45 |
  | after-ten start | 0.48 to 0.79, with 16% above 0.7 |
- Credits per accepted birth are 0.137, 0.022 and 0.0063. The last step is a factor of 0.28, near the 0.25 a fixed number of spellings gives.
- Two-original writes fall from 256 to 176 while their credited share holds at 0.50 to 0.43. Writes on three upper-born names grow from 3,653 to 8,274 while their credited share falls from 0.44% to 0.05%.
- The share of writes with no candidate at all is 1.2%, 4.5% and 11.3%, too small to explain the fall.
- Credited panels are 4 to 6 wide in the late bands, so the cap of 13 originals is not binding.

**5. Planted check: confirmed in a narrow form** (`planted_check.py`).
- At cut 11 the exact table and all four causes hold.
- At cut 57 the panel is not full (22 words lost).
- At cuts 94, 104 and 511 the word is not allowed before the write.
- Cut 511 was not graded by the strict pipeline. There is no positive control past 55 names.

## Fixes needed

- **(a)** "No tape made a depth-two join of its own" is stated as fact. It should say that the reader credits none among a tape's own births.
- **(b)** The epic ticket and the commit message still say "depth two stops by 300 names".
- **(c)** The prediction followed a pilot of one of the twelve tapes, made with an earlier reader (ratio 0.45). The advisor had read that pilot. This should be disclosed.
- **(d)** The frozen controls did not run as promised. The full substitution controls never finished, and `controls.json` predates the frozen reader. The shorter set finished 47/4, 47/8 and 47/10 only, after the census.
- **(e)** The third part of the prediction, about depth-two credits surviving the separate-parts guard, was not reported. It holds trivially, and the guard was not isolated.
- **(f)** The 139-original tape differs from the 47-original tapes at equal names per original. Credits times names stay near 19,000 to 26,600 against 7,900 to 3,400 (`windows.json`), so the difference is not only one of reach.
- **(g)** "Become rarer" and "ever more rarely" name no weighting. Use counts per accepted birth and the credited share.
- **(h)** The strict-sample seed restarts on each tape. The sample is 256 of 1,475 credits (17.4%), with only 47 in the two deciding bands.
- **(i)** Minor:
  - coverage does not test that a support has a state;
  - the four stored tapes took about 5 minutes to grow;
  - "on the first reading" overstates.

## Not checked

- the 139-original census, whose JSON was never written;
- the matched true/fresh comparisons, the parent omissions and source-only reimposition;
- the full substitution and present-names controls;
- whether the reader would see a valid depth-two join arising later;
- credits that are reachable only through uncredited writes or more than 13 originals;
- anything past about 1,200 names.
