# A junction of four knots carries the history's ring; the table and the law cannot see it

**Result.** At every junction where four knots (rules) form one block, the history supplies exactly one cyclic order of
the four, a ring along the spent names that join them (proved by the referee). The free-fermion matrix of SHARING-LINKS
turns such a junction into a ring, but the ring it makes is whatever order its places are listed in; listing them in the
history's order makes the two agree, and then the one pairing that costs a second bit is the one whose sides interleave
around the history's ring: the sign as the cost of reordering, at a junction. The missing table cannot give the ring
(histories with rings on different pairings share one table), and since the law's legality, the chance of each named
pair and the next table are functions of the missing table alone, no later payment can ever read it (narrowed after the
closing advice; see below). Witness counts, which the law does not read,
do: by an exact rule, the ring's pairing has the highest witness rank when the doubled link lies on the ring and the lowest
when it is the chord. At junctions of five knots the history gives one ring, two, or none.

[Question and results](order.md) · [Preregistration](preregistration.md) · [Referee](referee-R1/report.md) ·
[Advisor's closing answer](advisor_close_answer.md) · predecessor [SHARING-LINKS](../SHARING-LINKS-20261217-001/decision.md)

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — does the law's own data fix a junction's order? | **Status:** Successful | The history gives exactly one ring at every four-knot junction; the table and the law's growth cannot see it |
| Local direction — rings at junctions from the free-fermion matrix | Continue through the history | The ring is real in the history and in witness counts, invisible to the law |
| Broader exploration — readings that keep the history's links | Searching | Counting full allowed states, and laws whose tables keep their links, are untested |
| Long-term goal — G1 Space from a law (premise: distance is the only form of information) | Obstruction learned | Under this law, an order the history makes never reaches what growth can read |

The attempt leaves untested the merged junction of four branches without a block of four, and junctions of six or more
rules. The bridge to G1 that remains is a count the law's own states make, rather than a matrix the construction lists.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The count that keeps the links: count each full allowed state once and take agreements minus disagreements between two living names | 2/3 — Substantial | 3/3 — Ready | Pair counts from the witness counts in the seven 20-name states, against the advisor's predicted totals and values → stop if a number differs, or if two histories with different links share one pair-count matrix | Selected · started |
| 2 | What the links compose into: closed two-fold weaves on each block (the literature's sphere kind) rather than rings through every rule | 1/3 — Incremental | 3/3 — Ready | List them for every block at 20 to 28 names, then the advisor's seven-rule history → stop at a block of six or fewer rules with none | Alternative · deferred |
| 3 | A law whose missing table keeps its links | 2/3 — Substantial | 2/3 — Testable | On the links of draws 3 and 4, vary the rule over the 512 sets of allowed weights → which tables differ under every renaming, and which of those rules still grow; none: park | Alternative · deferred |
| 4 | Leftovers of this study: the merged junction, witness ranks at blocks of six, the value tables rerun with one listing | 1/3 — Incremental | 3/3 — Ready | The value tables with one listing → done | Alternative · deferred |
| 5 | Referee BEYOND-EIGHT's first section line by line | 1/3 — Incremental | 3/3 — Ready | Side job → a gap, or upheld | Alternative · deferred |

The directions and ratings are the advisor's ([answer](advisor_close_answer.md)); my checks follow. (1) Its reason: a
full allowed state is a set of rules held constant (each linked piece at one value) with every other rule odd, so the count
falls about 64-fold per link between two rules held constant together, a ruler along the history's links read from the
allowed states with no listing; payoff 2 because the law never performs this count. Checked: the count is computable from
the witness counts already in `bench/order.py`; its predicted totals and pair values are tested by the first step.
Unchecked: its closed formula. (2) Its claim that every block of six or fewer rules has such a weave is unchecked. (3) Its
claim that the law's futures depend only on the missing table I checked in `words.py` (`menu`, `pay`, `step` take only the
table and names), which is why it says only a different law can read the ring. (4), (5) carried.

**Corrections:** none.
**Goals:** checkpoint for G1 (obstruction learned: the history's order at a junction never reaches what growth can read).
**Assumptions:** A683 (a junction's order read from the history's ring) and A684 (witness counts as the law's data) added;
A682 gains the listing-order finding.
**Scaffolds:** the listing order of a block's places was varied over all three essentially different orders and the
matrix's ring followed it every time, so the matrix's ring is about that scaffold unless the order is read from the
history (A683); the witness-count reading (A684) is a reader's addition; the states (every history through three
payments, one per rule multigraph at 24 names) were extended to 28 names by the referee and the results held.

## Referee

[Report](referee-R1/report.md): **upheld with narrowings, no Block.** Folded in: the table singles out a pairing by side
sizes but cannot give the ring; an exact four-state rule replaces "witness counts read it, mostly"; "the history gives the
order" holds at blocks of four. The advisor's closing checks were folded in too: the value tables' second bit is the
reordering sign; "two rules joined to every other" holds in two of the four ringless blocks of five; the law cannot read the
ring.

## After the closing advice (narrowing)

`order.md` (a bound source of the closed proof family, so left unchanged) says "the law's legality, prices and next table
are functions of the missing table alone". The advisor, standing in for Fable 5.2 at its usage limit, pointed out that
`step` in `COMBINE-AGAIN-20261215-001/words.py` also reads `issue()`, which payment issued each name, to count the slots
of a pair of issues and the chance of a pair of origins. Checked: legality (`menu`), the chance of each named pair,
(1/a + 1/b)/n, and the next table (`pay`) use only the table; the chance aggregated over the names of two issues uses the
issue labels. The claim holds as "legality, the chance of each named pair and the next table", and the conclusion stands:
the growth draw, an eligible name and then a legal partner, reads only the table, so no later payment can separate a ring
from a chord. Logged in `docs/CORRECTIONS.md` as a Narrowing.

## Final report as sent

Posted to John in the project thread, 2026-12-17 23:11 UTC:

> The order a junction of four knots carries comes from the history, not from the law's table. The independent referee upheld this and found nothing that blocks it.
>
> **What fixes the order.** At every junction where four knots join in one block, the history gives exactly one ring: the cyclic order of the four along the spent names that join them. The referee proved this, and it never fails at four knots. The free-fermion matrix also turns the junction into a ring, but its ring follows whatever order the code lists the knots in; I tested all three orders. Listed in the history's order, the two rings agree. The one pairing that then costs a second bit is the pairing whose sides interleave around the ring, and that second bit is exactly the sign you pay for reordering. So the sign is the cost of reordering, located at a junction.
>
> **What cannot see it.** The table of missing words cannot give the ring. Six of the seven 20-name states share one table, with their rings falling on different pairings. The law's legality, prices and next table depend only on that table, so no later payment can ever separate a ring from a ring with a chord. The ring is real in the history and invisible to growth. Witness counts (how many settings of the spent names fit each word, which the law never reads) do see it, by an exact rule.
>
> At five knots the history gives one ring, two, or none.
>
> | Scope | Verdict | Why |
> | --- | --- | --- |
> | This attempt: does the law's own data fix a junction's order? | **Status:** Successful | The history gives one ring at every four-knot junction; the table and growth cannot see it |
> | Local direction: rings at junctions from the free-fermion matrix | Continue through the history | The ring is in the history and the witness counts, not in the table |
> | Broader exploration: readings that keep the history's links | Searching | Counting full states, and laws whose tables keep links, are new |
> | Long-term goal: G1 Space from a law | Obstruction learned | Under this law, an order the history makes never reaches what growth can read |
>
> **Next step:** Continue, selected: #1
>
> | # | Direction | Payoff | Concreteness | First step → stop when | Status |
> | --- | --- | --- | --- | --- | --- |
> | 1 | Count each full allowed state once (spent names included) and compare two names | 2/3 Substantial | 3/3 Ready | The seven 20-name states against the advisor's predicted numbers → stop if a number differs, or two histories with different links give the same counts | Selected · started |
> | 2 | What the links compose into: closed two-fold weaves on each block | 1/3 Incremental | 3/3 Ready | List them up to 28 names → stop at a small block with none | Alternative · deferred |
> | 3 | A law whose table keeps its links | 2/3 Substantial | 2/3 Testable | Vary the rule over 512 weight sets on draws 3 and 4 → none that still grows: park | Alternative · deferred |
> | 4 | Leftovers (merged junction, blocks of six) | 1/3 Incremental | 3/3 Ready | Value tables with one listing → done | Alternative · deferred |
> | 5 | Line-by-line referee of BEYOND-EIGHT's first section | 1/3 Incremental | 3/3 Ready | Side job → a gap, or upheld | Alternative · deferred |
>
> The advisor ranked these and I have taken its top pick. **Its first step has already run, and every predicted number matched exactly** (LINK-COUNT-20261217-001). Counting each full state once, two names whose knots are linked agree at least 1,074 more times than they disagree; unlinked ones manage at most 82. That gap is a ruler along the history's links, read from allowed states with no listing. The ring's pairing has the smallest within-side sum (148 against 3,220). Counting each word once instead loses all of this, as predicted. The law itself never performs this count, so this is a reader's ruler.
>
> **Corrections:** none.
> **Goals:** checkpoint for G1 (obstruction learned).
> **Assumptions:** A683 (a junction's order read from the history's ring) and A684 (witness counts as the law's data) added; A682 notes that the listing order sets the matrix's ring.
> **Scaffolds:** I varied the listing order over all three orders and the matrix's ring followed it every time, so that ring belongs to the listing unless it is read from the history. Reading witness counts is my addition, not the law's. The referee extended the states to 28 names and the results held.
