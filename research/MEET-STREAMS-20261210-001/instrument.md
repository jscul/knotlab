# Two streams meeting in a medium repeated two ways: pre-registration

Epic `MEET-STREAMS-20261210-001` (`GENERATORS-FIXED-20261210-001#1`, the coordinator's go-ahead; goals G5, G17),
2026-12-10. Code by the thread. The canonical K1–K3 test is unchanged.

## The question

The generators-and-layers study read "producing" with no order as implying over a medium, found a repeating chain on
which one written knot implies a copy in every later block, and proved that a chain carries only copies. Its direction
#1 asks whether two streams can meet and together imply what neither implies alone, starting a third stream; and
whether, in a medium repeated two ways, a finite seed can imply a set that never repeats. Stop (the coordinator's): a
third stream with a check of whether its output stops repeating, or a refereed proof that every meeting fails.

## In standard terms

Stages are positive not-all-equal formulas; a block's "one-colour event" is the clause set's models in which a triple is
000 or 111; the made set of a seed is the set of triples whose one-colour states all vanish. Carrying chains are wires;
the meeting is an AND gate; a medium repeated two ways with wires and gates is a monotone signal system on the integer
grid, read by SAT on finite windows (the literature's signal machines and freezing cellular automata are relatives).

## Prior work in the program

`scripts/track.py objects "two streams meeting imply a third stream" --until 2026-12-10 --exclude MEET-STREAMS-20261210-001 --limit 3`

`scripts/track.py objects "signal collision periodic medium non-periodic pattern from a finite seed" --until 2026-12-10 --exclude MEET-STREAMS-20261210-001 --limit 3`

`scripts/track.py objects "medium repeated two ways implied knots" --until 2026-12-10 --exclude MEET-STREAMS-20261210-001 --limit 3`

- `GENERATORS-FIXED-20261210-001` (the source): producing as implying (L1), the stream and the fuse, L6 (a chain carries
  only copies), L7 (on a split every crossing set is consistent and its closure faithful).
- `GROWN-RECURSION-20261205-001` (unrelated: grown readings of a third stream in growth, with an order).
- `EXCESS-KINDS-20261126-001` (unrelated: signalling between readers in a supplied model).
- `SHIFT-COUNT-20261112-001`, `PERIODIC-READ-20261111-001` and `PARITY-MIX-20261112-001` (relatives: periodic
  not-all-equal bases repeated two ways and their travelling patterns, read as bases, often through ties; here the medium
  is faithful and the read is what a finite seed implies).
- `SHIFT-LOCK-20261112-001` (a relative: copies on two shifts locking through their rings).
- `ORDER-FREE-20261210-001` (the source of Proposition 6: four knots of a Pasch half imply the other four).
- `MADE-COPIER-20261125-001`, `NEST-COUNT-20261112-001` (relatives: no grown copier; tile sets encoded into
  translation-invariant not-all-equal patterns make their infinite life undecidable, a supplied encoding).

## The construction (by hand; [proof.md](proof.md))

- **Blocks and links.** A block is three names in three places (the medium is three-part, one name of each part per
  block). A link X → Y is three knots, each name of X with the two names of Y in the other two places. If Y is
  one-colour v, X is one-colour not-v: forbidding one-colour on X forbids it on Y.
- **The meeting (Proposition 6 of the order-free study).** Input blocks x = (p, q, r), y = (p, q′, r′) share the name
  p; the output z = (p′, q′, r′); two medium knots (p′, q, r′), (p′, q′, r). Then {x, y, (p′,q,r′), (p′,q′,r)} is a Pasch
  half whose other half holds z: if x and y are both forbidden one-colour, so is z. Neither alone forbids z.
- **The bounce medium.** Sites (i, j) of the integer grid each hold four ray blocks H, V, D, R and two meetings. Links
  carry H rightwards (through a middle block, so its colour does not change), V upwards, D up the diagonal, R down the
  other diagonal; meeting G1 takes V and D into R, meeting G2 takes R and H into V. Colours balanced: links flip a sign σ, a meeting
  flips it from x and keeps it from y, and a consistent σ exists (σ(V_{i,j}) = σ(H_{i,j}) = j, σ(D_{i,j}) = σ(R_{i,j}) = j + 1,
  mod 2); with H linked directly none does.
- **Seeds.** Knots on the triples of H at (0,0), D at (0,0) and V at (i₀, 0).
- **The made set, lower bound (by hand, every distance).** Links and meetings are local: their inclusions of one-colour
  states hold in every stage containing their knots. So in the endless medium the seeds forbid H on row 0 and D on the
  diagonal (i ≥ 0); V on column i₀; then at (i₀, i₀) V and D meet, so R runs from (i₀, i₀) down to (2i₀, 0), where R and H
  meet, so V runs up column 2i₀; and so on: V on every column i₀·2^k, R from every (i₀·2^k, i₀·2^k). The gaps double:
  the set is not eventually periodic along row 1.
- **Exactness (by hand, with a finite local check).** Give every block outside a closed-backwards set E the status
  "not one-colour, odd place 1 or 2, alternating along its ray" and every block of E "one-colour": every link holds,
  and every meeting has a completion of its inner names exactly when its rule allows (`local_check.py`, all cases). So
  the endless medium forbids one-colour on exactly the forward closure of the seeds under links and meetings: for these
  seeds, exactly the doubling pattern. The closure of the medium is faithful (on a split every crossing set is
  consistent), with the same states.

## Parts

- **M1. The meeting between chains** (`gadget.py`, brute force over every state): three fuse arms (two in, one out)
  joined by the meeting, arms of 2 to 4 blocks: the stage faithful; seed A alone implies only arm A, seed B only arm B,
  both imply every block of arm C; no word lost.
- **M2. The bounce medium on windows** (`bounce.py`, `run_m2.py`, SAT per block): windows with open edges and 4 sites of
  margin behind the seeds (a window is a sub-stage, so what it implies the endless medium implies too); seeds none,
  single, pairs and all three; the forbidden blocks of each type against the doubling pattern. A check of the exactness
  proof's computations, not the proof itself.
- **M0. The local check** (`local_check.py`): the link and meeting completion cases the exactness proof uses.
- **M3. The medium is a faithful stage** (`faithcheck.py`): three-part by SAT, and every unwritten crossing triple
  one-colour in some state (the family-shape criterion), on 3 × 3 and 5 × 5 windows.
- **M4. Controls (scaffold tests).** The same medium with H linked directly (colours unbalanced; `bounce_unbalanced.py`);
  other starting columns i₀ = 2, 3, 5; the meeting with the inputs exchanged.

## Classification

The meeting and the links are **about the structure** (proved, local); the medium and the seeds are **samples**
(supplied faithful stages: possible under the structure); the doubling pattern is about this sample; what is typical is
not asked (no weighting is used).

## Seen before the freeze (pilots, [pilot/](pilot/))

- **M1** at arms (3 in, 2 out) and (2 in, 4 out): faithful (9,808 and 9,766 states); A alone implies arm A's 3 blocks, B
  alone arm B's, both together all of arm C; no word lost.
- **M2, first designs.** With the order-free study's fuse link (parts rotating) the meetings' cycle is not three-part
  and the two walls alone imply stray V and R blocks from W = 7. With links keeping the places but H linked directly
  (colours unbalanced), the walls alone imply nothing, but walls with V at 1 also imply a V column at 6 from row 2 and an
  R ray from (6,6): a colour clash around cycles. With H through a middle block (balanced), on W = 10 and 14: seeds none
  or single imply only their own rays; the two walls only the walls; walls with V at 1 imply V exactly on columns 1, 2,
  4, 8 and R exactly from (1,1), (2,2), (4,4), (8,8), nothing else among block triples.
- **M3** on 3 × 3 and 5 × 5: 234 and 660 names, three-part, 474,276 and 10,647,174 unwritten crossing triples, none
  implied.
- **M0** (`local_check.py`): with the meeting's colours as in proof.md, links complete exactly as the rule says (32
  cases) and meetings exactly as the rule says whenever no input has odd place 0 (128 cases; inputs with odd place 0
  fail some cases). A first run with y's colour wrong failed 32 cases; the colour lemma was corrected before the freeze.
- **M2 with margins** at W = 10, margin 4: exact.

## After the advisor's design check (adopted before the freeze)

The advisor (Opus 5.5 at maximum effort, standing in for Fable 5.2 and 5.1; its first run was stopped by a time limit
and rerun) traced the exactness proof and found it sound for the endless medium and for every window; each point below
was checked by the thread before adoption.
- **C1.** `local_check.py` must print its failing meeting cases and assert that each has an input with odd place 0 (it
  now does: 12 cases, all with an N0 input).
- **C2, the decisive test.** A pure closure (links pass "forbidden" on, a meeting fires when both inputs are forbidden)
  against SAT on random seed sets of 1 to 5 ray blocks, every block read (rays, middle blocks, the meetings' inner
  blocks); one mismatch overturns the theorem (`medium.py`, `closure_check.py`). Pilot: 20 sets at W = 6, no mismatch.
- **Compactness.** Every endless implication is witnessed by finitely many knots, so the endless medium forbids exactly
  the union of what its windows forbid; each window is a medium of the same kind, so the theorem holds on it, and for
  these seeds a window's closure is F within the window. The window runs test the theorem exactly.
- **Scope.** "Exactly" is about block triples; a firing meeting also makes the other half of its Pasch set, and links
  may make joining triples. The non-repetition holds for the block part, so for the whole made set.
- **M1 with the place-keeping link** of the bounce medium (the pilot used the rotating link): `gadget.py ... keep`.
- **Controls.** H linked directly with middle blocks on D and R (balanced; predicted the same F); D along (1,2) (middle
  blocks on V for balance; predicted V at i₀·3^k) and along (2,1) (predicted 8, 12, 18, 27 and then nothing from
  i₀ = 8): the gaps' ratio is set by the directions (the advisor's link: with t = 2i + j the medium is a one-dimensional
  signal machine, V and R at speeds ±1 between H at speed 0 and D at speed 1/3, ratio (1 + v)/(1 − v)).
- **The bare medium's faithfulness.** Windows bound it from below only; the advisor proposed tori (a torus state
  repeats to an endless state, so the torus forbids at least what the endless medium does). Pilot on the 4 × 4 torus:
  240 joining triples of consecutive blocks are implied, an effect of the wrap (chains become cycles), so the torus is
  no bound here. The made sets do not depend on it: the closure of the medium is faithful with the same states.
