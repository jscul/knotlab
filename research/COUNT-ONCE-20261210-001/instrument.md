# Count each coherent structure once: which shape wins?

**Question.** The order-free study found that the structure (every faithful stage) fixes what can hold but not how often, and that the one weighting it supplies by itself is counting each stage once. Its direction #1, given the go-ahead: under that count, which shape do faithful stages take? At 4 to 6 names most are **one-name stages** (every knot holds one common name; the literature's star, named once). Is that a small-size effect, and which shape wins beyond it?

**Population.** Faithful stages on n names using every name, any number of knots, labelled, each counted once. Splits: pair-joined or not; single-write or not (holding no self-implying set, the order-free study's Lemma 2′). Shape: **τ**, the fewest names such that every knot holds one of them (the literature's transversal number), and the busiest name's share of the knots. Words (the stand-in advisor's): one-name stage, its common name; two-name stage (τ = 2); a family, not a region.

## Parts

1. **Exact census** ([census_shape.py](census_shape.py)): a pruned search over all sets of triples, at 4 to 8 names, by knots, τ, busiest name, pair-joined, and (4 to 7 names) single-write.
2. **The one-name count, exact:** N1(m) = n Σ_k (−1)^k C(n−1, k) C(C(n−1−k, 2), m) − C(n, 2)[m = n − 2]. It is checked against the census at 6, 7 and 8 names, level by level.
3. **The moves are connected** ([moves_connected.py](moves_connected.py)): the single-write stages under single adds and removes, and each level under swaps, on 6 names.
4. **The ladder** ([ladder.py](ladder.py), [sampler.py](sampler.py)). This is an estimate of the size of the family a chain follows, by the acceptance-ratio identity N(m+1)/N(m) = (N − m) a(m) / ((m + 1) r(m + 1)).
   - Each level is sampled by a swap chain at fixed knot count, started from the level below.
   - The base is exact. For n a multiple of 3 it is n!/(6^(n/3) (n/3)!) at n/3 knots; otherwise it is the census count.
   - It counts single-write stages only: no add can complete a self-implying set.
   - At each level it records the sampled τ and the one-name share, beside the exact N1(m) for the check N(m) × (one-name share) = N1(m).
   - Run at n = 12, 15, 18, 21, 24, 27 and 30, three seeds each.
5. **The global sampler** ([sampler.py](sampler.py), the Metropolis chain over all knot counts) at 30 names from a sparse start, for the advisor's P5.

## Seen before the freeze

- **Census.** Shares by τ (1 / 2 / 3), with totals:
  - 4 names: 10/11 and 1/11 (11 stages);
  - 5 names: all 195 τ = 1;
  - 6 names: 0.616, 0.384 (7,453);
  - 7 names: 0.344, 0.652, 0.005 (558,897);
  - 8 names: 0.170, 0.720, 0.109 (88,625,019).

  Single-write stages are 7,438 of 7,453 at 6 names and 556,272 of 558,897 at 7. The pair-joined one-name counts are 10, 180, 4,353, 186,907 and 14,930,020 at 4 to 8 names.
- **N1(m)** matches the census at every level at 6, 7 and 8 names.
- **Moves.** At 6 names adds and removes reach all 7,438 single-write stages. Swaps alone split the levels with 6 or more knots into several pieces.
- **Ladder validation.**
  - 6 names: within 0.1 bits at every level it reached. It stopped at 6 knots, where its piece of the level admits no add.
  - 7 names: total 19.06 bits against 19.09 exact; levels within 0.5 bits.
  - 8 names: total 26.56 against 26.40. It follows the two-name stages to 10 knots within 0.7 bits. It then switches to one-name stages, and from there it is 1.7 to 2.0 bits low. The N1 check flags it, since a level sampled as all one-name gives N(m) below N1(m). So the ladder is right while its chain stays in one family, and the check detects a switch.
- **Pilot ladders, one seed.**

  | Names | Family with no common name, log2 | Peak at m | One-name stages, log2 (exact) |
  |---:|---:|---:|---:|
  | 12 | 65.1 | 20 | 58.6 |
  | 18 | 159.4 | 44 | 140.2 |
  | 24 | 288.0 | 79 | 257.6 |

  The run at 30 names failed at its base and is fixed by the adaptive sampling of removable knots.
- **The global sampler.** From one-name starts at 16 and 20 names it never leaves the one-name stages. From sparse starts it stays in stages with τ ≥ 3.

## Frozen predictions

The advisor's, written before it saw the 8-name census or the pilot ladders:

| # | Prediction | Credence | Seen? |
|---|---|---:|---|
| P1 | 8 names: 15,098,244 one-name stages, 14,930,020 pair-joined | 0.97 | yes: holds exactly |
| P2 | 8 names: one-name share 0.15 (0.08 to 0.28); τ ≥ 3 share 0.03 (0.005 to 0.08); total 1.0·10⁸ (5.4·10⁷ to 1.9·10⁸) | 0.75 each | yes: 0.170 holds; 0.109 misses; 8.86·10⁷ holds |
| P3 | 8 names: pair-joined one-name share 0.20 (0.10 to 0.35) | 0.75 | yes: 0.249, holds |
| P4 | Stages holding a self-implying set: 0.05% to 2% at 7 names, under 4% at 8 | 0.75 | 7 names, yes: 0.47%, holds; 8 not read |
| P5 | 30 names, sparse start, 400k steps, second half: mean m 100 to 180 (130); busiest share 0.12 to 0.22 (0.16) | 0.65 | no |
| P5b | The same run: the halves' mean m differ by more than 5% | 0.65 | no |
| P6 | One-name stages more than half (single-write, labelled): 12: 0.2; 15: 0.35; 18: 0.5; 21: 0.6; 24: 0.65; 30: 0.75 | as listed | 12, 18, 24 seen in the pilots |
| P7 / P7b / P7c | The one-name share is least between 9 and 20 names, then rises / tends to 1 / crosses 1/2 between 16 and 26 | 0.55 / 0.8 / 0.5 | partly |
| P8 | At 24 names a three-way split puts 90% of a sparse-start stage's knots one name in each part | 0.3 | not run |

The thread's, written after the pilot ladders at 12, 18 and 24:

| # | Prediction | Credence |
|---|---|---:|
| T1 | At every n in {12, 15, …, 30}, the family with no common name exceeds the one-name stages by at least 5 bits (median of three seeds) | 0.8 |
| T2 | That lead grows with n (Spearman ≥ 0.9 over the seven sizes) | 0.7 |
| T3 | The three seeds agree within 1 bit at every n | 0.7 |
| T4 | The family's peak m / n² lies in 0.12 to 0.16 for n ≥ 18 | 0.6 |
| T5 | The busiest name's share in the family at its peak falls with n | 0.8 |
| T6 | The N1 check passes at every level for n ≥ 12: no level where N1(m) ≥ N(m)/20 while no one-name stage is sampled | 0.7 |

## Decision

Report:
- the exact shares by shape to 8 names;
- for 12 to 30 names, the size of the family the ladder follows against the exact one-name count, with the spread over seeds, and the shape of that family (τ, busiest share, knots per name);
- which shape wins at each size, and what the data do not decide: families the ladder cannot reach (stages holding a self-implying set, and other families separated from it at high knot counts).

**Compute.** Pilot ladders took 3 seconds to 3 minutes. 21 ladders on 8 processes take about 10 to 20 minutes; the global sampler at 30 names about 5 minutes.
