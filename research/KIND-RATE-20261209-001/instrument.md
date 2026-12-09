# How often does a growing history hold the five-name parity kind, by size and law?

**Question.** The five-name parity kind ("a = b, or a ≠ b, forces x ⊕ y ⊕ z", every part free) has a least growable stage of 10 names. Under law A, short histories hold it at birth 60 in about one growing history in 400, never through a least stage ([least stage](../FIVE-LEAST-20261209-001/decision.md)). The native census found 219 such sets on 10 of 16 stored histories at name 200. What is missing is a rate a run can see: how often does a growing history hold the kind at 40, 70, 100 and 150 names, under each law? And once formed, does the kind last?

## Part 1: the rate by size ([sample](rate_by_size.py))

**The histories.** 360 histories per law grown from the single knot at 9/10 (about 200 that do not stall):
- law A by the one-law chance study's grower, seeds 7,000,000 to 7,000,359;
- the walk law (stop chance 1/2) by the self-layer study's grower, seeds 8,000,000 to 8,000,359;
- each to at most 650 births. Stalled histories are kept and counted apart; a history that has not reached a read size is "short" there.

**The reads.** At N = 40, 70, 100 and 150 names (the advisor advised reading up to 150 or 200 names, since the native sets on law-A seed 0 complete at 52 to 194 names; 200 was timed out of the budget), the stage read is the longest prefix with at most N names, the stage just before name N + 1 is born. The reader is exact:
- 1,500 states are sampled by SAT under random assumptions; any (pair, relation) with fewer than 16 sampled states is topped up to 16 by solving under that relation (the advisor's guard; without it a pair whose relation is rare in the sample would be skipped), and the least count per read is stored;
- for each pair and relation, the triples whose exclusive-or with a is constant on the sampled states with that relation are candidates (a forced relation is constant on every state, so none is missed);
- a candidate set counts only if SAT shows its allowed words are exactly one signed class's 24, with (a, b) read in either order for neq;
- then every set found at any read of a history is read directly by SAT at every read of that history (the advisor's one change): formation and ending are exact, and a set at 24 words that a read did not list is counted as a reader miss.

**Reported per law and size:** growing histories read, histories with the kind, its share with a two-sided 95% interval (Clopper–Pearson), sets, classes by set, by pin and by history, sets per holding history, the size at which each history first holds one, sets new and ended between reads (with the direct read of each ended set), growing histories too short for a read, and Fisher's exact test of the two laws at 150 names (the one decision cell). The pinned parity itself cannot end, since missing words only grow; only "exactly 24 words" can end.

**Controls.**
- **The known answer at size** ([control](control_native.py)): on each of the 16 stored histories at read 200, the reader must list every native set the pinned-parity census found there (219 in all).
- The reader finds both kind sets on the 10-name least stage 6 and the closure study's set on its 14-name stage (timing check, not stored).
- The direct reads catch any set the sampled reader misses at a read.

## Part 2: does the native kind last ([re-read](native_last.py))

Each of the 219 native sets is re-read on its stored history at names 400 and 600 (the stage just before that name is born). Recorded: still exactly its 24 words, or fewer. Missing words only grow, so a set that keeps 24 at 600 kept them throughout.

## Seen before the freeze (timing checks)

- **Part 1:** 10 law-A histories (5 growing): 1 holds the kind at 40, 60, 80 and 100 names (3 to 6 sets). 10 walk-law histories (6 growing): 2 hold it at 80 and 100 names. With reads at 40, 70, 100 and 150 names, 3 law-A histories: 1 at 40 to 100, 2 at 150 (15 and 37 sets); about 53 seconds a growing history with the guard and direct reads; the least sampled count per read was 31 or more.
- **The known answer:** walk-law seed 1's two native sets are both found at read 200.
- **Part 2:** at name 600, 205 of 212 law-A sets and 5 of 7 walk-law sets still hold exactly their 24 words; the rest hold 22.

## Frozen predictions (the advisor's)

Shares are of growing histories, under the weighting of these growers.

| Prediction | Credence |
|---|---:|
| Law A with the kind: 2–15% at 40 names, 16–46% at 70, 31–63% at 100, 62–92% at 150 | 0.8 each |
| Walk law: 0–7% at 40, 2–17% at 70, 12–39% at 100, 18–50% at 150 | 0.8, 0.8, 0.8, 0.75 |
| Law A above the walk law at each of 70, 100 and 150 names | 0.85 |
| Fisher p < 0.05 at 150 names | 0.88 |
| By histories holding a class at 150, neq below both eq classes: law A / walk law | 0.8 / 0.7 |
| eq pins are at least 70% of law A's pins at 150 | 0.8 |
| neq is 5–45% of law A's sets at 150 | 0.7 |
| Law A's median sets per holding history at 150 is between 3 and 15 | 0.75 |
| Law A's sets ending between reads, pooled: 0.5–6% / under 10% / none | 0.65 / 0.9 / 0.1 |
| Walk law: no set ends between reads | 0.35 |
| Every set listed as ended reads under 24 words directly | 0.8 |
| Some (pair, relation) has under 2 sampled rows at 150 names / a set is missed through it | 0.5 / 0.15 |
| All 219 native sets found at read 200 by the reader | 0.85 |
| Native re-read: 205 of 212 and 5 of 7 at 600 | 0.98 (seen; a replay) |

## Decision

The share of growing histories holding the kind at each size, per law, with intervals, and whether the laws differ. This is a rate under the weighting of these growers from the single knot; it is a sample, and a "none" at any size is a bound, not a negative.

**Compute.** About 6.5 core-hours (the control about half a core-hour), about 35 minutes on 12 processes, each capped at 8 GB; jobs of 15 seeds.
