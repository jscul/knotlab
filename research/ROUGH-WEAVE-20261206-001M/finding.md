# Step balls and bond balls on the random accretion tapes

All sixteen histories reached 65,536 knots under equal choice among distinct admissible written knots. At that size, the four histories enrolled for step measurements were at most four steps deep from the selvage. **None of the measured rosters supplied even one scale window strictly inside the selvage.** Fits using only the size cutoff gave different answers for original and grown names. The law's almost-sure exponential lower bound comes from the separate argument about the actual birth probabilities. It rules out fourth-power growth in ordinary step balls under this weighting. The exact smallest-bond measurements settle different questions. [Frozen instrument](../ROUGH-WEAVE-20261206-001/instrument.md), [step-ball argument](../ROUGH-WEAVE-20261206-001P/step_balls.md), [machine-readable results](summary.json)

## What the step counts show

Each entry below is the median over tapes of the median over the indicated roots on that tape. Fractional counts come from medians. The last two columns summarize names added after the seed, with twelve chosen from the entire grown population per tape. The seed column uses the three original names separately. A further calculation treats the initial knot as one set of three starting names. On the four largest step tapes that set reached medians of 1,121, 23,893 and 51,676 names at 4, 8 and 16 steps. [Root identities, raw shells, balls and depth](receipts/index.json)

| Written knots | Step tapes | Names per roster, all 16 | Seed root at 4 steps | Seed root at 8 steps | Grown root at 4 steps | Grown root at 8 steps |
|---:|---:|---:|---:|---:|---:|---:|
| 256 | 16 | 193–217 | 146.5 | 206 | 59.5 | 201 |
| 1,024 | 16 | 785–830 | 297 | 792.5 | 65.75 | 513.5 |
| 4,096 | 16 | 3,180–3,270 | 444.5 | 2,886 | 62.25 | 669.5 |
| 16,384 | 16 | 12,838–13,051 | 565.5 | 8,860.5 | 61.5 | 752.25 |
| 65,536 | 4 | 51,478–51,847 | 653.5 | 19,756 | 65 | 726.5 |

For each measured roster all co-knotted step shells were counted to their end and balls retained through radius 64. On the four largest tapes, median depth to the selvage was two steps for seed roots, zero for uniformly sampled grown roots, one for grown interior roots, and zero by definition for selvage roots. Their median ball sizes at eight steps were respectively 19,756, 726.5, 1,073.75 and 523.5. At sixteen steps they were 51,675.5, 34,763.75, 37,086 and 28,150.75. The four maximum depths over **every** name were 4, 3, 4 and 3. Every earlier roster measured had maximum depth at most four as well. The smallest registered doubling uses radii two and four, so the strictly-interior doubling requirement already exceeds every available depth. [Stratified results](summary.json)

At 65,536 knots each of the four tapes contributed three original names, twelve names from the entire grown population, eight grown interior names and eight grown selvage names. The grown and interior/selvage panels can overlap. A comparison of the registered mass-only fits illustrates the effect of the root and available window. Among 12 original-name readings, seven favoured fourth-power, three exponential and two were ambiguous. Among 48 uniformly sampled grown-name readings, 37 favoured exponential, five fourth-power and six were ambiguous. The interior-only group gave 23, two and seven respectively for exponential, fourth-power and ambiguous, and the selvage group gave 29 exponential and three ambiguous. These counts describe the sampled rooted observations, whose histories and nested prefixes are shared. [Fits and denominators](summary.json)

On the same four largest tapes, the grown-name median eligible doubling exponents at starting radii 2, 4 and 8 were 2.329, 3.414 and 5.103. The admitted rooted counts fell from 48 to 48 to 9. Among the 12 original names the respective entries were 3.899 on 12, 6.085 on one and zero eligible. The comparison cut off a ball exceeding one quarter of its whole roster. With the strict depth criterion, all these counts drop to zero. [Full doubling table](summary.json)

## What the allowed words show

At all five sizes on all sixteen histories, every written knot received three distinct classes, and every triple whose three pairs were co-knotted was written. Together these properties construct full allowed assignments for every permissible word. Across these 80 nested enrollments they certify 1,396,736 written-triple occurrences with exactly six words and 373,975,800,980,204 unwritten-triple occurrences with exactly eight. Each written projection binds the three names, every proper part is free and both bit values occur, so it passes the canonical K1–K3 test. Counts refer to enrollments, which share earlier knots. [Certificate and proof](bond_certificate.md), [roster-by-roster checks](receipts/index.json)

A separate whole-system SAT check used 12 written triples, 12 near unwritten triples and 12 uniformly sampled unwritten triples on tapes 00–03 at every size through 16,384. A near triple has exactly two co-knotted pairs. Solving one word from each complementary pair suffices by global bit reversal. All 2,304 queries finished within the limit of 5,000 conflicts each. The written triples yielded 576 allowed and 192 excluded representative words. Each unwritten group yielded 768 allowed. Each returned model and each independent constructive assignment was checked against every written knot. The canonical checker also read an entire eight-name history with the other five names forgotten. It found the six mixed words at the seed and all eight at the unwritten triple 0, 1, 3. [Canonical outputs](receipts/controls.json.gz), [full signed query receipts](receipts/index.json)

