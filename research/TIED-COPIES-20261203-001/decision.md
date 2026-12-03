# Copies tied at each height — what stands

`TIED-COPIES-20261203-001`. An exploratory study, not frozen (`README.md`); proofs in `proof.md`, outputs in `out/`.
**Referee pending.** The advisor was consulted before the write-up and at the close (`docs/ADVISOR_HIVEMIND.md`, 3
December 2026); its corrections are folded in and checked as stated in the hivemind.

**Answer: a tie can be laid and the stage stays strict; with knots that reach across the first cover's pairs there are
strict stages where no group does its binding alone; but under the paper's own reading every such stage read still
keeps a part standing apart, and the copying law never carries a tie up a height.**

- **A tie that keeps the stage strict exists, and it does to copies what the paper's change does.** In the plain tower
  every copy under a first-cover law is closed off: the rest of the stage never restricts it (Proposition 7, proved,
  every height, P6 and S6). Two copies that share two blocks, resampled together as one least set binding both
  crossings (weighting W_shrink), give a strict stage in 200 of 200 samples, 64 of them also through the registered
  gate; a copy's crossing then needs the other copy's knots, and the tied copies are restricted by the rest (5 of 5
  samples read). A single knot moved off its copy never works: 0 of 24,192 exchanges at height 2 stay strict
  (computed); a knot only added never does (immediate).
- **What can be tied is fixed by the first cover** (Lemma 6, proved, every height). If every knot descends from one
  first-cover law (true of copying, of the written substitution and of every tie laid on copies' blocks), some part is
  never restricted by the rest at any height: the three pairs of copies in P6 and S6, each copy in F5, the copy under
  (1,4,7) in C7 (a sufficient test; more such parts exist). The reason is an autarky (the literature's word): the rest's
  own distinctions can be set so that each of its knots holds a 0 and a 1 whatever the part does (in P6 and S6, a pair's
  group-0 and group-1 distinctions at 1 and 0). Ties inside copies can join the two copies of a pair, never two pairs.
- **Knots that join two pairs can end every group under the work reading.** Such a knot has its group-0 member from
  one pair and its group-1 member from another, so it lies on no copy's blocks. Offering a few of them last (W_near;
  2,100 P6 samples, 3 to 30 offered, 1,192 keeping one), 546 are strict and pass the gate, and 16 of those have one
  work group: no group does its binding alone (computed). Each binds exactly the first cover's six triples of readings.
  Under W_shrink none of 1,100 such P6 samples and 300 S6 samples was strict, which shows only that W_shrink gives them
  little weight (every strict stage is in its support, the advisor). S6 gave no one-group stage in 500 W_near samples.
- **Under the paper's own reading, a part still stands apart in each stage read.** In each of the 16 one-group stages,
  read at height 2 on the copies under first-cover laws, one to four copies are never restricted by the rest; the other
  530 strict, gate-passing stages were not read this way. Every unrestricted copy still holds all six of its own knots
  (46 of 46; 46 of the 52 copies that do are unrestricted). Every one of the 546 keeps at least two such copies, and
  when one knot is left out of every copy first (W_touch) none of 1,200 samples is strict. So on what was sampled a
  strict stage either keeps every knot inside single first-cover laws (then the pairs stand apart, Lemma 6) or keeps a
  whole copy; whether a strict stage can do neither is open. Read on any part, closed under growth or not, every stage
  the gate accepts keeps each single knot unrestricted by the rest (Proposition 1, proved); see the intuitions below.
- **The copying law never carries a tie up a height** (computed, height 3). It gives no strict stage from the 64 tied
  pairs (33 with the top free; in most of the other 31 the tie re-forms, with every crossing bound in some, and fails
  only on spare knots) and loses the top in all 16 joined stages, where the joining knots lie on block triples that
  hold no binding cover. **The written substitution** (every knot lays the first cover beneath it, a written rule)
  carries the tie with nothing new laid: 15 of the 16 joined stages stay strict and through the gate, 5 of them still
  one work group; from the 64 tied pairs, 43 stay strict. **A new joining tie at height 3** (W_near on the substitution
  of the first joined stage, which had split into 4 work groups): with 20 offered, 5 of 100 strict and through the
  gate, with 2 or 4 groups, none with one; with 60 offered, none strict (63 of 100 one group, with knots spare at the
  top).
- **Possible under the law, as samples.** Every tied stage here passes the gate; the advisor notes that, since no knot
  of a strict stage is implied by the others, ONE-HELD's Lemma 1 (refereed) gives every order of a strict gate-passing
  stage faithful prefixes, so each has a legal growth, A347's test for a sample (the advisor's one-line argument, not
  checked here). What is written into the rule is the search for the tie and the next-height rule (A349).

