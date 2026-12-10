# Deviations from the frozen design

Recorded as they were made, before the affected results were read.

1. **Part 5 cut (locality at 1,200 names).** On a machine loaded at about 38 processes for 24 cores, the archived word reader (`windows.words_on`, a blocking-clause enumeration) took over the 1,800-second case limit on five law-A histories (A_7000021, A_7000022, A_7000030, A_7000031, A_7000032). The gate run was stopped with 353 cases read: 250 of 250 redundant-knot cases, 80 of 80 refusal cases, and 23 of 32 law-A locality cases. Not run: law-A locality on A_8, A_9, A_7000022, A_7000030, A_7000031, A_7000032, A_7000037 and A_7000038, and all 16 walk-law locality cases. That is not a negative. The referee read A_7000021 with its own exact reader, so L1 and L2 are scored on 24 law-A histories.

2. **Part 4 relaunched with a faster exact reader and cut.** The first weighting run (`runs/weigh-stopped`) finished no case in 43 minutes: on stages with few hidden bits the blocking-clause reader enumerates up to 65,536 words with a growing clause list. It was stopped and relaunched with `words_fast` (`job_weigh.py`):
   - Lemma 4 pruning: repeatedly drop a knot holding a name outside the set that no other knot holds.
   - A depth-first walk over the set's names under SAT assumptions, with no blocking clauses.

   The two readers agree on every term of the split, to 10⁻⁴, on two 16-name sets of law-A seed 7,000,000 at 150 names. They give the same total for names 100 to 115 at 1,200 names (4.572687 bits; 0.84 seconds against about 15). Part 4 is cut to the first 32 law-A stages and the first 8 walk-law stages, to keep the run near an hour. The other 32 law-A and 8 walk-law stages were not run.

3. **The ten busiest names exclude the set's own names** in the Part 4 bits arm (`no_top10` in `job_weigh.py`). The referee found that Part 5's arm "the ten busiest outside 0 to 9" deleted name 115 of the set on A_7000017, and set names on two walk-law histories that were not read. Part 5's records are kept as run, and the finding says so.

4. **The 1,200-name re-reads (Part 6, `big:`) use `words_fast`.** The re-read run was stopped and resumed with the changed job. Its 80 nine-order cases at 150 names were already read and use no word reader.

5. **W1 without the pair-joined condition was not run.** Its 16 cases (`free:`) each passed the 2,400-second case limit under load. Without the pair-joined filter, every proposal goes to the whole-stage gate. The run was stopped with 7 timeouts and no record. The scaffold test of the pair-joined condition is therefore not run, which is not a negative. The pair-joined condition stays a scaffold of the weightings (registered).
