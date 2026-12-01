# Which two-layer carriers can births under the meeting rule lay? What stands

`ANY-CARRIER-20261201-001`. An exploratory check, not frozen (`README.md`). Results in `out/`.

> **Referee R1: confirmed with fixes, no Block.** The referee recounts every set and row, and adds a hand proof that
> settles the four-triple middle layer for direct covers of **any** size, and the six-triple layer too.
> - **Every four-law cover has a pair of blocks it seeds itself.** On each of two blocks it supplies the first and second
>   holders of both members it uses. Two covers cannot seed one block, since two pairs among three members meet.
> - **A count limits the laws.** n raw laws on D used members need n ≤ D − 1, by the take count. Four triples use at
>   most 18 members and so allow at most 17 laws, which forces at least three four-law covers; they seed all six
>   blocks, and the fourth triple then has a state with every block majority zero. Six triples allow at most 26 laws
>   and force four four-law covers seeding eight blocks; seven or more triples need at least 28 laws.
> - **The unit is narrowed.** The 12,816 rows are 1,151 distinct carriers under full relabelling.
> - **The wording on grown first layers is narrowed.** The named five-law cover G5 is a sufficient subset in 5,069 of
>   25,456 occurrences in the completed five-form panel.
> - **The controls are narrowed.** The family-only check reads the occupied triples; three layouts were fixed, not 16.
>   The positive control did not finish.
> - **Credit.** The earlier records already held the 8,748 minimal bindings of sizes four to six and the minimal four-
>   and five-law covers. This study adds sizes seven and eight, the 50 classes, and the four-law exclusion.
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2026-12-01.

**Answer: none, within the stated size, and more by the referee's proof.** No stage grown under the registered meeting
rule contains:
- any crossing two-layer carrier built from four-law covers, on any middle layer (computed, every class; and proved by
  the referee's two-block argument);
- any crossing two-layer carrier with direct covers of any size, on a middle layer of four triples or of six or more
  (the referee's proof).

The registered rule is one take per birth with dealing in the next round, either fresh count and any choice of take. It
starts from any start with at most two holders, with any outside laws and any number of rounds. The one middle size left
open for larger covers is five triples.

| Middle layer (minimal binding of the top) | Classes | Rows read (four-law covers, after the take count) | Distinct carriers | Bind the top exactly | Meet the growth conditions | Any direct covers |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Four triples | 1 | 112 | 11 | 112 | 0 | none (the referee's proof) |
| Five triples | 1 | 1,568 | 35 | 1,568 | 0 | **open** for covers of five or more laws |
| Six triples | 15 | 11,136 on five classes; the other ten have none passing the take count | 1,105 | 11,136 | 0 | none (the referee's proof) |
| Seven or eight triples | 33 | none: four-law covers need D ≥ 4m + 1 members, more than 27 | | | | none: at least 28 laws needed |

- **Why the family is finite.** In a four-law cover every used member is held twice, so m covers on D members need at
  least 12m − 2D takes, against at most 4m − 2 (LAY-TWO's Lemma 1, refereed). Hence D ≥ 4m + 1, the 27 read distinctions
  allow m ≤ 6, and within a class the count removes most ways of sharing members (1,811,840 pair-and-parity rows before
  it, 12,816 after).
- **Minimal bindings and minimal covers are one table**, as the advisor noticed: 37,800 minimal sets, 54 / 324 /
  8,370 / 28,728 / 324 of sizes 4 to 8, in 50 classes (`out/minimal.json`; a SAT enumeration gives the same counts,
  `out/minimal_crosscheck.log`). So a four-law cover is the smallest raw cover exactly as a four-triple binding is the
  smallest middle layer.
- **The check is LAY-TWO's search in its weakest one-take setting** (outside laws allowed, any start, FLOOR0). All
  12,816 rows have no solution, and none ran out of time (`out/enumerate4_*.log`). The referee settles 12,243 of them by
  a chronology argument alone and the other 573 by its own solver.
- **Covered as special cases:** LAY-TWO's 16 layouts (five distinct carriers) and its 24-knot carrier.
- **The combined any-cover run on the four-triple layer** (`pasch_any.py`, z3) ended undecided after its hour
  (`out/pasch_any.log`). The question it asked is settled by the referee's proof, not by the run.

**What was not read or run.**
- Covers of five or more laws on the five-triple middle layer: the one case the referee's proof leaves open.
- Joint constructions, where no crossing triple has its own cover, such as the 27-knot carrier.
- Laws outside the 27 read distinctions, and bindings on actual states not forced by crossing triples.
- Other growth settings: two takes (TWO-TAKE), later dealing, starts with a distinction held three times or more.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| A second layer built from four-law covers under the registered meeting rule | **None can be grown**, on any middle layer (computed and proved) |
| A second layer with direct covers of any size | **None** on four, six or more middle triples (the referee's proof); five triples with covers of five or more laws open |

## Intuition (not evidence)

A four-law cover needs two blocks of its own. On each, it supplies the first and second holders of both members it
uses. Two covers cannot both seed one block, since their member pairs meet. A middle layer of four triples has six
blocks for four covers, which need eight. Larger covers cost laws, and the take count allows at most one law fewer than
the members used. So on four triples at least three covers must be four-law ones, and they leave the fourth no block to
seed. The five-triple layer is the one place where the count leaves room. It has nine blocks and allows up to 26 laws,
so five-law covers with members held once could fit there.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: carriers built from four-law covers | **Status:** STOP (none within the stated size; proved by the referee) | 1,151 distinct carriers, every class; the two-block argument |
| Local direction: which direct-cover carriers one take per birth can lay | Narrowed to one case | Five middle triples with covers of five or more laws |
| Long-term goal: G18 | Obstruction learned | Under the registered rule a second layer needs a block seeded by two covers, and none can be |

**Next step:** Research directions. Selected: none. The coordinator takes stock with the owner first.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The five-triple middle layer with covers of five or more laws | 3/3: the last open case of the direct-cover family | 3/3: one middle class; the 26-law bound and the two-block test first, then `roles.py` | Apply the bound and the two-block test → an obstruction, or carriers to check and replay | Proposed (the referee's #1) |
| 2 | The roster's groups and shortness in the two-take conditions (TWO-TAKE's #1) | 3/3 | 2/3 | Encode the groups → a plan the engine follows, or none | Proposed |
| 3 | Complete outside laws under SHORT-TAKES with FLOOR0 (TWO-TAKE's referee) | 3/3 | 2/3 | One bounded completion → a legal history, or the first failed round | Proposed |

**Corrections:** this study's referee folded in (Narrowings on the counting unit, the controls, the wording on grown
first layers and the four-triple run; Not-a-blocks on `bindcheck.py`'s handling of undecided checks, now fixed and
rerun, and on credit; `docs/CORRECTIONS.md`, 2026-12-01).
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A334 (crossing reading), A336 and A338 are used.
**Scaffolds:**
- One take per birth and next-round dealing (A338, A336).
- Four-law covers: the stated size, not a property of the model. The referee's proof removes it on four and six or
  more triples.
- The crossing reading (A334), nine disjoint blocks of three, and direct covers.
- Starts with at most two holders.
**Advisor:** its observation that the two layers use one table (stock-take consultation) is what made the middle layers
enumerable; not consulted again. The referee is the check.