## Height 2 (P6 unless named; computed, exact readings)

| Stage | Samples | Strict | Strict and through the gate | Work groups | Copies the rest never restricts |
| --- | ---: | ---: | ---: | --- | --- |
| Plain P6² | 1 | yes | yes | 6 (the copies) | all 6 (Proposition 7) |
| One knot exchanged off its copy (every exchange) | 24,192 | 0 | 0 | — | — |
| One knot exchanged within its copy (every exchange) | 756 | 36 | 36 | 6 | — |
| One pair of copies resampled (W_shrink) | 200 | 200 | 64 | 5 (196 tied) | tied copies restricted (5 of 5 read) |
| All three pairs resampled (W_shrink) | 100 | 100 | 0 | 3 (95) or 4 | — |
| Whole layer from copies' blocks (W_shrink) | 200 | 200 | 9 | 3 or 4 | the pairs (Lemma 6) |
| — F5 | 100 | 19 | 3 | 5 (no crossing ever needs another copy; Lemma 6) | every copy (Lemma 6) |
| — S6 | 100 | 100 | 5 | 3 or 4 | the pairs (Lemma 6) |
| — C7 | 100 | 1 | 0 | 1 to 5; the strict sample 3 | the (1,4,7) copy (Lemma 6) |
| Laws anywhere (W_shrink) | 20 | 0 | 0 | 1 | — |
| Joining knots (W_shrink, `mix.py`) | 1,100 (S6 300) | 0 (0) | 0 (0) | 3 | — |
| Joining knots offered last (W_near, 3 to 30 offered), keeping one | 1,192 of 2,100 (S6 218 of 500) | 708 (S6 200) | 546 (S6 139) | one group in 16 (S6 0) | 1 to 4 copies in each of the 16 read |
| W_touch: one knot left out of every copy, joining knots offered last (15 to 100 offered) | 1,200 | 0 | 0 | — | — |

## One height up (computed)

| From | Rule | Strict and through the gate | Work groups |
| --- | --- | ---: | --- |
| 64 tied pairs | copying law | 0 (33 top free, 31 not strict) | — |
| 64 tied pairs | written substitution | 43 | 4 to 6; the tied pair stays one group |
| 64 tied pairs | written substitution, then a new pair tie | 1 (2 strict) | 4 |
| 16 joined stages | copying law | 0 (top free in all) | — |
| 16 joined stages | written substitution | 15 | one group in 5; 2 to 5 in the others |
| the first joined stage | written substitution, then 20 joining knots offered (W_near, 100) | 5 | 2 or 4 |
| the first joined stage | written substitution, then 60 joining knots offered (W_near, 100) | 0 (none strict) | one group in 63, not strict |

## On the owner's question, plainly

The paper ties copies together with a small change at each height so that, in the end, no part of its space is closed
off. Ours: a small change can tie copies of knots together and the stage stays strict, and with knots that reach
across two pairs of copies there are strict stages in which no group does its binding alone. But the paper's own
reading, a part that the rest of the stage never restricts, still finds one in every such stage read: a copy the tie
left whole. If parts are not required to grow with the tower, the gate itself guarantees one (each single knot). The
copying law never carries the tie up a height; a written rule (lay the first cover under every knot) carries some ties
up one height and loses others. So on what was tested the change must be written in, and it is not shown to leave no
part standing apart.

What this does not show: that no strict stage leaves no part apart under the paper's reading (16 stages read, a sample,
not a proof); anything past height 3; anything about the paper itself, which was not checked.

