# Why does the five-name kind sit on the first names, and do later names form it?

**Question.** The five-name parity kind ("a = b, or a ≠ b, forces x ⊕ y ⊕ z", every part free) is held by 16%, 43% and 72% of law-A histories at 70, 100 and 150 names, and at 150 names every set holds a name below 39 ([rate](../KIND-RATE-20261209-001/decision.md)). By read 600 it forms wholly on names past 50 on only 4 of 16 stored histories, once past 150, within 100-name windows ([layer census](../LAYER-SCALE-20261209-001/decision.md)). On one law, richer facts sit on the earliest names beyond knots per name ([age and layer](../AGE-LAYER-20261208-001/decision.md)). Why the first names? And does the growing structure keep making the kind as it grows (a generator, recurring at each size), on later names or on old ones, or only once near the start?

**The candidate readings, to separate rather than assume.**
- **(a) Exposure, with a clock set by birth.** A name gathers knots while it is present. If the kind on a set depends only on how many times its oldest name's age the stage has grown (N/s), the first names hold it first and later names at the same multiple of their birth: a self-similar generator.
- **(b) The start.** The single knot at 9/10 is a hand-built start, and law A's first old thirds fall among very few names, which knots the first names densely among themselves.
- **(c) Crowding.** (c1) The gate refuses the offers that would knot later names, or (c2) density turns sets into wider facts.
- **(d) Reach.** Law A takes its old third uniformly from all present names; the walk law (A477) takes it a short walk from the paying pair, which weights it by knots and ties it to the pair.

## The measurement ([reader](pin_reader.py) · [reads](late_read.py))

**Reads.** At N = 150, 300, 600 and 1,200 names (the stage just before name N + 1 is born).

**Pins.**
- **Every held pair** (two names sharing a knot), under both relations, with x, y, z among all names: the census, primary weighting.
- **Pairs at two steps** (no shared knot, a shared partner) with both names ≥ N/16: all at 150, a seeded uniform sample of 1,500 at 300, 600 and 1,200: the weighting's check. On the stored native sets, most pinned parities have a held pin and nearly all the rest a pin at two steps.

**The reader is exact for the pins it reads.** For each pin it takes the sampled states with the pin's relation (topped up by SAT to 64, with one plain solve before calling the relation not allowed), groups the names by their exclusive-or with a, proves by SAT that each constant column is forced and each shared column tied (a failed proof adds its state and regroups), finds every triple of free classes whose columns sum to a constant by a linear 64-bit hash with exact comparison, and reads each candidate's 32 words. A forced parity is constant on every state, so no kind under a read pin is missed. Events are counted per triple of classes.

**The unit.** A pinned parity (history, pinned pair, class), as in the earlier records; it is *late at ratio r* when one of its sets has all five names ≥ N/r. ρ(N, r) is the count of late pinned parities per held pair above N/r. A second denominator counts only the late held pairs lying in a knot with a name below 10.

