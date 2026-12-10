# Generators and layers in the fixed structure: pre-registration

Epic `GENERATORS-FIXED-20261210-001` (the owner's two central questions, asked again on the coordinator's go-ahead; goals
G17, G18, G5), 2026-12-10. Code by the thread. The canonical K1–K3 test is unchanged.

## The question

The owner asked two things the step-by-step studies kept circling: **is there a pattern that keeps producing patterns,
like a glider gun in Conway's Life**, and **does anything stack layer on layer by itself, with nothing added by us**. The
order-free study ([ORDER-FREE](../ORDER-FREE-20261210-001/decision.md)) defined the structure with no order: every
faithful stage, ordered by inclusion, which is not time. This study asks both questions there.

**With no order, producing is implying.** In a fixed structure nothing happens. The one way a part of a stage can bring
another about is that its knots imply it: every state they allow shows that triple's six mixed words only, so every
faithful stage holding them holds that knot too. The study reads "a pattern produces a pattern" as "a set of knots
implies knots", and nothing else.

## In standard terms

Stages are positive not-all-equal 3-SAT formulas whose solution sets show every unwritten triple all eight words. An
implied knot is a clause entailed by the formula. A repeating chain is a one-dimensional translation-invariant
constraint system (a subshift of finite type, read by its transfer graph). The count's typical stage is a sparse
3-partite 3-uniform hypergraph ([FAMILY-SHAPE](../FAMILY-SHAPE-20261210-001/decision.md)).

## Prior work in the program

`scripts/track.py objects "knot implied by one added knot along a repeating chain" --until 2026-12-10 --exclude GENERATORS-FIXED-20261210-001 --limit 3`

`scripts/track.py objects "implication along a periodic chain of blocks transfer" --until 2026-12-10 --exclude GENERATORS-FIXED-20261210-001 --limit 3`

`scripts/track.py objects "three-part stage read one layer up by part majority" --until 2026-12-10 --exclude GENERATORS-FIXED-20261210-001 --limit 3`

`scripts/track.py objects "self-implying set closed whole" --until 2026-12-10 --exclude GENERATORS-FIXED-20261210-001 --limit 3`

`scripts/track.py objects "widening a stage each name a part" --until 2026-12-10 --exclude GENERATORS-FIXED-20261210-001 --limit 3`

`scripts/track.py objects "Pasch completion bootstrap" --until 2026-12-10 --exclude GENERATORS-FIXED-20261210-001 --limit 3`

- `FOLD-20261112-001` and `SHIFT-LOCK-20261112-001` (the harmony line, a relative): on periodic not-all-equal bases a
  four-member bond of a travelling triple holds at every separation, and two copy shifts lock exactly when their rings
  do. Those are facts of a periodic base (often ties, which a faithful stage forbids). Here the repeating chain is
  faithful and implies nothing at a distance by itself; one added knot makes far triples knots.
- `DISTANCE-DIM-20261117-001` (a relative): order read from allowed states; its "a pair is ordered iff a joint pattern
  never occurs" is the same kind of inclusion of state sets as L1's Mono(u) ⊆ Mono(t), for pairs rather than triples.
- `TWO-UP-20261130-001` (a relative): no step two layers up along bare chains in the strict form; a growth question with
  block readings. Here layers are read with no order and no growth.
- `NAE-GROWTH-20261119-001` (unrelated in setting): no not-all-equal junction is implied in the cheapest growth, because
  every parent keeps two places of its own; in faithful stages implied knots do occur (L4, the chains).
- `FAMILY-SHAPE-20261210-001` (the source): the count's members are three-part; its criterion (a three-part stage is
  faithful iff every unwritten crossing triple is one-colour in some state) gives R2's proved direction; its draws are
  read here.
- `HELD-READING-20261203-001` and `HOLDER-LAW-20261201-001` (relatives): block majorities as readings of a tower and of
  grown stages; here majority is one of three part readings, tested against parity and unanimity.
- `ORDER-FREE-20261210-001` (the source): faithful stages, Lemma 2 (single writes iff no self-implying set), the 6-name
  whole and Proposition 6 (Pasch completion). This study reads implication as production on top of them.
- `TAKE-UP-20261202-001` (a relative): sets of laws implied by the rest in the substitution tower; its Theorem 3 (P^h
  faithful) is used in R2's narrowing.
- `WIDENING-ROSTERS-20261125-001` and `RULER-GROWN-20261128-001` (unrelated: "widening" there names a family of growth
  starts; this study does not use that word, and calls its operation "each name made a part", W(H), defined in Part R).
- `OVERLAP-READ-20261111-001` (a relative): finite not-all-equal relations read through pair counts, with the Pasch as
  an example, and minimal configurations forcing ties; here Pasch completion is measured against full implication.