- **Words.** The program's objects get no spatial words in the finding: the four streams are named by their letters and
  by the two counts i, j they advance ("V advances j"), never by columns, walls or bounces.
- **Not adopted:** the explicit E* certificate at W = 20 (C3; C2 covers it); a census over directions and meetings (a
  direction for the close).

## Predictions (frozen)

The advisor's (counts for windows with no margin, from F by hand):

| # | Run | Prediction | Credence |
|---|---|---|---:|
| A1 | W = 18, i₀ = 1 | exact; H 18, D 18, V 90 (1, 2, 4, 8, 16), R 21 | 0.97 |
| A2 | W = 20, i₀ = 1 | exact; H 20, D 20, V 100, R 23 | 0.97 |
| A3 | W = 18, i₀ = 2, 3, 5 | exact; V 72, 54, 36; R 19, 17, 14 | 0.96 |
| A4 | W = 18, partial seeds | none 0; each single seed its own stream; H+D, H+V their two; D+V: D 18, V 18, R 2 | 0.97 |
| A5 | Unbalanced control, W = 18 | nothing of F missing; not exact | 0.99; 0.93 |
| A6 | M1 (3,3) both links | faithful; A gives arm A, B arm B, A+B all of C; no word lost | 0.93 |
| A7 | C1 | the failure list non-empty, every case with an N0 input | 0.95 |
| A8 | C2 | no mismatch, inner blocks included | 0.93 |
| A9 | Tori T4, T6 | faithful | 0.8 (T4 seen to fail before the freeze) |

The thread's:

| # | Run | Prediction | Credence |
|---|---|---|---:|
| T1 | W = 34 (margin 4), i₀ = 1 | exact; V on 1, 2, 4, 8, 16, 32 | 0.97 |
| T2 | C2 at W = 8 and 10, 100 seed sets each, both the bounce medium and the H-direct control | no mismatch | 0.9 |
| T3 | Direction controls by SAT on one window each | D (1,2): V on 1, 3, 9, 27 within W = 30; D (2,1), i₀ = 8: 8, 12, 18, 27 within W = 30 and nothing more | 0.9 |
| T4 | Margins 4, i₀ = 2, 3, 5 at W = 18 | exact | 0.96 |

## Runs and stop rule

`runall.sh` in one capped unit: M0; C2; M2 with and without margins; the controls; M1 with both links; the tori T6
and T8 (pilot units, read after the freeze). About twenty minutes. Stop: the two-table report.
