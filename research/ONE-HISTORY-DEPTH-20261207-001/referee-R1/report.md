# Referee report R1: ONE-HISTORY-DEPTH-20261207-001

*Saved by the study's thread from the referee's final message, unchanged in substance: the referee (a background Claude
Opus subagent at extra-high effort, Codex being unavailable until 12-13) could not write this file itself. Its code is in
`code/`, outputs in `results/`, logs in `logs/`. None of its checks imports a module of the author's or of direction 1,
and it ran none of the author's scripts; it read the author's data files directly. Every run was capped with
`prlimit --as=8589934592`, at most two at once.*

## Verdict: confirmed with fixes

The headline holds as a computed statement about this reader: greatest credited depth is one in all 80 run files. All
16,245 credited closings pass the referee's own SAT recheck, and none of the 247 closings at nominal depth two can reach
depth two.

The fixes fall in three groups:
- **One prediction scored on the wrong window.** P7 is scored at width ≤ 2W, but at its registered window (≤ 3W) it fails.
- **Stated numbers and one proof step.** Three numbers or ranges are misstated, and one step in `late_writes.md` is called
  proved but is not justified as written.
- **The explanation of why depth two fails.** The reader's "dead" depth-one parts were all dead when the reader made them,
  so they are an artifact of how it merges readings, not readings spent by later knots. Joining the readings of actual
  depth-one closings fails differently: the two readings clash, mostly already on the prefix lower.

## Claim 1: depth stays at one

**Upheld.**
- **All cases.** All 80 run files have greatest depth one. The `old_writes` rows and `closings` agree in every file.
- **Every closing, not a sample.** Every credited closing in every case was rechecked (`code/r1_closings.py`), 16,245 in
  all, on the literal stage: the prefix lower plus every birth before the write. Every one passes:
  - the write equals operands plus free, and the free name is upper-born;
  - the panel is full before the write, and after it exactly the word and its complement are lost;
  - every proper projection is allowed after (prime);
  - each listed cause is a lower knot whose omission alone returns the word, and there are at least 2^d of them;
  - the measured reading has a state and forces both operands.
- **Separately necessary lower knots.** Counted over the whole lower, not only the reader's causes: 2 for 16,116
  closings, 3 for 120, 4 for 9.
- **Nominal depth two.** All 247 closings the reader ranked at nominal depth two have exactly 2 separately necessary lower
  knots in the entire lower. None can carry four, so none can be credited at depth two whatever supports are chosen.

