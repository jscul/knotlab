# Advisor answer for `TWO-UP-20261130-001`

**Short answer.** The form as worded cannot fail: four unrelated bonds pass it on a bare chain of 19 knots. With the repaired form below, I expect no step two layers up on a bare chain at any length from patterns of the eight-knot kind. The cheapest refuting check is the pattern count at ten and eleven knots, predicted 15 and 28, with no shared pairs.

Nothing was run. Status tags: **[read]** means I opened the record; **[hand]** means by hand, unverified.

Two phrases for this answer only, not proposed vocabulary:
- A reading's **forced set** is its carrier plus the third place of every knot with two places in the carrier.
- A bond is **parity-closed** when the three readings' own forced relations contradict, as in `why_eight.md`.

## 1. The definition

**Counterexample to the form as worded [hand].** Bare chain of 19 knots, K_i = (2i, 2i+1, 2i+2).
- For c = 0..3 take r1 = [10c+1 10c+2 10c+3], r2 = [10c 10c+6], r3 = [10c+4 10c+7 10c+8].
- Each triple misses only 111: r1 forces 10c = 10c+4, r2 forces 10c = 10c+6, r3 forces 10c+6 ≠ 10c+4. I checked the seven other words by hand on copy 0.
- Label copy (i,k) as a(i,k), b(i+k,i), c(k,i), and make every layer-three reading a "both": P_i = a(i,0)∧a(i,1), and likewise Q_j, R_k.
- Each (P_i, Q_{i+k}, R_k) then misses exactly 111, because it contains copy (i,k).
- It passes every stated requirement: pairs free, no reading a function of one lower relation, the other-arrangement triples take 111, the top clause holds with seven words, and every bond's laws are needed.

"Every law needed" does not catch this.

**What a fair definition needs [hand, proposal].**
- **Each layer-three relation is a step.** Its four alternating bonds are present, with exactly one "both", and dropping either member of that "both" lets 111 occur in that relation. This kills the counterfeit.
- **Roles.** The "both" readings are then one whole pair: if P0 is the "both", then Q0, R0, Q1, R1 are "either", and so P1 is the "both". The top "both" goes on Q or R, giving six role choices.
- **No flattening.** With the top "both" on P, the top readings are a four-way "both" and two four-way "either"s. That is one wider step one layer up on three groups of four, to be reported and not counted. Also test that neither depth-two top reading equals a plain "both" or "either" of any agreements on the allowed states.
- **Top "both" needed.** Each triple of the other arrangement (i ≠ j+k) takes 111. Otherwise "either" would do.
- **Locality at every lower layer.** No top reading is a function of any one layer-three relation or any one bond of the stage, not only the defining ones (the lesson of the `CHAIN-STEP` referee, [read]). In particular, no stage pattern may contain both pairs of the top "both".
- **Laws.** Each law in the witness set is needed, and no single layer-three relation needs all of them.

Two smaller points:
- `find_patterns` does not ask that the other-arrangement triples be free, and it admits either excluded value [read, lines 19–25].
- The inner labels match across the four relations in two inequivalent ways. A search by shared pairs covers both.

**The box one layer up is not better [hand].** Its upper readings are "exactly one of the pair" (the referee's "modulo two", [read]). A box of boxes is then one product pattern on three groups of four with 64 clauses, so it cannot tell a new layer from a wider box.

## 2. Smallest chain

I expect none at any length, built on the parity reading with carriers of two or three.

- **The eight-knot kind cannot supply it [hand].** A step two up needs two patterns sharing one pair of readings with their other eight carriers disjoint. Two eight-knot patterns sharing any pair lie on the same eight knots with the same five three-place carriers. The same holds on any stage with at most two holders a distinction.
- **The record so far [read].** At eight and nine knots every pattern is of this kind: sixth carriers [2 14]; then [2 14], [2 14 17], [2 14 18], [4 16], [0 4 16], [1 4 16]. All excluded values are 1 (`converse_chain_replay.json`).
- **Room alone.** Twelve disjoint carriers need at least 12 knots, and 18 if all have three distinctions. The guesses 18 and 23 measure length, which is not the limiting quantity (see 4).

I have no construction of the strict form.

## 3. Checks and search

- **Cheapest refuting check.** Run the bare-chain replay at ten and eleven knots. Predicted patterns: (n − 7)(2n − 15), so 15 and 28 (45 at twelve). Predicted pairs of readings shared by two patterns with the rest disjoint: 0. Any excess pattern is the only place a step two up can come from.
- **Cost.** Time one length first.
  - The thread's `bonds` holds a readings × allowed-states matrix: about 0.7 GB at ten knots, 2.8 GB at eleven, 11 GB at twelve.
  - It runs `np.unique` over all states for each candidate; the referee counted about 2 million candidates at nine knots. Bitset ANDs or the referee's `converse.py` are the faster route.
  - `Stage` stops at 26 distinctions, which is twelve knots.
- **Exact search for the step.** Apply `find_patterns` to the patterns, with pairs as readings and patterns as bonds, then assign roles. No twelve-tuple is ever enumerated.
- **Transfer matrices.** Yes for the joint image of a fixed set of readings, at 30 knots and beyond. Sweep the chain carrying the current shared value, one value-or-broken flag per open carrier, and the set of words reached. A deleted law is the all-equal option allowed at that knot. They verify candidates; they do not do the search.
- **Cut lemma [hand].** Readings on two sides of a shared distinction that no carrier straddles have a product image (complement one side). So only interlocking carriers can be related, which prunes the bond search.
- **Check the counterfeit.** One copy on a chain of four, then the product by the lemma.

## 4. Why the tower might stop

**The count [hand].** In a parity-closed bond, each two readings share a forced distinction. The step two up puts every reading in four bonds with eight different partners. A distinction can be reached by a reading in three ways: in the carrier, or through either holder. A carrier of at most three is therefore reached by at most six other readings. Partners needed double each layer (2, 4, 8) and the cap is six.

Your four-spine-points version is this count for the eight-knot kind, where all 17 distinctions are already used.

**It is not a proof.**
- **Bonds can close through a knot.** [4 5 10], [7 11 12], [2 3 8] on a chain of six should be a bond [hand]. The first two force 6 = 7, so knot (6,7,8) forces 8 = 4, while the third forces 8 ≠ 4. The forced sets of the last two are disjoint. Check it against the 4,911.
- **"All chain patterns are the eight-knot kind" is computed at eight and nine only.**
- **The relative signs alone allow the arrangement [hand].** Take a–b sign i·y, a–c sign x·z, b–c sign 1 + (j+k)y + (y+z)z. So carriers of four, which can be reached eight ways, are not excluded.

## 5. The rungs

Definitions as in `LAYERS-20261126-001/README.md` 9–15 [read].

| Rung | What counts here |
| --- | --- |
| Repetition, not a further step | A second pattern elsewhere, the both-of-both form, a box of boxes, the counterfeit |
| The tower's further step | The strict form of section 1 on one stage, at one size, with every check |
| The tower's every step | A construction for all layers; the count says fixed carrier size cannot give it on the parity reading |
| Recursion | The upper relations are again an instance of the input kind, and growth, not the thread, feeds them back |

Against recursion so far: an upper relation misses one word of eight where a knot's law misses two [read], and no two upper relations of a bare chain share a reading [hand]. A non-empty `find_patterns(patterns)` would be the further step, not recursion.

## Hivemind

One consultation entry and one standing fact (the eight- and nine-knot patterns, with source) are added to `docs/ADVISOR_HIVEMIND.md`. Nothing else was touched.