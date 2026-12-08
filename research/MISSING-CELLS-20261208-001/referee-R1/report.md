# Referee report R1 · UNPAID-READINGS-20261208-001 and MISSING-CELLS-20261208-001

The referee was an independent Claude Opus subagent working from [the brief](brief.md) with its own code (`refcore.py`, CaDiCaL 1.5.3), which imports nothing from either study or the archive. It ran the generator only as a black box, with hooks recording each raw offer (`gen_trace.py`). It took the stored censuses as the source of readings and did not rerun the frozen reader. The harness did not let it write this file, so the thread saved its report here; its scripts and results are in this folder.

## Verdicts

- **UNPAID-READINGS: confirmed.** The population, every pairing's rung, the table, the totals, the controls and the four-to-three account reproduce exactly. One optional wording fix.
- **MISSING-CELLS: confirmed with fixes.** The generator, both refusal rules, every count in cells.json, the Fisher tests and all 30 joins reproduce, and all 30 pass the six tests in the referee's code. Two problems with the finding:
  - The headline is refuted by the study's own span cell. "Joins appear only when the upper writes no knot wholly on the originals" and "the join does need [the closed rule]" cannot stand: the span tape carrying its two joins had accepted 63 knots wholly on the originals before birth 140.
  - Three of the 30 joins fail the complete-original sibling, which the ladder ran but the finding did not report.

## A. UNPAID-READINGS

- **Population and ladder.** The 40 censuses give 177 rows: 95 closed, 20 open, 23 running closings, 39 neighbour third. The referee climbed all 177 rows and all 1,542 pairings, checking the full panel before the table. Per row, the pairing counts and rungs equal rows_v2 exactly. The totals match: 232, 1,250, 28, 9, 6 and 17. The frozen rows differ only between the full-panel and table rungs, by 34 rows. No pairing's rung comes from a duplicated name (`ladder.py`, `compare_unpaid.json`).
- **Controls and table.** Each of the 16 built joins has exactly one pairing passing all six tests, and it passes the sibling. The table recounts exactly from rows_v2. Birth 96 holds the only passing pairing outside the controls.
- **Earlier closings.** 101's credited closings are at births 17, 24 and 31; 108's at 39, 47, 49 and 70.
- **Four-to-three.** The five closed rows failing only four-to-three each close the pairing's own pair, held with an original third.
- **Hashes.** The frozen hashes verify.
- **Optional fix.** The decision's "finds the birth-96 join itself" should say the reader credits the same write at depth two by another reading.

## B. MISSING-CELLS

1. **Generator: confirmed** (`gen_trace.py`, `gen/prefix_compare.json`).
   - **Reruns.** The black-box reruns reproduce the prefixes and bases of closed 47, closed 139, span seeds 1 and 3, and open 139. They reproduce whole 300-birth tapes of closed and open 94 at seed 9, and the two-constituents closed seed-1 tape to 1,000 births.
   - **Refusals.** Every raw offer was compared with the referee's own predicate, and the generator refused exactly the matching offers.
   - **The tapes.** The closed tapes hold no knot wholly on the originals. The span tapes hold none with an original from each constituent, but 684 wholly on the originals.
   - **A469 against A468.** Of the span refusals, 62 and 53 held an upper-born name, so A469 is neither narrower nor wider than A468.
2. **The 30 joins: confirmed** (`verify_joins.py`, `verify_joins.json`, `sibling.py`, `sibling.json`).
   - **The six tests.** All 30 pass, and so do all 71 passing pairings in those rows. Each part is a valid credited closing at its own birth, and the causes split two per side.
   - **Held pairs.** 29 operand pairs were never held; one was held with an upper-born third.
   - **The sibling.** 3 of the 30 joins fail it: closed-139 seed 2 birth 219, and closed-94 seed 21 birth 171 and seed 22 birth 183. With it required, closed 94 has 12 of 35 tapes (Fisher 7.8 × 10⁻⁵).
   - **Constituents.** 18 of the 20 joins on the 94-original lower have causes in both constituents. Two lie wholly in constituent A: seed 27 birth 125 and seed 39 birth 88.
3. **Counts: confirmed, with slips** (`compare_cells.py`, `compare_cells.json`).
   - **What recounts.** Every figure in cells.json recounts, as do the Fisher p-values (3.11 × 10⁻⁵ and 0.0128).
   - **The interval** for 13 of 35 is 0.215 to 0.551, so its lower end is 0.21.
   - **The span cell** separates from neither arm (p = 0.19 and 0.18).
   - **Rows failing only four-to-three** are 23 over all cells, not 22; 22 of them close a pair held with an original third.
4. **The open arms.**
   - **Stored readings.** The open-arm zeros are zeros of pairings of a capped reader's stored readings, and the open arms store far fewer: 2,651 against 6,537 depth-one credits on the 94-original lower.
   - **The reader's own credit there.** Its only depth-two credit on an open arm fails four-to-three (open-139 seed 4 birth 300; pair held with original 18).
   - **Readings the ladder misses.** On closed-94 seed 15 births 162 and 189, and seed 32 birth 122, the reader's own depth-two reading passes every test the ladder ran, and every parent findable, while the ladder classes those rows lower (`reader_credits.json`).
   - **No confound by births read.** The open 139-original tapes were read further, and every closed join lies within their reach. At matched births up to 350: 5 of 8 against 0 of 8, with 36 rows against 3 (`confound139.txt`).
   - **Post hoc.** The 139-original comparison is post hoc.
5. **Overclaims in MISSING-CELLS.**
   - The headline "only when" and "does need it" (refuted by the span cell).
   - "A narrower rule (A469)", in the finding and in A468's history.
   - "All the archived paid standard's tests except the matched comparisons". The sibling was run and not reported, and other archived tests were not run: the parents' outputs jointly held, an anchored pre-closing state, the cut, reimposition and bypass tests, and the pinned four-to-three.
   - The held-pair mechanism stated for the open arms. No open row reaches four-to-three.
   - The closed-47 explanation stated as fact, where it is a hypothesis.
   - The prediction table: the credence 0.8, not 0.75, and the omitted failed predictions.
   - Counting: joins count writes (30), not pairings (71); joins on one tape can share parts.
   - The recheck covered 30 of 71 pairings, undisclosed.
   - The open-139 p not marked post hoc.

## Fixes needed

**MISSING-CELLS**
1. Rewrite the title and lead.
2. Call A469 a different rule, not a narrower one.
3. Report the sibling and name the tests not run.
4. Correct the interval and the 22/21 counts.
5. Say that joins count writes.
6. Disclose the recheck's coverage.
7. Mark the 139 comparison post hoc.
8. Confine the held-pair mechanism to the closed and span arms.
9. State the closed-47 reading as a hypothesis.
10. Give the full prediction list.
11. Optionally, note the smaller stored books and the reader's own readings the ladder misses.

**UNPAID-READINGS**
1. The decision's Scaffolds wording (optional).

## Not checked

- The frozen reader itself (not rerun).
- The birth-96 further checks.
- The archived tests the authors did not run.
- Full-length regeneration of the missing-cells tapes.
- The base of the run_47 tapes (taken from a matching stored tape).
- Seeds 44 to 64.
- The run records and timing.
