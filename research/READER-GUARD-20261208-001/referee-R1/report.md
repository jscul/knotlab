# Referee report R1 · READER-GUARD-20261208-001

The referee was an independent Claude Opus subagent working from [the brief](brief.md), with its own code: CaDiCaL, plus MiniSat for the layer check, with a selector on every knot. It imported nothing of the authors'. The harness did not let it write this file, so the thread saved its report here. Its scripts and outputs (`refcheck.py`, `layercheck.py`, `probe_s2_pair.py`, `probe_side_causes.py`, `runs/`) are in this folder; each run took under 10 seconds.

## Verdict: confirmed with fixes

Its own code reproduces every guard verdict on all 107 stored items and on the cap-48 reading of birth 96:
- all 67 ladder joins pass;
- 19 of 40 reader credits pass and 21 fail;
- the cap-48 reading fails.

On every accepted item its parents, causes per operand and part panels match the guard's. Its parent search is wider than the guard's: every earlier old write holding the operand, needed or not, credited or not. It finds no valid part the guard missed, so there are no false refusals here. The corrections stand.

## 1. Verdicts rederived

All 108 items agree, and every accepted item has exactly one valid pair of parents, the guard's.

**Samples that pass:**
- the archived join at birth 10;
- missing cells: 94 closed seed 33 birth 77, and 139 closed seed 5 birth 251;
- spare bits: 94 at 1/2 seed 26 birth 210, and 139 at 7/10 seed 2 birth 310;
- birth 96;
- spare bits 7/10 seed 31 birth 354;
- both two-constituents credits.

**Samples that fail:**
- missing cells 94 closed seed 15 birth 162: 132's closings read 55 directly;
- the cap-48 reading of birth 96: 4 and 50 are read directly;
- the four "no single necessary parent" refusals. Three operands (158, 162 and 131) are not the output of any earlier closing: they are fresh-born on a closing's output. The fourth operand's only closing reads original 2 directly and is not needed;
- the one-law credit at birth 545;
- missing cells 94 closed seed 42 birth 40;
- spare bits 7/10 seed 2 birth 310, as a reader credit;
- 139 closed seed 2 birth 192.

## 2. The guard's logic

- **Parents.** Restricting parents to necessary census closings is narrower than the definition. The wider search changes no verdict. The reason label "no single necessary parent" misdescribes three of the four refusals.
- **Outputs.** Assigning outputs by membership in the knot could mislabel a parent knot holding both operands. That never happens here.
- **The set at birth.** It is minimal, not least. On every accepted side the size search finds a single smallest set, and it is the guard's.
- **Causes.** The guard's cause test is equivalent to choosing four distinct causes, one per parent operand.
- **The reader.** Its 2^(d−1) causes per side are not tied to one cause per parent operand. For example, at 94 closed seed 15 birth 162, causes 66 and 68 both unforce 135 while 55 is read directly. Together with the depth stamped by `_derive`, this is how the invalid credits arise.

## 3. One layer up

**Depth three.** All 12 pairs were checked.
- One pair is incompatible, sharing parent 87 and its causes.
- For the other 11, the merged panel is not full at either checkpoint. In 10 of them the merged word itself has no state.
- In the 11th (139 closed seed 2, joins 144 and 232), the merged panel has a dead word. A sub-panel probe there found join 232's own five originals forcing both outputs on a full panel, but only through join 232, with the same four lower causes, so not as two parts.
- "No depth-three write is possible" is shown only on the merged stored readings.

**Used as a part.** All 123 writes reproduce: 67 have no full panel, 41 (not 38) have no stored reading of another name, and 15 are incompatible.

**The reuse claims are confirmed.** 163 on 139 closed seed 5 is paid at birth 251 through birth 134. 109 on 94 closed seed 33 is paid at birth 165 through birth 92. But "because each new join takes the shallowest reading" is not shown. The joins' depth-two readings fail as parts there, and the other operands have only depth-one readings.

## 4. Overclaims

- The miscount: 38 should be 41.
- The depth-three headline should be limited to the stored readings.
- The causal clause about the shallowest reading.
- The counts include one join 16 times. Distinct, 52 joins pass and 4 of 25 reader credits pass.
- The reason label for the four refusals.
- No stored record of the cap-48 check.
- The defect's three routes are not named: depth stamped through any support, fresh births inheriting depth, and causes per side not tied to operands.

## Fixes needed

1. Correct 38 to 41.
2. Limit the depth-three headline to the stored readings, and report the 10 and 1 split and the sub-panel probe.
3. Drop "shallowest reading".
4. Give distinct counts.
5. Correct the reason label.
6. Store the cap-48 output.
7. Name the three routes in the finding and in A464.
8. Guard hygiene: assign outputs by the free name, call the set minimal, and state that parents are restricted.

## Not checked

- The ladder joins' later steps.
- Other readings of refused writes.
- Depth three beyond the merged stored readings.
- Reader credits in other studies' controls and in the pilot reader.
- Other citations of reader credits.
- A rerun of the census.
