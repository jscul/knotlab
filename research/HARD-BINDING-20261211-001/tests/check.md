# Structural controls for the width comparison

The checks use the [registered promise](../instrument.md) of a binding on the names occurring once at every finite stage. Reading width counts those names. Refutation width counts literals in a resolution clause after fixing a visible word. The tests keep these quantities separate.

## Symmetric primitives and selective menus

| Arity | Tables invariant under permutation and letter exchange | Tables passing K1–K3 | Tables with a five-place parity slice |
| ---: | ---: | ---: | --- |
| 3 | 4 | 1 | 0 |
| 4 | 8 | 4 | 0 |
| 5 | 8 | 2 | 0 |
| 6 | 16 | 7 | Both pure parities |
| 7 | 16 | 4 | 0 |
| 8 | 32 | 12 | Both pure parities and the rule excluding weights 2, 4 and 6 |

The census tests all 84 tables permitted by the two symmetries, including full and empty relations. Five-place slices try every possible number of ones among the pinned names. Permutation invariance makes that sufficient for every pinned set and every pin word. All pure parity histories offer every available pair. Joining two parity equations and forgetting their two shared names leaves the parity prescribed on the surviving names, since either parity of two names is realizable. The only non-pure symmetric law with a five-place parity slice in this range is the eight-name rule. Pins of weight one give even parity on its five remaining places. Pins of weight two give odd parity.

The short growth census checks all 134 reached primitive-and-record cases through four written knots and all 801 maker-pair classes at those stages. The machine-readable data give the first selective example within that range for each primitive that has one. The four-name parities have no width gain. The six-name rule excluding weights 2 and 4 already becomes selective within four knots, but has zero five-place parity slices.

**Arity seven can be selective.** Exclude weights 0, 2, 5 and 7. After `(0,1)` is spent, all 45 pairs of the ten survivors are offered. Use one name from each old maker, for example `(2,7)`. There are then ten offers, all within the fresh five, and 68 refusals. Use two names of the same maker instead, for example `(2,3)` at the previous stage. The three surviving groups have sizes 3, 5 and 5, and the missing words make each group constant. All 78 pairs are refused. This rule supports a selective stage despite having no five-place parity slice. A doubled chain stops after its third copy. Writing a fourth would free the proposed available list.

**The eight-name release.** Starting from the seed, use `(0,1)` and then cross the initial two makers with `(2,8)`, `(3,9)`, `(4,10)` and `(5,11)`. Before the last crossing, all 276 pairs on 24 names are offered. After it, 278 of the 378 pairs on 28 names are offered. `(6,14)` remains available and is refused. The two released pairs `(6,7)` and `(12,13)` each remain offered. The comparison is over the actual physical rows, including unsuccessful trials.

The independent projector uses, at each physical maker, the count of ones among its private names. Every full private word with those counts has the same extension status because each private name occurs once and its physical clause set is permutation-invariant. The method enumerates the hidden assignments' literal incidences, intersects the resulting restrictions on private counts and takes their union. Loss on erasure is tested by adjacent absent count patterns. Concrete small cross-checks enumerate all 21,504 named words over two first writes and the two arity-seven successors. Canonical `knotlab check` verifies the seven- and eight-name seeds, the five-place parity slice and an actual two-copy pure-parity reading.

## Chronological blocks and the twelve-name control

Use an auxiliary graph of physical copies. Each shared name gives one link, so two names shared by the same two copies count twice. In each final block, every copy after the oldest has exactly two earlier shared names within that block. The two incoming links at any write belong to the same block because the preceding physical record is connected, giving a path between their earlier owners. An original chronological prefix meets a final block in a connected set whenever it meets it at all. An outside path between two different copies of one block would belong to that block. This forces at least one earlier within-block link at each nonfirst copy, so both of its incoming links belong there.

A block of maximum degree four then has at most four shared names across any chronological prefix cut. A prefix of $k$ copies has exactly $2(k-1)$ links accounted for inside it. With one articulation copy held out until the end, at most four additional shared names in that block enter the cut, giving a bound of eight on the held list. The finite census among primitives lacking a five-place slice reached maxima of four for block degree, four for chronological cut size and six for the cut with an articulation held out.

