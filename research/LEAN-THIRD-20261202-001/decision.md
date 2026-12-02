# A third layer under the pair rule that breaks every self-forcing set — what stands

`LEAN-THIRD-20261202-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. Rates under the
registered census code: folded in (57 of 90 runs; the rest cut by the two-hour limit).

> **Referee R1: confirmed with fixes, one Block.** The 190-law order grows three layers from one knot: all 190
> prefixes pass the registered gate itself, and an independent gate accepts all 15,886 prefixes of the 75 saved
> three-layer orders.
> - **Block:** the unqualified "layered form". A339's layered reading also asks every law to be needed for some
>   crossing, and four laws of the 190 can each go without freeing any crossing. The stage binds layer by layer **with
>   four crossing-spare laws**. The 247-law stages are "a bound top and complete middle coverage, with top-spare laws",
>   not the joint form. No prefix of any recorded order meets any full A339 reading, the fourth included.
> - **Narrowings:**
>   - 47 crossings of the 280-law pool are kept, not "every crossing".
>   - The pruning counts.
>   - "Groups of idle laws cannot go": 0 of 474 groups pass, for several reasons.
>   - "A smallest self-forcing set" means an inclusion-minimal one.
>   - The stuck searches are stops inside one selected set: other sets allow steps.
>   - Two laws in the same two eight-law sets can go together.
>   - A 12-law self-forcing set can remain after all 48 eight-law sets are broken.
>   - The removal argument in the code's notes.
>   - The lean start's role.
>   - The relabelling counts.
>   - The four-law-cover carriers also fail by forcing, not only for want of shared pairs.
>   - The endpoint shortcut for the strict form needs a faithful endpoint.
> - **Not a block:** `rec17.py` tested no insertion orders; the direct state count settles the candidate.
> - **Upheld and strengthened:** each layer reads exactly the stage below. The first-layer readings take exactly 135,232
>   words and the second-layer readings exactly 106. Of all 729 possible first-layer crossings, only the 40 are bound.
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2026-12-02.

**Answer: under the pair rule three layers grow from one knot, binding layer by layer, with four laws spare for every
crossing.**
- **The headline stage** has 190 laws. It is built from the PAIR-TOWER referee's 40-law two-layer stage, with a full
  seven-law cover under each of its 40 laws, then pruned.
- **It grows from one knot.** All 190 prefixes pass the registered faithfulness gate, and each of the 189 births after
  the founder reuses a pair of distinctions an earlier knot holds.
- **It keeps its pool's crossings.** It holds all 81 distinctions. All 47 crossings bound in the 280-law pool stay
  bound: all 7 at the second layer and 40 of the 49 at the first.
- **The crossings alone bind the layer above.** With only not-all-equal imposed on those 40 first-layer crossings,
  every one of the 7 second-layer crossings is bound. Those 7 alone bind the top, which takes exactly the six unequal
  words.
- **Not every law is needed at the top: 64 of 190 are.**
  - 186 laws are each needed for some crossing. Eight pruning runs over two grown stages end at 190 to 193 laws, with
    4 to 7 laws needed for no crossing (`out/min_*keep*.json`).
  - Each of the other 4 stays for another reason. Three are forced by the 186 needed laws, so a faithful stage holding
    those must hold them (the record's word is a redundant knot). One is kept only because without it the stage would
    not hang together by shared pairs, which growth needs.

**Each layer reads exactly the stage below it** (the advisor's argument by hand, confirmed by the referee).
- Every first-layer reading word satisfies the 40 bound crossings, so it is a state of the 40-law stage.
- Conversely, set each block's three distinctions equal to its reading. That turns any state of the 40-law stage into a
  state of the 190 laws, since every kept law sits under one of the 40-law stage's laws.
- So the first-layer readings take exactly the 40-law stage's 135,232 states. By the same argument one layer up, the
  second-layer readings take exactly T7's 106 states.
- The chain one knot, T7, the 40-law stage, the 190-law stage is one stage read exactly from the next.

Against A339's readings, the stage binds the layers through their crossings, with four laws spare for the crossings. It
is not the **layered** form: that reading also asks every law to be needed for some crossing. It is not the **strict**
form, which asks every law to be needed at the top, nor the coordinator's fourth reading, **strict up to forced laws**:
64 laws are needed at the top and 3 are forced, which leaves 123 that are neither.

| Stage (all grown from one knot under the pair rule) | Laws | Crossings bound (first, second layer) | Crossings alone bind the top | Laws needed at the top | Laws needed for no crossing | Registered gate |
| --- | ---: | --- | --- | ---: | ---: | --- |
| From the 40-law stage, binding through the crossings, pruned (`min_lean_layered_40_3_keep_0`) | 190 | 40 of 49, 7 of 7 | **yes** (both layers) | 64 | 4 (3 forced, 1 kept for shared pairs) | every prefix |
| From the 40-law stage, binding through the crossings (`lean_layered_40`, seeds 3, 5 and 7 of 8) | 240 | 40 of 49, 7 of 7 | yes | 39–41 | 91 (seed 3) | sampled prefixes |
| From the 343-law stage, top bound and middle covered (`third3_joint`, seeds 1 to 3 of 4) | 247 | 20–30 of 49, 3–5 of 7 | no | 50–53 | — | every prefix |
| The same, pruned of laws the top does not need (`min_third3_joint_*`, 18 runs) | 158–169 | 11–20 of 49, 3–4 of 7 (seed 0: 11, 18 and 14, and 3) | no | 115–140 | — | every prefix (seed 0, three stages) |

**How.**
- A self-forcing set of laws is a set each of whose laws the others force. The plain height-3 tower has exactly 48
  eight-law self-forcing sets. From one knot an accepted stage can hold at most six laws of one of them.
- Removing exactly one law of an intact self-forcing set leaves the stage forcing it, so that stage is unfaithful.
  `out/invalid/` keeps my first attempt, which tested against too few absent laws; the registered gate caught it.
- So laws go in pairs or triples that the laws left force none of (`third3.py`). A sub-collection of the faithful
  343-law stage passes the gate exactly when it forces no omitted law on distinctions it holds, and forcing only weakens
  as laws go. So earlier removals stay unforced.
- When the greatest self-forcing set is empty, a backward search tries to build an order that shares a pair at every
  birth. The order it exhibits, checked under the gate, is the growth certificate.
- Pruning then sheds one law at a time while it stays unforced, the stage stays connected by shared pairs, and the
  chosen condition holds (`minimize.py`).
- No simultaneous removal of the headline's individually spare laws keeps faithfulness, connection and the readings.
  Across the eight prunings, none of 474 groups passed: in 424 a removed law stays forced, and the others lose a binding
  or come apart (the referee).

**What else stands.**
- **Searches that keep every crossing of the pool did not always finish.**
  - On the 40-law stage's upper pool (280 laws), keeping all 47 of its crossings bound, the search finished on 3 of 8
    seeds. On the other 5 it exhausted the groups of two or three laws inside the inclusion-minimal eight-law set it had
    selected (`out/lean_layered_40.json`).
  - On the 35-law stage's upper pool, 0 of 8 seeds finished (`out/lean_layered_35.json`).
  - The 40-law stage's lower pool binds all 56 crossings, as the built tower does. Keeping all 56 bound, 0 of 8 seeds
    finished, stopped at self-forcing sets of 8, 12 or 16 laws (`out/lean_layered_40_lower.json`).
  - On the plain 343-law stage, keeping all 56 crossings bound, 0 of 4 seeds finished (`out/third3_crossings_*.json`).
  - So no stage binding all 56 crossings was grown. But these are stops of a seeded search inside one selected set,
    not proofs. The referee found that at each of the four full-pool stops, other eight-law sets allow a removal that
    keeps the top, all 56 crossings and faithfulness (68 to 85 such pairs per stop).
  - A group that removes exactly one law of a self-forcing set leaves that law forced. But two laws can lie in the same
    two eight-law sets and go together, and a 12-law self-forcing set can remain after all 48 eight-law sets are broken.
- **Searches that keep only the top and the middle readings' cover finish easily.**
  - Each middle reading in some bound crossing triple and the top bound: grown on 3 of 4 seeds from the 343. From the
    lean pools (`out/lean_*.json`) it grew on 3 and 4 of 4 from the 35-law stage's upper and lower pools (205 laws), and
    on 1 and 4 of 4 from the 40-law stage's (240 laws).
  - With the top bound alone: 16 of 16.
  - The third kind of pool, which uses the lean stage at both levels at once, does not bind the top (167 and 230
    laws).
  - None of these has every law needed at the top. Of the 158 to 169 laws left after pruning, 22 to 50 can each go
    without freeing the top (the referee's count). Each is kept by a middle reading's cover, by faithfulness or by
    growth (`why_spare.py`).
- **Growth inside the 343 loses the top** (`out/forward_*.json`). Plain forward growth inside the stage (eleven runs,
  six in random order and five preferring to complete a cover) reaches 268 to 277 laws on all 81 distinctions with
  every prefix faithful. It keeps 21 to 38 first-layer and 0 to 4 second-layer crossings, and never the top.
- **Relabelled covers break faithfulness** (`out/relabel_h2_0_40seeds.json`, `out/relabel_h3_*.json`). Giving each
  cover its own labelling of a shared block's members:
  - at height 2, 37 of 40 stages force relations they do not hold; the 3 faithful ones have 12, 13 and 16 laws needed
    at the top (4 to 16 across all 40);
  - at height 3, all 40 force relations they do not hold.
- **The strict form of two layers is not found.**
  - None of the relabelled height-2 stages has every law needed at the top.
  - The PAIR-TOWER referee's exact search excludes it among subsets of the 49-law pool on its declared blocks.
  - The four-law-cover carriers of LAY-TWO cannot be grown by the pair rule. In each of the 16 layouts no two laws
    share a pair, so no birth after the founder is legal. Each four-law cover also forces the other four laws on the
    same three pairs, which rules out holding one even with births from outside (the referee).
- **The advisor's 17-law recursion candidate is not faithful** (`out/rec17.json`).
  - As it predicted, only the upper knot is forced by the rest.
  - But with the upper knot laid, the stage still forces nine other three-place relations it does not hold. One is on
    (0, 3, n_2): block members of two different blocks with the third block's new distinction.
  - On (0, 3, 11) the six allowed words include both equal words, so no faithful stage containing it exists.
  - `rec17.py` tested no insertion orders (its traversal reached only seven laws); the direct state count settles the
    candidate. Direction 3 needs a different candidate.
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
- A full A339 reading at three layers, beyond the searches above.
- Pools from other two-layer stages.
- The smallest grown three-layer stage of each form.
- Rates of three layers under the rule's own proposal process.
- More than eight seeds for one backward-removal pool and mode.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower: three layers grown from one knot | **Grown, binding layer by layer, with four crossing-spare laws** (190 laws; the crossings alone bind each layer above; 64 needed at the top; computed, every prefix checked, refereed) |
| Tower in a full A339 reading | Not met at three layers by any recorded order; strict not grown at two layers or three |
| Recursion | Not shown; the advisor's 17-law candidate is not faithful |

## Intuition (not evidence)

A self-forcing set is a closed loop of consequences. Growth from one knot can lay at most six laws of an eight-law loop.
Removing two laws of each loop, one from each of its two interlocking halves, leaves neither forced by what remains. The
eight-law sets are two sets of four laws meeting once each, the literature's Pasch configuration twice over. But a pair
that breaks one loop can still be forced through another, so the whole remainder has to be checked. A 12-law loop can
survive after every eight-law loop is broken.

On where to start: three of eight runs on the 40-law stage's upper pool kept its 47 crossings to the end. None of the
four runs that started from all 343 laws kept all 56. That points to the lean start, but shows neither that it is
needed nor that the plain start must lose crossings.

The laws left needed for no crossing are a second kind of need. A faithful stage must hold whatever its laws force, and
a grown one must hang together by shared pairs. These are the costs of being grown rather than built.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: a third layer under the pair rule | **Status:** STOP (found, with spare laws) | 190-law order, every prefix registered-checked; crossings alone bind each layer above; four crossing-spare laws |
| Local direction: the strict tower by growth | Narrowed | No full A339 reading met at three layers on the recorded orders; strict not reached at two or three |
| Long-term goal: G18 | Capability gained | The pair rule admits this three-layer construction once its self-forcing sets are broken |

**Next step:** direction 2 below (an exact search for the strict form, `STRICT-FORM-20261202-001`), since direction 1
overlaps the coordinator's study of growth that takes up forced knots (`TAKE-UP-20261202-001`).

The directions are the advisor's (asked at the close, per the owner's rule), with the thread's checks of each.

| # | Direction (the advisor's) | Payoff (likely; positive) | Concreteness | First step → stop | Thread's check |
| --- | --- | --- | --- | --- | --- |
| 1 | G18: a gate that lays the knots a stage forces, against the gate that refuses | 2/3; 3/3 | 3/3 | Search STATES-GROWTH and MANY-VALUED first. Then the registered gate on the 2,401-law stage, and T7 to the third in 20 pair orders with forced knots laid after each birth → a table of gate by height, or the first stage that fails | Overlaps the coordinator's `TAKE-UP-20261202-001`, which grows layers by taking up forced knots. A gate that lays is a different growth law, so it is a comparison for G18 and not a repair of the pair rule |
| 2 | The strict form as an exact search for a finished stage | 2/3; 3/3 | 3/3 | Replay 20 random pair orders of the 35- and 40-law stages. Then a search over all 27 laws under each of T7's seven crossings (189 laws), adding a clause from each failure → a strict two-layer stage and then three layers, or none, with the clauses as certificate | The shortcut needs a faithful endpoint, a pair-sharing order and every law needed at the top. Under those, deletion keeps the endpoint's witnesses for every unlisted word, and no omitted law is forced (the referee). Concreteness 2/3 by this check |
| 3 | Recursion: the readings' history as a history of the same rule | 2/3; 3/3 | 2/3 | Along the 190-law order, record when each of the 47 crossings becomes bound. Check that each shares two readings with one bound earlier, and at which prefixes the readings take exactly the bound crossings' states → one history legal one and two layers up, or the birth where none can be | Has a footing: each layer of the 190-law stage reads exactly the stage below (refereed). Cheap, since the order and the reader exist |
| 4 | A fourth layer under the refusing gate, and the count of removal steps by height | 1/3; 3/3 | 2/3 | Count removal steps with no reading condition (50 seeds on the 343), then a full cover under each of the 190 laws (1,330 laws) → a four-layer stage, or a count the covers cannot pay | Every finished removal run took 48 pair removals (343) or 20 (each lean pool), 912 pairs and no triples in all. That these are invariants is unproved |
| 5 | All 56 crossings, and no spare law, made exact | 1/3; 2/3 | 3/3 | Try groups across self-forcing sets that share a law, or direction 2's search with "all 56 bound" → a stage or a certificate | The referee found steps from other sets at every full-pool stop, so the stops say little |
| 6 | Stop | 0/3 | | More seeds of the searches as written; random relabelled covers; the family that copies a majority into a distinction; rates of the 190-law order | Agreed. The advisor also says its 17-law family has no faithful member at all; unchecked |

On what counts as needed: under the fourth reading, recorded in A339, the 190-law stage has 123 laws neither forced nor
needed at the top. The plain repeated substitution has 37 such laws at height two and 86 at height three (the referee).

**Corrections:** one Block and several Narrowings from the referee, folded in here and logged in `docs/CORRECTIONS.md`
(2026-12-02). One error was caught inside the study before it was reported (the one-law removal), kept in
`out/invalid/`.
**Goals:** G18 checkpoint row added and corrected.
**Assumptions:** none added. A339's history records this stage under its readings, with the fourth reading's separate
verdict (neither).
**Advisor:** consulted at the close for the directions and checks (hivemind, 2026-12-02). Two of its checks were upheld
by me and by the referee: the exact readings and the forced idle laws. The rest are unverified.
**Scaffolds:**
- The pair rule "free".
- The 343-law tower stage and the lean pools.
- Removals in pairs and triples from an inclusion-minimal self-forcing set, and pruning one law at a time, with seeded
  choices.
- The registered gate.
