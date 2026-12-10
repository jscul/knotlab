# Two streams can meet and start a third, and in a medium repeated two ways three seed knots imply a set that never repeats: its steps double

**The question.** The generators-and-layers study read producing, with no order, as implying over a medium, and found
that a repeating chain carries only copies. Its direction #1 (the coordinator's go-ahead): can two streams meet and
together imply what neither implies alone, starting a third stream; and in a medium repeated two ways, can a finite
seed imply a set that never repeats?

## The meeting (proved; checked exactly)

A link X → Y is three knots, each name of block X with the two names of block Y in the other two places; if Y is
one-colour, X is one-colour in the other colour, so forbidding one-colour on X forbids it on Y. A meeting joins two
input blocks x = (p, q, r) and y = (p, q′, r′) that share one name to an output z = (p′, q′, r′) through two medium knots
(p′, q, r′) and (p′, q′, r): with x and y they form half of the 6-name whole K(2,2,2) (the literature's Pasch
configuration), so if x and y are both forbidden one-colour, so is z ([proof](proof.md)).

Three chains of blocks joined by one meeting (two arms in, one out, three blocks each, both forms of link): the stage is
faithful (29,476 states); a seed knot on the first arm alone implies that arm's block triples and the joining triples
between them, nothing of the other arms; a seed on the second likewise; both seeds together every block of the third arm; no word is lost anywhere (every state, brute force). **Two
streams meeting start a third that neither starts alone.**

## A medium repeated two ways

Blocks are indexed by two counts (i, j). At every index there are four stream blocks, H, V, D and R, and two meetings:
- links carry H from i to i + 1 (through a middle block, below), V from j to j + 1, D from (i, j) to (i + 1, j + 1), and
  R from (i, j) to (i + 1, j − 1);
- meeting G1 takes V and D into R; meeting G2 takes R and H into V.

Every knot holds one name from each of three parts, so the medium is three-part. A sign can be given to every block so
that every link flips it and every meeting flips it from x and keeps it from y; with H linked directly no such sign
exists, which is why H goes through a middle block.

**Seeds and what they imply.** Knots on the blocks H(0,0), D(0,0) and V(i₀,0). H is then forbidden at every i on j = 0,
D at every (k, k), V at every j for i = i₀. Where V at i₀ meets D, at (i₀, i₀), G1 starts an R stream; it lowers j until
j = 0 at i = 2i₀, where it meets H, and G2 starts a V stream at 2i₀; that meets D at (2i₀, 2i₀), and so on. **V streams
start at i₀, 2i₀, 4i₀, 8i₀, …: the steps between them double, so the set never repeats.**

### Exactly that, on the endless medium (proved, with a finite local check)

- **Lower bound.** Every inclusion used is local (it holds in any stage containing its knots), so the endless medium
  forbids at least the doubling pattern.
- **Upper bound.** Give every block of a closed-backwards set E (closed under "Y in E puts every X with X → Y in E" and
  "a meeting's output in E puts one of its inputs in E") the status one-colour, and every other block the status "not
  one-colour, odd name in place 1 or 2, alternating along its stream". Every link then holds, and every meeting has
  values for its six inner names exactly when its rule allows (`local_check.py`: all 32 link cases and all meeting cases
  whose inputs avoid odd place 0; the 12 failing cases all have an input with odd place 0, which the construction never
  uses). So there is an endless state in which exactly E is one-colour.
- **Duality.** The largest closed-backwards set avoiding the seeds is the complement of the least set holding the
  seeds and closed forwards (links pass "forbidden" on; a meeting passes it when both inputs are forbidden). So the
  endless medium forbids one-colour on exactly that forward closure, which for these seeds is the doubling pattern.
  The same construction applies to every window directly, so a window forbids exactly the closure inside it; the window
  runs test the theorem on windows. (Compactness adds only that the endless medium forbids what its windows forbid
  together.) The referee also tested the endless level directly, with certificates that provably extend: on a 12 × 12
  core, for the doubling seeds and 60 random seed sets, the blocks one-colour in no certificate are exactly the closure.
- **What the proof assumes** (the referee): a sign as below; odd places 1 and 2 that can differ across every link
  (here every stream is a path); a meeting's inner names in its own knots only, and a block's names in its own links
  only; seeds on stream or middle blocks. The sign is sufficient, not necessary: D advancing (1, 2) with H through a
  middle block has no sign, yet SAT equals the closure there.

