# A growth law that lays implied knots, against the law that refuses them — what stands

`TAKE-UP-20261202-001`. An exploratory study, not frozen (`README.md`); proofs in `proof.md`, results in `out/`.
The rates' readings were cut at two hours (see "How often").

> **Referee R2: confirmed with fixes, one Block.** The proofs, the every-height result for unbounded laying along a
> supplied order, the strict theorem for readings that need each law individually, and the failure of every fixed bound
> stand, each rechecked with the referee's own code.
> - **Block:** the disconnected control was wrong at height 3. T7 less law 4 leaves a founder component of 125 laws.
>   The laying rule reaches it (112 births, 12 implied knots); the refusing rule cannot finish it, since it holds an
>   eight-law set. Fixed in the controls table.
> - **Narrowing, A339's fourth reading:** on "strict up to forced laws", added by the coordinator, the rules differ. K27
>   at height 2 passes it with all 729 laws forced, and only laying grows it. Theorem 1 covers the readings that need
>   each law individually.
> - **Further narrowings:** the reach theorem needs the target connected by shared pairs (two disjoint knots are
>   faithful and unreachable); only the specified crossings bind (7 of 84 middle triples at height 2); N7's crossings are
>   free though its knots bind; the checks' coverage (no brute-force comparison in the reach runs; 389 in the rates);
>   the rates' denominators and reading comparisons; the closure analogy's scope; wording and credit.
> - **Resolved:** Theorem 2's open converse. In a three-group target every pair of an implied law is already held by a
>   knot (the referee's argument), so an implied knot always shares a pair with the stage.
> [Referee report](referee-R2/report.md) · `docs/CORRECTIONS.md`, 2026-12-02.

**Answer.**
- **It reaches the three-layer stage, and every height.** The laying rule lays a knot on each relation the laws already
  imply, with no bound per birth. With T7 and a pair order supplied, from one knot it grows the 343-law three-layer
  stage. Along the breadth-first pair order that takes 294 births
  and 48 implied knots, at most 2 at one birth. From the 49-law stage's copy it takes 246 births and 48 implied knots.
  A proof covers every height: any pair order of the h-fold substitution S_h works, because S_h is faithful and
  connected by shared pairs (proof.md, Theorems 2 to 4). The 2,401-law stage S_4 was grown as a check (1,632 births, 768 implied knots).
- **What it reads.** At every height every specified crossing triple is bound (not every middle triple: 7 of 84 at
  height 2), the crossing triples alone bind the next layer, and the top takes the six unequal words. The readings at layer k take exactly the allowed states of S_(h−k)
  (Theorem 5).
- **But the rule does not choose towers.** It grows every faithful stage connected by shared pairs.
  - **A start whose crossings bind nothing.** N7 is a seven-law pattern holding all nine slots, and its top is not
    bound. The rule grows its 343-law height-3 stage just as readily (294 births, 48 implied knots). Its knots bind, but
    none of its 56 crossing triples does. Its free upper readings follow from its base (the referee).
  - **A trivial tower.** K27, all 27 laws across three groups of three, reads one layer, and two when substituted, with
    no law needed at the top. The laying rule grows it. The refusing rule cannot grow the whole of it, since every law
    is implied by the others.
- **On the readings that need each law individually the two rules are the same** (Theorem 1: A339's joint, layered and
  strict).
  - **Why.** An implied knot is needed for nothing that the allowed states read. So a stage with every law needed laid
    no implied knot, and its accepted births form a refusing-rule history.
  - **On "strict up to forced laws" they differ, trivially.** That reading (A339's fourth, added by the coordinator)
    excuses laws the rest forces. K27 at height 2 passes it with all 729 laws forced, and only the laying rule grows it
    (the referee). T7's stages fail it at heights 2 to 4.
  - **On these blocks no rule can do better.** On the 49-law stage's blocks, no subset of the 49 laws binds the top
    through T7's seven crossings with every law needed at the top, whatever rule grew it. The exclusion is the
    TWO-STACK referee's, repeated by the PAIR-TOWER referee. Rerun here without its connectivity cuts it still excludes
    every subset; this referee counts why: all 18,225 subsets keeping the seven crossings are connected.
  - **Born laws only.** In the two height-3 histories read, only 22 of 295 born laws are needed at the top (19 of 295
    under the second form). A sub-collection of S_3 whose born laws are each needed was not searched.
- **The all-at-once scaffold carries the "every height".**
  - **The second form fails at height 4.** Laying at most one implied knot per birth grows height 3, from one knot and
    from the copy, but cannot grow height 4: S_4 holds a set of 303 laws in which any two are implied by the rest
    (Lemma 4).
  - **Every bound fails somewhere.** No fixed bound of k implied knots per birth grows every height. It fails by height
    3⌈log₂(k+2)⌉, because S_h holds the complete pattern K(2^a, 2^b, 2^c) (Theorem 6).
  - **Computed.** The most laws a set of S_h can lose and still imply back is 0, 1, 2 and 3 at heights 2 to 5, so at
    most two per birth already fails at height 5.
- **Laying never changes the allowed states.** This is proved (Lemma 2) and checked. Every implied knot the reach runs
  record (1,089) and the rates lay (1,029 over three arms) is implied by the born knots alone (an independent solver).
  In the rates, the allowed states before and after were compared by brute force on the 389 laying events with at most
  20 distinctions; the reach runs recorded no such comparison.
- **How often: the two rules rarely part.** Under PAIR-TOWER's weighting W_pair(b), with its 300 seeds per bias to
  49 births (every seed's history computed, `out/growth_all.json`):
  - Among the refusing rule's evaluated proposals (17,178, 24,492 and 40,460 at b = 0.3, 0.6 and 0.9), the only fault
    is implied relations in 0.07%, 0.35% and 0.38%. Bonds of another shape refuse 17%, 43% and 55%, ties 0.1%, 1% and
    25%. (Proposals repeating a distinction or an existing knot do not reach the gate.)
  - So 288, 228 and 252 of 300 histories lay no implied knot and are the refusing rule's own. The rest lay 27, 151 and
    284 implied knots in all, at most 5, 3 and 6 at one birth.
  - Stalls are unchanged: 2, 20 and 144 runs, as under the refusing rule.
  - The readings were cut at two hours. Of the 132 changed histories, 18 were read (5 more ran out of time, 109 were not
    read). Each of the 18 reads one layer at some checkpoint, as its refusing twin does, and none has a crossing binding
    on free readings; none reaches five compatible crossings on 27 or more distinctions.
  - The counts underneath do change. The number of strict bound triples differs from the twin's in all 18, and one
    history at b = 0.9 first reads a layer at 14 born knots under laying and at 49 under refusing. Reading born knots
    only leaves every run's flags unchanged, but changes the strict-triple count in 7 of the 18: a laid knot can exclude
    a candidate block (the referee).
  - The other arms barely move. The second form parts from the laying rule in 9, 43 and 37 histories, and born knots
    alone offering pairs in 2, 23 and 13. (In the born-knots arm laid knots stay held and cannot be born again; they
    just offer no pairs.)
  - Three layers: not run (at most 51 distinctions by 49 births).

## The rules by height (G18)

The columns are about S_h itself, the h-fold substitution of T7.

| Rule | S_2 (49 laws) | S_3 (343 laws) | S_h, h ≥ 4 | Strict reading (A339) |
| --- | --- | --- | --- | --- |
| Refusing (the pair rule; bound 0) | grown (PAIR-TOWER) | not growable: 48 eight-law sets (PAIR-TOWER) | not growable: eight-law sets | not reached |
| Laying, at most one implied knot per birth | grown | grown (`peel1.py`, both starts) | S_4 not growable: a 2-robust set of 303 laws | adds no stage (Theorem 1) |
| Laying, at most two per birth | grown | grown | S_4 open; S_5 not growable: a 3-robust set of 5,451 laws | adds none |
| Laying, at most k per birth | grown | grown for k ≥ 1 | not growable from height 3⌈log₂(k+2)⌉ | adds none |
| Laying, unbounded | grown | grown | **every height** (proved; S_4 grown) | adds none |

Other three-layer stages exist under the refusing rule: LEAN-THIRD grows a 190-law stage whose crossings alone bind the
next layer, with spare laws, breaking every self-forcing set, with 40 of S_3's 49 first-layer crossings bound.

A set is ρ-robust when any ρ or fewer of its laws are implied by the rest (proof.md, section 6). The refusing rule is
the bound 0. PAIR-TOWER's eight-law sets are examples of 1-robust sets, and so is their 247-law union. The table counts
the largest nonempty set (0 means none).

| Height h | Laws of S_h | Largest 1-robust set | 2-robust | 3-robust | 4-robust |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 49 | 0 | 0 | 0 | 0 |
| 3 | 343 | 247 | 0 | 0 | 0 |
| 4 | 2,401 | 2,137 | 303 | 0 | 0 |
| 5 | 16,807 | (not run) | (not run) | 5,451 | 0 |

`robust.py`, exact implication by SAT. Each law the pruning removed is certified by its witness state (direct
evaluation), and each law of a set that remains by a second solver with another cardinality encoding.

## Controls: starts where no tower should arise, and a trivial one

| Pattern, substituted | Height | Laws | Laying rule (births, implied knots) | Refusing rule | Top bound | Crossings bound | Laws needed at the top |
| --- | ---: | ---: | --- | --- | --- | --- | ---: |
| T7 | 3 | 343 | all (294, 48) | no: a 1-robust set of 247 | yes | 49 + 7 of 49 + 7 | 10 |
| **N7** (all nine slots, top free) | 3 | 343 | all (294, 48) | no: a 1-robust set of 139 | **no** | **0 of 49 + 7** | — |
| T7 less law 0, 3 or 6 | 3 | 216 | all (191, 24) | no: 1-robust sets of 118 to 132 | no | 0 | — |
| T7 less law 1, 2 or 5 | 2–3 | 36, 216 | the founder's component only (1 to 27 laws), without laying | the same component | no | 0 | — |
| **T7 less law 4** | 3 | 216 | the founder's component, **125 laws (112, 12)** | **no: a greedy order stops at 105; the component holds an eight-law set** | no | 0 | — |
| K27 | 1 | 27 | all (18, 8) | not the whole: all 27 form a 1-robust set (a greedy order stops at 15) | yes | (one layer) | **0** |
| K27 | 2 | 729 | all (216, 512) | not the whole | yes | 27 of 27 | **0** |

- **The controls without law 0, 3 or 6.** Each of those laws is the only holder of one slot, so the stage it leaves
  holds 62 of 81 distinctions at height 3, and its "no layer" is partly a block with a missing member. N7 has no such
  gap: among the 23,625 seven-law patterns holding all nine slots and connected by shared pairs (all faithful), 1,728
  bind the top and 21,897 do not (`out/nine_slot_patterns.json`).
- **K27 also defeats the second form.** It is 2-robust (Lemma 5), so the second form cannot grow it, while at most two
  per birth does (the breadth-first order lays at most 2 at height 1).
- **These rows check code and readings, not the claim.** Every control is faithful, by Theorem 3. They show that the
  laying rule's reach is faithfulness, and that a tower comes from the substituted pattern.
- **Exact gate.** On K27 at height 1, T7, T7 less law 0 and N7 at height 2, and the four disconnected patterns at
  heights 2 and 3, the exact gate grows what the fast gate grows (`out/controls_exact.json`). The first version of this
  file left out T7 less law 4 at height 3, where the referee found the Block above. No implied knot joined two
  components, and none can in a three-group target (proof.md, Lemma 3a).

## What else was checked

- **The exact reader** agrees with the registered gate on 982 stage readings (942 distinct stages), and with brute
  force on the 500 of them with at most 20 distinctions (`out/check_reader.json`). Of the 224 unfaithful ones, only 4
  had an implied relation as their sole fault.
- **The refusing rule's first refusal** on the breadth-first order of S_3 from one knot comes at the 45th proposed
  birth after the founder (the 46th knot if accepted), as in PAIR-TOWER.
- **Not every implied knot comes from an eight-law set.** Eight-law sets explain the implied knots at every birth of
  the one-knot breadth-first histories at heights 3 and 4. They miss them at 1 of 246 births from the copy and at 2 of 294
  births of the second form's history (`checks.py eight`).
- **An implied knot can lie away from its birth.** In the second form's history, 5 of the 48 implied knots share no
  distinction with the birth that implied them.
- **The second form's backward search at height 4** stops on every seed: 15 seeds from one knot (885 to 889 laws left;
  seed 1's own count was not kept) and 3 from the copy (1,172 left). The one dead end stored contains all 303 laws of the 2-robust set, as Lemma 4
  requires (`checks.py starts`).

## What was not read or run

- **Bonds of another shape.** Laying knots on them would need signed knots, a different law.
- **At most two per birth at height 4.** Lemma 4 does not exclude it; the breadth-first order needs 6.
- **Robust sets at height 6 and up**, beyond the hand bound.
- **Sub-collections of S_3 whose born laws are each needed at the top.**
- **Three layers in the rates.** 49 births from one knot hold at most 51 distinctions; three layers need 81.
- **114 of the 132 changed histories' readings** (5 timed out at an hour each, 109 not reached). Of the second form's
  89 histories that part from the laying rule, 60 match the refusing rule (their readings are PAIR-TOWER's) and 29 were
  not read.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower, by repeating one substitution | **Every height under the unbounded laying rule** (proved): every specified crossing bound, the crossings alone binding each next layer, with spare laws. The order and the pattern are supplied |
| Tower, strict form (every law needed) | Not reached. Laying adds no stage on this reading (Theorem 1), and on T7's blocks at height 2 no subset of the 49 laws has it. On "strict up to forced laws" laying adds only trivial stages such as K27 |
| Recursion | Not shown by growth. Under the laying rule, S_(h−1) serves as the start of S_h at every height, and each layer reads as the stage one height down (Theorem 5). That is A333's form, but only with the order and the pattern supplied: nothing in the law names the next layer's births |

## Intuition (not evidence)

A gate that refuses must reach each closed stage one law at a time, through closed stages. The literature knows when
every closed set can be reached that way: in a convex geometry (an antimatroid's closed sets; Edelman and Jamison,
*Geometriae Dedicata* 19, 1985; the closed sets are the complements of the dual antimatroid's feasible sets). A
robust set is one obstruction to that: its last laws imply one another, so they can only arrive together. It is
sufficient, not necessary, for the pair rule, which also needs each birth to share a pair: two disjoint knots fail with
no robust set at all. For a bound k ≥ 1 a (k+1)-robust set forces a jump of k + 2 laws. Laying implied knots lets laws arrive together, and the tower's robust sets grow with height, so no
fixed bound climbs every height.

Making implied relations explicit leaves the solutions alone: Tarski's consequence operator (1930), and the minimal
network of a constraint problem (Montanari, 1974). Colourings pulled back along a product's projections are folklore
(Hell and Nešetřil, *Graphs and Homomorphisms*, 2004).

What is ours:
- the comparison of the two gates on T7's tower, and that the readings needing each law individually cannot see it;
- the laying rule's reach theorem applied to the tower at every height;
- the budget lemma, the tower's robust sets and the failure of every fixed bound.

Earlier work already had parts of the rest: the fast gate's six unequal words and complementary pair (PAIR-TOWER),
one-letter connectivity (the PAIR-TOWER advisor), the 106-word middle reading at height 2 (the TWO-STACK referee), and
constant blocks lifting a lower state (LEAN-THIRD, for its stages); Theorem 5 states them for every height.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the laying rule against the refusing rule on the substitution tower | **Status:** Successful (refereed: confirmed with fixes, one Block on a control) | Grows S_3 and every height with T7 and an order supplied (proved); the readings needing each law individually cannot tell the two rules apart (proved); every fixed bound per birth fails at some height (proved) |
| Local direction — changing the gate (the laying family) | Practically exhausted for the strict rung | Theorem 1 covers every gate with the same proposals that keeps every faithful proposal and only lays implied relations; reach is settled by proof |
| Broader exploration — growth laws for a tower | Known alternatives | The refusing rule's 190-law layered stage (LEAN-THIRD); proposals other than a held pair untested |
| Long-term goal — G18 Comparing growth laws | Obstruction learned | The gate is not what blocks the strict tower. On T7's blocks no subset of S_2 has the strict form, whatever grows it; elsewhere the proposal (a held pair) is the lever left |

The attempt leaves open the bound of two per birth at height 4, born-law readings of sub-collections of S_3, and what a
law does with no order supplied beyond the rates read here.

**Next step:** Research directions — selected: #1

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed at
the records; its table and ratings as it gave them), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The proposal against the gate, on the strict tower: a birth on one held distinction against one on a held pair, under the one registered gate | 2/3 expected; 3/3 if positive | 3/3 | The registered gate on the six-law pattern's stages at heights 1–3 (6, 36, 216 laws) and on every prefix of one order from one knot in which each birth shares one held distinction; count the parts under shared pairs (predicted 3^h parts of 2^h laws) → a prefix the gate refuses, or a proposal column in the rules table and a ruling on the one-distinction proposal as a rival | Selected · awaiting go-ahead |
| 2 | Recursion as a written law, then its ingredients removed (B338) | 2/3 expected; 3/3 if positive | 2/3 | Write the step S_(h−1) → S_h in rounds (two fresh successors per distinction, six births per knot, each keeping a pair of the one before), run rounds 1–4 under the laying gate and check Theorem 5's readings; then remove the rounds, the recipe and the roles of places one at a time → a version with an ingredient removed that still reads in layers, or the least list that must be handed in | Alternative · deferred |
| 3 | Strict two layers connected by shared pairs on the 189-law pool (all 27 laws under each of T7's seven crossings) | 1/3 expected; 3/3 if positive | 3/3 | An exact search, not seeded → a finished stage (every pair order then legal), or all excluded | Alternative · deferred |
| 4 | What the rules do with no order supplied | 1/3 expected; 2/3 if positive | 3/3 | When the rates end: the share of histories with an implied knot by bias, and whether any such history reads a layer its refusing twin lacks → if few lay anything by 49 births, record that the two gates are one process at this size | Alternative · deferred |
| 5 | Leftovers of this study, as one direction | 1/3 expected; 1/3 if positive | 3/3 | A bound of two at height 4; the born reading at height 3; a control holding every slot with forced laws inside a part → each cell proved, computed or open | Alternative · deferred |
| 6 | Stop: more gates of the laying family for the strict row (bounded forms, knots on bonds of another shape: Theorem 1 covers them); robust sets past height 5; more seeded prunings of T7's pools; single orders' weights | 0/3 | — | — | Alternative · deferred |

- **#1.** It moves G18 from gates to proposals. Its premise is in the record: the TWO-STACK referee's six-law-cover
  variant (36 laws) has no extra triple among all 2,925 (`growth_reach.json`, "six"), and its notes say every subset
  is faithful and nine supplied starts were needed. The 3^h parts and the pattern's faithfulness at every height (which
  Theorem 3 would give) are the advisor's by hand, not checked. It needs only the registered gate and small stages, an
  hour at most.
- **#2.** It aims at the third rung (A333). The recipe (T7 with slot orders 0,2,1 / 0,1,2 / 0,2,1) is the advisor's,
  not checked. The first step succeeds by construction; what counts is which ingredients the stage can supply itself.
- **#3.** The advisor's own estimate is low (the one strict cover on record shares pairs in one group only). The
  study's search covers only the 49-law pool, so this pool is new.
- **#4.** This study answers part of it: under W_pair(b), 12, 72 and 48 of 300 histories lay an implied knot by 49
  births, and none of the 18 read reads a layer its refusing twin lacks; the rest of the changed histories were not read.
- **#5 and #6.** Agreed.
- **Where the thread differs.** For T7's substitution the obstacle is the pattern and the reading, not the proposal: no
  subset of S_2 (the 49-law pool) on T7's blocks is strict, whatever grew it. *Narrowed later the same day:* with a wider
  pool on T7's blocks (any cover under each crossing) the held-pair rule grows a strict two-layer stage of 44 laws
  (`STRICT-FORM-20261202-001`, not yet refereed), so this holds for the 49-law pool only (`docs/CORRECTIONS.md`). The advisor's view (the obstacle is the shared pair) holds for the
  six-law pattern, whose strict stage grows from nine supplied knots. Its claims against this decision are folded in:
  15 seeds (not 14) at height 4, K27 grown in part by the refusing rule, the born-law claim narrowed, and the
  "bridging" control called untested.

**STOP** on this line. Settled: the laying rule reaches every height of the substitution tower; on the strict reading
it adds nothing; any fixed bound per birth fails at some height. Open: what a different proposal does (#1), and
recursion as a property of a law (#2). New evidence that would reopen it: a reading under which a laid knot counts.

**Corrections:** this study's referee fold-in (one Block: the disconnected control; narrowings on A339's fourth reading,
the reach theorem's scope, N7's wording, the checks' coverage, the rates' denominators and readings, and the closure
analogy; `docs/CORRECTIONS.md`, 2 December 2026). The guide's "repeating the substitution a third time cannot be grown
at all" refers to the recorded (refusing) rule and stays true.
**Goals:** G18 checkpoint row added (the gate does not decide the strict tower; every fixed bound fails at a height).
**Assumptions:** A340 (the laying rule's choices) and A341 (the tower, its orders and its pattern as the thing under
test) added; A339 history lines (Theorem 1 covers its joint, layered and strict readings; its fourth, strict up to
forced laws, admits K27, which only laying grows); A341 qualified with the referee (reach is exactly faithfulness only
for targets connected by shared pairs).
**Scaffolds:**
- The laying rule's all-at-once choice, swapped for bounds of one and two per birth: "every height" did not survive,
  so it is about the scaffold. The order of laying was proved immaterial.
- The shape of the relations laid: not swapped (signed knots would be a different law).
- The source of pairs (all knots or born knots only): swapped in the rates, with no run-level flag changed in the part
  read (strict-triple counts do change).
- T7 and its supplied orders: swapped for N7, T7 less one law and K27. The laying rule's reach survived; the layers did
  not, so the reach is about faithfulness and the layers about the pattern.
- PAIR-TOWER's weighting W_pair(b), 49 births and three biases, kept from PAIR-TOWER.
**Basket:** `WIDENING-ROSTERS-20261125-001#1`, `LINKED-UNDER-CAP-20261126-001#1`, `TWO-RECEPTIONS-20261126-001#1`;
taken: `PAIR-TOWER-20261202-001#2` (this study); none of the three is about growth gates, so none was ranked here.
**Advisor:** consulted before the claims were fixed (holes in the lemmas, readings of "needed", the second form, the
controls, the words and the citations; its points folded in, among them Theorem 3 needing only T7 and the word
"implied knot") and at the close for the directions above; both logged in `docs/ADVISOR_HIVEMIND.md`.

## Final report as sent

Sent to the thread on 2 December 2026 at 07:24 UTC.

**Result: the laying rule climbs every height, but it does so by growing anything faithful, and on the strict reading it is the same rule as the refusing one.** The rule lays a knot on each relation the laws already imply. Referee running.

**What holds**
- **Proved:** from one knot it grows the 343-law three-layer stage (294 births, 48 implied knots) and every taller one. The 2,401-law stage was grown as a check. Every crossing is bound at every layer, and each layer reads as the tower one height down.
- **Controls:** a seven-law pattern holding every slot that binds nothing grows to height 3 just as readily, with no layer. The complete pattern K27 gives towers with no law needed at the top.
- **The strict reading:** a laid knot changes no allowed state, so on A339's readings both rules grow the same stages (proved).
- **The cap:** allowing one laid knot per birth grows height 3 but provably not 4. No fixed cap reaches every height, so "every height" rests on the all-at-once scaffold.
- **How often:** under PAIR-TOWER's weighting the two rules share 768 of 900 histories, and stalls are unchanged.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: laying against refusing | **Successful** (referee pending) | Every height proved; strict reading blind to the gate; every cap fails somewhere |
| Local: changing the gate | Practically exhausted | Theorem 1 covers every gate of this family |
| Broader: laws for a tower | Known alternatives | LEAN-THIRD's 190-law stage; other proposals untested |
| Goal: G18 | Obstruction learned | The gate does not decide the strict tower; on T7's blocks no subset of the 49 laws is strict |

**Next step:** Research directions, selected #1. The directions are the advisor's, not mine.

| # | Direction | Payoff | Concreteness |
| --- | --- | --- | --- |
| 1 | Proposal against gate: births on one held distinction, under the registered gate, on the six-law strict pattern | 2/3 (3 if positive) | 3/3 |
| 2 | Recursion as a written law, then strip its ingredients (B338) | 2/3 (3) | 2/3 |
| 3 | Exact search for strict two layers on the 189-law pool | 1/3 (3) | 3/3 |
| 4 | What the rules do with no order supplied | 1/3 (2) | 3/3 |
| 5 | This study's leftovers | 1/3 | 3/3 |
| 6 | Stop: more gates of this family, robust sets past height 5 | 0 | — |

Where I differ from the advisor: it says the obstacle is the shared-pair proposal. For T7 the obstacle is the pattern and the reading, since no rule could grow a strict subset there. Its view holds for the six-law pattern.

**Corrections:** none. **Goals:** G18 checkpoint row added. **Assumptions:** A340 and A341 added; A339 has a new history line. **Scaffolds:** the all-at-once choice was swapped for caps and did not survive, so "every height" is about that scaffold. The patterns were swapped too (N7, K27, T7 less one law): reach survived, the layers did not, so the layers come from the pattern.

[Decision record](https://github.com/jscul/knotlab/blob/main/research/TAKE-UP-20261202-001/decision.md)

*Note after the referee (2 December 2026).* As sent, the report says "growing anything faithful", "every crossing is
bound" and "a seven-law pattern ... that binds nothing", and "on A339's readings both rules grow the same stages". The
referee's fold-in above narrows these: any faithful stage connected by shared pairs; every specified crossing; N7's top
and crossings free though its knots bind; the readings that need each law individually (on A339's fourth reading only
laying grows K27). The control row for T7 less law 4 was wrong (the Block).

*Note (2 December 2026, later).* The report's "For T7 the obstacle is the pattern and the reading, since no rule could
grow a strict subset there" holds for the 49-law pool of T7's substitution only. `STRICT-FORM-20261202-001` grows a
strict two-layer stage under the held-pair rule from a wider pool on T7's blocks (`ONE-HELD-20261202-001`, "How this
fits with STRICT-FORM").