**Per kind:** read directly at N/2 (new or carried), at 2N (lasts or ends), and on the knots of its own and later names (stands on them alone or not). **Per pinned parity** (its set whose oldest name is youngest): reach back (the largest c with the knots on names ≥ c still giving it), m\* (the least m with its own and later names' knots plus every knot holding a name below m giving it; both monotone, since the full stage gives exactly the kind and fewer knots only add words), and two deletion-minimal causes (old knots tried for deletion first, and young first; failed-assumption cores of the 4 missing words up to the flip, then deletion): knots, names, oldest name, knots on names below 10.

**Per read:** held pairs, those on a knot with a name below 10, pairs at two steps, names and knots above N/r (r = 16, 8, 4, 2); every pin read tallied by family, relation, tier, the younger name's band and the pair's fan, with the word counts of forced-parity events that are not kinds (a kind with one more pair missing reads 22).

## The histories ([grower](grow.py) · [seeds](seeds.json))

| Arm | Law | Start | Histories | Reads |
|---|---|---|---|---|
| A (big) | law A at 9/10 | single knot | stored seeds 0, 2, 6, 8, 9, 10, 15, 16 and the first 24 growing seeds of the rate sample (7,000,000 on) | 150 to 1,200 |
| A (small) | law A at 9/10 | single knot | the rate sample's 178 other growing seeds | 150 (and two-step pins), 300 |
| T | law A at 9/10 | a sampled tree: 200 fresh births from the single knot, each on a uniform held pair | seeds 14,000,000 to 14,000,011 | 150 to 1,200 |
| W | walk law (A477), stop 1/2 | single knot | the first 16 growing seeds of the rate sample (8,000,000 on) | 150 to 1,200 |
| D | law A with the old third a uniform name of a second, independent uniform held pair | single knot | the first 12 growing seeds from 15,000,000 | 150 to 1,200 |

- Big arms grow until 1,201 names (cap 6,000 births), the small arm until 301 names. A read size a history does not reach is listed as short. Before the freeze, 32 big and 126 small law-A histories and one walk-law history were grown (not read): the big law-A ones by the grower before its revision (to 3,400 births, with a gate tally lacking the reason and epoch), the rest by the revised grower without the name target (to 1,000 and 3,200 births); the reads use only each history's prefix, so this changes nothing read.
- **T** keeps law A and the order of birth but removes the small-stage regime: law A's first old thirds fall among 203 names, not 3. A tree is a start law A itself can grow (each birth a fresh one, chance 1/10; the rarity is a note, not a test).
- **D** has the walk law's resting law for the old third (deg(x)/2P) with no tie to the paying pair: A against D isolates the weighting by knots, D against W the walk's locality.
- **The gate by age.** Every decided offer is tallied by kind (fresh or old), decision, the gate's reason, the epoch floor(log₂ n), and the bands of its youngest and oldest present names (floor(log₂(n/(v + 1))), capped at 6). The 32 big law-A histories carry the tally without reason and epoch.

## Decision

**Primary (law A, big arm, held pins), co-primary at r = 16 and r = 8:** the slope b of log ρ(N, r) against log N over N = 300, 600, 1,200, with a 95% interval by resampling histories (2,000 draws, seed 0). The three readings predict:
- **0:** self-similar; the late rate per held pair holds at every size (a generator recurring at a fixed ratio).
- **γ − 1 = −0.68:** late kinds held by the first names; knots on names 0 to 9 grow as N^γ, with γ = 0.32 measured on the 8 stored law-A histories before the freeze.
- **−1 or below:** bound to the start; the late count per history stops growing.

The verdict names the nearest of the three and which of them the interval excludes. The base of 150 names is left out of the primary slope because there the thresholds (names ≥ 10 and ≥ 19) lie inside the first names; the slope over all four sizes and C = ρ(1200, r)/ρ(150, r), pooled and paired on the big histories, are secondary. r = 4 is reported but not judged (too few sets at 150).

**The readings, each secondary:**
- **The generator table:** pinned parities at 300, 600 and 1,200, new since N/2 or carried, by the band of their oldest name (names below 10, and N/r bands): does the kind keep forming, and where?
- **(a) exposure:** pin reads with a kind by the younger name's band and fan; ρ under the second denominator (late pairs on a knot with a first name).
- **(b) start:** T against A, ρ ratio at each size and each arm's slope.
- **(c1) the gate:** refusal share of old offers by epoch and youngest band. **(c2) density:** lasting from N to 2N by band, and the word counts of forced-parity events that are not kinds, by band.
- **(d) reach:** W and D against A.
- **What a kind rests on:** on its own names' knots alone; reach back; m\* against its oldest name; the causes' size, oldest name and knots on names below 10, by band and size.

**Scaffolds tested under another choice:** the start (T), the law (W, D), the read clock (thresholds at the names present after births(N)/r births, against N/r), the pin weighting (pins at two steps). **Known answers** ([known](known_answers.py)): the regrown stored histories equal the stored ones; at 150 names every rate-study set with a held pin is found and nothing else.

A "none" is a bound under these pins and this weighting, unverified until refereed.

## Prior work in the program

- [AGE-LAYER](../AGE-LAYER-20261208-001/decision.md): on one law, the first names stay richer at matched knots per name; the one match that loses significance is when a set's knots were laid.
- [KIND-RATE](../KIND-RATE-20261209-001/decision.md): the kind's rate by size and law; denser histories hold it less.
- [LAYER-SCALE](../LAYER-SCALE-20261209-001/decision.md), Part 2: 100-name windows at reads 400 and 600; window 0 keeps gaining sets.
- [FIVE-LEAST](../FIVE-LEAST-20261209-001/decision.md) and [STOCK-CLOSURE](../STOCK-CLOSURE-20261209-001/decision.md): least stages (10 names) and closed causes (14 to 81 names); early native causes of 12 names or more.
- The objects index was searched for "birth order richness cohort", "self-similar growth ratio clock", "late names facts older names" and "preferential attachment degree growth" up to the freeze date; nothing measures where the kind sits at scale or what it rests on.

## Seen before the freeze (timing checks)

- **Law-A seed 0 at read 200,** every pair under both relations: 27 kinds, holding the 24 native sets with pins on names 0 to 99 (the known answer) and 3 more; held pairs alone give 21 of the 27.
- **Held pins, names ≥ N/16:** seed 0 at 600, 23 kinds on 9 pinned parities (oldest names 38 to 62), all absent at 300; at 1,080, 287 kinds on 8 pinned parities, pins (78, 511), (109, 262), (114, 247), (266, 414). Seed 9 at 1,080: 61 kinds on pin (115, 141). Three new histories at 1,200: law A seed 7,000,000, 136 kinds on 4 pinned parities (pins (134, 168), (189, 366)); tree start of 20 births seed 14,000,000, 18 kinds on one pin (159, 234); walk seed 8,000,000, none.
- **What they rest on (seed 0 at 600 and the three new histories):** no late kind stands on its own and later names' knots; reach back is 0 for all. A knockout of single older names broke 60 to 90% of them, but a size-matched random deletion broke nearly as many, so the knockout was replaced by causes. With every held pin read on seed 0 (150 to 600): 7, 25 and 56 pinned parities; at 600, 17 of the 56 are new on names past N/16 and 11 new on names below 10; deletion-minimal causes have 41 to 62 knots at 150, 105 to 145 at 300 and 136 to 285 at 600, each holding name 0, and m\* is within 4 of the set's oldest name.
- **The mechanism check (no SAT, the 8 stored law-A histories):** knots on names 0 to 9 grow as N^0.32; knots per name in each N/s band are nearly the same at every size (7.6 to 6.9, 14.0 to 11.7, 19.3 to 17.9 from 150 to 1,080), but the share of a band's knots whose three pairs are each held again falls (0.21 to 0.12, 0.41 to 0.24): the stage is nearly self-similar in knots, not in closed structure.
- Random uniform pins from name bands are a weak probe (0 kinds in 150 pins per band on three histories).

## Frozen predictions

The advisor's (Opus 5.5 standing in for Fable 5.2 and 5.1, which were at their usage limit), made against the draft with r = 8 and C as primary; the thread's own beside them for the revised primary. Weighting: these growers' histories.

| Prediction | Credence |
|---|---:|
| Advisor: C(8) lower end ≥ 1/3 / upper end < 1/5 / neither | 0.2 / 0.1 / 0.7 |
| Advisor: C(8) point in [0.15, 0.8]; C(16) point in [0.25, 1.0] | 0.7 / 0.7 |
| Advisor: slope of log ρ(N, 16) over the four sizes in [−0.8, −0.1] | 0.6 |
| Advisor: late kinds at (1,200, 8) standing on their own and later names' knots under 5% | 0.9 |
| Advisor: median reach back 0 | 0.85 |
| Advisor: new since 600, of those readable at 600, ≥ 70%; lasting 600 to 1,200 ≥ 80% | 0.75 / 0.7 |
| Advisor: T/A at (1,200, 16) in [0.5, 2] (made for the 20-birth tree) | 0.7 |
| Advisor: W/A < 0.2; W has none on all 16 | 0.8 / 0.4 |
| Advisor: old-offer refusal share touching band ≥ 4 exceeds the all-band-≤ 1 share by ≥ 5 points | 0.75 |
| Advisor: every big-arm history reaches 1,200 names; the known answer at 150 holds | 0.85 / 0.95 |
| Advisor: a late kind at (1,200, 4) on at least one law-A history; γ in [0.4, 0.6] (measured 0.32 before the freeze: failed) | 0.55 / 0.6 |
| Advisor: late causes span more names than FIVE-LEAST's 12 to 19 | 0.8 |
| Thread: primary slope (r = 16, 300 to 1,200) nearest "held by the first names" (−0.68) | 0.45 |
| Thread: nearest "self-similar" (0) / nearest "bound to the start" (−1) | 0.3 / 0.25 |
| Thread: the interval excludes 0 at r = 16 | 0.55 |
| Thread: new pinned parities keep coming at 1,200 on names below 10 on at least half the big law-A histories | 0.8 |
| Thread: median cause knots grow from 300 to 1,200 at fixed band | 0.8 |
| Thread: every cause holds a knot on a name below 10 | 0.75 |
| Thread: T's slope within 0.3 of A's at r = 16 | 0.5 |
| Thread: D/A at (1,200, 16) below 1 | 0.6 |

## Compute

Timed: a big law-A history grows to 1,200 names in about 7 minutes and reads in about 12 to 15 (the 1,200-name read about 8); a small one grows and reads in about 2. About 25 core-hours in all, about 85 minutes on 18 processes at 6 GB each under a systemd user unit capped at 48 GB. Registered in `docs/LONG_RUNNING.md`; results are committed marked "stress test pending" if the referee is still running.