**Observation, not an error.** Seven depth-one credits do have four causes that split two per side (A s10 W100 write
316, A s2 W200 #264, A s8 W47 #188, A s9 W200 #180, B139 growing #691, B47 s1 W100 #264, B47 s2 W400 #388). Their operands
are originals forced through two-knot lower chains, which are depth-0 parts, so depth one is correct under the reader's
recursion, which requires parts that pass through a credited closing.

## Claim 2: power and the diagnostic

**Upheld.**
- Law A writes on three upper-born names at width ≤ 2W, per tape: 1–7 (W=24), 2–5 (47), 3–7 (100), 8–18 (200), 7–24 (400).
  Law B at ≤ 2W: 1–24 per tape.
- Law A seed 2, W=47, read to the end: 1,049 such writes, 9 credited. Other tapes: 1,057–1,185 with 2–7 credited.
- Only these writes can carry depth two: the reader gives originals only depth-0 supports.
- The law A table (11.3/0.47/0.24 … 425.3/1.06/0.65), the new-join shares (30/39/48/57/67%) and the thinning bins (0.258,
  0.483, 0.231, 0.099, 0.015; two-prefix-name credited share 0.54–0.82; 5,517 of 7,498) all match.

**Fix.** decision.md says "only 1 to 24 such writes per prefix in the windows read". That range holds at width ≤ 2W only.
The windows read go to 3W for W ≤ 100, where law A has 10–31, 13–25 and 28–46 per tape; W=47 was also read to the end,
with about 1,050–1,185 per tape. finding.md states the qualifier correctly; decision.md drops it.

**Diagnostic rerun** with the referee's own re-implementation of the reader's bookkeeping (`code/myreader.py`): on the
archived 139-name history it credits depths 1, 1, 2, 1, 1, 2, 3; it reproduces every old-write row (candidates, tried,
credited, depth, failure counts) of A s2 W47 (164 rows to 3W) and B47 s1 W47 (190 rows). Two diagnostic rows, checked with
its own SAT calls, match exactly:

| Row | Writes | Pairs | Well-formed | One part dead | Other | Thin, too few causes |
|---|---:|---:|---:|---:|---|---:|
| A s2 W47 | 14 | 4,838 | 104 | 104 (50 with both dead) | — | 24 |
| B47 s1 W47 | 13 | 5,104 | 248 | 238 | 10 with parts alive but jointly impossible | 102 |

**New finding.** Every dead part was already dead when the reader made it: 154 of 154 on A s2 W47 and 338 of 338 on B47 s1
W47 had no state on the stage of their own creation. The deadness comes from merging readings without a check, not from
later knots spending them. A variant keeping only live supports (A s2 W47, cap 12) gives the same 55 depth-one credits,
but none of its 3,976 depth-two pairs is well-formed. At this cap the reader has no live well-formed depth-one part, so its
zero at depth two has essentially no power of its own.

**Not checked:** the A s2 W100 diagnostic row (the replay hit the 30-minute cap).

## Claim 3: is "depth one" about the law or the reader?

A bounded search on law A seed 2, W=100, n/W ≤ 3, without the reader (`code/r3_search.py`, `r3_hits.py`, `r3_verify.py`).

**(A) The brief's test.** Every old write two of whose names are outputs of earlier credited closings: 18 writes and 57
pairs of closings. Each part's reading is its closing's own measured word, oriented so both outputs are forced to the same
bit; every prime sub-word of the joined word was tested.
- 5 pairs clash on a name.
- 46 joined readings have no state, although each closing's reading is alive by itself: 42 already impossible on the
  prefix lower, 1 at the later closing, 3 through later births.
- The 6 remaining pairs give 26 prime words, 5 of them on full panels.

**(B) Reader-free sampler.** On every write on three upper-born names (28 writes, 84 orientations), 60 random states per
orientation, kept when the measured originals force the lost word, each cut to a minimal word: 373 distinct minimal lost
words, 206 prime on full panels; 97 meet a loose two-per-side cause count.

**Strict recheck** of every candidate whose parts both go through a credited closing (11), with CaDiCaL, under the reader's
separation rules (no shared lower knot, separate upper knots, neither reading inside the other): none qualifies at depth
two. Most fail on a shared lower knot or identical readings. The nearest miss is write 419, (162, 196, 214): prime on a
full panel, 16 separately necessary lower knots, causes 2 and 14 on disjoint lower and upper knots, both parts through
credited closings (198 and 278); it fails only because one part's reading lies inside the other's (direction 1's freeze
filter), and the reader could not see it anyway: the second part forces an original only through upper-born names, longer
than one-step forcing.

**Bound:** one tape; outputs of closings used directly; 60 samples per orientation. Cap 36 and original supports of 6 also
give greatest depth one in every file.

**Reading.** On this tape the zero survives a reader-free bounded search, so within the bound it is not only the reader.
The reader's own zero carries almost no information; the law-level obstacle is that the readings of separate closings clash
or share knots.

## Claim 4: null count and thinning

**Upheld.** The tape recount equals `null_classes.json` in all 14 cells checked (A s2, A s9 and B47 s1, every W). P3 fails
only at A s9 W24 (0.286) and A s15 W24 (0.35), at ≤ 2W and ≤ 3W; every other cell is 0.59–1.43. P4: early 0.26–0.46
against late 0.015–0.032. P5: all seven tapes rise with W. P6: 9 of 17 fail (late-cause shares 0.14–0.50 at W ≤ 139,
0.10–0.19 at W ≥ 200). At W=400 seed 2, writes with one prefix name: 125 of 143 credited.

**Fix (P7).** The deviation moved only P1, P2, P3 and P5 to n/W ≤ 2, but `analyze.py` also scores P7 at ≤ 2W. At P7's
registered window (≤ 3W) cap 36 changes credited counts by +23.6% at W=47 (55 to 68) and +14.2% at W=100 (176 to 201), so
P7 fails in 2 of 4 cases. Greatest depth is unchanged.

**Fix (law B range).** decision.md says "Law B gives 0.75 to 1.06 per prefix name". Per cell at ≤ 2W the range is
0.75–1.17 (B47 s1 W47 1.17, B47 s1 W200 1.095); 0.89–1.05 is the mean of the four B47 tapes at each W.

## Claim 5: histories

**Upheld.** An own generator with an exact whole-stage gate (no shortcut for fresh offers) regrows law A seed 2 to 300
births: accepted triples and paying pairs identical, over 1,082 offers (113 fresh accepted, 7 fresh refused, 187 old
accepted, 775 old refused, 117 repeats). The stall chance is exactly 81/182 by enumeration; the four-name closure is the
only stalled stage reachable before a fifth name (32 stages); 98/200 against 89.0 expected (z = 1.28, two-sided p = 0.20).

**Fix (A467).** It says not stalling "selects between two five-name stages". There are three up to renaming, with chances
52/101, 36/101 and 13/101.

## Claim 6: late writes

**Partly upheld.** P_t ≥ 2(n_t − n_0) holds along all 13 tapes. The step "at most 3K'_t of the P_t held pairs" is not
justified: upper knots with two prefix names also make held pairs on the prefix (20–291 such pairs per tape and W). The
inequality held on every tape, with at least 62 to spare, but the proof needs K'_t to count knots with at least two prefix
names, or the count of prefix pairs used directly. "About 97%" fresh acceptance: law A tapes run 0.86–0.99, pooled 0.93.
The pilot counts 113 and 130 match seeds 0 and 2 within one, and 1,872 matches.

## Claim 7: overclaims

The reader's provisional status is carried throughout.
1. **The mechanism for the failure at depth two.** The intuition paragraph and direction #5 rest on readings being "spent
   by later knots" and say "usually" without a weighting. Both are contradicted: every dead part checked was dead at
   creation (claim 2). Correction item (2) swapped a law-level statement (the readings clash on the prefix's own knots) for
   one that holds only of the reader's merged readings; for real closing readings the clash on the lower dominates (claim 3).
2. **Numbers.** The "in the windows read" range, the law B range and P7 "Holds".
3. **Proof step.** The late-write bound is called proved with an unjustified step.
4. **Unweighted word.** "they simply become rare" names no weighting; it means share of old writes.
5. **Minor.** CPU time is 37 hours by the runs' own seconds, not "about 30". The runs record reader sha ff479d93…, the
   snapshot file with its added paragraph; its body is byte-identical to direction 1's frozen file (2d8e3bb8…).

## Not checked

The A s2 W100 diagnostic row (cap); the 47-name archived control (its tape is built through another study's code); claim 3
on a second tape; the diagnostic rows for cap 36, A s6 W200 and B47 s2 W100 were recounted from the author's diag files only.