## Exact smallest bonds

On each of the first eight histories take the earliest complete roster reaching each of 8, 10 and 12 names. The reader enumerated every bit assignment and all subsets of names, then checked all three-name projections and all supports whose proper projections are free. For the smallest cohort, the canonical all-support implementation independently read the first tape. Below, “unbonded” counts unordered pairs for which no minimal constrained set contained both. The last column counts a strict logical shortcut relative to ordinary steps plus one. Nested prefix occurrences count separately. [Matrices and explicit supports](receipts/index.json)

| Names per whole roster | Rosters | Written triples with six words | Unwritten triples with eight words | Unordered pairs | Unbonded | Bond smaller than steps plus one |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 8 | 56 | 392 | 224 | 0 | 2 |
| 10 | 8 | 74 | 886 | 360 | 1 | 3 |
| 12 | 8 | 94 | 1,666 | 528 | 5 | 4 |

Two small histories distinguish the readings. On tape 02 after seven knots, names 5 and 6 were three steps apart. The four-name bond 0, 3, 5, 6 excludes exactly 0110 and 1001 in that order, and each of its three-name projections admits all eight words. Its bond distance is three. On tape 06 after eight knots, names 8 and 9 were three steps apart, and none of the smallest constrained supports held both. Their bond distance is infinite in that complete finite roster. [Actual writes and allowed-word checks](checks.json)

At any finite size the exact bond-radius-two ball equals the ordinary one-step ball, including the center. At radius three a four-name projection can already contribute. The cyclic cost criterion permits an exhaustive six-step closed-walk computation on each otherwise complete roster, including those with names closed at four. It matched all four-name supports at **every name in all 24 small whole rosters** and on the separate count-four control. On 140 rooted observations across the five sizes on tapes 00–03 it counted 10,302 incidences of a four-name bond with a root. At 49 of the 140 observations it reached one or more names three ordinary steps away, 75 rooted pair occurrences in all. In these 140 samples every name within two ordinary steps lay in the radius-three bond ball. The latter inclusion can fail on a legal two-knot start: for two written triples sharing their only pair, their two remaining names are two steps apart and share no bond. The logical ball at larger radii remains unmeasured on large rosters. [Criterion, hypotheses and bound](bond_certificate.md), [exact root memberships](receipts/index.json)

## Comparison method and reproducibility

- Boundary names are exactly the names on a singly held pair. For each snapshot, rank eligible nonseed names by SHA-256 of `ROUGH-WEAVE-20261206-001M | seed_id | stratum | name`, using the full digest. The same entry keeps its rank at every size. Depth means the shortest co-knotted route to any current boundary name. The three seed names each have their own row. All 68 enrolled step rosters and 80 enrolled structural rosters were measured. [Reader](balls.py)
- The doubling exponent is $\log_2[(B(2r)-1)/(B(r)-1)]$. Fit radii are 2, 3, 4, 6, 8, 12 and 16. Each eligible fit uses at least four radii and a last/first ratio of at least three. Each uses $B(r)\le N/4$. A strictly-interior fit also requires $r$ less than depth. The three predictors for $\log(B-1)$ are an intercept plus $2\log r$, an intercept plus $4\log r$, and an intercept plus a fitted slope times $r$. Evaluate leave-one-radius-out root mean squared error. A recorded preference requires at least a 20% improvement over the second-best error. A fitted preference has only this finite descriptive interpretation. [Formulae and fixed controls](balls.py)
- Exact comparison curves are $1+3r(r+1)$ for the six-regular weave, $\sum_{j=0}^4 2^j {4\choose j}{r\choose j}$ for four independent chains, and $1+6(5^r-1)/4$ for the six-regular tree. On the full fit panel each matched its known growth type. The known fourth-power example was ambiguous through radius six and through eight. The quadratic and exponential controls were distinguished at every eligible cutoff. [Control scores and raw curves](receipts/controls.json.gz)
- The independent structural reader matches the generator on all 80 snapshots. SciPy's separate shortest-path implementation reproduced every step shell and the entire distribution of depths to the selvage at 65,536 knots on tape 00, including 31 distinct roots and the three-name seed as a set. A full producer run took about 15 seconds on one process. [Validation](checks.json)

From the repository root, run the following in order. The index binds every decompressed receipt, its compressed file and the input index by SHA-256. `summary.json` contains the scale, population and censoring breakdown. The `.gz` files contain the source row hashes, root names, full shells, finite logical matrices, exact radius-three memberships, sampled words and whole-model digests. [Input tapes](../ROUGH-WEAVE-20261206-001A/samples/index.json), [output index](receipts/index.json)

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/ROUGH-WEAVE-20261206-001M/measure.py
OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/ROUGH-WEAVE-20261206-001M/summarize.py
OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/ROUGH-WEAVE-20261206-001M/verify.py
```
