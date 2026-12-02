# An exact search for the strict form of the tower under the pair rule — what stands

`STRICT-FORM-20261202-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. **Referee pending.
Three layers: running.**

**Answer: yes. The strict form of two layers grows from one knot under the pair rule.**
- **The stage** (`out/strict7_on_on.json`) has 44 laws, drawn from the 189 possible laws under T7's seven crossings
  of blocks, on 27 distinctions.
- **It grows from one knot.** Each of its 43 births after the founder shares a pair with an earlier knot, and every
  one of its 44 prefixes passes the registered faithfulness gate.
- **Its crossings alone bind the top.** It holds all 27 distinctions. Each of the seven crossings is bound by the laws
  under it alone, and the seven crossings alone bind the top (T7), which takes exactly the six unequal words.
- **Every one of its 44 laws is needed at the top.** Without any one of them the top can take an equal word.
- **So it meets A339's strict reading:** the middle crossing triples alone bind the top, and every law is needed at
  the top. That is the built tower's form, which no grown stage had met before. Strict implies the coordinator's
  fourth reading too.
- **The check.** It was found by a solver (`strict7.py`) and checked by separate code written for the purpose: a fresh
  state encoding, a recount of needed laws, pair legality of the order, and the registered gate on every prefix
  (`check44.py`, `out/check44.json`).

**How it was found.** The advisor's direction 1, after this study's first draft.
- Ask that each crossing be bound by the laws under it, as in the built tower. That binding is 64 fixed clauses per
  crossing, one for each state of the crossing's nine distinctions with all three block majorities 0. The clause says
  some chosen law is broken there.
- Write "needed at the top" into the solver with one witness state per law: a state with top word 000 that keeps every
  other chosen law.
- Write connection by shared pairs in as reachability from one founder law, exact up to 188 steps.
- Every model is then a strict stage and "no model" would be a certificate, with nothing learned in rounds.
- Four runs: connection on or off, gate on or off. With connection off, the first model (42 laws) is strict and
  faithful but falls into 5 parts by shared pairs. With connection on, the first model is the 44-law stage, with or
  without the gate. Each answered in one round, in 12 seconds and 4 minutes respectively.

| Stage | Laws | Crossings alone bind the top | Needed at the top | Connected | Registered gate | A339 |
| --- | ---: | --- | ---: | --- | --- | --- |
| **The 44-law grown stage** (`strict7_on_on`) | 44 | yes (each crossing by its own laws) | **44** | yes | every prefix of a pair order | **strict** |
| The 42-law stage without connection (`strict7_off_on`) | 42 | yes (each crossing by its own laws) | 42 | no (5 parts) | passes | strict, not growable by the pair rule |
| The referee's 40-law stage (PAIR-TOWER) | 40 | yes | 24 | yes | every prefix | layered |
| The referee's 35-law stage (PAIR-TOWER) | 35 | no | 35 | yes | every prefix | joint |
| Strict stages from sampling (7) | 28–31 | yes (jointly) | all | no | refused | strict conditions, not faithful |
| Their closures | 33–41 | yes | 16–30 | no | passes | reading d in 5 of 7 |

**What else stands.**
- **Sampling found strict conditions without faithfulness** (`sample2.py`, `closure.py`). Among 12,000 least stages
  binding all seven crossings (deletion in seeded random order), 7 have every law needed at the top (28 to 31 laws).
  - They bind their crossings mostly jointly: in 4 of the 7 no crossing is bound by its own laws alone.
  - The gate refuses all 7: each forces not-all-equal relations on pool triples it does not hold. Adding those as knots
    gives stages the gate accepts (33 to 41 laws), meeting reading d in 5 of 7.
  - None of the 12,000 sampled least stages is connected, strict or not, so the sample says nothing about connection.
  - None of 4,000 least stages kept connected during deletion is strict. At the plain rate a run of 4,000 with none
    has chance about 0.1, so this too is weak.
- **Searches that learned the crossing bindings did not finish.**
  - `strict2.py` learned "needed at the top" from failures and was stopped at 1.6 million clauses.
  - `strict4.py` and `strict5.py` wrote "needed" in and learned only the bindings; both timed out undecided (113,520
    and 169,580 proposals), every proposal failing to bind a crossing.
  - `strict6.py`, the same solver listing strict stages without connection, found none in 50 minutes, though sampling
    meets one about every 12 minutes.
  - The reason, per the advisor: each learned binding clause names at least nine laws, and the solver walks sets that do
    not bind while sampling walks sets that bind. Their silence is no evidence.
- **A 42-law grown two-layer stage from the connected sample** (`out/grown_42.json`). Every prefix passes, and the
  crossings alone bind the top. 30 of its 42 laws are needed at the top and 2 more for a crossing. Of the other 10,
  8 keep it connected, 1 alone holds a distinction and 1 is spare.
- **Least stages binding the top almost never bind all seven crossings** (`sample3.py`, 5,010 samples, none).
- **The 37,800 least direct covers of one crossing** (54 of four laws, 324 of five, 8,370 of six, 28,728 of seven, 324
  of eight) match ANY-CARRIER's count.

**What was not read or run.**
- Three layers (running).
- Whether a strict stage exists whose crossings are bound only jointly, connected and faithful.
- Other tops (ONE-HELD's 1,728 pair-connected seven-law tops).
- The smallest strict grown stage.
- How often the pair rule's own proposal process reaches it.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower in the strict form (A339), two layers | **Grown from one knot under the pair rule** (44 laws; computed, every prefix checked; referee pending) |
| Tower in the strict form, three layers | Running |

## Intuition (not evidence)

The built tower binds each crossing by its own cover, and so does this stage. Asking for that is what made the
search exact. A law is needed at the top when removing it lets one crossing's three majorities agree in a state whose
middle word breaks no other crossing. T7 has eleven such words with top 000, one to three for each crossing (the
advisor). So strictness is a matching condition between each cover and the covers it shares blocks with. Pair sharing
is not against it: the 44-law stage shares pairs freely. My earlier reading, that critical systems avoid shared pairs as
the Fano plane does, is withdrawn: T7 itself is critical for its top and shares six pairs.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: the strict form under the pair rule, two layers | **Status:** found (referee pending); three layers running | 44-law stage, every prefix registered-checked, every law needed at the top |
| Local direction: the strict tower by growth | Reached at two layers | The built tower's form, grown |
| Long-term goal: G18 | Capability gained | The pair rule, a law that asks a shared pair at every birth, can grow the strict form |

**Next step:** three layers by the same method (`strict3l.py`), then the advisor's directions with the thread's checks.

**Corrections:** none to published claims. The first draft's "connection is the obstacle", never committed, is
withdrawn here (the advisor's check).
**Goals:** G18 checkpoint row to be added at the close.
**Assumptions:** none added. The class searched, each crossing bound by its own laws, is a condition of the search,
stronger than A339's strict reading. The stage found meets strict either way.
**Scaffolds:**
- The pool (laws under T7's crossings).
- Each crossing bound by its own laws (a search condition, not a reading).
- The solver's first model (no weighting).
- The registered gate.
