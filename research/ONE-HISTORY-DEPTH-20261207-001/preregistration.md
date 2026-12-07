# Does depth keep rising on one history? Pre-registration

Epic `ONE-HISTORY-DEPTH-20261207-001` (`SUBSTITUTE-UPPER-THIRDS-20261206-001#2`; goals G18, G17), 2026-12-07. Frozen
2026-12-07 before the census run; the pilot below was seen before freezing. The canonical K1–K3 test is unchanged.

## The question

The closed substitute study worked under A461: the weight-one A454 lower is stopped at a ready prefix and the A461 upper is
drawn on it for ever, so the depth of a join is capped by what the stopped lower can pay. This study drops the stopped
lower. One history is grown under one law and its own first W names are read as the originals. Against each prefix it
reads every later old write with the closing reader of direction 1 and asks whether the greatest depth of a credited
closing keeps rising as W grows, and how the closings per old write fall as the history grows past the prefix.

## In standard terms

A random 3-uniform not-all-equal system grown one constraint at a time under a whole-stage gate (every unwritten triple
keeps all eight assignments, every written one its six). Fix the first W variables as inputs. A credited closing is a later
constraint that removes one assignment and its complement from an otherwise full panel of inputs and one grown variable,
forced through two disjoint one-step derivations, each needing its own input constraint. Its depth is 1 + the smaller
depth of its two parts. The quantities are the largest depth and the closings per constraint, as functions of W and of
width over prefix n/W, along sample paths.

## Prior work in the program

Searches (2026-12-07, `--until 2026-12-07 --exclude ONE-HISTORY-DEPTH-20261207-001`):

`python3 -B scripts/track.py objects "earlier names read as originals" --until 2026-12-07 --exclude ONE-HISTORY-DEPTH-20261207-001`
`python3 -B scripts/track.py objects "depth against a prefix of the same history" --until 2026-12-07 --exclude ONE-HISTORY-DEPTH-20261207-001`
`python3 -B scripts/track.py objects "upper born names as originals lower" --until 2026-12-07 --exclude ONE-HISTORY-DEPTH-20261207-001`
`python3 -B scripts/track.py objects "Strahler number of forcing" --until 2026-12-07 --exclude ONE-HISTORY-DEPTH-20261207-001`
`python3 -B scripts/track.py objects "single A461 history grown from one knot" --until 2026-12-07 --exclude ONE-HISTORY-DEPTH-20261207-001`

- `GROWN-RECURSION-20261205-001` — a relative: two wholly grown readings linked on one uninterrupted chronology (75 losses in
  546 births, no complete paid prospective pair). This study reads every closing against several prefixes instead.
- `GROWN-LOWER-SUPPLY-20261206-001` — a relative: one grown lower supplying a depth-three reading with eight original
  causes; here the lower is the history's own prefix.
- `COMPOSE-GROWN-JOINS-20261206-001` — a relative: a prime word needing two earlier joins and four lower knots.
- `ALMOST-SURE-JOIN-SUPPLY-20261206-001` — same question one level down: an A454 history supplies lowers for every finite
  depth almost surely, with the upper births prescribed; here the upper is drawn.
- `FIFTH-JOIN-TAIL-20261206-001` — the archived depth-five construction this study's question generalises (2^d lower causes).
- `SUBSTITUTE-UPPER-THIRDS-20261206-001` — the predecessor: the route theorem, the pinned names on five A461 tapes
  (law B here), the second closing (A463).
- `RANDOM-UPPER-JOIN-20261206-001` — the A461 clock and the 1/n cost of a named old third.
- `RUNNING-CLOSINGS-20261207-001` — direction 1, open: its reader is this study's instrument, used unchanged.
- `SEQUENTIAL-WALL-20261116-001`, `LAYER-RANK-20261117-001` — the program's Horton–Strahler measurements on random circuits
  (largest Strahler number about d^0.41 layered, a few phases unlayered); offered here as an intuition only.
- `SIXTEEN-CAUSES-20261206-001` — a relative: sixteen separate lower causes at the fourth level, where one or two of the
  required knots already explain most losses; the cause bound reported here asks the same of every credited closing.
- `NEWBORN-TABLES-AND-THREE-DONOR-RETURNS-20261121-001` — unrelated (a receiver return through three donors), matched on words.
- `OLD-CORE-20261112-001`, `PREFIX-END-20261112-001` — unrelated (ends of growing patterns), matched on words only.

## Prior work outside the program

The Horton–Strahler number of random binary trees grows like log₄ of the size (Flajolet, Raoult and Vuillemin 1979); a
balanced join needs two parts of equal depth, so it is the same counting. No result on depth of joins in growing
constraint systems is known to me.

