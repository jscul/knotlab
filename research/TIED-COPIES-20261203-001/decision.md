# Copies tied at each height — what stands

`TIED-COPIES-20261203-001`. An exploratory study, not frozen (`README.md`); proofs in `proof.md`, outputs in `out/`.
**Refereed** ([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block to the central result; the
seven narrowings are folded in below (3 December 2026, `docs/CORRECTIONS.md`). The advisor was consulted before the
write-up and at the close (`docs/ADVISOR_HIVEMIND.md`).

**Answer: a tie can be laid and the stage stays strict; with knots that reach across the first cover's pairs there are
strict stages where no group does its binding alone; but under the study's one-way analogy of the paper's notion
(A348) every strict stage read still keeps a part standing apart, and the copying law gave no strict stage one height
up.**

- **A tie that keeps the stage strict exists, and it does to copies what the paper's change does.** In the plain tower
  every copy under a first-cover law is closed off: the rest of the stage never restricts it (Proposition 7, proved,
  every height, P6 and S6). Two copies that share two blocks, resampled together as one least set binding both
  crossings (weighting W_shrink), give a strict stage in 200 of 200 samples, 64 of them also through the registered
  gate; a copy's crossing then needs the other copy's knots, and in the five samples read both tied copies are
  restricted by the rest in 3 and at least one in all 5. A single knot moved off its copy never works: 0 of 24,192
  exchanges at height 2 stay strict (computed); a knot only added never does (immediate).
- **What can be tied is fixed by the first cover** (Lemma 6 and Corollary 4, proved, every height). If every knot
  descends from one first-cover law (true of copying, of the written substitution and of every tie laid on copies'
  blocks), some part is never restricted by the rest at any height: the three pairs of copies in P6 and S6, each copy in
  F5, the copy under (1,4,7) in C7 (a sufficient test; more such parts exist). The reason is an autarky (the
  literature's word): the rest's own distinctions can be set so that each of its knots holds a 0 and a 1 whatever the
  part does. In P6 and S6 more holds: as long as every knot keeps its group-0 and group-1 members within one pair's
  slots, the enlarged pairs (all such knots) stand apart both ways. The referee built a strict, gate-passing 39-knot
  stage that restricts all three original pairs and leaves no copy whole, by moving knots to another group-2 slot; its
  enlarged pairs still stand apart, and its work groups are three. Only a knot joining two pairs (group-0 member from
  one, group-1 member from another) can end them.
- **Knots that join two pairs can end every group under the work reading.** Such a knot lies on no copy's blocks.
  Offering a few of them last (W_near; 2,100 P6 samples, 3 to 30 offered, 1,192 keeping one), 546 are strict and pass
  the gate, and 16 of those have one work group: no group does its binding alone (computed). Each binds exactly the
  first cover's six triples of readings. S6 gave no one-group stage in 500 W_near samples. The W_shrink pools for such
  knots (`mix.py`: 0 strict of 1,100 P6 and 300 S6) kept the third pair plain, which forces at least three groups; only
  73 of the 546 fit that pool and none of the 16, so those zeros say nothing about the weighting.
- **Under the one-way analogy, a part still stands apart in every strict stage read.** Every one of the 546 strict,
  gate-passing W_near stages with a joining knot keeps at least one copy the rest never restricts (one to six; the
  referee read all 546, the thread the 16). In the 16, every such copy holds all six of its own knots (46 of 46; six
  whole copies are restricted); across the 546, 4 unrestricted copies have lost knots. When one knot is left out of
  every copy first (W_touch), none of 1,200 samples is strict (635 reach one work group, all with knots spare at the
  top). Read on any part, closed under growth or not, every stage the gate accepts keeps each single knot unrestricted
  by the rest (Proposition 1, proved).
- **The copying law gave no strict stage one height up** (computed, height 3). From the 64 tied pairs: none strict;
  33 with the top free; of the 31 with the top bound, one has every crossing bound and fails only on spare knots, and
  three have every knot needed but a crossing free. From the 16 joined stages: the top comes free in all, the joining
  knots lying on block triples that hold no binding cover. **The written substitution** (every knot lays the first
  cover beneath it, a written rule) carries ties with nothing new laid: 15 of the 16 joined stages stay strict and
  through the gate, 5 of them one work group; from the 64 tied pairs, 43 stay strict (5 work groups in 38, the tied
  pair one group; 6 in 5). **New joining knots at height 3** (W_near on the substitution of the first joined stage,
  which had split into 4 work groups): with 20 offered, 22 samples kept a new joining knot, 7 of them strict and 5
  also through the gate, with 2 or 4 groups (the other 78 returned the substitution); with 60 offered, none strict
  (63 of 100 one group, with knots spare at the top).
- **Possible under the law, as samples.** The 16 joined stages each admit an order of one-distinction births, every
  prefix connected (the referee); under births on held pairs confined to their own knots each splits. Not every tie
  passes the gate: 132 of the 196 tied pair samples fail it. What is written into the rule is the search for the tie
  and the next-height rule (A349).

## Height 2 (P6 unless named; computed, exact readings, recounted by the referee)

| Stage | Samples | Strict | Strict and through the gate | Work groups | Copies the rest never restricts |
| --- | ---: | ---: | ---: | --- | --- |
| Plain P6² | 1 | yes | yes | 6 (the copies) | all 6 (Proposition 7) |
| One knot exchanged off its copy (every exchange) | 24,192 | 0 | 0 | — | — |
| One knot exchanged within its copy (every exchange) | 756 | 36 | 36 | 6 | — |
| One pair of copies resampled (W_shrink) | 200 | 200 | 64 | 5 (196 tied), 6 (4) | both tied copies restricted in 3 of 5 read, one in 2 |
| All three pairs resampled (W_shrink) | 100 | 100 | 0 | 3 (95) or 4 | — |
| Whole layer from copies' blocks (W_shrink) | 200 | 200 | 8 | 3 (183) or 4 | the pairs (Lemma 6) |
| — F5 | 100 | 19 | 3 | 5 (no crossing ever needs another copy; Lemma 6) | every copy (Lemma 6) |
| — S6 | 100 | 100 | 5 | 3 or 4 | the pairs (Lemma 6) |
| — C7 | 100 | 1 | 0 | 1 to 5; the strict sample 3 | the (1,4,7) copy (Lemma 6) |
| Laws anywhere (W_shrink) | 20 | 0 | 0 | 1 | — |
| Four copies with joining knots, the third pair kept plain (W_shrink, `mix.py`) | 1,100 (S6 300) | 0 (0) | 0 (0) | 3 at least, by the frozen pair | — |
| Joining knots offered last (W_near, 3 to 30 offered), keeping one | 1,192 of 2,100 (S6 218 of 500) | 708 (S6 200) | 546 (S6 139) | one group in 16 (S6 0) | 1 to 6 copies in each of the 546 |
| W_touch: one knot left out of every copy, joining knots offered last (15 to 100 offered) | 1,200 | 0 | 0 | one group in 635, none strict | — |
| The referee's 39-knot stage (knots moved to another group-2 slot) | 1 | yes | yes | 3 (the enlarged pairs) | no unrestricted original pair; three unrestricted copies; the enlarged pairs, both ways (narrowed after HELD-TIE's referee) |

## One height up (computed, recounted by the referee)

| From | Rule | Strict and through the gate | Work groups |
| --- | --- | ---: | --- |
| 64 tied pairs | copying law | 0 (33 top free, 31 not strict) | — |
| 64 tied pairs | written substitution | 43 | 5 in 38 (the tied pair one group), 6 in 5 |
| 64 tied pairs | written substitution, then a new pair tie | 1 (2 strict) | 4 |
| 16 joined stages | copying law | 0 (top free in all) | — |
| 16 joined stages | written substitution | 15 | one group in 5; 2 to 5 in the others |
| the first joined stage | written substitution, then 20 joining knots offered (W_near, 100) | 83 (85 strict); of the 22 keeping a new joining knot, 5 (7 strict) | 2 or 4 among those 5; 4 in the 78 that returned the substitution |
| the first joined stage | written substitution, then 60 joining knots offered (W_near, 100) | 0 (none strict) | one group in 63, not strict |

## On the owner's question, plainly

The paper ties copies together with a small change at each height so that, in the end, no part of its space is closed
off. Ours: a small change can tie copies of knots together and the stage stays strict, and with knots that reach
across two pairs of copies there are strict stages in which no group does its binding alone. But our closest reading
of the paper's notion, a part that the rest of the stage never restricts, still finds one in every strict stage read:
a whole copy, or, when no knot reaches across the pairs, an enlarged pair. If parts are not required to grow with the
tower, the gate itself guarantees one (each single knot). The copying law gave no strict stage one height up; a written
rule (lay the first cover under every knot) carries some ties up one height and loses others. So on what was tested the
change must be written in, and it is not shown to leave no part standing apart.

What this does not show: that no strict stage leaves no part apart under the one-way reading (546 stages read, a
sample, not a proof); anything past height 3; anything about the paper itself, which was not checked, and whether our
reading matches its notion (A348 is an analogy: allowed states cannot see direction).

## Intuitions (links to known mechanisms, not evidence)

- **An autarky is a part that stands apart.** The parts Lemma 6 and Corollary 4 find are autarkies in the
  satisfiability literature's sense (Monien and Speckenmeyer): an assignment that satisfies every clause it touches. In
  that literature an autark part can be set aside without changing what the rest allows, which is "the rest never
  restricts it". Tested (`autarky.py`): it explains the pairs but none of the 46 copies left unrestricted in the 16
  joined stages (no assignment outside a copy satisfies the rest, since the partner copy shares two blocks with it).
  Those 46 kept all six knots; the partner's mirror (Proposition 7's mechanism) explains some of them, not all (one
  whole copy with a whole partner is restricted, the referee).
- **The gate as locality, the finite eigenvector (intuition only).** Every operator on a nonzero finite-dimensional
  complex space has an invariant line; the paper must go to the limit to escape it. Our gate guarantees the analogue at
  every finite stage (each single knot is never restricted, Proposition 1), so an escape has to be about parts that
  grow with the tower.
- **A direct sum survives powers (an analogy).** If an operator splits as a direct sum, so does every tensor power of
  it (the literature's). The first cover's pairs act like such a split, though they share group-2 distinctions, and the
  tower keeps it at every height (Lemma 6, Corollary 4). A change inside copies cannot reach across it; only knots
  joining two pairs, which no copy holds, can.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — copies tied at each height | **Status:** Answered (refereed, confirmed with fixes, no Block) | Ties that keep the stage strict exist (pair ties; joining knots); parts fixed by the first cover stand apart whenever no knot joins two pairs (proved); all 546 strict joined stages keep an unrestricted copy (computed); the copying law gave no strict stage one height up |
| Local direction — ties inside copies or pairs | Exhausted | Corollary 4: such ties never reach across the first cover's pairs, at any height |
| Broader exploration — a tower with no part apart | Narrowed | Needs knots joining pairs and no copy left unrestricted; none in 546 sampled strict stages, none strict under W_touch; open |
| Long-term goal — G18 (the recursion rung: something new at each height) | Obstruction learned | A change at a height can make something new (a tie no copy holds) and keep the stage strict, but the copying law does not carry it; on the strict reading (A347) it is written in |

**Next step:** Research directions — recommended: #1, not started (the coordinator asked to keep the study small).

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed
at the records; its table and odds as it gave them, the steps shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A height-2 stage where every crossing needs a knot not beneath it (every copy restricted) | 2/3 | 3/3 | The four 37-knot one-group stages share one form (copies (1,4,8) and (2,5,8) each lose a knot, three joining knots on block 8): lay that tie through all three group-2 blocks at once, so every copy loses one knot; read strictness, the gate and the 62 unions of copies → a stage with no union unrestricted, or none after all 546 stages are read and a solver search with "no copy binds alone" | Recommended · awaiting go-ahead |
| 2 | A tie at every height by one rule | 2/3 (3/3 if it lands) | 2/3 | Two rules: copy the whole tied stage under each first-cover law and tie the copies again (the paper's form; Lemma 6 then makes a new tie necessary each height), or lay a cover under every knot and tie the newest covers; build the first from the strict 37-knot stages and offer joining knots as `near3.py` does → no strict gate-passing height-3 stage under either; height 4 only if one fixed tie pattern does it | Alternative · deferred |
| 3 | What a law must allow, written down | 2/3 | 3/3 | Lemma 6's parts are closed under sharing two slots, the parts held-pair births cannot leave (LEAN-TOWER's record); several kept joining knots share no pair with a plain knot. Rerun W_near offering only joining knots that share a pair with a knot held → none strict at that sample size (an obstruction for held-pair births), or one found | Alternative · deferred |
| 4 | The study's proofs in Lean | 1/3 | 3/3 | Proposition 1, Lemma 6, Proposition 7 for every word, the reach lemma, faithful prefixes → stop at the first statement that does not match | Alternative · deferred |
| 5 | Leftovers, as one direction | 1/3 | 3/3 | The lone unrestricted copies of two joined stages at height 3; the colouring test with a joined stage as the pattern; the all-three-pairs gate rate (0 of 100 against about 3 expected); S6, F5 and C7 with joining knots; two-way splits of plain F5² and C7² | Alternative · deferred |
| 6 | Stop: sampling for one work group (it does not track the primary reading); the copying law on tied stages; W_shrink on joining pools | 0/3 | — | — | Alternative · deferred |

The advisor's odds: for #1, every copy restricted 55%, every union of copies 40%; for #2, strict and through the gate at
height 3 40%, all parts restricted 20%, every height proved 10%; for #3, a strict tie from held-pair births only 35%;
for #4, 85%.

- **#1.** The thread's W_touch run bears on it: leaving one knot out of every copy and offering 15 to 100 random
  joining knots gave no strict stage in 1,200 samples, and the referee found an unrestricted copy in every one of the
  546 strict joined stages, so the advisor's 55% looks high for random ties; its first step lays one structured tie
  form, which W_touch did not try. The referee adds that the advisor's reach lemma needs the copy to hold every input
  of its crossing (two tied samples have a crossing needing a partner knot while their copy is unrestricted).
- **#2.** The paper's form (copies of the whole stage under each first-cover law) was not run here: every next-height
  rule in this study grows beneath the stage. Rated 2/3 because a positive at height 3 would still be a written tie.
- **#3.** Unchecked: the claim that some kept joining knots share no pair with a plain knot (the advisor's, by hand).
  The referee found the 16 joined stages split under shared-pair births confined to their own knots, which fits it.
- **#4.** The program's other thread is machine-checking proofs in Lean; this direction would be routed there.
- **Where the thread differs.** On #1's odds (lower), nowhere else.

**STOP** on this question. Settled: a small change at a height can tie copies and keep the stage strict; what any tie
can join without a knot reaching across the first cover's pairs is fixed by the first cover (proved); knots joining
those pairs give strict stages with no group doing its binding alone (computed), yet all 546 sampled strict ones keep a
copy the rest never restricts; the copying law gave no strict stage one height up. Open: a strict stage in which every
copy, and every union of copies, is restricted (#1), and a rule that ties at every height (#2).

**Corrections:** seven narrowings after the referee, no Block (`docs/CORRECTIONS.md`, 3 December 2026): the reading is
the study's analogy, not the paper's notion; a necessity sentence after Lemma 6 (a strict counterexample; the enlarged
pairs added as Corollary 4); the tied copies' restriction (3 of 5 both); the W_shrink zeros (a frozen pair); the
copying-law and height-3 sentences and counts; the whole-layer gate count (8, not 9) and the 20-offered row; "every
tied stage passes the gate".
**Goals:** G18 checkpoint row added, narrowed after the referee.
**Assumptions:** A348 added and reworded after the referee (the study's one-way analogy of the paper's notion; a
reading); A349 added (the tie rules, weightings and next-height rules; a scaffold); A347 used (tied stages as samples).
**Scaffolds:** the tie rules (exchange, pair resampling, joining knots offered last), the weightings W_shrink, W_near
and W_touch, the frozen pair of `mix.py`'s pool, the crossing lists and the written substitution are written into the
study (A349). Each result was read under a second choice where one ran. Survived the swap: strictness of pair ties
(four first covers), the parts fixed by the first cover (proved for every rule that keeps knots inside pairs).
Changed with the swap: one work group (W_near yes, W_touch no; the W_shrink pool could not give it), one group one
height up (substitution sometimes, copying never), "no part apart" (work reading yes, the one-way reading no). The
model is not expected to keep any written tie rule.
