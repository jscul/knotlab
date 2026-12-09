# How far is the native five-name parity stock from a full parity class?

**Question.** Under one pinned pair, 219 native five-name sets on 10 of 16 histories hold a parity that their parts do not give: "a = b forces x ⊕ y ⊕ z". The parity-attachment study showed that a stage holding a four-name full parity class recurs under the walk law, because it is attachable. What does each native set need?
- **Its least closed stage.** This is a deletion-minimal set of knots keeping the set's eight missed words, closed under the knots it constrains. By the advisor's closure lemma it is faithful and keeps the fact with every part free.
- **How big that stage is.**
- **Whether it is attachable.** If so, the walk-law recurrence theorem would make it recur too.

[Pinned parities](../PINNED-PARITY-20261209-001/finding.md) · [Attaches](../PARITY-ATTACH-20261209-001/finding.md)

**The census.** [Script](closure.py)
- **The population.** All 219 sets from the pinned-parity referee's enumeration, each on its stage at name 200.
- **The core.** Knots are dropped one at a time, in two fixed orders (the stage's order, and reversed), keeping a knot only when dropping it restores a missed word.
- **The closure.** Every knot of the stage whose three names the core constrains is added.
- **Asserted.** The closed stage keeps the eight missed words with every part free, and passes the archived reader.
- **Recorded.** Core and closed sizes (knots, names) per order, and the least of the two.
- **Attachability.** On a seeded sample of 30 sets (seed 1), up to 10 held pairs of the closed stage are tried in a seeded order, stopping at the first that attaches.

**Seen before the freeze.** On the first three sets in forward order, the cores hold 92 to 199 knots on 70 to 118 names.

**Scaffolds.**
- **The deletion order** (two choices).
- **The sample of 30, and the 10 pairs tried.**
- **"Least" is deletion-minimal, not minimum.**

**Frozen predictions (the advisor's).**

| Prediction | Credence |
|---|---:|
| A closed stage on 14 names or fewer for some set | 0.45 |
| (Its stop) no closed stage on 16 names or fewer | the stop |

**Compute.** Under a second per set for the cores; the attachability tries seconds to minutes each. Under an hour in all.
