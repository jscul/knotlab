# Levels without end in one fixed medium, fed back: pre-registration

Epic `FED-LEVELS-20261210-001` (`LADDER-20261210-001#1`, the coordinator's go-ahead, aimed at the owner's question of
unaided recursion; goals G5, G17), 2026-12-10. Code by the thread. The canonical K1–K3 test is unchanged.

## The question

In one fixed medium of streams and meetings read with no order (the meeting study: what the seeds imply is the forward
closure, given a consistent sign), can one level feed the next with no new meeting per level: a set of streams every
member of which has infinitely many members resting on it (then every member is at every level)? Or is there a bound?
The coordinator: "Focus on whether one level can feed the next with no new hand-built meeting per level, since that's
the difference between built layers and John's recursion."

## Words

As in the ladder study ([finding](../LADDER-20261210-001/finding.md)): first block, rests on, level. New (the
advisor's word, provisional): a **self-bearing set**, a set of streams each of which bears (has resting on it) the
first blocks of infinitely many members; the union of all of them is the made set's **self-bearing part**. "Family"
(two glossary meanings), "endless" (the glossary's word for infinite), "kernel" (the literature's, and used three other
ways in the record) and "self-keeping" (a glossary term) are avoided. Levels without end are claimed only as "a
self-bearing set exists": a stream can be at every finite level without lying in one ([proof.md](proof.md)).

## In standard terms

Monotone signal systems on the integer grid (the literature's signal machines whose signals never stop); the levels are
the iterates of a derivative on sets of streams and a self-bearing set is a set inside its own derivative (the
literature's dense-in-itself set; the largest is the Cantor–Bendixson perfect kernel).

## Prior work in the program

`scripts/track.py objects "family every member has infinitely many members resting on it levels without end kernel" --until 2026-12-10 --exclude FED-LEVELS-20261210-001 --limit 4`

`scripts/track.py objects "fed back pair of streams two counters recursion tower made set" --until 2026-12-10 --exclude FED-LEVELS-20261210-001 --limit 4`

- `LADDER-20261210-001` (the source: three built levels, each a new meeting, nothing fed back; L1 to L4, L4 the
  referee's: a made set that repeats has no level-3 stream).
- `GENERATORS-20261120-001` (a relative in ordered growth: a released product that is itself a source, two levels).
- `RECURSION-LEAD-20261126-001` (a relative: no free return or cycle in growth).
- `MEET-STREAMS-20261210-001` (the media, the exactness theorem, the doubling and tripling counters).

## Design (seen before the freeze)

- **The construction** ([proof.md](proof.md)): two doubling counters supply the other inputs, V streams at i = 2ⁿ and
  K streams at j = 2ᵐ; a fed-back pair, A advancing (1, 1) and B advancing (1, 3), with (A, V → B) and (B, K → A); one
  seed A(1, 0). Proved by hand: every A stream, and every B stream whose course is not a multiple of 3, has infinitely
  many such streams resting on it, so the set of them is self-bearing. The same proof covers counters of ratio r, B
  advancing (1, s), s prime, r a primitive root modulo s, s(r − 1) > r: (2, 3), (2, 5), (3, 5).
- **Other geometries** (the advisor's proofs by hand, by bounds on the courses; child formulas checked by
  formula_check.py): one counter only ((A, V → B), (B, V → A)) is self-bearing; B advancing (2, 1) over both counters
  is self-bearing; B advancing (1, 2) has a stream at every finite level and no self-bearing set (2-adic valuations
  drop along the child links).
- **Controls:** the pair without feedback (only (A, V → B)); the counters replaced by guns (V and K at 2 + 4m, made sets
  that repeat, so no level 3 by L4).
- **Other choices of each supplied part** (the scaffolds): counters of ratio 3 (with B (1, 5)); B advancing (1, 5); A
  advancing (1, 2) with B (1, 5); the seed moved, or a B seed instead; one counter instead of two; the geometries
  above.
- **All direction pairs:** every ordered pair (dA, dB) of 16 directions over the two counters (sweep.py).
- **Nothing built:** a census of small media drawn uniformly (census.py: 3 to 5 kinds, 16 directions, 2 to 4 meetings
  with two-colourable inputs, 1 to 3 seeds), read by a screen: the proxy depth (threshold 2) rising at both steps of
  windows 512, 2048, 8192 with some stream holding at least 8 children. The screen is not a proof: the constructed media
  pass it and both controls fail it, but it reads finitely many children that grow with the window as depth, it
  passes B (1, 2) (no self-bearing set) and misses A (1, 2) with B (2, 1) (self-bearing, the advisor). Each flagged
  medium is read by hand (does its made set repeat? by L4 a repeating one has no level 3).

**Seen before the freeze** (pilot): the lemma checks find every predicted child and miss none at size 65,536 for
(r, s) = (2, 3), (2, 5), (3, 5), for (3, 4) with seed A(2, 0) and for the seed A(7, 2) (lemma_check.py); the exact
closure by streams (courseclose.py) agrees with the grid closure (fastclose.py) on the constructed media and on 400
census media, 250 with a meeting of parallel kinds (a first version mishandled kinds advancing opposite counts on one
course; fixed before the freeze; the pilot census read with it is set aside); the sign is balanced and SAT equals the
closure at W = 12 and W = 30 (670 blocks); the proxy depth rises with the window for the construction and its variants
and stays flat for both controls and for the ratio-3 counters with B (1, 3), which is (r, s) = (3, 3), outside the
theorem's residue condition (the advisor; first written here as "too few counter streams", wrong); with B (1, 5) the
lemmas hold (above) though the proxy cannot see it below 8,192; 11 of 240 direction pairs were flagged by the screen
with the old closure; the advisor's child formulas for one counter, B (2, 1) and B (1, 2) hold on the closure at 4,096
(3,072 and 1,079 predicted children, none missing; every one of 3,060 valuation links as predicted, besides the 10
from A course 0); census pilots with the fixed closure: 'small' 20,000 draws, none flagged; 'richer' 20,000 draws,
one flagged (4 kinds, 6 meetings, its first blocks on rows repeating with period 5: read as a false positive, not
proved).

## Advisor (Opus 5.5 standing in for Fable, at its usage limit)

Asked for counterexamples before the freeze. It found no gap in Lemmas 1 and 2 or the theorem (by hand); added that the
windows are exact here, that the converse fails (B (1, 2)), that a rival can be excluded by bounds on the courses
instead of the counts of j per i (its proofs for one counter and B (2, 1)), that the ratio-3 variant read flat is
(3, 3), outside the residue condition; proposed the word "self-bearing"; found that sweep.py imported a moved module
(fixed) and that the census dropped inert media without counting them (now counted); judged the proxy the scaffold most
in need of a second choice (exact child formulas instead, where available); and gave the predictions below its
credences, among them that P3 for the base (rising at both steps) was at risk (reworded). On a medium whose other inputs
are made by the self-bearing set itself: a cosmetic construction (the counters' D made once from the seed's A stream),
the strong form open (credence 0.35), with the test to delete the pair's meetings and ask whether the rest repeats.

## Predictions (frozen)

| # | Prediction | Credence |
|---|---|---:|
| P1 | The lemma checks find every predicted child and miss none at size 2²⁰ for (r, s) = (2, 3), (2, 5), (3, 5) | 0.97 |
| P2 | The advisor's child formulas hold at size 2¹⁶ for one counter and B (2, 1) (none missing), and for B (1, 2) every valuation link but those from A course 0 keeps or drops as predicted | 0.85 |
| P3 | SAT equals the closure at W = 24 for the (2, 5) pair and for the one-counter medium, and both are balanced | 0.96 |
| P4 | Both controls stay flat on the screen from 4,096 to 65,536; the one-counter medium reads higher at 65,536 than at 4,096 | 0.8 |
| P5 | The sweep rerun with the fixed closure flags 9 to 13 of the 240 pairs, and leaves A (1, 2) with B (2, 1) unflagged | 0.75 |
| P6 | The census flags at most 3 of 100,000 'small' draws (seed 20261211) and at most 5 of 30,000 'richer' draws (seed 20261212); every flagged medium reads as repeating | 0.8 |

## Runs and stop rule

After the freeze, all in runall.sh under memory caps: lemma_check.py at 2²⁰; formula_check.py at 2¹⁶; sat_check.py at
W = 24; media.py at 4,096, 16,384, 65,536; sweep.py; census.py 'small' (100,000, seed 20261211) and 'richer' (30,000,
seed 20261212), about half an hour together. Stop: a self-bearing set in one fixed medium refereed, or a refereed
bound; then the two-table report.
