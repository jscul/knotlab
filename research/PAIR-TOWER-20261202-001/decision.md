# The pair rule's grown two layers: which laws, how often, and a third layer — what stands

`PAIR-TOWER-20261202-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. **Referee pending.**

**Answer.** The pair rule grows two layers from one knot, with spare laws, and its tower stops there.
- **Height 2 confirmed.** Under the rule's registered gate, a legal birth order from the founder lays the 49-law stage
  with every prefix faithful. The stage binds all seven crossing triples and the top to exactly the six unequal words.
- **Spare laws.** Only 12 of the 49 laws are needed at the top. 29 hold their own crossing triple, and 20 are needed
  for neither. No smaller stage meeting the strict standard (A339) turned up.
- **Rare.** A first layer appears in most runs from one knot, but no run reached a real two-layer reading, and the
  one known order has a chance of at least 10^-112 to 10^-120 depending on the closing bias.
- **Height 3 proved impossible.** The substitution stage reads three layers but cannot be grown in any order: 247 of
  its laws are each forced by the other 246, so the rule's gate refuses every order before the set is complete.

| Height | Laws / distinctions | Reads | Needed at the top | A legal order with every prefix faithful |
| --- | --- | --- | ---: | --- |
| 1 (T7) | 7 / 9 | one layer, top exactly six words | 7 of 7 | yes (the founder run) |
| 2 | 49 / 27 | 7 crossing triples bound, top exactly six words; within-block triples free | 12 of 49 | **yes** (all 49 prefixes, registered gate) |
| 3 | 343 / 81 | 49 and 7 crossing triples bound, top exactly six words; within-block free | 10 of 343 | **no** (proved: a closed set of 247 mutually forced laws) |

- **Rerun (asked 1).** My pair order from the founder passes the registered gate at all 49 prefixes, with no illegal
  step (`out/tower_h2.json`). This is a different order from the referee's; its gate was a crossing-triple proxy. The
  advisor's claims check out:
  - the renaming 0,…,8 → 2,8,4,7,0,3,6,5,1 carries the founder-grown seven-law layer onto T7 and its blocks onto the
    three groups (computed);
  - the 49-law stage is T7 substituted into itself (by construction);
  - pair order survives substitution: the stage at every height has an order in which each law shares a pair with an
    earlier one (computed to height 3; in general, two laws with one word letter equal and the other letters' T7 laws
    sharing a pair share a pair, so the substituted stage is pair-connected whenever T7 is).
  What does not survive is faithfulness at height 3.
- **What the laws do (asked 2)** (`out/spare.json`, part A). Of the 49 laws:
  - 12 are needed at the top, from six of the seven covers;
  - 29 are needed for their own crossing triple;
  - 20 are needed for neither;
  - deleting any one leaves the stage faithful.
  So the stage holds the binding with redundancy: a cover's laws hold its triple, and the other covers' laws on shared
  blocks back it up.
  Searching for a smaller stage meeting the strict standard: 3,000 randomised greedy least sets were found (30 to 37
  laws, each binding the top, with no law removable without unbinding the top or dropping a read distinction). None keeps every block in a bound crossing triple; 76 have a pair
  order passing the gate. So no smaller grown two-layer stage with every law needed was found within this search
  (`out/spare.log`).
- **How often (asked 3)** (`out/rates_summary.json`). The weighting is W_pair(b), the rule's registered proposal process,
  with 300 runs from the founder per closing bias, to 49 knots.

| Closing bias b | First layer by 49 knots | First seen (knots) | Two-layer reading | Stalled before 49 knots |
| --- | ---: | --- | ---: | ---: |
| 0.3 | 298 / 300 | mostly 14 to 28 | 0 | 2 |
| 0.6 | 280 / 300 | mostly 14 to 28 | 0 | 20 |
| 0.9 | 99 / 300 | 14 to 49 | 0 | 144 |

  "First layer" here means the stage contains a strict bound triple (the containment reading). Two runs at b = 0.9
  have a crossing binding on free readings at 49 knots, but with 24 and 25 distinctions, fewer than the 27 a two-layer
  reading needs. They are not two-layer readings of those stages. The one known 49-law order has a chance of at least
  10^-112.3, 10^-110.7 and 10^-120.3 under b = 0.3, 0.6 and 0.9 (`out/order_weight_h2.json`; a lower bound only).
- **Height 3 (asked 4)** (`out/tower_h3.json`, `out/h3_closed_set.json`, `out/peelorder_h3_0.json`).
  - The whole 343-law stage passes the registered gate and reads three layers.
  - Of its laws, 247 are each implied by the other 246 of those 247. In any birth order the 247 are born one by one,
    and once all but one are present the stage forces the missing one on distinctions it already holds. That is an
    extra three-place bond, so the gate refuses the birth that completes it.
  - The backward search confirms it: it removes the 96 laws not forced and stops at exactly those 247.
  - At height 2 no law is forced by the others, which is why every order there passes.
- **The scaffold of the law.**
  - Under the meeting rule (one take per birth), T7 itself has six third-or-later holdings against the five the take
    count allows, so not even the first layer of this tower lies in a meeting-rule stage.
  - Under the rule's variant "open" (a pair in at most two knots), the height-2 stage is excluded: 12 of its pairs sit
    in four knots.
  - So the two-layer result is about the "free" pair rule, not about growth in general.

**What was not read or run.**
- Other first layers the pair rule grows besides T7, and substitutions of one cover into a different one.
- Runs past 49 knots, closing biases other than the registered three, and the "open" and "disc" rules' own rates.
- A two-layer stage with every law needed, outside the greedy subsets of this stage.
- An exact chance of the 49-law order (only a lower bound).

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower, second layer, by growth | **Shown with spare laws** under the pair rule (one legal order, rare under its own weighting); with every law needed (A339), not shown |
| Tower, third layer, by this substitution | **Impossible** under the pair rule (proved) |
| Recursion | Not shown; the substitution that builds the tower is ours, and growth refuses it at height 3 |

## Intuition (not evidence)

Faithfulness forbids a stage from forcing a relation it does not hold. Substitution makes a law's own cover appear
inside every larger structure that reads it. At height 2 that redundancy stays below the line: each law is still free
given the rest. At height 3 the copies overlap enough that 247 laws each follow from the others. A grown stage must lay
each of those before its consequences arrive, and a set that forces every member of itself has no last member to lay.
The literature's name for a set of statements each derivable from the others is a dependent (non-irredundant) axiom
system. Growth under faithfulness can only build irredundant stages, while the substitution tower stops being
irredundant at height 3.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: the pair rule's grown two layers and a third | **Status:** STOP | Height 2 confirmed and its spare laws named; height 3 proved impossible by this substitution |
| Local direction: a tower by the pair rule | Narrowed | Two layers with spare laws, rare; three not by substitution |
| Long-term goal: G18 | Obstruction learned | Faithful growth builds only irredundant stages; the substitution tower is not irredundant at height 3 |

**Next step:** research directions from the advisor (consulted after the close; table below).

**Corrections:** one, made at the start: lesson 12.3 and G18 said two layers from a small start were "not shown"; a
recorded law grows them with spare laws (Narrowing, `docs/CORRECTIONS.md`, 2026-12-02).
**Goals:** G18 checkpoint row added.
**Assumptions:** A339 added (the tower rung's standard: every law of the stage needed). Backlog B338 (recursion as a
property of a law) and B339 (old shared distinctions per birth, by height) added for the advisor's directions 2 and 3.
**Scaffolds:**
- The pair rule "free" (GROW-COUNT), tested against "open" (excluded at height 2) and the meeting rule (excluded at
  height 1).
- T7 as the first layer substituted into itself; other grown first layers not tried.
- The registered biases and 49 knots; the containment reading of "first layer".
**Advisor:** its direction 1 and claims were checked (above); consulted again after the close for the next directions.
