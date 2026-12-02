# A third layer under the pair rule that breaks every self-forcing set — what stands

`LEAN-THIRD-20261202-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. **Referee pending. Rates
under the registered census code: folded in (57 of 90 runs; the rest cut by the two-hour limit).**

**Answer: yes. Under the pair rule, three layers grow from one knot, and in the layered form.**
- **The headline stage** has 190 laws. It is built from the PAIR-TOWER referee's 40-law two-layer stage, with a full
  seven-law cover under each of its 40 laws, then pruned.
- **It grows from one knot.** Every one of its 190 growth steps reuses a pair of distinctions an earlier knot holds,
  and every prefix passes the registered faithfulness gate.
- **Every crossing stays bound.** It holds all 81 distinctions. All 7 second-layer crossing triples and 40 of the 49
  first-layer ones are bound.
- **The crossings alone bind the layer above.** With only not-all-equal imposed on those 40 first-layer crossings,
  every one of the 7 second-layer crossings is bound. Those 7 alone bind the top, which takes exactly the six unequal
  words.
- **Not every law is needed at the top: 64 of 190 are.**
  - 186 laws are each needed for some crossing. Eight pruning runs over two grown stages end at 190 to 193 laws, with
    4 to 7 laws needed for no crossing (`out/min_*keep*.json`).
  - Each of the other 4 stays for another reason. Three are forced by the 186 needed laws, so a faithful stage holding
    those must hold them (the record's word is a redundant knot). One is kept only because without it the stage would
    not hang together by shared pairs, which growth needs.

**Each layer reads exactly the stage below it** (an argument the advisor gave by hand, checked here). Every
first-layer reading word satisfies the 40 bound crossings, so it is a state of the 40-law stage. Conversely, setting
each block's three distinctions equal to its reading turns any state of the 40-law stage into a state of the 190 laws,
since every kept law sits under one of the 40-law stage's laws. So the first-layer readings take exactly the 40-law
stage's states, 135,232 by the referee's count, not recounted here. By the same argument one layer up, the second-layer
readings take exactly T7's states. The chain one knot, T7, the 40-law stage, the 190-law stage is therefore one stage
read exactly from the next.

Against A339's readings, this is the **layered** form: the middle crossing triples alone bind the top. That is the
three-layer counterpart of the referee's 40-law stage ("bound by its middle triples, 24 of 40 needed at the top"). It
is not the **strict** form, which also needs every law at the top. Nor is it the coordinator's fourth reading, **strict
up to forced laws** (every law needed at the top or forced by the rest; A339): 64 laws are needed at the top and 3
are forced, which leaves 123 that are neither.

| Stage (all grown from one knot under the pair rule) | Laws | Crossings bound (first, second layer) | Crossings alone bind the top | Laws needed at the top | Laws needed for nothing | Registered gate |
| --- | ---: | --- | --- | ---: | ---: | --- |
| From the 40-law stage, layered, pruned (`min_lean_layered_40_3_keep_0`) | 190 | 40 of 49, 7 of 7 | **yes** (both layers) | 64 | 4 (kept by faithfulness or growth) | every prefix |
| From the 40-law stage, layered (`lean_layered_40`, seeds 3, 5 and 7 of 8) | 240 | 40 of 49, 7 of 7 | yes | 39–41 | 91 (seed 3) | sampled prefixes |
| From the 343-law stage, joint (`third3_joint`, seeds 1 to 3 of 4) | 247 | 20–30 of 49, 3–5 of 7 | no | 50–53 | — | every prefix |
| The same, pruned of laws the top does not need (`min_third3_joint_*`, 18 runs) | 158–169 | 11–18 of 49 (seed 0), 3 of 7 | no | 115–140 | — | every prefix (seed 0, three stages) |

**How.** No birth order completes a self-forcing set of laws, meaning a set each of whose laws the others force,
because the gate refuses the prefix before its last law. The plain height-3 tower has 48 such sets. Removing one law
of a set leaves the stage forcing it, so that stage is unfaithful (`out/invalid/` keeps my first attempt, which missed
this; the registered gate caught it). So laws go in pairs or triples that the laws left force none of (`third3.py`).
Forcing only weakens as laws go, so earlier removals stay unforced. When no self-forcing set remains, a backward peel
finds a birth order, and the pair rule checks every step. Pruning then sheds one law at a time while it stays
unforced, the stage stays connected by shared pairs, and the chosen reading holds (`minimize.py`). Groups of the
remaining idle laws cannot go either: the laws that bind force them.

**What else stands.**
- **The layered form's search does not always finish.**
  - On the 40-law stage's upper pool (280 laws), keeping every crossing the pool binds bound, the search finished on
    3 of 8 seeds. On the other 5 it was stuck at an 8-law self-forcing set with no removable pair or triple
    (`out/lean_layered_40.json`).
  - On the 35-law stage's upper pool, 0 of 8 seeds finished (`out/lean_layered_35.json`).
  - The 40-law stage's lower pool binds all 56 crossings, as the built tower does. Keeping all 56 bound, 0 of 8 seeds
    finished, stuck at self-forcing sets of 8, 12 or 16 laws (`out/lean_layered_40_lower.json`). So no stage binding every
    crossing was grown.
  - On the plain 343-law stage, keeping all 56 crossings bound, 0 of 4 seeds finished (`out/third3_crossings_*.json`).
  - In every case "stuck" describes a seeded search, not a proof. Each run draws one self-forcing set, tries groups
    inside it only, and stops at the first set where none passes. A law lying in two such sets cannot be freed by a
    partner from one of them (the advisor). Several runs stopped at zero removals in under a second.
- **The joint reading's layer conditions are easy to keep.**
  - Each middle reading in some bound crossing triple and the top bound: grown on 3 of 4 seeds from the 343. From the
    lean pools (`out/lean_*.json`) it grew on 3 and 4 of 4 from the 35-law stage's upper and lower pools (205 laws), and
    on 1 and 4 of 4 from the 40-law stage's (240 laws).
  - With the top bound alone: 16 of 16.
  - The third kind of pool, which uses the lean stage at both levels at once, does not bind the top (167 and 230
    laws).
  - None of these has every law needed at the top. Pruning leaves 18 to 54 laws that the top does not need, and each is
    kept by a middle reading's cover, by faithfulness or by growth (`why_spare.py`).
- **Growth inside the 343 loses the top** (`out/forward_*.json`). Plain forward growth inside the stage (eleven runs,
  two orderings) reaches 268 to 277 laws on all 81 distinctions with every prefix faithful. It keeps 21 to 38
  first-layer and 0 to 4 second-layer crossings, and never the top.
- **Relabelled covers break faithfulness** (`out/relabel_h2_0_40seeds.json`, `out/relabel_h3_*.json`). Giving each
  cover its own labelling of a shared block's members:
  - at height 2, 37 of 40 stages force relations they do not hold, and the other 3 need only 4 to 16 of 49 laws at the
    top;
  - at height 3, all 40 force relations they do not hold.
- **The strict form of two layers is not found.**
  - None of the relabelled height-2 stages has every law needed at the top.
  - The PAIR-TOWER referee's exact search excludes it on the 49-law stage's blocks.
  - The four-law-cover carriers of LAY-TWO cannot be grown by the pair rule at all: in every 16-law layout no two laws
    share a pair, so no birth after the founder is legal.
- **The advisor's 17-law recursion candidate is not faithful** (`out/rec17.json`). As it predicted, only the upper knot
  is forced by the rest. But with the upper knot laid, the stage still forces nine other three-place relations it does
  not hold, for example on (0, 3, n_2): block members of two different blocks with the third block's new distinction.
  So it cannot be grown, and direction 3 needs a different candidate.
- **Rates under the registered census code** (`census_rates.py`, `out/census_rates_summary.json`; GROW-COUNT's own
  growth loop to its 80-knot cap, read every tenth knot). Every final stage it could compare reproduces the census's
  record (15 of 15, seeds 0 to 9).
  - A first layer (a strict bound triple at some reading) appeared in 30 of 30 runs at bias 0.3, 13 of 14 at 0.6 and
    3 of 13 at 0.9.
  - At 0.9, 10 of the 13 stalled at 4 knots, as 4 of the census's own 10 do.
  - No run had a crossing binding on free readings at any reading with 27 or more distinctions.
  - Not run, cut by the two-hour limit: 16 runs at 0.6 and 17 at 0.9 (each process ran the first seeds of its block
    of six).
  - So under the rule's registered proposal process, two layers did not appear by 80 knots in these 57 runs, and the
    grown three-layer stage above comes from a chosen order, not from that process.

**What was not read or run.**
- The strict form at three layers, beyond the searches above.
- Pools from other two-layer stages.
- The smallest grown three-layer stage of each form.
- Rates of three layers under the rule's own proposal process.
- More than eight seeds for any search.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower: three layers grown from one knot | **Grown in the layered form** (190 laws; the crossings alone bind each layer above; 64 needed at the top; computed, every prefix checked) |
| Tower in the strict form (A339) | Not grown at two layers or three |
| Recursion | Not shown; the advisor's 17-law candidate is not faithful |

## Intuition (not evidence)

A self-forcing set is a closed loop of consequences. Growth can lay all but one of its laws, and then must stop. The
cure is to give up two laws of each loop, one from each of its two interlocking halves (the eight-law sets are two sets
of four laws meeting once each, the literature's Pasch configuration twice over). Then neither of the two is forced by
what remains. The lean start matters because its middle layer is already irredundant: the 40-law stage keeps exactly the
crossings it needs, so breaking the loops below costs no crossing. Starting from the plain substitution's 49 laws, it
costs crossings.

The laws left needed for nothing are a second kind of need. A faithful stage must hold whatever its laws force, and a
grown one must hang together by shared pairs. These are the costs of being grown rather than built, and the strict form
may have to count them.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: a third layer under the pair rule | **Status:** STOP (found, layered form) | 190-law stage, every prefix registered-checked; crossings alone bind each layer above |
| Local direction: the strict tower by growth | Narrowed | Layered reached at three layers; strict not reached at two or three |
| Long-term goal: G18 | Capability gained | A growth law with a faithfulness gate grows three layers when its self-forcing loops are broken and its middle layer starts irredundant |

**Next step:** direction 2 below (an exact search for the strict form), since direction 1 overlaps the coordinator's
study of growth that takes up forced knots (`TAKE-UP-20261202-001`).

The directions are the advisor's (asked at the close, per the owner's rule), with the thread's checks of each.

| # | Direction (the advisor's) | Payoff (likely; positive) | Concreteness | First step → stop | Thread's check |
| --- | --- | --- | --- | --- | --- |
| 1 | G18: a gate that lays the knots a stage forces, against the gate that refuses | 2/3; 3/3 | 3/3 | Search STATES-GROWTH and MANY-VALUED first. Then the registered gate on the 2,401-law stage, and T7 to the third in 20 pair orders with forced knots laid after each birth → a table of gate by height, or the first stage that fails | Overlaps the coordinator's `TAKE-UP-20261202-001`, which grows layers by taking up forced knots. A gate that lays is a different growth law, so it is a comparison for G18 and not a repair of the pair rule. "T7 to the h is faithful at every height" is the advisor's argument and is unchecked beyond height 3 |
| 2 | The strict form as an exact search for a finished stage | 2/3; 3/3 | 3/3 | Replay 20 random pair orders of the 35- and 40-law stages. Then a search over all 27 laws under each of T7's seven crossings (189 laws), adding a clause from each failure → a strict two-layer stage and then three layers, or none, with the clauses as certificate | Its premise checks: a stage with every law needed has no forced law, so any pair-connected order of it is legal, and only the finished stage needs to be found. "Needed at the top" holds for every state, so each candidate costs one solver call per law. The pool is wider than the referee's exclusion, which covered the 49-law stage's blocks. Concreteness 2/3 by this check |
| 3 | Recursion: the readings' history as a history of the same rule | 2/3; 3/3 | 2/3 | Along the 190-law order, record when each of the 47 crossings becomes bound. Check that each shares two readings with one bound earlier, and at which prefixes the readings take exactly the bound crossings' states → one history legal one and two layers up, or the birth where none can be | Now has a footing: each layer of the 190-law stage reads exactly the stage below (checked above). Cheap, since the order and the reader exist |
| 4 | A fourth layer under the refusing gate, and the count of removal steps by height | 1/3; 3/3 | 2/3 | Count removal steps with no reading condition (50 seeds on the 343), then a full cover under each of the 190 laws (1,330 laws) → a four-layer stage, or a count the covers cannot pay | Every finished removal run took 48 steps (343) or 20 (each lean pool), all pairs. That these are invariants is unproved. At 1,330 laws the search for a smallest self-forcing set is too slow as written |
| 5 | All 56 crossings, and no spare law, made exact | 1/3; 2/3 | 3/3 | Try groups across self-forcing sets that share a law, or direction 2's search with "all 56 bound" → a stage or a certificate | The stuck runs try one set at a time (see above), so this is the honest version of the stuck verdicts |
| 6 | Stop | 0/3 | | More seeds of the searches as written; random relabelled covers; the family that copies a majority into a distinction; rates of the 190-law order | Agreed. The advisor also says its 17-law family has no faithful member at all; unchecked |

On the owner's question of what counts as needed, the advisor's view is that a law forced by the others should not
count against "every law needed", and a law kept only for shared pairs should count. Its reasons: deleting a forced law
changes no allowed state, and any faithful stage holding the laws that force it must hold it. A law kept only for
shared pairs restricts states and serves no reading. On that count the 190-law stage has one spare law. Excusing forced
laws would also let the whole substitution tower count at every height under a gate that lays them, which is why the
choice is the coordinator's to make knowingly (A339 stays as it is until then).

**Corrections:** none to earlier claims; one error caught inside the study before it was reported (the one-law
removal), kept in `out/invalid/`.
**Goals:** G18 checkpoint row added.
**Assumptions:** none added; A339's readings are used to name what is met. Open for the coordinator: whether laws
forced by the rest count against "every law needed".
**Advisor:** consulted at the close for the directions and checks (hivemind, 2026-12-02); two of its checks upheld,
the rest unverified.
**Scaffolds:**
- The pair rule "free".
- The 343-law tower stage and the lean pools.
- Removals in pairs and triples from a smallest self-forcing set, and pruning one law at a time, with seeded choices.
- The registered gate.
