# A tower among outside knots, and two towers that touch — what stands

`TOWER-AMONG-20261203-001`. An exploratory study, not frozen (`README.md`); hand arguments in `proof.md`, outputs in
`out/`. **Refereed** ([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block; the six
narrowings are folded in below (3 December 2026, `docs/CORRECTIONS.md`). The advisor was consulted before the full runs; its description of the tower's states and
its exact predictions one height up were checked against the runs (`docs/ADVISOR_HIVEMIND.md`, 3 December 2026).

**Answer.** (a) Beside outside knots sampled under W_one(b) and W_pair(b) (b = 0.3, 0.6; up to 16 kept) the next layer of the strict tower still grows
in most samples (91% at height 1, 96% at height 2 with the knots before the layer; 80% when they arrive during it), and a
single outside knot does one of three things, each decided exactly by the tower's states. Most are harmless: the next
layer grows under every order and cadence, every tower law stays needed, and the readings read (the top and the layer
below it) do not change. A few take a law's place: a knot that
forces the third member of a block lets one of the two tower laws on that block go, because a majority needs only two
members, so the stage holds a second strict core with the outside knot in it. A few cannot be held with the next layer:
a knot on two members that a pair of tower distinctions forces together reveals a relation the gate refuses, so the
layer can never be completed while that knot stands; proposed after the layer, the same knot is refused instead (first
come, first kept). And together, outside knots can do more than any one: three knots on a block hold its reading as a
new distinction, and a tenth knot on three such held readings puts a not-all-equal knot on the tower's readings, through
the gate, with the next layer still growable (the advisor's construction, `held_reading.py`): the surroundings can lay
a knot one layer up. (b) Two towers that share one group both complete under any order, and neither restricts the other's
states; exactly the shared group's readings cross between them when they read it by the same blocks, so their tops are
two knots sharing one distinction, one layer up. Read by different blocks, the shared group's two top readings can be independent (36 joint words for
the five random maps sampled) or not (26 for the map that reverses the letters of every shared C distinction, the
referee's). Sharing two groups laid by one map, one tower restricts the other in 4 of 9 role pairs.

Both kinds are reported: with outside knots present the whole stage always binds with spare knots (no outside knot is
needed while every tower law is there); "a strict core" below means a sub-collection with every knot needed at the top,
every crossing bound, and the gate passing.

## (a) The tower among outside knots

### Single outside knots, every one (exact censuses)

An outside knot with a distinction of its own cannot restrict the tower alone, so the single knots that can matter are
those on three tower distinctions and those on two tower distinctions and one new one ("pair knots"). Every one was read
beside P6^h and with the next layer grown (`census.py`, `census_summary.py`, `census_during.py`).

| Tower | Outside knots | Refused beside the tower | Kept, harmless | Kept, takes a law's place | Kept, cannot be held with the next layer |
| --- | --- | ---: | ---: | ---: | ---: |
| P6, h = 1 | 78 on three tower distinctions | 25 | 44 | 3 | 6 |
| P6, h = 2 | 2,889 on three tower distinctions | 840 | 1,995 | 18 | 36 |
| P6, h = 3 | the 216 + 108 predicted, 300 others drawn uniformly | 87 of the 300 others | 213 of the 300 others | 108 of 108 | 216 of 216 |
| P6, h = 1 | 36 pair knots | 3 | 33 | 0 | 0 |
| P6, h = 2 | 351 pair knots | 36 | 315 | 0 | 0 |
| S6, h = 1 (each of its six copies) | 78 on three tower distinctions | 23 | 44 (46 under (2, 5, 8)) | 9 | 2 (0 under (2, 5, 8)) |
| S6, h = 2 | 2,889 on three tower distinctions | 572 | 2,255 | 54 | 8 |

- **Harmless:** the grown stage passes the gate and no tower law is implied by the rest, so every order of the
  remaining births in which each shares a distinction with the stage, and every cadence, passes (ONE-HELD's Lemma 1
  with the start fixed); every tower law is still needed at
  the top; the top keeps its six words and the readings one layer below keep their 126 (the two layers read; at heights 3 and 4
the lower layers were not read, and at h = 3 "harmless" means only that P6^4 with the knot passes the gate and every
tower law is needed at height 3). A knot on three tower
  distinctions always removes two words of a triple that took all eight, so "it restricts the tower's states" holds of
  every kept one and says nothing; the readings, which never changed, are the informative row.
- **The rule (proved, every height; `proof.md`).** In the TWO-STACK referee's form the laws are NAE(A[p], B[p], C[q]),
  q in the cube of p, and any two cubes share a word. A pair A[p] = B[p] = v forces every C of its cube to the other
  value. **Lemma T:** a knot (C[q], C[q'], z) beside both laws of a common cube forces z = v when A[p] = B[p] = v, a
  three-place relation of another shape; the three knots are refused together in every order. Every two C distinctions
  share 2^e cubes (e the number of equal letters), so every pair knot on two C distinctions is refused beside the whole
  tower, and a knot (A[p], C[q], C[q']) survives only when p is the only common cube (q, q' opposite in cube(p): 6^h
  knots); one height up the copy sharing its C block adds a second common cube, and the layer cannot be held. The
  refused knots are three kinds, 25 and 840 by formula, matching the censuses.
- **Taking a law's place (proved; `proof.md`).** A knot (A[p], B[p], C[r]) whose r completes a bottom block two of whose
  members lie in cube(p) forces all three members of that block when A[p] = B[p]; a majority needs two, so either of the
  two laws on that block can go, and dropping one leaves the tower with the cover beneath that upper law changed to the
  second six-law class. 3^h · 2^(h−1) knots (3, 18, 108); for every one at h ≤ 3 the stage less one of the two laws is
  strict with the outside knot in it and passes the gate (computed).
- **One height up, predicted before it was run.** The advisor predicted the h = 3 outcome of every knot on three tower
  distinctions (23,067 refused, 216 that cannot be held with P6^4, 108 that take a law's place, 61,713 harmless of 85,104);
  all 324 special knots and 300 others drawn uniformly (seed 20261203) came out as predicted. That no other single knot
  is special at h = 3 rests on that sample; it is proved at no height above 2.
- **During the layer** (`census_during_h1.jsonl`): every pair knot of P6^2's 27 distinctions proposed when both its
  tower distinctions are first held. The 36 C pairs follow Lemma T exactly: refused when some common cube already has both
  laws born (11), otherwise kept, and then the later law of each of the 2^e common cubes is refused for ever (16 with one
  law left unborn, 9 with two); the other 315 are kept and harmless.
- **S6, the other strict tower:** the same three behaviours, but the rules are P6's only for the knots that cannot be
  held with the next layer. Its cubes {0,1}, {0,1}, {0,2} all meet, yet C1 and C2 share none: a pair knot (C1, C2, o) is
  kept beside whole S6, and six of its nine knots that take a law's place are (A[p] or B[p], C1, C2), a kind P6 lacks.
  Whether a knot can be held with the next layer depends on the copy the tower sits under: its two such knots are
  harmless under the law (2, 5, 8) (height 1, all six copies; height 2 read under the copy (0, 3, 6) only).

### Two outside knots together (exact, h = 1)

`census2.py`: every two knots on tower distinctions (3,003), every two pair knots sharing their new distinction (630),
every knot on tower distinctions with every pair knot (2,808).

| Two outside knots | Refused together though each is kept and harmless alone (each merely kept: 424, 189, 60) | Take a law's place together, neither alone | Cannot be held with the next layer together, neither alone |
| --- | ---: | ---: | ---: |
| both on tower distinctions | 340 | 408 | 6 |
| two pair knots sharing their new distinction | 189 | 0 | 0 |
| one of each | 48 | 0 | 0 |

Combinations matter: two knots on tower distinctions, each kept and harmless alone, take a law's place together in 408 of
the 606 such pairs kept together. The 6 joint losses imply a knot of the law's shape on a later copy (no bond of another
shape): under TAKE-UP's laying rule they would be laid and the layer would complete.

### Ten outside knots that put a knot on the tower's readings (`held_reading.py`, `out/held_reading.json`)

The three knots (x, y, o), (x, z, o), (y, z, o) on a block {x, y, z} and a new distinction o force o to be the opposite of
the block's majority: the block's reading held as a distinction. Beside P6 they pass the gate on an A block and on a B
block and are refused on a C block (Lemma T). Laid on A blocks 0 and 1 and B block 2 of P6^2, with a tenth knot on the
three new distinctions (the advisor's construction), every one of the ten births passes the gate in turn (each a
one-distinction birth), the readings (A0, A1, B2) take exactly the six not-all-equal words (all eight for the tower
alone), the nine readings one layer below the top keep 90 of their 126 words, the top and all 36 tower laws are
unchanged, and P6^3 with the ten knots passes the gate. So outside knots can lay a knot on three of the tower's
readings that no crossing of the tower binds: a knot one layer up made by the surroundings, through the registered gate.
It is a built sample (A347: possible under the law, as every prefix is a legal birth); its rate under W_one(b) and
W_pair(b) was not measured, and no sampled stage did it.

### Sampled outside knots (W_one(b), W_pair(b); k = 1, 2, 4, 8, 16)

Outside knots sampled around P6^h under A342's weighting W_one(b) (a held distinction uniformly, the other two places
each old with chance b, uniformly among held distinctions, or new) or the registered W_pair(b) (a held pair uniformly,
the third old with chance b or new), each kept only through the gate; then the next layer grown (`batch_a.py`,
`summarize_a.py`; per-cell tables from `out/`, seeds 20261203000 onward, the same in every cell).

| Height | When the outside knots come | Their gate | Samples | Layer grown | Takes a law's place (strict core through the gate, the referee's recount) | Readings changed |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 → 2 | before the layer | each birth | 4,000 | 3,651 | 369 | 0 |
| 1 → 2 | before the layer | one batch | 2,000 (65 with no outside knot kept) | 1,888 (1,823 of the 1,935 with all k) | 159 | 0 |
| 1 → 2 | during the layer | each birth | 2,000 | 1,600 | 65 | 0 |
| 2 → 3 | before the layer | each birth | 1,000 | 959 | 28 | 0 |
| 2 → 3 | during the layer | each birth | 400 | 324 | 4 | 0 |
| 3 → 4 | before the layer | each birth (by Lemma 1) | 60 | 58 | 0 | 0 |

- **Height 3** (W_one(0.6), W_pair(0.6); k = 1, 4, 16; 10 samples a cell): the two lost layers each hold one of the
  216 knots that cannot be held with P6^4; where the grown stage passes, no tower law is implied by the rest, so every order
  passes and the births were not followed one by one.
- **The cadence of the tower's own births does not matter.** In every sample the layer was grown with the gate read
  after every birth exactly when it was grown with one reading a copy and with one reading for the whole layer, and
  exactly when the whole grown stage passes the gate (the whole-layer reading is that gate by definition; 43 failures
  before arrival and the 58 height-3 passes were inferred from it, not followed birth by birth). No tower law outside the
  starting copy was implied by the rest of a passing grown stage; inside it the referee found three such laws in two
  passing samples (height 1, W_pair(0.6), k = 16, seed 20261203065: the others imply (0, 9, 19) and (1, 10, 19)), which
  does not touch completion with the start fixed. The 2,400 during-arrival samples followed one cadence only. A342's
  cadence scaffold is idle here.
- **First come, first kept.** In every sample whose layer could not be grown (349 at h = 1, 41 at h = 2) the tower
  grown first refuses one or two of the same outside knots (one in 318 and 40, two in 31 and 1; `control.py`). This
  control cannot fail (a gate that reads sets and only refuses must refuse one of them); the two-sided evidence is the
  during census above, where the same kind of knot is kept or refused by the moment it arrives. Of the 349 lost layers at h = 1, 336 hold a bond of another shape (never healed) and 13 only an
  implied knot of the law's shape, which the laying rule (A340) lays, completing the layer; at h = 2 all 41 are bonds of
  another shape.
- **The order of arrival is a scaffold, and it matters.** With outside knots arriving during the layer more layers are
  lost (W_pair(0.6), k = 16: 37 of 100 against 140 of 200 before at height 1, and 8 of 20 against 42 of 50 at height 2), because the gate then keeps pair knots on two C
  distinctions of unfinished copies, which it refuses beside the finished tower.
- **Rates fall with height.** Per kept knot on three tower distinctions, 6 of 53 cannot be held with the next layer at
  h = 1, 36 of 2,049 at h = 2, 216 of 62,037 at h = 3: under the weighting uniform on kept knots on three tower
  distinctions the share is about (3/10)(2/9)^h (the referee).
- **Where losses and law places come from**: with outside knots before the layer, every lost layer holds a knot that
  cannot be held with it (329 of 349 at h = 1, 41 of 41 at h = 2) or a joint pair or triple (the other 20: 13 pairs of
  knots on tower distinctions, 7 triples with two pair knots sharing their new distinction); "no tower law implied by
  the rest" was read in the samples for the laws outside the starting copy only; and every sample with a tower law spare has a
  strict core using outside knots (370 of 370 at h = 1).

## (b) Two towers that touch

Two copies of P6^h (also S6^h, and one of each) sharing all distinctions of one group, every pair of roles, the shared
group laid by the identity, a random automorphism of the place tree (both read it by the same blocks) or a random
permutation (different blocks); and two groups shared (`run_b.py`, `batch_b.py`; `b_grid.jsonl`, `b_patterns.jsonl`).

| Shared | Heights | Configurations | Both complete (gate passes, nothing implied) | One restricts the other | Every law needed at its own top, none at the other's | Only the shared group's readings cross (W_AB = F) |
| --- | --- | ---: | --- | ---: | --- | --- |
| one group, same blocks | 1, 2, 3 | 108 (P6) + 54 (S6, mixed) | all | 0 | all | all, at the top and one layer below |
| one group, different blocks | 2, 3 | 45 | all | 0 | all | top: all 45 (36 joint words); one layer below: 28 |
| two groups | 1, 2 | 18 (P6) + 54 (S6, mixed) | all | 32 (4 of 9 role pairs throughout) | all | all |

- **Neither restricts the other** with one shared group, any roles, any height (`proof.md`: a tower's two unshared
  groups set to 0 and 1 satisfy all its laws whatever the shared group holds). So every law stays needed at its own top,
  nothing is implied, and the two complete under every order and cadence.
- **What crosses.** Read by the same blocks, W_AB = F by constant lifts (proved): at the top the joint words are
  NAE(x, y, z) and NAE(z, u, w) sharing z (18), one layer below 2,322, 1,998 or 2,052 by roles, the advisor's hand counts.
  Read by different blocks: for the five random maps sampled the top took all 36 joint words and one layer below more
  than the readings crossed in 17 of 45, all with the shared group as C in a tower (where a C block's minority member
  sits); but reversing the letters of every shared C distinction at height 2 leaves all four pairs of shared top
  readings yet only 26 joint top words (9,090 against 10,530 one layer below; the referee): more than one reading can
  cross at the top when the blocks differ.
- **Two shared groups:** a tower's states take every word on (A, C) and (B, C) but not on (A, B), so, with both groups
  laid by one map keeping A and B positions in step, one restricts the other exactly when its (A, B) is laid on the
  other's (B, C) or (C, A); exchanging two B positions alone can make (A, B) on (A, B) restrict both ways (the referee).
- **What the pair makes one layer up:** two knots sharing a distinction, in the program's words a common hub through z,
  not a knot (forgetting x leaves NAE(z, u, w) constrained, so K2 fails). P6^(h+1) is six copies of P6^h touching as P6's
  laws touch, but of its 15 pairs of copies 3 share two groups, 3 share one (C on C, the only one of the nine role pairs
  that occurs) and 9 share none; the other configurations are unfinished layers in other roles. Nothing here makes two
  distinctions one, so B221's "affect one another" is not tested; "nothing crosses" is about allowed words, no weighting.
- **The two-group rule** assumes both groups laid by one map; with the identity on one and two slots exchanged on the
  other a state of one tower is refused by the other (the advisor, by hand, not run).

## About the model or about a scaffold

| Result | Scaffold it depends on | Tested under another choice | About |
| --- | --- | --- | --- |
| The three behaviours and their rule | the tower P6, its copy | S6 under each of its six copies: same behaviours; the rule for lost layers carries over (none under (2, 5, 8)); of S6's nine law places six make one law spare and three make two | the model, for these two patterns |
| The layer grown or not, whatever the tower's cadence | gate after every birth | once a copy, once a layer | the model: decided by the grown stage |
| How many layers are lost | outside knots before the layer | during the layer: more lost | the order of arrival (first come, first kept) |
| Rates of loss and of law places | W_one(b), W_pair(b), b, k; one at a time | both weightings, two b, five k, one batch | the weighting: rates only |
| Lost layers | the refusing gate | the laying rule: 13 of 349 completed at h = 1, 0 of 41 at h = 2 | the gate's refusal of a relation of another shape (unsigned knots only) |
| "Takes a law's place" | dropping tower laws first, top only | outside knots first returns the tower (both cores exist) | a reading |
| One reading crosses at the top | the shared group read by the same blocks | different blocks: none at the top, more one layer below | the identification |
| Neither restricts the other | one group shared | two groups: 4 of 9 role pairs restrict | the model, for one group (proved) |

## Prior work in the program

- `TIED-COPIES-20261203-001` (Proposition 7, Lemma 6): copies under first-cover laws are never restricted by the rest;
  (b)'s one-group result is that autarky for two towers in any roles; the two-group restriction rule is new.
- `ONE-HELD-20261202-001` (Lemma 1, Theorem 1): its outside knots were built to carry pairs and needed for nothing;
  here they are sampled and can take a law's place. The TWO-STACK referee's form of P6^h, and the second six-law class.
- `TAKE-UP-20261202-001` (the laying rule, A340), `HELD-TIE-20261203-001` and `THIN-TIE-20261203-001` (written joining and
  thinning). `GENERATORS-20261120-001` (B221, "one bit crosses" between patterns sharing a distinction): two towers sharing
  a group pass exactly the shared group's readings, one at the top.

## Intuitions (links, not evidence)

- **A majority needs two of three.** A knot that takes a law's place is the third module of a majority vote (the
  literature's triple modular redundancy, von Neumann 1956): once all three members of a block are forced, any one forcing
  can fail. The cheapest test is the one run: exactly the knots that complete a block two of whose members the pair
  already forces.
- **First come, first kept.** The refused sets for a bond of another shape are closed upward (a larger stage keeps the
  missing words), so the gate keeps an order-dependent maximal set, as a greedy choice does in an independence system:
  which of two incompatible knots survives is decided by arrival alone.
- **Only the separator's readings cross.** W_AB = F is the word-set form of conditional independence given a separator
  (the literature's Markov property): the shared group's readings are a sufficient summary of it exactly when both towers
  read it by the same blocks.
- **The surroundings compute a reading.** NAE(x,y,o), NAE(x,z,o), NAE(y,z,o) hold exactly when o is the opposite of
  maj(x, y, z), the literature's majority gadget from not-all-equal clauses; a knot on three such outputs is a knot on
  readings. That is how surroundings can lay a knot one layer up.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the strict tower among outside knots; two touching towers | **Status:** Successful (referee pending) | Exact rule for every single knot (refused, harmless, takes a law's place, cannot be held with the next layer), checked one height up; rates under two weightings; outside knots can lay a knot on the readings; two towers sharing a group pass exactly the shared readings |
| Local direction — a tower beside surroundings | Continue | The surroundings can compute and bind readings through the gate (the ten-knot stage): the next layer can come from outside the tower |
| Broader exploration — growth laws for towers (G18) | Known alternatives | The laying rule heals only implied knots of the law's shape (13 of 349, 0 of 41); signed laying and growth with no "before" untested |
| Long-term goal — G18 Comparing growth laws (the recursion rung, A339, A347) | Capability gained | A347's open clause tested for the strict tower; a knot one layer up laid by outside knots, every birth through the gate, as a built sample |

The ten-knot stage is a built sample: its rate under the weightings was not measured and no sampled stage formed it. The
rates of loss are about the order of arrival and the weighting; the rules are about P6 and S6 only (a cover in which no
two laws share two slots gives Lemma T nothing to act on, and none was read).

**Next step:** Research directions — selected: #1

The directions are the advisor's (Fable 5.2 at extra-high effort, at the close; `docs/ADVISOR_HIVEMIND.md`), with my
checks after the table.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A reading held as a distinction: surroundings that compute and bind the tower's readings | 3/3 — a next layer made from outside | 3/3 — first step run | Three knots on an A, a B and a C block (done: kept, kept, refused), the ten-knot stage (done: binds); then a whole crossing (A, B, C) held, sampled rates under W_one/W_pair → stop when the C block's obstacle is settled and a rate is measured | Selected · started |
| 2 | Laying extended to signed knots, as a rival law | 2/3 — a law that keeps towers among surroundings | 3/3 — rows exist | `why_refused` on the 865 knots refused beside the tower; the 390 lost samples with bonds of another shape laid → stop after those rows and direction 1's stages under it | Alternative · awaiting go-ahead |
| 3 | No "before": tower and outside births from one knot | 2/3 — removes the order scaffold | 3/3 — code exists | Predict the loss rate from Lemma T, run heights 1 and 2 under two birth orders → stop when prediction matches or an unlisted loss appears | Alternative · awaiting go-ahead |
| 4 | Towers beneath a stage not of three groups (three towers pairwise sharing groups; a weave's least part) | 2/3 | 2/3 | Three towers each sharing a group with the other two, mixed roles → stop at the first bond among three covers, or the weave part passes | Alternative · deferred |
| 5 | Leftovers (lower layers at heights 3 and 4, S6 height 2 under (2,5,8), row 3866's core, a control that can fail) | 1/3 | 3/3 | Read them → stop when read | Alternative · deferred |

- **#1** moves G18 and the recursion rung: if surroundings can hold a whole crossing's readings, the layer above is
  made of knots the gate reads, not of blocks an observer chose. Checked: the first step ran here and came out as the
  advisor predicted (A and B blocks kept, C block refused by Lemma T; the ten knots bind (A0, A1, B2) to the six
  not-all-equal words, every prefix through the gate). Main uncertainty: a C block cannot hold its reading this way
  beside the tower, so a whole crossing may need another construction or the laying of signed knots (#2). Bound: small
  exact stages first, then about 1,000 samples.
- **#2**: the advisor predicts all 390 lost samples complete under signed laying (unchecked); a laid knot is never needed
  (TAKE-UP), so it is a law for keeping towers, not for strictness.
- **#3**: checked the advisor's figure: in the during census 25 of 36 C pairs are kept and then stop a law (16 and 9).
- **#4**: the advisor's argument that towers beneath any stage read exactly its states (constant lift) is unchecked.
- Not recommended by the advisor, and I agree on the record: the laying rule alone (13 of 349, 0 of 41); iterating
  "takes a law's place" (those knots are of the tower's own shape and the law never removes a knot); the C-block
  minority slot as a second channel between towers (none at the top under different blocks; the knot that would force it
  is refused).

**Corrections:** none (no published claim was changed; the draft's "readings never change" was narrowed before it was
published).
**Goals:** G18 checkpoint row added (Capability gained); G17 named for two towers that touch (B221 not yet tested:
nothing here makes two distinctions one).
**Assumptions:** A354 entered (this study's start, weightings, order of arrival and readings; scaffold); A347's history
records its open clause tested for the strict tower.
**Scaffolds:** the tower's copy (tested: S6 under all six copies), outside knots before the layer (tested: during it; the
rates are about this), W_one(b)/W_pair(b) with b and k (tested: both, two b, five k, one batch; rates only), the tower's
written next layer and cadence (tested: three cadences, no difference), the refusing gate (tested: the laying rule),
"takes a law's place" by thinning tower laws first (a reading), the identification of a shared group (tested: three);
none is expected to stay in the model; the order of arrival is the one the results depend on.
