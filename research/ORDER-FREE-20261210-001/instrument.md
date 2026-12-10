# What survives without the order of births?

**Question (the owner's).** The owner's picture is one fixed structure with no ticks; births and rounds are only a reading of it, outward. The recent line grows histories one birth at a time under law A (a uniform held pair, a uniform old third at 9/10, else a fresh name; the archived gate refuses offers) and the walk law (A477), and reports which write first forces a fact, which names were born first, how much a set hides "as the stage grows". This study defines the structure with no order and re-checks the line's main results, to say which are about the structure and which about the law or the order.

## The structure with no order

- **A stage** is a set of not-all-equal knots on names. Its allowed states fix every fact on every set of names.
- **The structure is every faithful stage**: each knot shows exactly its six words and every other three names all eight, with no pair tied (the archived gate's test, `growth.ModelBank.check`). A faithful stage is fixed by its allowed states alone: its knots are exactly the three names its states constrain. No stage is privileged.
- **Inclusion orders the stages, and it is not time.** A history is one chain of stages; a growth law is a weighting on chains. Its stages are samples of the structure under that weighting (A347).
- **A weighting is still needed to say "often".** The structure alone fixes what can hold, never how often; every rate is read under a named weighting. This study uses three on stages of 150 names (Part 4).

## Part 1: four lemmas (proof)

- **L1. Facts belong to the stage.** Every fact of a stage depends only on its knots. Along every chain, a fixed set's words only shrink, so the bits it hides only grow, under every reading and not only law A's.
- **L2. The gate and the order.** Let T be faithful and k₁ … k_m an order of its knots, each after the first holding a pair held before it. Every prefix passes the gate exactly when no knot is implied by the knots before it. So two orders of one stage differ at the gate only through its *redundant* knots (knots the others imply), and a stage whose every knot the others imply has no order.
- **L3. Two kinds of refusal.** An offer k refused at a faithful stage S is *structural* when S + k leaves no state, ties a pair, or removes a mixed word from some three names: missing words only grow as knots are added, so no faithful stage contains S + k. Otherwise it is *order-only*: S + k only forces a knot's six words on unwritten triples, and S + k with those triples written is faithful.
- **L4. A knot with a name of its own says nothing about the other names.** If name x is in one knot only, every state of the other knots extends to x. This is the order-free core of the relation study's theorem that no newborn first forces a parity on old names.

## Part 2: exact census on 4 to 6 names ([census](census_small.py))

Every set of triples on n names using every name, read up to the global flip: faithful or not, pair-joined or not, and whether some order of single writes from one knot passes the gate at every step (a breadth-first search over subsets).

## Part 3: the gate on grown histories ([refusals](refusals.py), [job](job.py))

- **Refusals.** The first 64 growing rate-sample law-A histories (seeds 7,000,000 on, stored by the late-kinds study) and the 16 stored walk-law histories are regrown to 150 names (the regrowth must equal the stored births), and every refused offer is classed by L3 (structural: no state, a tie, a mixed word; or order-only, with the number of triples its closure writes).
- **Redundant knots.** On all 250 stored histories, the knots implied by all the others at 150, 300, 600 and 1,200 names, with their places in the order and whether the start knot is one.

## Part 4: three weightings of stages of 150 names ([swap chains](swap.py), [job](job.py))

On each of the 64 law-A histories and the 16 walk-law histories, the 150-name stage (the stage just before name 151 is born) under:
- **W0, the law's stage as grown;**
- **W1, the even weighting on stages of the same size:** every faithful, pair-joined stage on the same 150 names with the same number of knots, each name in a knot, counted once. Sampled by a swap chain (remove a uniform knot, add a uniform unwritten triple; keep it when the result is such a stage), started from the W0 stage, read at 5,000 and 10,000 kept swaps;
- **W2, the even weighting keeping every name's count of knots:** two uniform knots exchange one uniform name each, read at 2,500 and 5,000 kept swaps.

Both proposals are symmetric, so each chain's resting law is even on the stages it can reach.

**Reads on each stage** (no read uses an order; names 0 to 9 are named only to compare with the first names):
- the five-name kind (`read_kind_fast`, the newborn study's reader): sets, whether the stage holds one, other forced pinned parities;
- redundant knots;
- knots per name (the ten names with most knots, names in one knot, names 0 to 9), held pairs and knots per held pair;
- where kinds sit: sets holding one of the ten names with most knots, and one of names 0 to 9;
- the bits two seeded 16-name sets with no knot among them hide, in support, split by part size (`windows.py`).

**Scaffold tests.** W1 without the pair-joined condition (16 law-A stages, 10,000 kept swaps, kinds only); the chain length (each chain read twice); the chain's start (W1 from the walk-law stages against W1 from law-A stages).

## Part 5: locality without birth order (stored stages, 1,200 names)

On LEVEL-LOCAL's 48 histories (law A 32, walk law 16), names 100 to 115 at 1,200 names: the bits kept with every knot on names 0 to 9 deleted (LEVEL-LOCAL's arm), on the ten names with most knots, and on the ten names with most knots outside 0 to 9, each beside three deletions of as many uniform knots (seeded per history).

## The classification

Each of the line's main results is classed as:
- **about the structure:** it holds on every faithful stage (proved), or it holds on the law's stages and under W1 with the order unread;
- **about the law's placement:** it holds under W0 and fails under W1 (W2 says whether each name's knot count carries it);
- **about the order:** stating it needs birth labels or a chain.

## Seen before the freeze

- **Part 2:** the census on 4, 5 and 6 names (seconds): 11, 195 and 7,453 faithful stages using every name; every pair-joined one on 4 and 5 names has an order; on 6 names 15 pair-joined faithful stages (one up to renaming) have none.
- **Part 3:** refusals on law-A seeds 7,000,000, 7,000,002 and 7,000,003 to 150 names and walk-law seed 8,000,000 (structural 901 of 916, 950 of 994, 1,155 of 1,187, 1,102 of 1,120); redundant knots on law-A seeds 0 and 7,000,000 and walk-law seed 8,000,000 at the four sizes.
- **Part 4:** W1 (10,000 kept swaps) and W2 (4,000) from law-A seeds 0, 7,000,000 and 7,000,002 at 150 names, read for kinds, other candidates and redundant knots; one W0 read with bits.
- **Part 5:** law-A seed 7,000,000 at 1,200 names.
- **The stall.** Every stalled law-A history regrown here (seeds 7,000,001, 7,000,007, 7,000,011) stops on the four knots of four names, each of whose pairs is a co-follower pair.

## Frozen predictions: the gate part (the thread's, before Parts 3 and 5 run)

| # | Prediction | Credence |
|---|---|---:|
| G1 | Law A, pooled over 64 histories: order-only refusals under 6% of refused offers | 0.85 |
| G2 | Law A: order-only under 10% of refusals on at least 60 of 64 histories | 0.8 |
| G3 | Walk law, pooled over 16: order-only under 6% | 0.75 |
| G4 | Every regrown history equals its stored births | 0.95 |
| G5 | Redundant knots at 1,200 names are 1% to 3% of the knots on every law-A and walk-law history read there | 0.7 |
| G6 | The start knot is redundant at 1,200 names on at least a quarter of the law-A histories read there | 0.5 |
| L1 | Names 100 to 115 at 1,200 names, law A: deleting the knots of the ten names with most knots keeps no more bits than deleting those of names 0 to 9 (median over histories) | 0.65 |
| L2 | Deleting the knots of the ten names with most knots outside 0 to 9 keeps fewer bits than the mean of its random deletions on at least 24 of 32 law-A histories | 0.75 |

Part 4's predictions (the advisor's and the thread's) are added after the advisor's design check, before Part 4 runs.

## After the advisor's design check (the design as run for Parts 4 and 6)

The advisor (Opus 5.5 at max effort, standing in for Fable 5.2 and 5.1, both at their usage limit) pressed one point first: **W1 and W2 change the stage, so they test the law's weighting, not the order.** Law A's chance of a stage already sums over its orders, so W0's stage-level reads are order-free; the direct test of the order is to keep each stage and read it in other orders. That is the owner's picture taken literally: one structure, many readings. Changes, checked by the thread before adoption:
- **Part 6, the re-order arm (new; [reorder.py](reorder.py), [job_weigh.py](job_weigh.py)).** Each 150-name stage (64 law A, 16 walk law) is read in nine orders: the law's, four drawn by random peeling (remove a uniform knot that keeps the rest pair-joined and that the rest does not imply; reverse), and four by the pair rule on the stage's own knots (a uniform held pair, then a uniform unwritten knot of the stage on it, written when the stage so far implies no unwritten knot of the stage). By Lemma 2 every prefix of both passes the gate. Per order: each name's birth rank (first appearance), the rank–knots correlation (Spearman), the kinds on the ten first-born names, and for each kind the write at which its eight missing words are first all missing. The 32 law-A stages at 1,200 names are read in three orders (the law's, one peeled, one by the pair rule): the bits of the order's names 100 to 115 and of the law's names 100 to 115 at the prefixes with 150, 300, 600 and 1,200 names.
- **Four classes, not three:** a theorem on every faithful stage; holds under W0, W1 and W2; the law (W0 only); the order (changes when the same stage is read in another order). "Needs birth labels to state" is not the same as "about the order": the re-order arm decides.
- **Lemma 2's converse corrected (the advisor's; checked).** Ignoring held pairs, a faithful stage has a single-write order exactly when it holds no non-empty *self-implying* set (each of its knots implied by the rest of the set); peeling is confluent. The thread checked the advisor's counterexample: the 6-name stage plus (0, 1, 6) is faithful and has no order.
- **Lemma 3 refined (the advisor's counterexample, checked):** an order-only refusal can be blocked for ever (S = the 6-name stage without (0,1,2) and (3,4,5) is faithful; S + (0,1,2) only forces (3,4,5); every faithful stage above it holds the 6-name stage). The order-only refusals are split three ways by [refusals2.py](refusals2.py): avoidable (peels back to S), not through S, blocked for ever (the closure holds a self-implying set). Pilot on law-A seed 7,000,003: of 44 order-only refusals, 27 avoidable and 17 blocked for ever (their self-implying sets of 8, 12 and 16 knots).
- **W1 is even only on the stages it reaches (the advisor's, by hand; adopted as a scaffold).** A knot the others imply is never swapped out while it stays implied, and no swap creates a self-implying set, so W1 never enters a stage holding one. Mixing is checked by reads at two chain lengths, by the correlation between a statistic at the start and under W1 across histories (knots on names 0 to 9 should settle near the mean), and by W1 from walk-law starts matched on knot count.
- **W3 (new): W1 with the 50-name prefix's knots held fixed** (law A): do the kinds come from the early stage or from where later knots fall?
- **Locality at 150 names:** at this size the knots within one step of a 16-name set are about 98% of the stage (seen on one W0 read), so the radius arms cannot discriminate and are dropped; each set read is instead the bits kept without the ten names with most knots against three random blocks of ten names outside the set. Locality by names is read at 1,200 names (Part 5).
- **Cuts for compute:** W2 read at 2,000 and 4,000 kept swaps; Part 4 on the first 48 law-A stages and the 16 walk-law stages.
- **Not adopted:** the advisor's claim that faithful stages fail amalgamation. Its example ({(u,u′,y),(u,u′,z)} and {(y,z,v)} over {y,z}) loses a mixed word only when v is a new name; identifying v with u or u′ gives a faithful amalgam (checked by enumeration), so only strong amalgamation fails there.

## Frozen predictions: Parts 4 and 6

The advisor's (W0 is the law-A stages at 150 names):

| # | Read | Prediction | Credence | Run |
|---|---|---|---:|---|
| A1 | Kind share, W0 | ≥ 0.6 | 0.8 | yes |
| A2 | Kind share, W1 | ≤ 0.1 | 0.8 | yes (mostly seen in the pilot) |
| A3 | Kind share, W2 | ≤ 0.3 and above W1's | 0.5 | yes |
| A4 | Kind share, W2 below W0 | | 0.85 | yes |
| A5 | Redundant knots, W1 median | ≤ 1 | 0.8 | yes (mostly seen) |
| A6 | Redundant knots, W2 median | 0 to 4, and below W0 on ≥ 56 of 64 pairs | 0.55 | yes (48 pairs; scaled 42 of 48) |
| A7 | Other forced pinned parities, W2/W0 median | 0.1 to 0.6 | 0.5 | yes |
| A8 | Hidden bits, 16-sets with no knot, W0 median | 0.3 to 3 | 0.6 | yes |
| A9 | Hidden bits, W1 > W0 | | 0.55 | yes |
| A10 | Hidden bits, W0 < W2 < W1 | | 0.35 | yes |
| A11 | Hidden bits rise with the set's knots per name, in every weighting | | 0.8 | yes |
| A12–A16 | Radius-0 and radius-1 kept shares at 150 names | | | not run (dropped above) |
| A17 | Without the 10 names with most knots, W0 keeps less than W1 | | 0.65 | yes |
| A18 | … and less than a random block of ten names | | 0.55 | yes |
| A19 | W0 kind sets holding one of the 10 names with most knots | ≥ 0.7 | 0.7 | yes |
| A20 | Order-only share of refusals | 1% to 6% | 0.75 | yes (Part 3) |
| A21 | At least one blocked-for-ever refusal | | 0.55 | seen in the pilot (17) |
| A22 | W1 reads agree at L and 2L | | 0.75 | yes |
| A23 | W1 from walk-law starts matched on knot count agrees with law-A starts | | 0.65 | yes |
| A24 | W2's matched first-names difference within zero | | 0.6 | read as knots on names 0 to 9 against names of equal counts |
| A25 | AGE-LAYER's matched gap weaker by re-order rank | | 0.6 | not run as stated (the re-order arm reads kinds on the first-born names instead) |
| A26 | 7 names: least self-implying sets hold the 6-name stage | | 0.6 / 0.7 | not run |

Forced outcomes, run as code checks: no self-implying set on any stored, W1, W2 or W3 stage; W2's knots per name equal W0's; every drawn order passes the gate.

The thread's, written after the pilot on law-A seed 0 (nine orders) and seed 7,000,000 (one 1,200-name read):

| # | Prediction | Credence |
|---|---|---:|
| O1 | The rank–knots correlation under random peeling is at least 0.7 times the law's on at least 56 of 64 law-A stages | 0.7 |
| O2 | Pooled over law-A stages holding the kind, the share of kind sets on the ten first-born names under random peeling is at least half the law's | 0.65 |
| O3 | Pooled over kinds and re-orders, the law's first-forcing write is the first-forcing write of fewer than half of the re-orders | 0.8 |
| O4 | No first-forcing write is a fresh birth whose new name lies outside the kind's set (Lemma 4; a code check) | 0.97 |
| O5 | 1,200 names, the peeled order: its names 100 to 115 gain less at the last doubling than at the first on at least 24 of 32 | 0.6 |
| O6 | Kind share under W3 at least 0.2 above W1's | 0.5 |

## Compute

Part 4: about 12 minutes a law-A stage (three chains and their reads) and 9 a walk-law stage, 64 cases on 12 processes: about an hour. Part 6 and the refusal split: about 1 to 3 minutes a case, 224 cases on 8 processes: about 45 minutes. Each case is capped at 1 GB, each runner at 13 GB.