**Computed checks (all frozen predictions about them held).**
- **The closure equals SAT.** On 300 random seed sets of 1 to 5 stream blocks, every block read (streams, middle
  blocks, meetings' inner blocks), at 8 × 8 and 10 × 10, and on a balanced variant: no mismatch.
- **The doubling pattern on windows.** Exact at W = 18 and 20 (i₀ = 1: V streams at 1, 2, 4, 8, 16), at W = 18 for
  i₀ = 2, 3, 5 (2, 4, 8, 16; 3, 6, 12; 5, 10), with and without 4 sites of margin before the seeds, and at W = 34 with
  margin (1, 2, 4, 8, 16, 32). Single seeds and pairs imply only their own streams, except D with V, whose meeting starts
  one R stream: the third stream. The referee reproduced every count, and found no closure–SAT mismatch on 1,860 more
  balanced seed sets (seeds on inner blocks too).
- **Controls.** With H linked directly (no sign exists), nothing of the pattern is missing but 66 V blocks and 25 R
  blocks are implied beyond it, including V streams at i = 6, 10, 12, 14 that start at j = 2 with no meeting below
  them: the colour clash fills the doubling's gaps, and SAT and the closure differ on 15 of 200 random seed sets (the referee). Moving
  the middle blocks from H to D and R (still balanced) gives the same pattern. Changing which counts D advances changes
  the ratio: D advancing (1, 2) gives V streams at 1, 3, 9, 27; D advancing (2, 1), from i₀ = 8, gives 8, 12, 18, 27 and
  then nothing (27 is odd), by closure and by SAT alike. Meetings happen only where two streams share an index, which is
  where the arithmetic comes from; whether a run stops is decided by the seeds as well (the advisor: one more seed on D
  makes the 3/2 run go on; not run here).

**The ratio comes from which counts each stream advances.** Every link raises t = 2i + j. Per unit of t, H's i rises by
0, D's by 1/3, V's and R's j by +1 and −1; so each time an R stream reaches H's level and a V stream reaches D's, the
step is multiplied by (1 + 1/3)/(1 − 1/3) = 2. This is the literature's signal machine (Durand-Lose), with "speeds" in
its sense, here with signals that never stop (the literature's freezing cellular automata; geometric sequences of this
kind are standard there, Fischer 1965): an intuition, the advisor's.

## The medium itself is a faithful stage (the referee's proof)

The bare medium is three-part and faithful on 3 × 3 and 5 × 5 windows: none of their 474,276 and 10,647,174 unwritten
crossing triples is implied. With indices taken modulo 4, 6 and 8 (the literature's torus) 240, 540 and 960 joining
triples of consecutive blocks are implied, 15 for each index: every stream becomes a cycle, on which X is one-colour
exactly when Y is, so these are no bound for the endless medium. The referee settled the endless medium: it is a
faithful stage. Its proof has two lemmas by hand (an extension lemma: certificates on a box extend to endless states,
checked on 30 samples; a combination lemma for triples whose sites are three or more apart, not machine-checked) and
one finite certificate (every translation class of crossing triples within four sites, about 2.7 million, made
one-colour in some certificate). The made sets do not depend on it in any case: on a split every set of crossing
triples is consistent, so the closure of medium and seeds is faithful with the same states.

## What this answers

- **A third stream: yes.** Two streams meeting start one that neither starts alone, in three chains joined by one
  meeting and in the medium repeated two ways.
- **Does the output ever stop repeating: yes, here.** Three seed knots imply V streams at steps that double, exactly,
  on the endless medium. A repeating chain cannot do this (the generators-and-layers study's L6); a medium repeated two
  ways can.
- **New patterns: only positions.** Everything implied is a copy of finitely many kinds (the four streams, the middle
  blocks, the meetings' inner blocks and the other halves of firing meetings); what is new at each step is where a
  stream starts. The medium and the seeds are supplied samples (possible under the structure); the link,
  the meeting and the exactness theorem are about the structure.
- **Recursion.** The pattern is itself again at twice the scale: the first return, then the same with every step
  doubled. Each R output starts the next V, so "a product fed back as its own start" holds literally, but every rung
  has the same kinds and the same meetings: repetition at a growing scale, not something new going up.

## Prior work

The program already recorded that seeded patterns of not-all-equal knots repeated two ways can carry counters, through
a supplied encoding of tile sets (`NEST-COUNT-20261112-001`, conclusion 4; Wang 1961). This study adds the made-set
reading over a faithful medium, an exact theorem (implying equals the forward closure of links and meetings), and a
small explicit instance. In ordered growth, disjoint continuing packets could meet only on the first step after their
release (`GENERATORS-20261120-001`); with no order, streams meet at any distance.

## Classification

| Result | Class |
| --- | --- |
| Link and meeting inclusions | the structure (proved, local) |
| A medium of links and meetings with a sign, private inner names and streams that can alternate odd places 1 and 2 forbids exactly the forward closure of its seeds | the structure (proved, with a finite local check; refereed) |
| The third stream and the doubling pattern | samples (supplied media and seeds), exact on the endless medium |
| The ratio 2 (3, or 3/2 and stopping) | the sample's directions |
| The bare medium is a faithful stage | the sample (the referee's computer-assisted proof; two lemmas by hand) |

## Predictions (frozen)

| # | Prediction | Outcome |
| --- | --- | --- |
| A1 | W = 18, i₀ = 1: exact; H 18, D 18, V 90, R 21 | Holds |
| A2 | W = 20, i₀ = 1: exact; H 20, D 20, V 100, R 23 | Holds |
| A3 | W = 18, i₀ = 2, 3, 5: exact; V 72, 54, 36; R 19, 17, 14 | Holds |
| A4 | Partial seeds as stated | Holds (D+V: D 18, V 18, R 2) |
| A5 | Unbalanced control: nothing missing; not exact | Holds (extras V 66, R 25) |
| A6 | M1 (3,3), both links | Holds |
| A7 | C1: failures non-empty, all with an N0 input | Holds (12) |
| A8 | C2: no mismatch | Holds (300 sets) |
| A9 | Indices modulo 4 and 6 faithful | Fails (240, 540 implied): decided before the freeze (seen at 4 in the pilot; the cycle reason holds for every even size) |
| T1 | W = 34 with margin: exact, 1 to 32 | Holds |
| T2 | C2 at 8 and 10, with the control | Holds |
| T3 | Direction controls | Holds (1, 3, 9, 27; 8, 12, 18, 27) |
| T4 | Margins, i₀ = 2, 3, 5 | Holds |

## Nonclaims

- The media are built by hand: samples, possible under the structure; how often such media occur under any weighting is
  not asked.
- The exactness theorem covers block triples; a firing meeting also implies the other half of its K(2,2,2), and links
  may imply joining triples.
- The faithfulness of the bare endless medium rests on the referee's proof, two lemmas of which are by hand.
- **Not run:** the frozen control with a meeting's inputs exchanged (listed in the instrument, left out of `runall.sh`).
- No claim about time, space or motion: "stream" and "meeting" name sets of implied knots and the knots that join them.