## Settled by construction (stated, not tested)

- **Late writes are finitely many at a fixed prefix** (C(W,3) triples, none written twice); their rate is order W·K/n²
  per draw (`late_writes.md`).
- **Depth one is close to a count of writes** (advisor, 2026-12-07): an old write with two prefix names, each in a lower
  knot, and an upper-born third has depth-one candidates; "lost after" holds for every candidate. So credited closings
  are compared with the count of such writes, which thins as n/W grows (`null_classes.py`).
- **The reader's caps and omissions** (direction 1): one-step forcing along births and credited closings only, measured
  originals ≤ 13, original supports ≤ 4 originals, 12 supports per literal kept by depth; no sibling, four-to-three,
  parent-at-common-original or matched true/fresh test. It over-credits against the paid standard; its depths are
  provisional until direction 1 calibrates and freezes it. A depth-d credit need not have 2^d distinct lower causes, so
  each closing also reports min(d, ⌊log₂ |causes|⌋).
- **The law from one knot stalls** with probability 81/182 by hand (98 of 200 seeds, `histories/stall_rate.json`), always
  at the four-name closure after three births.

## Population

- **Law A.** The A461/A428 upper weighting (uniform held pair; present third 9/10, next fresh name 1/10; a refused or
  repeated offer spends a raw draw; the archived gate) run from the single knot (0,1,2), seeds in order; the first eight
  that do not stall: 0, 2, 6, 8, 9, 10, 15, 16, each to 3,000 accepted births, with the drawn pair stored
  (`histories/grow.py`, `histories/survivors.json`).
- **Law B.** The five stored A461 tapes of the predecessor (A454 weight-one lower stopped at 47 or 139 names), replayed
  with the drawn pair recovered and asserted identical (`histories/replay_B.py`).
- **Prefixes.** Law A: W = 24, 47, 100, 200, 400. B47: 47, 100, 200, 400. B139: 139, 200, 400.
- **Readings.** Frozen: the lower is the stage just before name W is born; later knots wholly on the prefix are upper
  old writes (never credited, since a credited output is upper-born). Growing: such knots join the lower at their birth
  (`reader/growing.py`).
- **Window.** Every birth after the prefix until the width would exceed 3W (equal n/W), except W = 47 on the frozen
  reading, read to the tape's end for the long tail.
- **Reader.** `research/RUNNING-CLOSINGS-20261207-001/reader/closings.py` at sha256
  69fa19afb928afb4dbafc88dafb7be971ed1daaa7b878c379105a6d2fc2f5fab, snapshot `reader/closings_snapshot.py`, used unchanged.
  If direction 1 freezes a different version, the cases whose decisions it changes are rerun and both are reported.

Seed 0 (pilot, frozen reading, W = 47, 100, 400, partly read with this and an earlier reader version) was seen before
freezing. It is reported but left out of every confirmatory count; the confirmatory law-A tapes are seeds 2, 6, 8, 9,
10, 15, 16.

## Measurements

For each case: every old write with its births after the prefix, width, names on the prefix, candidates, credited flag
and depth; every credited closing with depth, output, operands, re-closing flag (A463), width, causes and late causes.
Tabulated by n/W bins (1–1.25, –1.5, –2, –2.5, –3, –4, –6, –10, beyond): credited closings per old write by class (0, 1 or
2 prefix names); greatest depth; depth-2 and deeper closings per original; new joins against re-closings.

## Predictions (frozen)

Confirmatory law-A tapes unless stated; cells are (tape, W) with n/W ≤ 3.

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gate: `archived_check.py` reproduces the ten archived closings with the snapshot; the replayed law-B tapes equal the stored ones | either fails |
| P1 | Depth does not keep rising with W: greatest depth is at most 2 in at least 29 of the 35 law-A cells, 3 in the rest, 4 in none; and greatest depth at W = 400 exceeds that at W = 47 on at most 2 of 7 tapes | more than 6 cells reach 3, any reaches 4, or W = 400 exceeds W = 47 on 3 or more tapes |
| P2 | Depth-2 closings per original at n/W ≤ 3, pooled over the 7 tapes, are within a factor 3 of each other at W = 47, 100, 200, 400 (compounding per original does not depend on W) | the largest over the smallest exceeds 3 |
| P3 | Credited closings follow the null: at every (tape, W) the credited count at n/W ≤ 3 is between 0.5 and 1.5 times the count of old writes with two prefix names | any cell outside |
| P4 | Against a fixed prefix the supply thins: on W = 47, credited closings per old write at n/W > 6 are below half those at n/W ≤ 3, on every tape | any tape fails |
| P5 | A later prefix renews the supply: total credited closings at n/W ≤ 3 rise with W (24 < 47 < 100 < 200 < 400, ties allowed) on at least 6 of 7 tapes | 2 or more tapes break the order |
| P6 | The growing lower changes little: late-cause share of credited closings at most 10% at W ≤ 100 and at most 30% at W = 400; greatest depth changes by at most 1 in every cell | any cell outside |
| P7 | Reader caps do not bind: cap 36 and original supports of 6 leave greatest depth unchanged and change credited counts by under 10% | any of the four cases outside |
| P8 | Law B behaves alike: P1's bounds hold on all 19 law-B cells, and P3 on every law-B cell | any law-B cell outside |

