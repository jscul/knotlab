# Independent strict-triple recount

The input is the 1,404 rows of the raw later-stage feed. It contains 232 newest-choice meeting-rule histories in rounds 7 through 12 and one changed-release history in rounds 1 through 12. The 116 previously omitted rows have 64 to 96 distinctions. Stage laws have three to seven places. Each row keeps its form, census entry and round. The archived reads enter only after enumeration, when their full lists are compared. [Raw feed](../out/later_stages.jsonl.gz)

A strict block has three distinctions and shares at most one with each stage law. A strict bound triple uses three disjoint blocks. Their majority readings must realize all six unequal words and exclude both equal words. For each block and each law, two allowed raw states must agree on the distinctions of the law and give opposite majorities. The sign counts unordered pairs of strict bound triples with one identical block and no shared distinction among the other four blocks.

## Recounted stages

All 1,404 raw stages completed and yielded 724,892 strict bound triples. All 1,288 archived stage lists agree, including every block, sign pair count, sign-bearing block and count of pairs sharing one or two whole blocks. The 116 formerly omitted stages add 105,285 strict bound triples and 19 sign-positive stages. [Complete inventory](recount_triples.jsonl.gz) · [Formerly omitted stages](recount_wide.jsonl.gz) · [Counts by round and census entry](recount_summary.json)

| Meeting-rule round | Stages | With the sign | Formerly omitted stages with the sign | Sign pairs per positive stage |
| --- | ---: | ---: | ---: | ---: |
| 7 | 232 | 0 | 0 | |
| 8 | 232 | 15 | 1 | 8 |
| 9 | 232 | 15 | 2 | 36 |
| 10 | 232 | 15 | 2 | 96 |
| 11 | 232 | 15 | 7 | 200 |
| 12 | 232 | 15 | 7 | 360 |

The same 15 histories carry the sign at each round from 8 to 12. In each of the 75 positive stages, the two sign-bearing blocks share exactly two distinctions. For each such block, let (k) be the round minus seven. At (k=1) the four sign pairs run between two classes of two triples. At (kgeq2) the sign pairs run between classes of (k+2) and (k(k+1)) triples, with each member of the larger class missing exactly one member of the smaller. Exactly (k) smaller-class triples are missed, each by (k+1) members. Either description gives (k(k+1)^2) pairs at each of the two shared blocks. [Pair classes by stage](recount_summary.json)

The changed-release history on five-knot census entry 1297 has 10 sign pairs in round 6 and 883, 2,763, 3,680, 4,556 and 5,860 in rounds 8 through 12. From round 8 onward every sign-bearing block contains the same distinction pair. In all 81 sign-positive stages, any two sign-bearing blocks share exactly two raw distinctions. [Shared distinctions by stage](recount_summary.json)

## Why the search covers the registered reading

1. A reduced decision diagram represents allowed raw states. When its last distinction is assigned, each law discards the two constant words on its members. Raw branches with the same remaining choices share a node. Previously assigned distinctions cease to be tracked when no remaining law reads them.
2. A separate diagram represents whether a prescribed set of zero values is impossible. At a raw choice between 0 and 1, prescribing 0 requires failure of the 0 continuation. Leaving the distinction free requires failure of both continuations. A zero majority requires some two zeros among its three members. Thus each strict bound triple must make all 27 choices of six zeros impossible. The search needs only minimal impossible sets of up to six distinctions. It can also drop any set with four distinctions in one law, because each of the three blocks contributes at most one. The diagram traversal checks a set's minimality by removing each prescribed distinction in turn.
3. For a partially filled roster, the search picks an extendible choice of zero values to which no minimal impossible set yet applies. If it already has six zeros, the choice has an allowed extension and the roster cannot bind. Otherwise every qualifying completion must contain a minimal impossible set in the completed choice. The search tries every eligible augmentation and all ways to assign its new distinctions to the three blocks. It can discard an augmentation containing a smaller one because every completion of the larger one also extends an assignment of the smaller one. If every current choice is impossible, it fills one further block member in every legal way. Increasing the number of filled places terminates the search.
4. Exact Boolean checks verify that every candidate excludes 000. The study's unsigned laws are invariant under complementing every distinction, so the three words with one 1 and their complements suffice for the unequal words. For a block and a law, the code checks each nonconstant assignment of that law up to the same complement symmetry. The block passes if one of those assignments permits both majority values. Sampled allowed states can supply witnesses. When the samples are inconclusive, exact queries decide the comparison.
5. For each common block, an index records which triples use each remaining distinction. A pair is counted when those indices mark no overlap. Counting in both orders and dividing by two gives the unordered count.

The reduction to 27 choices follows the archived strict reading. The raw-state projection, per-law comparison and sign counter were implemented separately. The finite recount covers the stated unsigned laws and the registered strict reading. [Recount](recount.py) · [Decision diagrams](recount_decisions.cpp) · [Archive comparison](recount_compare.py) · [Literal small cases](recount_validate.py)