## Definitions and lemmas (by hand; [proof.md](proof.md))

- **One-colour states.** For a triple u of a faithful stage S, Mono(u) is the set of S's states on which u is 000 or 111.
- **L1 (what one added knot implies).** If S is faithful, t is unwritten and S + t loses no mixed word on any triple
  (the order-free study's "order-only" case), then S + t implies exactly the unwritten u with Mono(u) ⊆ Mono(t), and S
  with t and those knots is faithful.
- **L2 (the gate never shows it).** By the order-free study's Lemma 2, a growth law under the gate never writes a knot
  after knots that imply it; implied knots are what step-by-step reading cannot show as made.
- **L3 (implying only adds).** Adding knots never removes an implied knot: what a set implies grows with the set.
- **L4 (complete three-part stages).** The stage with every crossing triple of a split into parts of sizes p, q, r ≥ 2 is
  faithful, has 2(2^p + 2^q + 2^r − 3) states, every knot is implied by the others, and no triple can be added.
- **L5 (endless chains are read from windows).** On a repeating chain whose every block state extends to the next block
  and to the previous one, every state of a finite stretch extends to the two-way endless chain; so the endless chain's
  words, implied knots and lost words are read exactly from finite windows, and the windows reachable from "t not
  one-colour" repeat after finitely many blocks (a finite graph), so a pattern seen through one repeat holds at every
  distance.
- **L7 (closed sets; the advisor's, checked by hand).** A subset of a faithful stage that holds every triple it implies is
  faithful, and the intersection of two faithful stages is faithful: faithful stages are the closed consistent sets of
  triples under not-all-equal implication (the literature's Scott information systems, from memory). On a split every
  set of crossing triples is consistent, so every crossing addition to a three-part stage is order-only.
- **L6 (a chain makes copies).** On a repeating chain the knots one added knot implies at distance k depend on k only
  through the reachable window set, which is eventually periodic; so what a chain carries is eventually periodic, copies
  of finitely many patterns. Anything new at every distance needs a medium that is not a chain.

## Part G: does a pattern keep producing patterns?

- **G1. Repeating chains (sampled templates).** A template is a block of b names (b = 3, 4, 5) with up to two knots inside
  a block and one to six knots between consecutive blocks, drawn uniformly (named weighting below). Each template is
  repeated over L = 4 blocks with open ends; if that stage is faithful, every unwritten triple inside the first two blocks
  is tried as the added knot t (brute force over states). A template **carries** when some t implies a knot in the last
  block. Every carrying template is then checked on the two-way endless chain by L5 (windows of three and four blocks):
  extension both ways, the medium faithful on windows, the knots implied at every distance, no lost word at any
  distance.
- **G2. Separate copies.** For each carrying template, the implied knots' groups (knots joined when they share a name).
  A **stream** is a carrying template whose implied knots at every distance fall into separate groups, one per period.
- **G3. The count's stages.** On FAMILY-SHAPE's stored draws at 21 and 27 names (25 per file, ten files), every
  unwritten triple t: structural or order-only (the order-free study's Lemma 3), and for order-only t the number of knots
  S + t implies.

## Part R: does anything stack layer on layer by itself?

- **R1. The count's stage one layer up.** On every three-part draw, each state's parts read three ways: by majority (odd
  parts; a tie read apart), by unanimity (all 0, all 1, or neither), by parity; and the busiest name of each part. The
  top relation is the set of words the three readings take. A knot one layer up under a reading = K1–K3 on those words.
- **R2. Where the layering stops.** In a three-part stage no knot lies inside a part, so a part has no layer of its own;
  with each name made a part (W(H): each name x becomes a part P_x, each knot (x, y, z) becomes all of
  P_x × P_y × P_z; the literature's blow-up), the knot gives K(p,q,r), and K(2,2,2) with each name made a part is again a
  complete three-part stage (L4).
- **R3. Fed back.** On each carrying template, whether each implied copy implies the next (one-colour sets nested), the
  literature's chain of consequences, against copies each implied by the seed directly.

## Classification

Each result is said to be **about the structure** (a theorem on every faithful stage, or every endless chain of a
template), **about a reading** (it changes when the part reading changes), or **about a sample** (a supplied chain or a
drawn stage: possible under the law; how rare it is, under a named weighting, is a note).

## Scaffolds and samples

- **The chain templates** are samples (supplied media); their uniform draw is a named weighting (scaffold), changed by
  block size and by the number of knots between blocks.
- **The part readings** are a reading (scaffold), changed three ways.
- **The windows** (L = 4 screen, windows of three and four blocks) are a reading of the endless chain; a carrying
  template is claimed only after the endless-chain check.
- **The count-once draws** are FAMILY-SHAPE's (scaffold A503), single-write stages (A495).

## Seen before the freeze (pilots, in [pilot/](pilot/))

- **L4** at (2,2,2), (2,2,3), (3,3,3), (2,3,4), (4,4,4) (`p1.py`).
- **G1, b = 3 and 4** (`chain3.py`, seed 3, 40,000 draws): 24,017 distinct templates, 3,797 faithful, 32 carrying; 31
  confirmed on the endless chain at every distance (period one), the other fails extension (`verify_hits.py`); 28 of the
  32 three-part.
- **Two exemplars.** The *fuse*: b = 3, knots (b_i, b_{i+1}, c_{i+1}), (c_i, a_{i+1}, c_{i+1}), (a_i, a_{i+1}, b_{i+1});
  if block i+1 is one-colour v then block i is one-colour not-v, so adding block 0's triple implies every later block's
  triple and the triples between them (one connected group); faithful with 3^L − 1 states at L = 3 to 7; nothing implied
  backwards; three-part, parts rotating along the chain. The *stream*: b = 4, knots (w_i, y_i, x_{i+1}),
  (w_i, x_{i+1}, y_{i+1}), (x_i, x_{i+1}, z_{i+1}), (y_i, w_{i+1}, z_{i+1}), (z_i, y_{i+1}, z_{i+1}); adding
  (w_0, y_0, z_0) implies exactly one knot (y_k, w_{k+1}, x_{k+2}) for every k ≥ 0, pairwise sharing no name, and nothing
  else in windows of up to four blocks; the copies are not nested (each is implied by the seed directly); checked at
  every distance on the endless chain; not three-part. It is the only stream among the 32.
- **G3 at 21 names** (all 125 draws): order-only additions are 22% of unwritten triples on three-part draws, 13–14% on
  the others, 8% on the one-name chain (which implies nothing); on three-part draws almost every order-only addition is a
  crossing triple, and it implies on average 6 to 7 knots, up to 112. At 27 names, 13 draws read so far: up to 170.
- **G3b/c pilot** (`pasch.py`): three three-part draws at 21 names and one at 27: Pasch completion reaches 51% to 67%
  of implied triples; near-complete halves 0.64 to 1.42 per unwritten crossing triple against 0.98 to 1.79 in random
  sets (27 names: 0.95 against 1.38).
- **R1 against density pilot**: one random set on (7,7,7) at each of 29, 58, 87 knots: majorities show 8, 6, 6 words.
- **Removal pilot** (`removal.py`): above.
- **R2 pilot**: 4 and 5 names, above.
- **R1** on all 145 three-part draws: majority takes exactly the six mixed words on 53 of 56 at 21 names and 74 of 89 at
  27; elsewhere one-colour words in at most 0.2% of states. Parity takes all eight words on every draw. The busiest names
  take six words on 24 of 56 and 33 of 89 (when they form a knot).

## After the advisor's design check (adopted before the freeze)

The advisor (Opus 5.5 at maximum effort, standing in for Fable 5.2 and 5.1 at their usage limit; [hivemind](../../docs/ADVISOR_HIVEMIND.md))
pressed five points; each was checked by the thread before adoption.
- **Producing is a relation between two stages, not a fact inside one.** "t produces u over S" is L1 (u in what S + t
  implies and not in what S implies). Inside the finished stage the fuse's copies imply one another (its closure is a
  sequence of octahedra, K(2,2,2), each sharing a block triple with the next), so removing the seed leaves them implied.
  Adopted: L1 is the definition; removal is a classifier (**seed needed**: the copy is not implied by the medium and the
  other copies without the seed; **copies hold each other**: it is). Pilot (`removal.py`, six blocks): every stream copy
  needs the seed (4 of 4); on the fuse 3 of 20 implied triples do.
- **The medium holds the far facts; the seed adds about one bit.** That each copy's one-colour states lie within the
  seed's is a fact of the medium. Adopted as the reading of G1 (the generator study's "only one bit crosses" again).
- **Made by made is made.** Implied knots remove no state, so there are no native rounds of making; R3 reads the only
  native depth, the order of one-colour sets.
- **Towers sit inside the count's shape.** The record's towers substitute a pattern with one slot per group (TAKE-UP
  Theorem 3: P^h faithful when P is), so every P^h is three-part; T7^h from height 3 holds K(2,2,2), so the gate blocks
  it while it is faithful (ONE-HELD `out/onedist_T7_h3.json`: faithful, 247 of 343 laws forced by the others). So R2's
  "a part holds no knot" does not by itself stop layering; what stops it under the count is that the count's members are
  sparse random parts of one split. R2 is narrowed accordingly, and the census of W(H) added.
- **One exact link: bootstrap percolation.** On a split the smallest rule of implication is the Pasch completion (four
  knots of a half imply the other four, the order-free study's Proposition 6), the literature's K(2,2,2)-bootstrap
  percolation and weak saturation. A random three-part set at the draws' density would let one knot's Pasch completions
  spread (about one near-complete half per unwritten crossing triple); the pilot shows no such spread. **G3 is extended
  (G3b, G3c)** to say why.
- **Words.** "Fuse" and "stream" are names of the two exemplars only; the results are said as "copies each implying the
  next" and "copies each implied by the seed".
- **Dropped or not run:** G1 at blocks of five names (300 draws took over five minutes; cut, reported as not run); the
  advisor's layer detector with P6² and T7² as controls (not run); counting every faithful stage once with closed wholes
  allowed (C4, not run); minimal closed wholes on 8 and 9 names (C1, not run).

## The design as run

- **G1** (`census_tr.py`, read directly on the endless chain by windows of three blocks; `analyze_g1.py`): seed 101,
  20,000 draws, blocks of 3 or 4 names, 1 to 6 knots between blocks, 0 to 2 inside. Classes: faithful, carrying, and
  among carriers copies in separate groups (a **stream**: the far set's shifts fall into groups of bounded size) or one
  growing group. Every carrier: three-part or not; the removal classifier on six blocks.
- **G3a** (`making2.py`): all 250 draws at 21 and 27 names. **G3b, G3c** (`pasch.py`, every three-part draw): the share
  of implied crossing triples that Pasch completion alone reaches; near-complete halves per unwritten crossing triple
  against 20 random sets of crossing triples of the same size on the same split (seeded).
- **R1** (`top.py`, all three-part draws) and **R1 against density** (`density.py`): random crossing sets on (7,7,7) at
  29, 58 and 87 knots and on (9,9,9) at 50, 100 and 150, ten seeds each, read the same three ways.
- **R2** (`widen.py`): every faithful stage H on 4, 5 and 6 names using every name: three-part or not, and whether W(H)
  with parts of two names is faithful. One direction is proved: if H is three-part, W(H) is a
  three-part stage whose unwritten crossing triples are one-colour in a state lifted from H, so it is faithful (the
  family-shape study's criterion). Pilot: 4 and 5 names, W(H) faithful exactly when three-part (6 of 11, 100 of 195).
- **R3** (`removal.py`, `nest.py`): copies each implying the next, or each implied by the seed.

## Predictions (frozen)

The advisor's (credences by hand):

| # | Prediction | Credence |
|---|---|---:|
| A1 | G3a, 27 names: no structural crossing addition on any three-part draw (a lemma; a failure is a bug or a wrong split) | 0.97 |
| A2 | Median over draws of the mean number implied (zeros included) between 4 and 15 | 0.6 |
| A3 | No added knot implies more than half the unwritten crossing triples | 0.8 |
| A4 | Near-complete Pasch halves on the draws at most half those of matched random sets | 0.5 |
| A5 | Pasch completion alone reaches at least 70% of the implied triples, summed over added knots | 0.45 |
| A6 | R2: no faithful H on 6 names that is not three-part has a faithful W(H) | 0.6 |
| A7 | R1 against density: the share of stages whose majorities show exactly the six mixed words rises with the knot count, and the draws sit on that curve, not above it | 0.65 |

The thread's:

| # | Prediction | Credence |
|---|---|---:|
| T1 | G1: carrying templates are 0.3% to 2% of the faithful ones | 0.7 |
| T2 | G1: at least one stream besides the pilot's among the 20,000 draws | 0.5 |
| T3 | G1: every carrier's window set repeats with period one | 0.7 |
| T4 | G1: at least 70% of carriers are three-part, and every carrier whose copies form one growing group is three-part | 0.5 |
| T5 | Removal: on every stream every copy needs the seed; on every carrier with one growing group, most implied triples are held by the others | 0.7 |
| T6 | G3a, 27 names: three-part draws imply more per added knot (mean) than the others, as at 21 names | 0.8 |
| T7 | G3b: Pasch completion reaches 40% to 80% of implied triples, pooled at 21 and at 27 names | 0.6 |
| T8 | G3c: near-complete halves below the random sets' mean on at least 90% of three-part draws | 0.75 |
| T9 | R2: at 6 names W(H) is faithful exactly when H is three-part | 0.7 |
| T10 | R1 against density: at the lowest count (half the draws') majorities show a one-colour word on at least half the sets; at 1.5 times, on none | 0.55 |

## Runs and stop rule

G1 about 5 minutes; G3a at 27 names five processes (about 20 minutes, pilot units carried on; the 27-name results are
read only after this freeze); G3b/c about 25 minutes over five processes; density about a minute; W(H) at 6 names a
few minutes. Every run under a memory cap (4 to 8 GB). Stop: the two-table report.
