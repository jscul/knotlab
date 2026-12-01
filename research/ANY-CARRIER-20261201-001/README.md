# Which two-layer carriers can births under the meeting rule lay?

`ANY-CARRIER-20261201-001`, on the coordinator's go-ahead of 1 December 2026 (LAY-TWO's direction 2). An exploratory
check, not frozen.

## The family

Nine blocks of three read distinctions in three upper groups. A **crossing carrier** is a set of raw three-place
not-all-equal laws, each a crossing law (one member from each block of one crossing triple), such that:
- the crossing triples that carry laws bind the top on free readings (A334's crossing reading);
- each such triple is bound by its own laws, a direct cover.

Then the top excludes 000 and 111 on the carrier's allowed states. A carrier contains a sub-carrier whose triples form a
**minimal** binding (delete whole triples with their covers), and a stage containing the carrier contains that
sub-collection. So it suffices to read carriers whose
middle layer is a minimal binding.

- **Minimal bindings and minimal covers are one table** (the advisor's observation, `docs/ADVISOR_HIVEMIND.md`,
  2026-12-01). Both are the minimal hitting sets of the 64 words with at most one 1 per group, over 27 items.
  `minimal.py` enumerates all 37,800: 54 of size 4, 324 of 5, 8,370 of 6, 28,728 of 7 and 324 of 8. Up to permuting
  the groups and the slots within each group they form 50 classes (1, 1, 15, 32 and 1 by size; `out/minimal.json`).
  A SAT enumeration cross-checks the counts (`out/minimal_crosscheck.json`).
- **The stated size: one four-law cover per triple** (`enumerate4.py`). A four-law cover uses two members of each of
  its blocks and the four laws of one parity class on them. With m covers and D used members, every used member is
  held twice per cover. Lemma 1 of LAY-TWO (refereed) then needs 12m − 2D ≤ 4m − 2, so D ≥ 4m + 1, and with D ≤ 27 only
  bindings of four, five or six triples can qualify. Every class of those sizes is read. Within a block, the member
  pairs the covers through it use matter only up to permuting the block's members, so each block's tuple of pairs is
  read once per class. Every parity of every cover is read. That gives 12,816 rows (1,151 distinct carriers under full
  relabelling, by the referee's count) on seven of the 17 classes; the other ten classes of size six have no carrier passing Lemma 1.
- **Every carrier read binds the top exactly** (`bindcheck.py`, z3 on the 27 read distinctions): no allowed state has
  top word 000 or 111, and each of the six unequal words is allowed.
- **The check** is LAY-TWO's `roles.py` (refereed, with its engine controls) in its weakest setting: outside laws
  allowed, any start with at most two holders, FLOOR0. A carrier with no solution there has none in the registered
  one-take, next-round settings from such starts (later dealing and two takes admit assignments, LAY-TWO's probes).
- **Any covers on the four-triple layer** (`pasch_any.py`). The combined model of `carriers.py` lets z3 choose the
  covers (any size) and the growth roles together on the four-triple minimal binding. It ended undecided after an hour
  (`out/pasch_any.log`), as the same model over all 27 triples had after 25 minutes. The referee's hand proof settles
  the question instead.

## Controls

- `ctl_carriers.py`: `carriers.py`'s family accepts three of LAY-TWO's 16 layouts and the 24-knot carrier (its
  family-only branch reads the occupied triples only; the referee checks the covers), and its growth conditions reject
  them, as LAY-TWO proved. The positive control (at least one triple, no top) did not finish within the run's limit;
  `roles.py` finds a single four-law cover under the conditions (three start knots and one birth) in a fraction of a
  second.
- The four-triple class's 112 carriers include LAY-TWO's 16 layouts (no block whose two covers use the same pair).

## Commands

```sh
cd research/ANY-CARRIER-20261201-001
../../.venv/bin/python -B minimal.py
for c in 0 1 10 12 13 14 16; do ../../.venv/bin/python -B enumerate4.py $c; done
../../.venv/bin/python -B bindcheck.py
../../.venv/bin/python -B pasch_any.py 3600
```
