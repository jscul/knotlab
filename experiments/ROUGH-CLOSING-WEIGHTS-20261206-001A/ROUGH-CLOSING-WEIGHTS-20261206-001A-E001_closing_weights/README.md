# Weighted local growth producer

Build from this directory with `g++ -std=c++20 -O3 -Wall -Wextra -pedantic accretion.cpp -o weighted_accretion`. The executable implements the protected one-knot rule from the earlier growth study. Each input contains three seed names. Every old write shares exactly two present singly held pairs and adds the outer pair. The new pair has precisely one common co-knotted name among its endpoints, so every reachable triple with three co-knotted pairs already has its knot. This accounts for the absence of a final closing. Each eligible center therefore identifies one distinct old knot. [Original incidence rule and audit](../../../research/ROUGH-WEAVE-20261206-001A/accretion.py)

## The draw and prefix

Write the closing weight in lowest terms as p/q. The draw uses one integer uniformly below qF+pC, with F the number of singly held pairs and C the number of eligible old knots. Integer division by q selects a fresh pair in the first interval. In the remaining interval, subtract qF and divide by p to select an old knot. The program reduces the input fraction. SplitMix64 starts from the supplied unsigned 64-bit seed. It adds the fixed increment and mixes the result before each draw. Rejecting words below 2^64 mod (qF+pC) gives an equal number of accepted words in each residue class.

The first three identities are 0, 1 and 2. Each new identity takes the next available integer. Both fresh pairs and old centers append on insertion. Removal fills the vacated slot with the final entry. A write updates its three pairs in sorted order. It then removes and refreshes candidate old centers in increasing identity order, restricted to the names participating in the write and their singly held partners before and after it. This gives the same slot order as the archived Python rule when using the same random stream. The order represents a set of equally weighted slots within each class. It supplies no distinction-specific permission.

For tape XX, the seed is the unsigned big-endian value of the first eight bytes of the SHA-256 digest of the UTF-8 string `ROUGH-CLOSING-WEIGHTS-20261206-001A|accretion|tape_XX`. The same integer initializes each weight. For independent implementation checks, the distinct string namespace uses `|timing|` and a fixture label.

```python
import json
from job import invoke, seed_for

record = json.loads(invoke(374, seed_for(0), (80,), prefix=True))
knots = record["knots"]
```

The prefix reaches its requested number of names for the first time at its last write. It starts with [0,1,2] and returns each sorted triple in chronological order. A 64-bit rolling checksum starts at 0xcbf29ce484222325 and xors each successive name into the word before multiplying by 0x100000001b3 modulo 2^64. With `--prefix --replay-receipt` the program also lists the fresh and old menu counts after each write for requests of at most 16,384 names.

## Checkpoint output

`--names` takes a comma-separated ascending list of name counts. The program emits one complete JSON line at first attainment of each count. At every attained size it records the number of knots including the seed, singly and twice held pairs, old write offers, and the incident-knot histograms for open and closed names. It includes the running sum of each conditional old-write probability measured before sampling, and the sum of conditional changes in the number of singly held pairs. Subtract two accumulated readings for a corresponding interval. Phase timing fields give cumulative growth time and the current measurement time.

The step count is the minimum number of consecutive co-knotted pairs in the current roster. The seed-set shells give counts at each step count to the nearest of seed names 0, 1 and 2. Their last index gives the largest such count. `selvage_depth_shells` similarly gives counts to the nearest name with singly held pairs. For a separate birth-route reading, give every fresh name two directed links back to its earlier paying names. This gives an acyclic graph. Assign each seed name zero and each fresh name one plus the smaller of its two parents' route counts. The resulting count measures the shortest path back to the seed in this birth graph. The largest recorded birth route is an upper bound on the largest current step count to the seed.

The root panel includes each seed name individually and one maximally deep name. For each of grown, closed and selvage populations it enrolls up to `--roots K` nonseed names by the lowest deterministic ranks under the mixing permutation of the seed, the name and a fixed group constant. Root selections and traversals consume no draws in the growth stream. Overlapping strata share one exact reading. Each root record gives its full distance-shell counts, its distance to the nearest selvage name, and its number of incident knots. Full shell vectors sum to the number of names and have no trailing zero. Whole-name shortest step counts, the seed-set maximum, and the largest birth route are kept separately.

The Python module `job.py` provides both the prefix interface and the shared runner's case interface. Each of the 304 cases stores all its raw checkpoints as gzip-compressed JSON lines, with a digest of the raw bytes. The module's `read_metrics` reverses that compression and checks its digest.

## Timing and implementation checks

The timing-only cases ran through 250,000, 500,000 and 1,000,000 names. With two roots per group, wall times were 2.13 s, 2.26 s, 1.09 s and 0.69 s at weights 1, 2, 3.74 and 8 respectively, under 152 MiB peak resident memory per process. The 3.74 case took 0.89 s with one root per group and 1.52 s with four. The cases ran concurrently and measured 7, 10 and 16 distinct individual roots at 3.74. The longest raw output was the weight-eight case at 4.55 MB, dominated by its exact shell lists.

Two further timing-only cases used all ten planned sizes and two roots per group. Both used the same build and one process per case. The labels below go after the `|timing|` string of the seed derivation.

| Weight | Timing label | Wall time (s) | Peak RSS (KiB) | Raw JSONL bytes | gzip level 6 bytes | Compression time (s) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 3.74 | `all_ten_374` | 1.04 | 153,368 | 196,390 | 22,193 | 0.0032 |
| 8 | `all_ten_800` | 0.75 | 155,676 | 5,732,765 | 1,467,341 | 0.2961 |

`python3 -B verify_accretion.py` independently replays the compiled producer with the archived Python growth law. Across two timing-domain seeds at each of the 19 weights it checked 8,764 chronological writes and menus. The check also independently rebuilt all five small checkpoints per tape and 1,440 complete individual-root shell vectors from the written knots. [Producer](accretion.cpp) · [Case and prefix interface](job.py) · [Literal replay](verify_accretion.py)

The fixed fixture at seed 0x61c8864680b583eb begins under bound 150 with rejection threshold 16. It rejects word `0000000000000000`, then uses word `e220a8397b1dcdaf` to choose slot 85. The six consecutive nonseed writes include an old closing on the third write. The verifier reconstructs all random words, bounds, slots and paid triples using the archived Python rule and invokes the compiled producer on the equivalent unreduced ratio 374/100. The two write histories and all menu sizes coincide. [Fixed fixture](literal_fixture.json)