## Intuitions (links to known mechanisms, not evidence)

- **An autarky is a part that stands apart.** The parts Lemma 6 finds are autarkies in the satisfiability literature's
  sense (Monien and Speckenmeyer): an assignment that satisfies every clause it touches. In that literature an autark
  part can be set aside without changing what the rest allows, which is "the rest never restricts it". Tested
  (`autarky.py`): it explains the pairs (Lemma 6) but none of the 46 copies left unrestricted in the 16 joined stages
  (no assignment outside a copy satisfies the rest, since the partner copy shares two blocks with it). Those 46 are
  copies that kept all six knots, which the partner mirrors (Proposition 7's mechanism).
- **The gate as locality, the finite eigenvector (intuition only).** Every operator on a finite space has an invariant
  line; the paper must go to the limit to escape it. Our gate guarantees the analogue at every finite stage (each
  single knot is never restricted, Proposition 1), so an escape has to be about parts that grow with the tower.
- **A direct sum survives powers.** If an operator splits as a direct sum, so does every tensor power of it (the
  literature's). The first cover's pairs are such a split, and R^h keeps it at every height (Lemma 6). The paper's
  change works because it is added across the copies at every height; a change inside copies cannot reach across the
  first cover's split, and only knots joining two pairs, which no copy holds, can.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — copies tied at each height | **Status:** Answered (referee pending) | Ties that keep the stage strict exist (pair ties; joining knots); parts fixed by the first cover stand apart whenever every knot descends from one first-cover law (proved); 16 strict one-group stages each keep an unrestricted copy (computed); the copying law never carries a tie |
| Local direction — ties inside copies | Exhausted | Lemma 6: such ties never reach across the first cover's split, at any height |
| Broader exploration — a tower with no part apart | Narrowed | Needs knots joining pairs and no copy left whole; W_touch found no strict stage of that kind; open |
| Long-term goal — G18 (the recursion rung: something new at each height) | Obstruction learned | A change at a height can make something new (a tie no copy holds) and keep the stage strict, but no growth law here produces or carries it; on the strict reading (A347) it is written in |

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
  joining knots gave no strict stage in 1,200 samples, so the advisor's 55% looks high for random ties; its first step
  lays one structured tie form, which W_touch did not try. The form it names was checked by the advisor in the four
  37-knot stages; the thread did not recheck it.
- **#2.** The thread agrees the paper's form (copies of the whole stage under each first-cover law) was not run here:
  every next-height rule in this study grows beneath the stage. Rated 2/3 because a positive at height 3 would still be
  a written tie.
- **#3.** Unchecked: the claim that some kept joining knots share no pair with a plain knot (the advisor's, by hand).
- **#4.** The program's other thread is machine-checking proofs in Lean; this direction would be routed there.
- **Where the thread differs.** On #1's odds (lower, from W_touch), nowhere else.

**STOP** on this question. Settled: a small change at a height can tie copies and keep the stage strict; what any tie
inside copies can join is fixed by the first cover (proved); knots joining the first cover's pairs give strict stages
with no group doing its binding alone (computed), yet each of the 16 read keeps a copy the rest never restricts; no
growth law here produces or carries the tie. Open: a strict stage in which every copy, and every union of copies, is
restricted (#1), and a rule that ties at every height (#2).

**Corrections:** none (no published claim changed).
**Goals:** G18 checkpoint row added.
**Assumptions:** A348 added (what stands apart: a part the rest never restricts, closed under growth; a reading); A349
added (the tie rules, weightings and next-height rules; a scaffold); A347 used (tied stages as samples).
**Scaffolds:** the tie rules (exchange, pair resampling, joining knots offered last), the weightings W_shrink, W_near
and W_touch, and the written substitution are written into the study (A349). Each result was read under a second
choice where one ran. Survived the swap: strictness of pair ties (four first covers), the parts fixed by the first
cover (proved for every rule that keeps knots inside first-cover laws). Changed with the swap: one work group (W_near
yes, W_shrink and W_touch no), one group one height up (substitution sometimes, copying never), "no part apart" (work
reading yes, the paper's reading no). The model is not expected to keep any written tie rule.
