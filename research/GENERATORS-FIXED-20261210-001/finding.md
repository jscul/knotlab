# With no order, one written knot can bring an endless stream of separate copies, but only through a repeating chain that already holds them; counted once, the whole reads as one knot of its three parts by majority, and nothing new stacks above it

**The questions (the owner's).** Is there a pattern that keeps producing new patterns, like a glider gun in Conway's
Life? Does anything stack layer on layer by itself, with nothing added by us? Both are asked here on the fixed
structure with no order: every faithful stage ([the order-free study](../ORDER-FREE-20261210-001/decision.md)).

**The reading.** In a fixed structure nothing happens. The one way a part can bring another about is that its knots
imply it: every state they allow shows that triple's six mixed words only, so every faithful stage holding them holds
that knot too. "Producing" is read as implying, over a medium: t produces u over a stage S when S + t implies u and S
does not ([proof.md](proof.md), L1). Step-by-step growth can never show this, because its check refuses any knot the
knots before it already imply (L2).

## Generators

### One written knot, endless copies, on a repeating chain (exact on the endless chain)

A repeating chain is a block of names repeated without end in both directions, with the same knots inside each block
and between each block and the next. "Distance" below means blocks apart. When every block state extends to the next
block and to the previous one, the endless chain is read exactly from finite stretches, and what one written knot
implies repeats after a few blocks (L5, with the referee's span argument: powers of the chain's transfer relation
repeat, so triples of every span fall into finitely many classes).

- **The stream: separate copies, each brought by the seed.** Blocks (w, x, y, z); knots (w_i, y_i, x_{i+1}),
  (w_i, x_{i+1}, y_{i+1}), (x_i, x_{i+1}, z_{i+1}), (y_i, w_{i+1}, z_{i+1}), (z_i, y_{i+1}, z_{i+1}). The chain is
  faithful. Writing the one knot (w_0, y_0, z_0) implies exactly one knot (y_k, w_{k+1}, x_{k+2}) for every k ≥ 0 and
  nothing else at any span; it loses no word anywhere; no two copies share a name; no copy implies the next; and every
  copy needs the seed: the chain with all the other copies and without the seed does not imply it (exact on the
  two-way endless chain, the referee). Copies of one fixed pattern, one per block, at every distance, each brought by
  the source. It is the fixed structure's counterpart of a gun's stream with one difference that matters: a gun builds
  its stream into an empty medium, while here the chain is supplied and already holds every link from the seed to each
  copy.
- **The fuse: copies each bringing the next.** Blocks (a, b, c); knots (b_i, b_{i+1}, c_{i+1}), (c_i, a_{i+1}, c_{i+1}),
  (a_i, a_{i+1}, b_{i+1}); faithful, with 3^(L+1) − 1 states on L blocks. If block i + 1 is one-colour v, block i is
  one-colour not-v (by hand), so writing block 0's triple implies every later block's triple and the three triples
  joining each block to the next, and nothing backwards. The closure on each pair of neighbouring blocks is K(2,2,2)
  (the 6-name whole, the literature's octahedron), each sharing a block triple with the next. Here the copies hold one
  another: on the endless chain only the three joining triples next to the seed need it, and the seed itself is implied
  by its products.
- **How often, under a named weighting** (templates drawn uniformly: blocks of 3 or 4 names, 0 to 2 knots inside, 1 to
  6 between; a scaffold). Frozen run, 20,000 draws: 14,689 distinct templates, 10,785 whose blocks extend both ways,
  3,799 faithful (all of them at every span, the referee), **9 carrying** a written knot's consequences to every
  distance (0.24%). All nine are fuses: one connected group of copies each bringing the next, three-part with the parts
  rotating along the chain, repeating from the first block or two, the seed implied by its products. No stream. Kept
  to templates whose every block name lies in a knot (the census drew such idle names; a post hoc recount after the
  advisor's close), it is 9 of 3,344 (0.27%). Read the same way, the pilot's draws give 7,362 faithful templates and 40 carriers, one of them the stream: one stream in
  11,161 faithful templates over both draws.

### What the chain holds and what the seed adds (the advisor's point, checked by the referee)

That each copy's one-colour states lie within the seed's is a fact of the chain itself, before the seed is written. The
seed is one written knot, one choice, and the chain carries it: under the count of states it removes 1.76% of the
stream's states (0.026 bits), and on the fuse a share that vanishes with the stretch (0.12% at 10 blocks). The far
facts belong to the medium. This is the generator study's parking reason ("only one bit crosses") in its fixed form:
what crosses is one choice.

### Nothing new along a chain (proved)

Along any repeating chain, what one knot implies at distance k is fixed by a finite, repeating set of reachable block
states, so from some distance on it is the same patterns with a fixed period (L6; the classical finite-state fact for
one-dimensional shifts of finite type, Lind and Marcus 1995; the program's Lemma S of `TWO-ENDS-20261117-001` is the
same argument). A chain carries copies, never anything new. Something new at every distance needs a medium that is not
a chain, such as blocks repeated two ways, where carried facts can meet.

### Under the structure's own count: no distance

The count here is the single-write count (each faithful stage holding no set whose every knot the rest imply, counted
once; scaffold A495, under challenge). On its typical stages (three-part, about 0.14 n² knots) any two names are at most three steps apart (two on 211
of the 250 draws at 21 and 27 names, three on the other 39). Nothing can be far. Separate consequences do occur: about
half of the allowed crossing additions imply two knots sharing no name, and among additions that imply anything, 4% to
10% imply groups that share no name (the referee).

- **What one more knot brings.** On a three-part draw every crossing triple can be written (0 of 15,407 at 21 names and
  0 of 54,979 at 27 lose a word), and it brings on average 6.6 knots at 21 names and 12.0 at 27 (median over draws 6.3
  and 11.4); pooled, 23% and 15% bring none (per draw 12–33% and 9–22%); the largest bring 112 and 193 (at most 42% and
  32% of the unwritten crossing triples). On the draws that are not three-part about a tenth of the unwritten triples
  can be written and they bring 2.8 and 3.6 on average; the one-name stages bring nothing.
- **About half of it is the smallest rule.** Completing Pasch halves (four knots of a half imply the other four; the
  literature's Pasch configuration and its trade) reaches 62% of the implied knots at 21 names and 53% at 27, pooled
  (43–94% and 31–81% per draw); the rest needs wider sets of knots.
- **The count stays back from that rule.** Per unwritten crossing triple the draws hold 1.02 and 1.15 halves it would
  complete, against 1.37 and 1.60 in random sets of crossing triples of the same size on the same split: about 0.7 of
  random on the median draw, below the random mean on 55 of 56 and 89 of 89 draws (by two standard deviations on 51
  and 88). Single-write stages hold no complete half (a complete half implies the other, giving a set whose every knot
  is implied by the others; none of the 145 three-part draws holds one); the count also holds fewer nearly complete
  ones than chance. Post hoc, against the fairer control the advisor asked for (random crossing sets of the same size
  that hold no complete half either), the draws still hold about 0.77 of their near-complete halves (1.03 against 1.30
  at 21 names, 1.05 against 1.38 at 27; below on 47 of 49 draws read, by two standard deviations on 44). So the stay-back
  is the count's, not only the single-write rule's.

## Recursion

### Counted once, the whole reads as one knot of its three parts by majority (about the reading and the density)

Read each part of a three-part draw by its majority (odd parts; ties set apart): the three readings take exactly the
six mixed words, never 000 or 111, on 127 of 145 draws (53 of 56 at 21 names, 74 of 89 at 27); on the rest one-colour
words occur in at most 0.2% of states. So by majority the whole is a knot one layer up (K1–K3 on the parts' readings).
- **By unanimity** (a part read only when all its names agree) the top is the six mixed words on every three-part stage
  with a knot, by definition: a part-uniform state is allowed exactly when the three values are not all equal. It says
  nothing about the count.
- **By parity** the three parts take all eight words on every draw: no knot.
- **Random crossing sets on one split** give the same as the draws: six majority words in 10 of 10 on 7+7+7 names at 58
  knots and 9+9+9 at 100; at half that count 3 of 10 and 8 of 10; at one and a half times 10 of 10. So the knot of
  parts comes with the three-part shape at this density, under the majority reading. The count chooses the shape (the
  family-shape study); the shape gives one layer.

### Which stages can be made into parts (corrected by the referee)

Make each name of a faithful stage H into a part of s ≥ 2 names and each knot into every triple across its three parts
(W(H), the literature's blow-up). **W(H) is faithful exactly when H is faithful and every name can be left free**:
some state of the other names satisfies every knot avoiding that name and gives the other two names of each of its
knots different values (the referee's proof; the advisor had proposed the criterion). A three-part H always qualifies
(free the name's part, set the other two parts to different values), so W(H) is then faithful for any part sizes.
- On 4, 5 and 6 names the two coincide: W(H) is faithful for exactly the three-part stages (6 of 11, 100 of 195, 3,505
  of 7,453; census, reproduced by the referee).
- **From 7 names they part.** The seven consecutive triples on a ring of seven names, (i, i+1, i+2), are faithful (28
  states) and not three-part, yet W of them is faithful (84 states); so is {(0,2,5), (0,3,4), (1,4,5), (3,5,6)} (36
  states; W: 228). In a seeded random sample, 71 of 1,144 faithful stages on 7 names are such (the referee; the two
  examples rechecked by the thread).
- So making names into parts can give a layer whose own pattern is not the count's shape: one name-level stage read
  through parts of a different stage. Doing it twice gives parts of parts with the same pattern (W_s of W_t is W_{st}):
  repetition, not something new. Such stages are supplied samples; the count's typical members are not of this kind.

### Towers are present, but supplied

The record's towers substitute a pattern with one slot per group (TAKE-UP's Theorem 3: P^h is faithful when P is), so
every P^h is itself a three-part stage, inside the count's shape. T7^h from height 3 holds K(2,2,2), so the step-by-step
check blocks it, yet it is faithful (ONE-HELD's `out/onedist_T7_h3.json`): with no order it is part of the structure.
So the order-free view lifts that obstruction. Both are rung two (a tower by a supplied substitution), and the count's
typical members carry no such block structure: they are sparse random parts of one split. (Not checked by the referee.)

### Fed back

On the fuse each copy implies the next (one-colour sets nested): a product that starts the next. That matches the
wording of lesson 12.3's third rung ("a pattern whose product is fed back as its own start"), and it still is not
recursion: every link Mono(t_{i+1}) ⊆ Mono(t_i) is in the chain before the seed is written, so the feeding back is the
medium's, and every copy is the same (repetition). On the stream the copies are not nested: each is implied by the seed directly. Implied knots
remove no state, so "made by made" is just "made": there are no native rounds of implying.

## Classification

| Result | Class |
| --- | --- |
| Producing read as implying; the gate never shows it (L1, L2) | the structure (proved) |
| Complete three-part stages are maximal closed wholes (L4) | the structure (proved; checked at eight sizes) |
| A chain carries only copies (L6) | the structure (proved, for every repeating chain) |
| The stream and the fuse exist | samples (supplied chains, exact on the endless chain); how often is a note under the template weighting |
| Under the count, nothing is far | the count's weighting (dense three-part members) |
| The whole is a knot of its parts | a reading (majority: yes on 127 of 145; unanimity: yes by definition; parity: no) and the shape's density (random sets on a split agree) |
| W(H) faithful iff H faithful with every name freeable | the structure (proved); "iff three-part" holds to 6 names and fails at 7 |
| Towers present with no order | samples (supplied substitutions); T7^h's presence is about the structure |

## Predictions (frozen)

| # | Prediction | Outcome |
| --- | --- | --- |
| A1 | No refused crossing addition on any three-part draw at 27 names | Holds: 0 of 54,979 |
| A2 | Median over draws of the mean implied between 4 and 15 | Holds on the reading of three-part draws and crossing additions: 6.3 (21), 11.4 (27); the frozen text is ambiguous, and over all unwritten triples of all draws it would fail (0.72, 2.25; the referee) |
| A3 | No added knot implies more than half the unwritten crossing triples | Holds: at most 42% (21), 32% (27) |
| A4 | Near-complete halves at most half those of random sets | Fails: about 0.7 of random |
| A5 | Pasch completion alone reaches at least 70% | Fails: 62% (21), 53% (27) |
| A6 | No faithful H on 6 names that is not three-part has a faithful W(H) | Holds: 0 of 3,948 (it fails at 7 names) |
| A7 | Six majority words rise with knot count; draws not above that curve | Holds: 3, 10, 10 of 10 (7+7+7) and 8, 10, 10 (9+9+9); draws 127 of 145 |
| T1 | Carrying templates 0.3% to 2% of faithful ones | Fails: 0.24% (9 of 3,799) |
| T2 | Another stream among 20,000 draws | Fails: none |
| T3 | Every carrier repeats with period one | Holds: 9 of 9 |
| T4 | At least 70% of carriers three-part; every connected one three-part | Holds: 9 of 9 |
| T5 | Every stream copy needs the seed; on connected carriers most implied triples are held by the others | Holds: on the stream exactly, on the endless chain; on the 14 fuses 7 to 13 of 8 to 16 held (five blocks) |
| T6 | At 27 names three-part draws imply more per added knot than the others | Holds: 12.0 against 3.6 |
| T7 | Pasch completion reaches 40% to 80%, pooled | Holds: 62%, 53% |
| T8 | Near-complete halves below the random mean on at least 90% of draws | Holds: 98%, 100% |
| T9 | At 6 names W(H) faithful exactly when H is three-part | Holds at 6 names (fails at 7) |
| T10 | At half the count a one-colour majority word on at least half the sets; at 1.5 times on none | Fails as written: 7 of 10 (7+7+7) but 2 of 10 (9+9+9); none at 1.5 times holds |

## Nonclaims

- **Media.** The chains are supplied samples; their uniform draw is a scaffold. The census read windows of three blocks
  forward; the referee read every span on all 3,799 faithful templates for faithfulness and on the carriers and a
  sample of 60 for implications.
- **Sizes.** The count's draws are single-write stages at 21 and 27 names (FAMILY-SHAPE's, scaffold A503).
- **Not run.** Blocks of five names (cut for time); the advisor's layer detector with P6² and T7² as controls; counting
  every faithful stage once with closed wholes allowed; minimal closed wholes on 8 and 9 names.
- No claim about time, space, matter or living things; "gun", "stream" and "fuse" name the literature's picture and the
  two exemplars only.

Computed and proved; refereed (confirmed with fixes, one draft claim refuted and replaced). [Instrument](instrument.md) ·
[Proofs](proof.md) · [Runs](runs/) · [Referee](referee-R1/report.md)