## Runs and stop rule

80 cases through the shared runner (`job.py`): 59 frozen main cases, 17 growing (A seeds 2 and 6, B47 seed 1, B139), 4 cap
cases. Timing on the pilot with this reader: about 0.3–1 s per birth; cases take 2 to 40 minutes; about 20 CPU-hours in
all, about 1.5 hours on 12 workers, 512 MB per case (measured below 60 MB). Registered in `docs/LONG_RUNNING.md`. The
study stops when the table is filled; results are provisional on the reader's calibration (direction 1) and referee
pending. The advisor (Fable 5.2) was consulted twice before freezing (hivemind, 2026-12-07): it found the cap of 2^d lower
knots is not in the registered standard, that depth one tracks a null count, and asked for equal n/W, W = 24, the cap
test and per-write records, all adopted.

## Deviation before the run

2026-12-07, 21:40 UTC. Direction 1 tightened its reader after this contract was committed: a depth-d credit now needs both
parts at depth d − 1, a full panel, and 2^d separately necessary lower knots, 2^(d−1) on each side (a candidate with fewer
is credited at the largest depth its causes support), and it reports the count of candidates failing each condition. The
first launch (snapshot 69fa19af…) was stopped after three cases, none of them read, and the census was relaunched on the
new version, snapshot `reader/closings_snapshot.py` at sha256 bfc05db0096aae8a80878de62a2011683b01213e9d7e8251df476db8f15aea67.
With the snapshot and `reader/growing.py` the ten archived closings are reproduced (depths 1, 1, 2 on 47 originals; 1, 1,
2, 1, 1, 2, 3 on 139, with 2, 2, 4 and 2, 2, 4, 2, 2, 4, 8 causes). The per-write records now also keep the reader's
failure counts. The predictions are unchanged; the cause bound min(d, ⌊log₂ |causes|⌋) now equals d by construction.

2026-12-07, 22:00 UTC, scheduling. Timing of the first W = 200 and 400 cases put the whole census near three hours on 12
workers, over the two-hour limit, with the scaffold cases last in the order. The growing-lower cases on law A seed 2 and
B47 seed 1 and the four cap cases were moved to a second unit of 4 workers (`job_scaffold.py`, same `run`), started at
once. The main unit is stopped when it reaches its own growing cases; the growing cases on law A seed 6 and B139 are run
only if time allows and are otherwise reported as not run. No result of a moved case had been read.

2026-12-07, 22:10 UTC, reader frozen. Direction 1 froze its reader (sha256 2d8e3bb848009654d9eee9559a08d157643f20f263c5ca16873d6590ddbaf024,
`research/RUNNING-CLOSINGS-20261207-001/frozen.sha256`). It adds one filter to candidate pairs of parts (no shared lower
knot, neither part's measured originals inside the other's) and a coverage count; no other decision changed. Both units
were stopped 30 minutes in and relaunched on the frozen snapshot, so every number reported comes from it; the 14 cases
finished under bfc05db0 are kept in `superseded_bfc05/` as a comparison only. With the frozen snapshot the ten archived
closings are reproduced. To keep the census near two hours on 13 workers (direction 1's census shares the machine), the
window for W = 200 and 400 is cut from 3W to 2W, and P1, P2, P3 and P5 are evaluated at n/W ≤ 2 for every W (the smaller
prefixes are also reported to 3W). No case result of the frozen reader had been read.

2026-12-07, 23:26 UTC, law-B loader. Every law-B case failed at import in both units: the stored lower's loader imports a
module that imports a module named `job`, which resolved to this study's `job.py` inside the runner. `histories/prefix.py`
now reads law B from the replays in `histories/` (checked identical to the stored tapes, start and births), and all 26
law-B cases (19 main, growing on B47 seed 1 and B139) run in a third unit, `job_lawB.py`. With the two restarts and this
rerun the census takes about three and a half hours in all instead of two; nothing else is changed.

