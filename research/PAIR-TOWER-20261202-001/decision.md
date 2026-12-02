# The pair rule's grown two layers: which laws, how often, and a third layer — what stands

`PAIR-TOWER-20261202-001`. An exploratory check, not frozen (`README.md`). Results in `out/`.

> **Referee R1: confirmed with fixes, two Blocks.** The 49-law growth result and the height-3 obstruction stand, and
> the obstruction is explained by 48 eight-law sets.
> - **Block:** "faithful growth builds only irredundant stages" is false. Later births can make an earlier law
>   redundant: in a sampled history at bias 0.9, a law becomes forced by the others at knot 13. The gate constrains only
>   the prefix before each birth.
> - **Block:** the rates were attributed to the registered census implementation. GROW-COUNT's `census.py` keeps a
>   refused fresh name, and `rates.py` does not, so the two give different histories for 22 of the 30 original seeds.
>   The rates are under the written free rule as implemented here.
> - **Narrowing, the strict rung:** the 3,000 greedy seeds missed two stages. A 35-law stage grown from one knot has
>   every law needed at the top and every block in a bound crossing triple, but its crossing triples alone do not bind
>   the top. A 40-law stage keeps all seven crossings, with every law needed for some crossing and 24 at the top.
>   Requiring both "the crossings alone bind the top" and "every law needed at the top" excludes every pair-connected
>   subset among the subsets of that fixed 49-law stage on its declared blocks. (A wider pool on the same blocks has a
>   strict 44-law stage grown from one knot: `STRICT-FORM-20261202-001`, its referee R1.)
> - **Further narrowings:** the scope of the two-layer zero (stages with 27 or more distinctions; checkpoints), the
>   phrase "needed" (individual deletion), the chance of an order (an upper bound of about 10^-56 to 10^-39 too),
>   credit (the order and its counts were the TWO-STACK referee's), and wording.
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2026-12-02.

**Answer.**
- **Two layers grow from one knot.** Under the pair rule, the substitution tower grows to two layers from one knot, with
  spare laws.
- **Stricter stages grow too.** Smaller stages meeting stricter readings of "every law needed" also grow, and the
  strictest reading is still not met.
- **No two-layer reading in the sample.** In the runs sampled from one knot, a first layer is common and a two-layer
  reading on 27 or more distinctions never appeared.
- **Height three cannot grow.** Repeating the substitution once more gives a stage that cannot be grown in any order.

| Stage (all grown from one knot in a legal order, every prefix faithful under the registered gate) | Laws | Every block in a bound crossing triple | Crossing triples alone bind the top | Laws individually needed at the top |
| --- | ---: | --- | --- | ---: |
| T7, the first layer | 7 | (one layer) | yes | 7 of 7 |
| The substitution tower, height 2 | 49 | yes (7 crossings) | yes | 12 of 49 |
| The referee's 40-law sub-stage | 40 | yes (7 crossings) | yes | 24 of 40; every law needed for some crossing |
| The referee's 35-law sub-stage (checked here independently) | 35 | yes (3 disjoint crossings 036, 147, 258) | **no** (8 words on free readings; the actual states bind it) | **35 of 35** |
| The substitution tower, height 3 | 343 | yes (49 and 7) | yes | 10 of 343; **cannot be grown in any order** |

- **Height 2 (asked 1).** The TWO-STACK referee's order, renamed by first appearance, passes the registered gate at all
  49 knots (48 births), with no illegal step (`out/tower_h2.json`). The advisor's claims check out:
  - the renaming 0,…,8 → 2,8,4,7,0,3,6,5,1 carries the founder-grown seven-law layer onto T7 and its blocks onto the
    three groups;
  - the 49-law stage is T7 substituted into itself;
  - the substituted stage is pair-connected whenever T7 is: change one letter at a time along a pair-sharing order of
    T7, and two group distinctions stay the same.
  The endpoint at height 3 is faithful too, but every birth order has an unfaithful prefix.
- **What the 49 laws do (asked 2)** (`out/spare.json`).
  - **12 at the top:** deleting any one of 12 laws (from six of the seven covers) frees the top while the other 48
    stay.
  - **29 for their crossing:** deleting any one of 29 frees its own crossing triple.
  - **20 for neither:** each of 20 can be deleted while keeping the whole middle relation and the top. The advisor notes
    that the stage is unchanged when the two letters are exchanged, and 18 of these 20 are needed for a crossing of
    that other reading.
  - **A smaller strict stage:** my greedy search (3,000 seeds, 2,498 distinct least subsets) kept only the top bound, so
    it could not find one. The referee's targeted search found the 35- and 40-law stages above.
- **How often (asked 3)** (`out/rates_summary.json`). The weighting is the written free rule as implemented in `rates.py`:
  a held pair uniformly, then an old name uniformly from held distinctions with probability b, else a fresh one. It
  differs from GROW-COUNT's `census.py`, which keeps a refused fresh name. 300 runs from the founder per bias, to 49
  knots, read every seventh knot.

| Closing bias b | First-layer hit by 49 knots | Stalled before 49 | Runs reaching 27 distinctions | Runs with 4 or more compatible crossings | Crossing bindings on stages of 27+ distinctions |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 298 / 300 | 2 | 298 | 0 | 0 |
| 0.6 | 280 / 300 | 20 | 280 | 31 | 0 |
| 0.9 | 99 / 300 | 144 | 15 | 11 | 0 |

  - **Two undersized bindings.** Two runs at b = 0.9 have a crossing binding on free readings, but with 24 and 25
    distinctions, too few for nine blocks. No checked stage with 27 or more distinctions had one.
  - **The zero is a screen on free readings.** A negative screen can miss a binding made by the actual states, as the
    35-law stage shows.
  - **The first-layer counts hold at every birth in these histories,** per the referee's between-checkpoint check.
  - **The one known 49-law order** has a chance between about 10^-112 and 10^-56 (b = 0.3), 10^-111 and 10^-47 (0.6),
    and 10^-120 and 10^-39 (0.9), bounds for that one order only (`out/order_weight_h2.json`, the referee's
    `order_counts.json`).
- **Height 3 (asked 4)** (`out/tower_h3.json`, `out/h3_closed_set.json`, `out/h3_eight_sets.json`).
  - **The finished stage passes.** The whole 343-law stage passes the registered gate and reads three layers.
  - **Why no order works.** The stage contains every choice of one distinction from each of three pairs: 48 sets of
    eight laws (the advisor's explanation, checked), whose union is exactly the 247 laws forced by the others. In such a
    set, any seven force the eighth. So the gate already rejects the prefix before the last law of a set is born, or an
    earlier one.
  - **Scope.** This excludes every order for this stage, and for any stage holding such a set. It does not exclude
    sub-collections of the 343 that break every set, or covers relabelled from one upper law to the next (the
    advisor); those were not tried.
- **The scaffold of the law.**
  - **The meeting rule:** under one take per birth, T7 already has six third-or-later holdings against the five the
    take count allows.
  - **The "open" variant:** with a pair in at most two knots, the height-2 stage is excluded, since 12 of its pairs sit
    in four knots.
  - So the results are about the "free" pair rule.

**What was not read or run.**
- Other first layers the pair rule grows, other substitutions, and sub-collections of the height-3 stage.
- Rates under the census implementation, runs past 49 knots, and screens between checkpoints at b = 0.3 and 0.6
  (8,729 stages).
- The minimum size of a stage like the 35-law one; the frequency of the 35- and 40-law stages.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower, second layer, by growth | **Grown with every law needed at the top** (35 laws, the referee; checked here) when the top may be bound by the actual states; with the middle crossings alone binding the top and every law needed, not found among the subsets of the 49-law stage on these blocks; a wider pool has one (`STRICT-FORM-20261202-001`) |
| Tower, third layer, by repeating this substitution | **Impossible** (proved: 48 eight-law sets) |
| Recursion | Not shown |

## Intuition (not evidence)

The gate forbids a stage from forcing a relation it does not hold, at the moment of each birth. Four laws meeting once
each, on two distinctions from each of three groups, appear twice in eight laws, and any seven of those force the
eighth. Two letters of substitution cannot build that pattern, and three always do. Growth therefore refuses the third
copy of the substitution, while a stage that forces nothing it lacks at each birth can still grow redundancy later.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: the pair rule's tower | **Status:** STOP | Height 2 confirmed, with smaller strict stages (the referee); height 3 by repetition impossible |
| Local direction: a tower by the pair rule | Continue (bounded) | A third layer avoiding the eight-law sets is untried |
| Long-term goal: G18 | Obstruction learned | Faithful growth refuses stages whose laws force one another; the substitution makes them at height 3 |

**Next step:** research directions from the advisor (Fable 5.2, consulted after the close; its own table and ratings):

| # | Direction (the advisor's) | Payoff (expected; positive) | Concreteness | First step → stop when |
| --- | --- | --- | --- | --- |
| 1 | Three layers with every eight-law set broken | 2/3; 3/3 | 3/3 | Remove one law of each parity from each of the 48 sets, keeping the 49 and 7 crossings and the top bound; test with the fast gate; peel the rest; else relabel covers per upper law → a legal order of a three-layer stage, or a stuck peel on a non-eight-law set, or every removal loses a layer |
| 2 | G18: a gate that refuses, against a gate that lays the knots a birth forces | 2/3; 3/3 if every height | 3/3 | Add the forced laws to each prefix of the height-3 order and run the gate; then test whether the 2,401-law stage is faithful → a table of rules by height |
| 3 | Recursion: a law that lays a cover for a knot already born (B338) | 2/3; 3/3 | 2/3 | The advisor's 17-law stage (T7 plus three knots per block and one upper knot) by SAT → a law whose prefixes are faithful through three letters, or the first refusal |
| 4 | A339: "needed" under both readings of the 49-law stage | 1/3; 2/3 | 3/3 | Rerun part A with blocks formed by the other letter, with the referee's report → one sentence for the standard |
| 5 | G17: the registered process itself to its 80 knots | 1/3; 2/3 | 3/3 | `census.py`'s own `grow` at 0.6 and 0.9, reading every stage → a share by bias, or a bound |
| 6 | Stop: more greedy subsets, one order's exact weight, B339's 64-law run, the one-take leftovers | 0/3 | | |

**The thread's checks of the advisor's answer.**
- **Upheld, computed:** the 48 eight-law sets and their union, exactly the 247 forced laws (`out/h3_eight_sets.json`).
- **Upheld, also found by the referee:** the rates' census difference, and the scope of "height 3 impossible".
- **Upheld, by the referee's counterexample:** "only irredundant stages" is too strong.
- **Its point 8 (no file showing the whole height-3 stage faithful) is fixed** in `out/h3_eight_sets.json`.
- **Not checked:** the 17-law recursion candidate, the claim that any pair-connected substitution of three covers holds
  an eight-law set, and the letter-exchange reading of the 20 laws.
- **Note on direction 4:** the referee's 35- and 40-law stages already answer part of it.

**Corrections:** two made today in this line:
- the guide and G18 said two layers from a small start were "not shown" (Narrowing, made at the start);
- this study's referee fold-in: two Blocks and narrowings, including the guide's "with every law needed", which the
  35-law stage now meets under one reading.
See `docs/CORRECTIONS.md`, 2026-12-02.
**Goals:** G18 checkpoint row added and corrected.
**Assumptions:** A339 added, and narrowed to name the readings of "needed". Backlog B338 and B339 added.
**Scaffolds:**
- The pair rule "free", tested against "open" and the meeting rule.
- T7 and its repeated substitution.
- The weighting as implemented (not the census code).
- 49 knots and the three biases.
- The crossing screen on free readings.
**Advisor:** its direction 1 and claims were checked above; its next directions are its own.
