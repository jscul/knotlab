# Deviation from the frozen run (recorded 2026-12-09 09:56 UTC, before any of the affected outputs existed)

**Why.** At 09:53 UTC, 90 minutes into the run, stage A was still running. The ten walk-law sample jobs had each used about 5,400 seconds of one core, against about 2,200 seconds timed on 100 histories, and they write only when they finish. The law-A jobs had taken 1,400 to 2,550 seconds each, against about 320 seconds timed. Every other stage-A job had finished: all cells, the nulls without clauses, the symmetry enumeration, the native sets and nine of the ten law-A sample jobs.

**What was done.**
- **Stages B and C** (orders, attachability, controls) do not depend on the sample. They were started by hand at 09:53 UTC, with the same commands as `run.sh` ([stageBC.sh](stageBC.sh), 12 at a time), in a separate capped unit writing to the same output paths.
- **The frozen unit was stopped at 09:54 UTC,** so that `run.sh` would not repeat stages B and C. This stopped the ten walk-law jobs (no output) and the tenth law-A job (seeds 2,009,000 onward, no output).
- **The sample was relaunched** ([sample2.sh](sample2.sh), 10 at a time, one hour cap): the tenth law-A job as frozen, and the walk law cut to its first 2,000 seeds (3,000,000 to 3,001,999), in 20 jobs of 100 histories. Walk-law seeds 3,002,000 to 3,009,999 are not run.
- The tally (`analyze_fl.py`) runs after both.

**What it changes.** Nothing in leg 1 or leg 2. Leg 3 under the walk law is a prefix of 2,000 of the frozen 10,000 seeds; what was not run is reported as not run, not as a negative.

## Second cut (recorded 2026-12-09 11:06 UTC)

At 11:05 UTC the order checks of the two 12-name cells (eq_opp and neq, each cut at its stage cap) were still running after 71 and 48 minutes, with no output, while every 10- and 11-name cell had been checked. They were stopped at 11:06 UTC under the two-hour limit. The orders, joins and forced spaces of the 12-name stages are **not run**; their enumeration (stage counts and the fewest knots found) stands. Stage C (attachability and controls) then ran on the checked cells.

## The attachability step rerun (recorded 2026-12-09 11:10 UTC)

Stage C's attachability step failed at once on every cell: each input line ended in a blank, so `xargs -L 1` joined the lines of different cells and each job read the next cell's output path as an input. The same line is in the frozen `run.sh`. The step was rerun by hand at 11:10 UTC, one process per checked cell (eq_same 10 and 11, eq_opp 11, neq 11), with the frozen `attach_least.py` unchanged. The controls ran as frozen.
