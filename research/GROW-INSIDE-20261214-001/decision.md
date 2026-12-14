# Does a condition grow when births keep landing inside it?

**Yes, along chosen orders, and always as one relation repeated.** If every birth pays two names of one six of the
condition, the law carries a single condition upward without end. The referee proves this for every finite birth of
two such orders, and checks it exactly through birth 41. Each six paid off has its parity rewritten as one plus the
parities of the three sixes it issued, and adds the clause "not all three of those odd". That is the relation the seed
leaves on its sixes, repeated at every generation: new places each time, the same kind. Choosing the pair uniformly
inside the condition instead dissolves it: half the runs by the eleventh birth. The law's own weighting puts 4.5% of
births inside it from the start.

[The question](context.md) · [Frozen design and predictions](instrument.md) · [All results](results.md) ·
[Referee report](referee-R1/report.md)

## What was found

* **Oldest order** (pay the two oldest names): 10 to 126 names in 29 births, four per birth, never dividing. At every
  third birth it is a relation on the parities of 3, 5, …, 21 untouched sixes alone, with 7, 24, 82, …, 427,923 words,
  given exactly by the parity recurrence in the results.
* **Newest order** (pay inside the newest six): this implementation stops at its size limit after four births; the
  referee's decision diagrams follow one prime condition to 130 names at birth 30, with totals obeying
  *N*ₜ₊₂ = 16*N*ₜ₊₁ − 16*N*ₜ.
* **Uniform pair inside**: 140 of 200 runs dissolve within 30 births, half by birth 11. While a condition lasts it gains
  four names at most births and two when an opposite pair is released from it.
* **Plain weighting** from the same start: 4.5% of births land inside; ten in a row from the start in 0.2% of runs; the
  widest condition in 30 births stays below 50 names in 1,997 of 2,000. A birth taking both names of one six has chance
  at most 5/(*N* − 1) in a part of *N* names.

**Intuition.** The law can stack its own relation without limit: pay off a six inside the condition and its place is
taken by a parity of three new sixes under the clause "not all odd", so each generation rests on the one before. But
the law's own weighting rarely lets births land there, and what it stacks is always the same relation. So under this
law a continuing hierarchy exists along chosen orders, of one kind only.

## Decision

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · growth of one condition when births land inside it | **Status:** Successful, refereed with fixes | Proved growth along same-six orders; dissolution under uniform inside pairs |
| Local direction · stacking along chosen orders | Continue in kind only | The stacked relation is always the seed's; a second kind is the open question |
| Broader exploration · a hierarchy under this law | Known alternatives | The clause form of the law; births native to the law that favour same-six pairs |
| G5 Dynamics and G17 Typical and rare meeting patterns | Capability gained | A proved unbounded condition along chosen orders; rare under the weighting |

**GO** by the frozen rule: one condition keeps growing through 30 births along the oldest and newest orders, with a
new relation at every birth, and the proof needed is done (the referee's). **STOP in kind**, as the advisor proposes:
every relation reached is the seed's own relation on new places, so more runs of these orders cannot show a new kind.
Reopen with a composite read through more than one parity, a second junction, or a weighting native to the law that
keeps same-six births from vanishing in large parts.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The clause form of the law | 2/3 — Substantial | 3/3 — Ready | Prove that every missing set is one parity and clauses of parity literals, and build an engine without a size limit → a stored block not of that form, or a mismatch at 23 sixes | Selected · awaiting go-ahead |
| 2 | A second kind: a composite read through more than one parity | 2/3 — Substantial | 2/3 — Testable | Enumerate all histories of six births from a lone even six in the clause engine and compute the rank of the parities each closed set is read by → rank one everywhere, with a merging lemma | Alternative · deferred |
| 3 | Births and ends of clauses under the plain weighting | 2/3 — Substantial | 2/3 — Testable | Label each stored division by the clause it ended; predict the 0.064 conditions per part → a division with no ending clause | Alternative · deferred |

These are the advisor's directions (Fable 5.2, extra-high effort, at this close), with its ratings: it rates #2 as most
likely a STOP in kind for this law under any order, and #3 at 1/3 for the north star. My checks:

1. Its clause reading matches the referee's derivation and reproduces every count of the oldest and newest runs; that
   every missing set has this form is unproved, and the first step is to prove or refute it.
2. Its "rank one everywhere" expectation is unverified; this is the direction that could reopen the north star under
   this law, which makes it worth running even at a likely negative.
3. Consistent with the inside-part counts; the clause-ending reading of divisions is unverified.

**Corrections:** None to published claims. Before publishing, the referee's fixes were taken into the results (the late
hazard range, the switching condition, and the scores of P2 and P3).

**Goals:** G5 and G17 checkpoint (capability gained); no goal change.

**Assumptions:** A new scaffold entry records the inside-birth rules.

**Scaffolds:** The three rules for which births land inside, the start, the 30-birth length, the size limit and the
signature reading. The proof of growth is about the law along same-six orders; the dissolution rate is about the
uniform-inside rule; the plain-weighting rates are about the law's own weighting.
