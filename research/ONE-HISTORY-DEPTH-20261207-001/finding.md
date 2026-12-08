# Depth stays at one on a single history

**The reader credits only depth-one closings on 13 histories read against their own earlier names, at every prefix from
24 to 400 names, in all 80 cases, under both starts, both readings of the lower and two wider support caps.** A larger
prefix gives more depth-one closings, about one per prefix name by the time the width has doubled once the prefix holds 100
names or more. A depth-two credit needs a write on three upper-born names; such writes are few in the windows read (1 to
24 per history at width up to twice the prefix), so a zero there has little power. The long read on 47 originals has
thousands of them, with 0 to 1% credited at any depth. Where the reader lists a pair of depth-one parts that a write could
join, nearly every pair whose parts each carry two lower knots fails because one part's own reading has no allowed state;
the referee found every such part dead from the moment the reader made it, so the reader's own zero at depth two carries
little information. A reader-free bounded search on one history (the referee's) also found no depth-two join: the readings
of two separate closings clash, mostly already on the prefix's own knots. These are computed counts under the frozen reader
of direction 1, which reads one-step forcing only, refereed (confirmed with fixes). Nothing here bounds what longer
reasoning or another reader would credit. [Contract and deviations](preregistration.md) ·
[Per-case table](analysis.json) · [Depth-two diagnostic](diag_depth2.py)

## What was run

- **Histories.** Law A: the A461 upper weighting alone, from the single knot (0,1,2); the first eight seeds that do not
  stall (0, 2, 6, 8, 9, 10, 15, 16), 3,000 births each, about 1,150 names. Seed 0 was the pilot. Law B: the five stored
  tapes of the substitute study (A454 lower stopped at 47 or 139 names, then the same upper), replayed identically. Both
  laws use one upper weighting; they differ in the start.
- **Readings.** The first W names are the originals; the lower is the stage just before name W is born (frozen), or that
  plus every later knot wholly on the first W names (growing). Each case is read until the width would pass 3W (2W for
  W = 200 and 400), and W = 47 to the tape's end.
- **Reader.** Direction 1's closing reader, frozen (sha256 2d8e3bb8…), unchanged; `reader/growing.py` only lets the lower
  grow. A depth-d credit needs two parts of depth d − 1 with no shared upper or lower knot, a full panel before and exactly
  the word and its complement lost after, a prime word, and 2^d separately necessary lower knots, 2^(d−1) on each side. It
  reproduces the ten archived closings (depths 1, 1, 2 and 1, 1, 2, 1, 1, 2, 3). It has no positive control at depth two
  on a prefix reading.
- **Cases.** 80 in three systemd units (`job.py`, `job_scaffold.py`, `job_lawB.py`), 37 CPU-hours by the runs' own
  timings. The runs record the snapshot file's hash (ff479d93…), which is direction 1's frozen file (2d8e3bb8…) with one
  added header paragraph.

## Depth-one closings by prefix (computed)

Law A, the seven confirmatory tapes pooled, at width up to 2W:

| Prefix W | Lower knots | Credited per tape | Per prefix name | Per old write | Writes on three upper-born names per tape | Greatest depth | New joins |
|---:|---|---:|---:|---:|---|---:|---:|
| 24 | 45–89 | 11.3 | 0.47 | 0.24 | 1–7 | 1 | 30% |
| 47 | 108–157 | 34.1 | 0.73 | 0.40 | 2–5 | 1 | 39% |
| 100 | 243–333 | 97.9 | 0.98 | 0.56 | 3–7 | 1 | 48% |
| 200 | 504–619 | 209.9 | 1.05 | 0.63 | 8–18 | 1 | 57% |
| 400 | 1,028–1,195 | 425.3 | 1.06 | 0.65 | 7–24 | 1 | 67% |

*New joins* are credited closings whose two operands were not held together before (A463). Law B gives the same picture:
0.75 to 1.17 credited closings per prefix name per cell (means over the four 47-original tapes 0.89 to 1.05 at W = 47 to
400), depth one in all 19 cells. Every case, including pilot seed 0, the 17 growing-lower cases and the 4
cap cases (support cap 36, original supports of up to 6 originals; the cap of 13 measured originals was not widened), has
greatest depth one.

**Against a fixed prefix the supply thins, mostly by composition.** On W = 47 read to the end (seven tapes pooled),
credited closings per old write are 0.26 to 0.48 below width 1.5W, 0.23 at 3W, 0.10 at 6W and 0.015 beyond 10W. The
credited share of writes with two prefix names stays between 0.54 and 0.82 in every width bin; what falls is their share
of all writes, as writes on upper-born names take over. Writes on three upper-born names are 5,517 of the 7,498 old writes
beyond 10W, and almost none are credited at any depth. The credited count is 0.6 to 1.4 times the count of writes with two
prefix names in every cell but two at W = 24 (0.29, 0.35); at W = 400 writes with one prefix name are also credited
often (125 of 143 on seed 2), so that count is a rough guide, not a construction.

## Why no depth-two credit appears (computed, six cases)

Before each old write `diag_depth2.py` lists every pair of supports the reader would rank at depth two (both parts of
depth one, the reader's filters) and tests them in the reader's order with the reader's own solver calls. A pair is
*well-formed* when each part's support carries at least two lower knots, as a depth-two credit needs; the rest are *thin*.

| Case | Writes offering a pair | Pairs | Well-formed | Well-formed: one part's own reading has no state | Other first failures of well-formed pairs | Thin pairs reaching the cause test |
|---|---:|---:|---:|---:|---|---:|
| A seed 2, W = 47, to 3W | 14 | 4,838 | 104 | 104 | — | 24, too few causes |
| A seed 2, W = 47, cap 36 | 18 | 63,742 | 10,670 | 9,958 | knot on equal names 286, union on the lower 160, at the later part 144, tied later 8, output already held 20, not prime 92, table 2 | 42, too few causes |
| A seed 2, W = 100, to 3W | 22 | 9,554 | 234 | 210 | knot on equal names 12, union on the lower 12 | 142, too few causes |
| A seed 6, W = 200, to 2W | 15 | 6,792 | 156 | 138 | union on the lower 12, not prime 6 | 338, too few causes |
| B47 seed 1, W = 47, to 3W | 13 | 5,104 | 248 | 238 | knot on equal names 8, union on the lower 2 | 102, too few causes |
| B47 seed 2, W = 100, to 3W | 23 | 11,620 | 328 | 308 | at the later part 12, union on the lower 8 | 200, too few causes |

*One part's own reading has no state*: the measured originals of one part's support, with their values, are already
impossible before the write. The reader derives supports for a closing's output by merging its operands' supports without
checking that the merged reading can occur. The referee found every such dead part (154 of 154 on A seed 2 at W = 47, 338
of 338 on B47 seed 1) already dead on the stage where the reader made it, and a reader keeping only live supports finds no
well-formed depth-two pair at all on A seed 2, W = 47: an artifact of the reader, not readings spent by later births. *Knot on equal names*: a knot of the stage
lies wholly on measured originals the joint reading sets equal. *Union on the lower*, *at the later part*, *tied later*:
each part's reading can occur but not both together, already on the prefix's own knots, on the stage where the later part
was completed, or only after later births. Thin pairs fail the same ways, and those that pass the panel tests lack two
separately necessary lower knots on some side. No pair reached depth two. Only 13 to 23 writes per case offered any pair.

## Referee (R1, confirmed with fixes)

The referee rechecked all 16,245 credited closings with its own SAT code on the literal stages: every one passes, and all
247 ranked at nominal depth two have exactly two separately necessary lower knots in the whole lower, so none could carry
depth two. Its own re-implementation of the reader reproduced every old-write row of two cases and two diagnostic rows. On
law A seed 2 at W = 100 to 3W it searched without the reader: of 57 pairs of earlier credited closings that a later write
names, 5 clash on a name and 46 joined readings have no state although each is alive alone (42 already on the prefix lower,
1 at the later closing, 3 through later births); 26 prime words remain, and a strict recheck of every candidate whose parts
both pass through credited closings (11) finds none that qualifies at depth two. The nearest miss, write 419, is prime on a
full panel with separately necessary lower knots on disjoint parts and fails only because one part's reading lies inside
the other's; its second part needs longer than one-step forcing. Bound: one tape, 60 random states per orientation. Its
fixes are folded in above: P7's window, the law-B range, the dead-at-creation reading of the diagnostic, the late-write
proof step, the CPU time. [Report](referee-R1/report.md)

## What this does not show

- It reads one-step forcing along births and credited closings. A depth-two join whose parts are held only by longer
  reasoning is not seen, and nothing here is a ceiling: the opportunities are few and the reader has no depth-two
  positive control on a prefix reading.
- Thirteen histories of 3,000 births under one upper weighting; widths to 3W (2W for the largest prefixes). No frequency,
  no almost-sure statement, no proof that depth two never occurs on a longer history or under another weighting.
- The archived depth-two and depth-three joins were built on A454 lowers with hand-chosen upper schedules; this says free
  A461 growth did not produce one in these windows, not that one is impossible.

## Predictions

| # | Outcome |
|---|---|
| G | Holds: archived closings reproduced; replays identical |
| P1 | Holds: greatest depth one in all 35 cells (at most 6 at three were allowed) |
| P2 | Void: no depth-two closing at any W, so the per-name ratio is undefined |
| P3 | Fails in 2 of 35 law-A cells (W = 24 on seeds 9 and 15, ratios 0.29 and 0.35); holds in all others and in law B |
| P4 | Holds on all seven tapes: 0.26–0.46 per old write at n/W ≤ 3 against 0.015–0.032 beyond 6, mostly by composition |
| P5 | Holds on all seven tapes: totals rise with W |
| P6 | Fails in 9 of 17 cells: late writes are causes of 14–50% of credited closings at W ≤ 139 (10% allowed at W ≤ 100, 30% above), 10–19% at W ≥ 200; greatest depth unchanged everywhere |
| P7 | Fails in 2 of 4 at its registered window (width ≤ 3W): the support cap 36 raises credited counts by 23.6% (55 to 68) and 14.2% (176 to 201); original supports of 6 change nothing; depth one in all four. First scored at ≤ 2W by mistake; the referee caught it |
| P8 | Holds: law B depth one in all 19 cells, P3's band in every cell |

## Reproduce

From the repository root, with the repository's `.venv`: `histories/grow.py --seed S --births 3000`,
`histories/replay_B.py`, then `job.py`, `job_scaffold.py` and `job_lawB.py` through `scripts/longrun.py`, then
`analyze.py`; `diag_depth2.py --law A --seed 2 --W 47 --stop 3` reruns the first diagnostic row in about five minutes.