A conservative resolution accounting also includes the clauses at the articulation itself. For a child block, keep the attaching copy's names measured without imposing that copy's clause. Eliminating inside the block in chronological order can combine at most eight carried names with at most four names at the next copy. At an articulation, the clauses from child blocks and the actual local clauses range over names incident to this one physical copy. There are at most $r$ of them even when many different blocks meet there. Eliminate child incidences there before forming the next block description. This yields a bound of $\max(r,12)$ by direct resolution elimination once the degree-four block condition is established. The same variable sets can carry exact integer counts by summing assignments and multiplying contributions from disjoint eliminated name sets. One missing word suffices to deduce the structural restriction on the entire legal history, so the restriction also applies when fixing a possible word. The count-profile comparisons here track existence of completions. The general counting argument is separate.

**A width bound independent of arity fails.** Use the twelve-name primitive excluding weights 5 and 7. In successive writes, spend five disjoint pairs from the seed, one per child. For the prefix with $j$ children, pin each child's ten private names at weight five. The child's two shared names must differ. Pin the seed's surviving names at weight $5-j$. Every completion would give the seed weight five. The all-zero control is possible. In the final stage, the seed has ten hidden names distributed over five repeated-pair blocks, whose individual degrees are just two. Every surviving seed axiom has width ten after the visible pins. The leaf clauses alone are satisfiable. Every resolution refutation uses at least one seed axiom of width ten, and the recorded elimination attains width ten.

## Doubled chains and matching connectors

In the eight-name controls each chain write uses two private names of the previous copy. After building the chain, write one connector for each matched pair of old copies, taking one unused name from each. Each copy has at most five hidden names. Fix its other names to a mixed word, which removes the two allowed constant cases and leaves a parity constraint on its hidden names. Choose the pinned parity odd at just one copy and even at all others. In all tested prefixes, literal SAT rejects that word and admits the all-zero word. The current one-name visible erasures of the missing word and each individual physical omission restore satisfiability. More generally, assigning all but one available name in a connected two-use history extends by recursively peeling a copy with an unassigned name. That supplies K2 for the entire projected list. A one-bit change to the designated seed pin changes the sum of the required parities and gives the recorded possible word.

| Control | Written copies | Visible width | Pinned input-clause width | Width evidence |
| --- | ---: | ---: | ---: | --- |
| Doubled chain | 12 | 52 | 4 | A literal resolution refutation of width 4 |
| Eight-copy region with four opposite-half matches | 12 | 52 | 5 | Balanced cut 5. A direct elimination reaches an upper bound of 10. |
| Ten-copy region with five opposite-half matches | 15 | 64 | 5 | Balanced cut 6, above the input-clause width |
| One further legal write using two names of the newest connector | 16 | 68 | 5 | The same designated ten-copy region still has least literal cut 6 |
| Twelve-name seed with five repeated-pair children | 6 | 52 | 10 | Necessary seed axiom of width 10, attained in elimination |

For a given balanced selection of chain copies, each doubled-chain join across the selection counts two. Each matching pair across it needs at least one shared name across the cut of any placement of the connector copy. The code enumerates all perfect matchings at sizes four, six and eight. Their best balanced cut sizes are four, four and five respectively. It then checks the corresponding literal links for all 182 balanced selections and all 16 connector placements in the chosen eight-copy control. For the ten-copy control every one of 672 balanced selections is checked against 32 connector placements, and against 64 placements after the further write. The two exact minima are six. The [balanced-support argument](../width/proof.md) explains the implication from these cuts to refutation width. The computations supply no growth rate or result about how often such a family occurs under a random order.

The matching also grows legally with pure even parity of arity five, without common-letter-exchange invariance. Its available width is sixteen after the twelve copies, and one changed seed pin realizes the wrong-sign control. Across all the width controls there are 58 checked prefixes, 391 literal single-copy omissions and 1,646 single visible-name erasures of a designated missing word. The larger width checks use literal SAT and omit a full truth table. See the [exact data](results.json) for physical names, pinned signs, refutation steps, release menus and the cut census.

## Reproduce

Under a 384 MiB address-space cap, the pilot took 0.20 seconds and used 42,936 KiB at peak. The full check took 1.44 seconds and used 60,468 KiB at peak.

```sh
prlimit --as=402653184 .venv/bin/python -B research/HARD-BINDING-20261211-001/tests/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/HARD-BINDING-20261211-001/tests/check.py \
  --canonical --output research/HARD-BINDING-20261211-001/tests/results.json
```
