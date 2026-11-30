# Independent census of the archived stages

Both readings were checked on the 144 distinct read stages in the union of the two archives. The earlier [independent growth rule](../../NAE-LAYER-20261127-001/referee-R1/growth_rule.py) regrew the [stored census starts](../../FORBID-EDITS-20261126-001/starts.json). Knot counts, distinction counts, and read flags matched all 640 archived round rows. The literal supports matched the stored first-hit replay at both rounds. All 286 archived count rows and 72 stored examples matched, including law indices. [Full data](census_results.json)

| Reading and roster | Read stages | Eligible disjoint triples | Stages with any | Bound triples | Strict eligible triples | Stages with any strict | Strict bound triples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority, archived | 144 | 1,835,007,690 | 142 | 122 | 181,072,931 | 130 | 0 |
| Parity, archived | 142 | 1,796,024,724 | 140 | 0 | 179,480,051 | 128 | 0 |
| Parity, full archived union | 144 | 1,835,007,690 | 142 | 0 | 181,072,931 | 130 | 0 |

The two extra parity checks were rounds one and two of the four-knot census start at index 852. The 122 majority positives came from 36 stages on 29 starts. The round counts for positive stages were 5, 11 and 20. All 122 need a law added after the start. Of those, 100 need a knot born in the displayed round and 22 need only earlier births. Every eligible parity triple had a witness giving 111. Every strict eligible majority triple also admitted 111. The hand-built six-knot control gave ten majority positives, of which four passed the strict gate, and zero parity positives. Its strict gate admitted four triples for each reading. [Full data](census_results.json)

Eligibility requires each block to be open, each reading to vary on some two allowed states agreeing on each single knot, and the three blocks to use disjoint distinctions. Openness follows because both readings reverse when every raw value flips and the allowed relation is nonempty and closed under that flip. A pair of allowed states differing only outside a knot excludes locality whenever the reading changes. Remaining locality queries use the exact projections of the two output preimages. On these stages the flip witnesses settled every query for blocks that were outside any single knot. The strict gate additionally requires each block to use at most one place of every knot. [Census implementation](census.py)

Up to 256 actual allowed states per stage screen the candidate triples. A witnessed 111 rules out an exact not-all-equal image. The first screen left 677 majority candidates. Testing the full allowed relation reduced them to 122, each realizing all six required words. A law is needed when a state breaking only that law restores 000 or 111. The screen seeds govern which witnessed rejections are fast. They leave the census exact. The alternative seed reproduced all exact fields. A separate check counted disjoint triple opportunities through their three possible pairs and directly checked all 122 positives and 3,486 comparisons to single knots from literal state arrays. The hand-built control also matched scalar enumeration. [Screen](census_scan.cpp) · [Validation code](census_verify.py) · [Validation counts](census_verification.json)

The three-worker pilot took 0.47 seconds elapsed. Its stages at 9, 15 and 22 distinctions took 0.0032, 0.0152 and 0.1846 seconds for both readings. The full census took 1.46 seconds elapsed and peaked at 113,076 KiB in one worker. The alternative seed run took 1.50 seconds elapsed, peaking at 124,312 KiB. The separate validation took 4.87 seconds elapsed and peaked at 104,980 KiB. The census capped each of its three workers at 1,550 MiB and used one OpenMP and one OpenBLAS thread per process. Starts outside the archived roster and an unrestricted census above 22 distinctions were not run. [Census pilot](census_pilot.json) · [Validation pilot](census_verify_pilot.json)

From the repository root, with the published inputs present, run the following commands.

```sh
referee_dir=research/ONE-RULE-20261130-001/referee-R1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
env TMPDIR="$PWD/$referee_dir" g++ -O3 -Wall -Wextra -Wpedantic -std=c++17 -fPIC -shared \
    "$referee_dir/census_scan.cpp" -o "$referee_dir/census_scan.so"
/usr/bin/time -v .venv/bin/python -B "$referee_dir/census.py" --workers 3 --pilot \
    --output "$referee_dir/census_pilot.json"
/usr/bin/time -v .venv/bin/python -B "$referee_dir/census.py" --workers 3 \
    --output "$referee_dir/census_results.json"
/usr/bin/time -v .venv/bin/python -B "$referee_dir/census.py" --workers 3 \
    --pilot --witness-seed 7739 --output "$referee_dir/census_replay_pilot.tmp.json"
/usr/bin/time -v .venv/bin/python -B "$referee_dir/census_verify.py" \
    --census "$referee_dir/census_pilot.json" --replay "$referee_dir/census_replay_pilot.tmp.json" \
    --output "$referee_dir/census_verify_pilot.json"
/usr/bin/time -v .venv/bin/python -B "$referee_dir/census.py" --workers 3 \
    --witness-seed 7739 --output "$referee_dir/census_replay.tmp.json"
/usr/bin/time -v .venv/bin/python -B "$referee_dir/census_verify.py" \
    --census "$referee_dir/census_results.json" --replay "$referee_dir/census_replay.tmp.json" \
    --output "$referee_dir/census_verification.json"
rm -- "$referee_dir/census_scan.so" "$referee_dir/census_replay_pilot.tmp.json" \
    "$referee_dir/census_replay.tmp.json"
```