## What overlap among the sign-bearing blocks implies

Fix three upper groups, each of three readings. A crossing rule reads one distinction from each group. Call a pair of crossing rules a sign pair if they share exactly one reading.

With no sign pair, two rules holding the same readings (a,b) and different readings (c_1,c_2) force each other rule either to hold (a,b) or to avoid all four readings. Sharing just (a) or just (b) would require matching both (c_1) and (c_2) to avoid a sign. The same argument applies to every pair obtained by varying (c). Thus the rules split into mutually disjoint families. Each family is a singleton or varies one reading while holding two fixed. There are at most three families, and if there are three, every family is a singleton. Choose one fixed reading per family, each in a different upper group, and set those chosen readings to 1. A singleton offers all three group choices and a varying family offers two. Every rule sees exactly one 1, and each upper group has at most one 1, giving top word 000.

Suppose instead that every sign pair shares the same block (X), and that there is at least one sign pair. Call its two rules ((X,b_1,c_1),(X,b_2,c_2)). Each rule taking another reading from (X)'s group must use a matched pair ((b_i,c_i)) for (i=1,2,3). Any other choice shares just one reading with one of the two named rules. Each of the other two readings in (X)'s group can occur in at most one rule because different matched pairs would give a sign there. Set (X=1) and both other readings in its group to 0. If none of the remaining rules need a 1, set both other groups to zero. If one matched pair suffices to hit them, set just its (b_i=1). If the two remaining rules have different matched pairs, (i) and (j), set (b_i=c_j=1) and leave the other readings at zero. The sole candidate for an all-one rule would be ((X,b_i,c_j)), which would make a forbidden sign at (b_i) with the rule on matched pair (i). Every rule is therefore satisfied with top word 000.

In a grouping of disjoint raw blocks, any two sign-bearing blocks that share a raw distinction cannot both serve as readings. Hence if the complete lower reading has pairwise overlapping sign-bearing blocks, its crossing rules always admit 000 when read on otherwise free upper readings. This statement concerns the consequence of the crossing rules. Whether 000 lifts to a raw state depends on the full relation on the readings. The comparison script also enumerates every subset of abstract crossing rules whose signs are confined to one fixed block, including the subsets with no signs, and checks directly for 000. [Abstract and stage checks](recount_compare.py)

## Rerun

Run the following commands from the repository root.

```sh
ref=research/ONE-BLOCK-20261201-001/referee-R1
replay="$ref/recount_replay"
c++ -std=c++20 -O3 -march=native -DNDEBUG -fPIC -shared "$ref/recount_decisions.cpp" -o "$ref/recount_decisions.so"
OMP_NUM_THREADS=1 .venv/bin/python -B scripts/longrun.py launch "$ref/recount_job.py" \
  --out "$replay" --unit one-block-recount-replay --workers 2 --case-timeout 180 \
  --case-mem 1536M --mem-max 4G --max-cases-per-worker 80 \
  --retry timeout,memory,crashed --prepare-only
OMP_NUM_THREADS=1 .venv/bin/python -B scripts/longrun.py run --out "$replay" --foreground --limit 20
OMP_NUM_THREADS=1 .venv/bin/python -B scripts/longrun.py run --out "$replay" --foreground
OMP_NUM_THREADS=1 .venv/bin/python -B "$ref/recount.py" "$replay/controls.json" --controls --with-four
OMP_NUM_THREADS=1 .venv/bin/python -B "$ref/recount_validate.py" --output "$replay/validation.json"
OMP_NUM_THREADS=1 .venv/bin/python -B "$ref/recount_compare.py" --run "$replay/results.jsonl" \
  --output "$replay/triples.jsonl.gz" --wide-output "$replay/wide.jsonl.gz" --summary "$replay/summary.json"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json
```

Use an empty replay directory for a fresh timing. The indexed pilot read seven raw stages in 28.08 seconds with a process high-water mark of 860,020 KiB. Its largest stage, on 96 distinctions, took 19.64 seconds. The two-worker trial completed the first 20 rows in 18.82 seconds, with a maximum sampled process footprint of 523 MiB during that trial. It included the 12 changed-release stages and eight previously omitted stages. Resuming the remaining rows took 1,005.48 seconds, with a maximum sampled case footprint of 1,505.32 MiB. [Pilot rows](recount_pilot_indexed.jsonl.gz) · [Shared runner configuration](recount_run/job.json) · [Final runner state](recount_run/state.json)

Literal truth tables agreed with the new reader on all 71,828 structurally eligible rosters across 30 small stages. They included the five-knot stage, two copies sharing a block, a renaming with nonconsecutive distinction labels, and 24 fixed-seed cases. The two rejection controls exposed 166 rosters determined by a single law and 34 rosters missing unequal words. All four built controls reproduced their strict triple and sign counts on replay. The projected six-word relation passes K1–K3. [Literal validation](recount_validation.json) · [Built controls](recount_controls.json)
