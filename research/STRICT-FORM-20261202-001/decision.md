# An exact search for the strict form of the tower under the pair rule — what stands

`STRICT-FORM-20261202-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. **Three layers: open;
the exact searches ran to their time limits undecided.**

> **Referee R1: confirmed with fixes, two scoped Blocks. The headline stands: the 44-law growth witness meets A339's
> strict reading in full.**
> - **Upheld.** Every one of the 44 single deletions admits top 000 and 111 and frees exactly its own middle crossing.
>   The stage realizes exactly T7's 106 middle words, and of the 84 middle triples only the seven crossings bind. All 44
>   prefixes pass the registered gate itself, and every founder reaches all 44 laws, so every order sharing a pair
>   works. The 12,096 clause memberships of the direct-binding encoding agree with raw states.
> - **Block:** with connection off, `strict7.py` added component clauses after a gate refusal. Such clauses can discard
>   valid solutions: a 37-law static solution refused by the gate produces a clause that cuts 9 of the 24 relabellings
>   of the saved faithful 42-law solution. No run reported a false "no model", but the "certificate" wording was wrong.
> - **Block:** the 4,000 "least stages kept connected" include stages that are not least. In 1,311 a further deletion
>   keeps every crossing, distinction and connection, so none could pass the test of each law's need.
> - **Narrowings:**
>   - The samples are one-pass endpoints, not least stages: 6,484 of 12,000 and 3,072 of 5,010 are least for their
>     binding alone.
>   - The stated deletion criterion is necessary, not sufficient.
>   - The stopped searches' wording.
>   - The three-layer code reads the gate once.
> - **Not a block, credit:** "the first recorded strict two-layer stage under the registered pair rule from a single
>   founder". The built tower grew strict from nine supplied knots, and ONE-HELD's rule, one held distinction per
>   birth, grows strict stages from one founder.
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2026-12-02.

**Answer: the free pair rule admits a faithful order from one knot to a strict 44-law stage on the supplied blocks.**
- **The stage** (`out/strict7_on_on.json`) has 44 laws, drawn from the 189 possible laws under T7's seven crossings
  of blocks, on 27 distinctions.
- **It grows from one knot.** Each of its 43 births after the founder shares a pair with an earlier knot, and every
  one of its 44 prefixes passes the registered faithfulness gate. Every founder reaches all 44 laws, and every order
  that shares a pair works (the referee).
- **Its crossings alone bind the top.** It holds all 27 distinctions. Each of the seven crossings is bound by the laws
  under it alone, and the seven crossings alone bind the top (T7), which takes exactly the six unequal words. The
  middle readings take exactly T7's 106 words.
- **Every one of its 44 laws is needed at the top.** Without any one of them the top can take both equal words, and
  only that law's own crossing is freed.
- **So it meets A339's strict reading:** the middle crossing triples alone bind the top, and every law is needed at
  the top. This is the first recorded strict two-layer stage under the registered pair rule from a single founder.
  Strict implies the coordinator's fourth reading too, with no forced law.
- **The check.** It was found by a solver (`strict7.py`) and checked by separate code written for the purpose: a fresh
  state encoding, a recount of needed laws, pair legality of the order, and the registered gate on every prefix
  (`check44.py`, `out/check44.json`). The referee rechecked it independently.

**How it was found.** The advisor's direction 1, after this study's first draft.
- Ask that each crossing be bound by the laws under it, as in the built tower. That binding is 64 fixed clauses per
  crossing, one for each state of the crossing's nine distinctions with all three block majorities 0. The clause says
  some chosen law is broken there.
- Write "needed at the top" into the solver with one witness state per law: a state with top word 000 that keeps every
  other chosen law. Once the chosen laws bind the top, such a witness exists exactly when the law is needed.
- Write connection by shared pairs in as reachability from one founder law. 188 steps are more than enough: a shortest
  chain has at most 66 (the referee).
- The static clauses then decide direct binding and each law's need at the top, up to member relabelling, with
  connection when it is asked for. Faithfulness is checked afterward. All four saved runs accepted their first proposal.
- Four runs: connection on or off, gate on or off. With connection off, the first model (42 laws) is strict and
  faithful but falls into 5 parts by shared pairs. With connection on, the first model is the 44-law stage, with or
  without the gate. Each answered in one round, in 12 seconds and 4 minutes respectively.

| Stage | Laws | Crossings alone bind the top | Needed at the top | Connected | Registered gate | A339 |
| --- | ---: | --- | ---: | --- | --- | --- |
| **The 44-law grown stage** (`strict7_on_on`) | 44 | yes (each crossing by its own laws) | **44** | yes | every prefix of a pair order | **strict** |
| The 42-law stage without connection (`strict7_off_on`) | 42 | yes (each crossing by its own laws) | 42 | no (5 parts) | passes | strict, not growable by the pair rule |
| The referee's 40-law stage (PAIR-TOWER) | 40 | yes | 24 | yes | every prefix | layered |
| The referee's 35-law stage (PAIR-TOWER) | 35 | no | 35 | yes | every prefix | joint |
| Strict endpoints from sampling (7) | 28–31 | yes (jointly) | all | no | refused | strict conditions, not faithful |
| Their closures | 33–41 | yes | 16–30 | no | passes | reading d in 5 of 7 |

**Three layers: open.**
- **The exact search (`strict3l.py`).**
  - The 44-law stage is put one layer up, with the 27 possible laws under each of its laws: 1,188 laws on 81
    distinctions.
  - Each first-layer crossing must be bound by the laws under it, and each law gets one full witness state: 3.1 million
    clauses.
  - The first solve did not end in 50 minutes, nor, with member exchanges broken, in 7,000 seconds
    (`out/stopped/logs_summary.json`). Undecided.
  - On the first connected model it would read the gate once; a refusal would end the run and leave the question
    open.
- **A narrower class is excluded** (`strict3w.py`, `out/strict3w_unsat.log`).
  - Two extra demands: one first-layer reading word per crossing, shared by all laws under it; and each law's witness
    moving only the members of that crossing's three first-layer blocks, every other block taking its reading on all
    three members.
  - Then the solver finds no stage at all, even without connection or the gate (one round, 133 seconds). The run kept
    no proof.
  - Letting each law choose its own first-layer reading word (`strict3v.py`, the advisor's direction 1(a)) still
    leaves no model (one round, 1,052 seconds; `out/strict3v.json`).
  - The class is sufficient for strictness, not necessary. So a strict three-layer stage above the 44-law stage, if
    one exists, needs a witness that moves members outside its own crossing's three first-layer blocks.
- **By parts** (`strict3p.py`, direction 1(b)). With the full witnesses asked only for the laws under one first-layer
  crossing at a time, all 44 parts have a model, in under 3 seconds each (`out/strict3p_*.json`). So no single
  crossing rules the class out.
- **Crossing by crossing** (`strict3i.py`). Adding the full witnesses one crossing at a time, in an order where each
  new crossing shares a first-layer block with one already added, the first 10 crossings are met together
  (`out/strict3i.json`; solves of up to 168 seconds). The 11th step did not finish within the 50-minute limit.

**What else stands.**
- **Sampling found strict conditions without faithfulness** (`sample2.py`, `closure.py`). Among 12,000 one-pass
  endpoints preserving all 27 distinctions and all seven crossings (deletion in seeded random order), 7 have every law
  needed at the top (28 to 31 laws).
  - They bind their crossings mostly jointly: in 4 of the 7 no crossing is bound by its own laws alone.
  - The gate refuses all 7: each forces not-all-equal relations on pool triples it does not hold. Adding those as knots
    gives stages the gate accepts (33 to 41 laws), meeting reading d in 5 of 7. Here faithfulness after closing
    under the forced relations is guaranteed (the referee).
  - Zero of the 12,000 were connected under this deletion weighting, leaving no connected comparison within the sample.
  - None of 4,000 connection-preserving endpoints was strict. But in 1,311 of them a further deletion preserves all
    crossings, all distinctions and connection, so none could pass the test of each law's need. On the same 4,000
    seeds the plain arm found two strict endpoints.
- **The searches learning the bindings have no terminal verdict.**
  - `strict2.py` learned "needed at the top" from failures. Its last checkpoint counts 1,630,363 clause instances
    through proposal 45,050, at 143.9 seconds.
  - The last classified checkpoints of `strict4.py` and `strict5.py` count 113,520 and 169,580 proposals, and 261,163
    and 346,033 crossing-clause instances.
  - The connection-off listing (`strict6.py`) has an empty log and no saved result.
  - Clause width is a proposed explanation for the timing, not a measured one. A failed crossing breaks at least 12
    pool laws; a direct clause can name nine.
- **A 42-law grown two-layer stage from the connected sample** (`out/grown_42.json`). Every prefix passes, and the
  crossings alone bind the top. 30 of its 42 laws are needed at the top and 2 more for a crossing. Of the other 10,
  8 keep it connected, 1 alone holds a distinction and 1 is spare.
- **Endpoints preserving top binding bound all seven crossings in none of 5,010 samples** (`sample3.py`).
- **The 37,800 least direct covers of one crossing** (54 of four laws, 324 of five, 8,370 of six, 28,728 of seven, 324
  of eight) match ANY-CARRIER's count, confirmed by the referee.

**What was not read or run.**
- Three layers past these limits: the full search, the incremental one past 10 crossings, the advisor's directions 2
  and 3.
- Whether a strict stage exists whose crossings are bound only jointly, connected and faithful.
- The other class of pair-connected seven-law tops (432 labelled patterns); T7's class accounts for the other 1,296.
- The smallest strict grown stage.
- How often the pair rule's own proposal process reaches it.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower in the strict form (A339), two layers | **Grown from one knot under the pair rule** (44 laws; computed, every prefix checked, refereed) |
| Tower in the strict form, three layers | Open: a class with local witnesses has no stage; the exact searches stopped undecided at their limits (10 of 44 crossings' witnesses met together) |

## Intuition (not evidence)

The built tower binds each crossing by its own cover, and so does this stage. Asking for that is what made the
search exact. After a deletion from a directly covered stage, a middle word with equal top that breaks only the deleted
law's crossing must extend to one raw state satisfying every remaining law. At top 000 there are eleven such candidate
middle words, two, one, two, one, one, one and three for the seven crossings. Strictness asks each law to have one.
Pair sharing is not against it: the 44-law stage shares pairs freely. My earlier reading, that critical systems avoid
shared pairs as the Fano plane does, is withdrawn: T7 itself is critical for its top and shares six pairs.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: the strict form under the pair rule | **Status:** STOP (two layers found, refereed; three layers open) | 44-law stage, every prefix registered-checked, every law needed at the top; three layers undecided at the run-time limits |
| Local direction: the strict tower by growth | Reached at two layers | The built tower's form, grown from one knot |
| Long-term goal: G18 | Capability gained | One held pair at each birth suffices for the strict form at two layers |

**Next step:** research directions; the advisor's list below. Its direction 1(a) and the first part of 1(b) are done
here (no stage with a reading word per law; every single crossing has a model; 10 crossings together); what remains
of it is 1(c), the full run with the added clause families.

The directions are the advisor's (asked at the close, per the owner's rule), with the thread's checks of each.

| # | Direction (the advisor's) | Payoff (likely; positive) | Concreteness | First step → stop | Thread's check |
| --- | --- | --- | --- | --- | --- |
| 1 | The 44-law stage's third layer, decided by parts | 2/3; 3/3 | 3/3 | (a) `strict3w.py` with a reading word per law; (b) the full witnesses for the 27 laws under one crossing at a time (44 runs of about 64,000 clauses), then a crossing with its neighbours; (c) the full run with three sound clause families added (first-layer readings keep the other 43 laws; second-layer readings are one of T7's eleven deletion words; each crossing holds five to eight laws) → a part with no model (a certificate, its clauses being a subset of the full formulation's), or a model the gate accepts on every prefix | (a) done: no model (`strict3v.py`). (b) done for single crossings (all 44 have models) and 10 crossings together; the 11th did not finish in 50 minutes. (c) not run. The added families follow from the witness keeping every other cover whole; checked by reading, not run |
| 2 | A regular stage built to extend: P6's form under every crossing on one cyclic labelling | 2/3; 3/3 | 3/3 | Read all 6^7 = 279,936 two-layer stages over T7 (needed at the top, connected, gate), then their third layers with the same six options → a strict connected faithful three-layer stage, or the family excluded | The advisor worked one case by hand (all 42 needed, but 3^k parts by shared pairs) and one change that fails. Unchecked. The 44-law stage's four P6-form covers fit one cyclic labelling (by hand) |
| 3 | Which strict two-layer stages extend | 1/3; 3/3 | 3/3 | `strict7.py on on` with blocking clauses for 20 more models; run 1(b) on each → one extends, or a common core | Rests on a lemma by hand: the upper layers of a strict stage bound crossing by crossing are strict. Not checked |
| 4 | Recursion: the recipe "T7 at round 1, P6 after" handed to SELF-COVER, the odd place as a choice | 2/3; 3/3 | 2/3 | Its readings on 42 and 252 laws, then the odd place set by what #2 finds → a choice rule whose rounds are strict and connected, or a record that the choice must be handed in | SELF-COVER is another thread's study; this would go to it through the coordinator |
| 5 | G18's row as one statement: under the registered gate a stage with every law needed grows from one knot exactly when it is faithful and connected | 2/3; 2/3 | 3/3 | Write the statement and the table of proposal against height, each cell citing a proof or a run | The referee's check supports the two-layer case (every founder and every pair-sharing order of the 44-law stage pass) |
| 6 | Stop | 0/3 | — | More hours of `strict3l.py` as written; wider local classes beyond 1(a); weights; other tops; the smallest strict stage | Agreed; `strict3l.py` ran two hours undecided |

**Corrections:** two Blocks and four Narrowings from the referee, on the search wording and the connected sample, not
the headline; logged in `docs/CORRECTIONS.md` (2026-12-02). The first draft's "connection is the obstacle", never
committed, was withdrawn before commit (the advisor's check).
**Goals:** G18 checkpoint row added.
**Advisor:** consulted twice: after the first draft (its direction 1 found the stage) and at this close (the
directions above). Its checks of the first draft were upheld by the referee; the hivemind logs both.
**Assumptions:** none added. A339's history records the first grown stage meeting strict. The class searched, each
crossing bound by its own laws, is a condition of the search, stronger than A339's strict reading. The stage found
meets strict either way.
**Scaffolds:**
- The pool (laws under T7's crossings).
- Each crossing bound by its own laws (a search condition, not a reading).
- The solver's first model (no weighting).
- The registered gate.
