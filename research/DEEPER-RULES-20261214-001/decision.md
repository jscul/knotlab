# Can a jointly allowed birth's products do it again?

**Once, not yet twice; and the once is only where a six is issued.** Pay a jointly allowed birth where it is legal and a fixed rival where it is not, so matched
histories differ in one birth. Then a later birth can be legal exactly when one level-one permission holds and another
does not, each reading two separately grown contributions. No shared sequence of births gives such a rule, because it
is not monotone. The law enforces it, given which birth was paid, but which rule appears depends on the rival chosen.
In one run the six issued by such a birth makes a later pair legal in all 27 histories where it was paid, and the rival
refuses it there; but the rival lay in another part in all 27, so this is only where the six was issued (see the
correction below), not a product building on a product. **A third level
does not follow from the same recipe unchanged.** An automatic rule applying the recipe built what looked like up to
eight levels. The referee showed most of these readings were not caused by the payment before them, and no run had two
products in a row that each enabled the next permission. Every reading recombines the same three level-one values.
Composing paid results to any finite depth by a construction is already in the record (PRODUCTIVE-CHOICES).

[The question](context.md) · [Design](instrument.md) · [All results](results.md) · [Referee report](referee-R1/report.md)

## What was found

* **Level two** (two gadgets, 16 histories). After paying G1 = "either of the first two contributions is wide" and G2 =
  "either of the second two", the pair (20, 219) is legal exactly when G2 holds and G1 does not, both names unpaid in
  every history. Name 219 was issued by G1 where G1 was legal and by its rival elsewhere; the referee's parity
  derivation shows the law then forbids the flip where G1 was paid. On two engines, and literally. A different rival
  makes the pair illegal everywhere; paying the rival in every history leaves "G2" alone.
* **Hand levels three and four.** The level-three gate R reads the same before and after the level-two gate is paid, so
  it is not caused by it. Paying R does change a later permission ((330, 38): 16 legal histories become 7, both names
  unpaid).
* **The automatic chain.** With rivals inside a gate-issued six, 9 of 20 seeds reached eight readings; with any legal
  rival 0 of 20 did. But changing only the preceding payment changed 74 of 107 readings, and with both names unpaid only
  32. Read with names unpaid in every history, the same rule built one further level in 12 of 20 seeds and five at most.
* **Products doing it again.** Of 195 saved readings, 13 are legal somewhere because the previous gate itself issued one
  of their names, and 6 lose that under the rival (seed 120 is the clean case). None of the runs has two such readings
  in a row. **Correction (the advisor's check, after publication):** in seed 120 the rival (339, 342) was outside 334's
  part in all 27 histories before the payment, so the six simply joined the gate's part instead of the rival's; the
  next study found the same for every candidate it sampled ([ENABLING-CHAIN](../ENABLING-CHAIN-20261214-001/decision.md)).
* **Prior work.** PRODUCTIVE-CHOICES (another line's study) composes paid results ("either input may itself be the paid
  result of this procedure") and reaches *L* pivotal inputs in 38*L* − 36 births. What this study adds: level-one inputs
  that are themselves joint, a fixed rival, and the finding that the rival and the reading rule decide most of what
  looks like depth.

**Intuition.** Paying one birth instead of another leaves a mark, the six it issued sits with its parents, and later
permissions can read that mark. What carries forward is which birth was taken. A level built on a level needs the new
mark to be read through the old one, and here the reading usually went around it to the first three answers. In the
literature's terms this is the difference between a circuit's depth and the
[number of its inputs](https://en.wikipedia.org/wiki/Circuit_complexity): more gates in a row recombining the same three
inputs add depth without adding information. This is an intuition, not evidence.

## Decision

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · level two on a jointly allowed birth | **Status:** Successful with limits · refereed with fixes | A non-monotone level-two rule and one enabling product; no strict third level |
| Local direction · the same recipe repeated | Narrowed | Most automatic levels are not caused by the previous payment |
| Broader exploration · levels that add information | Searching | Every reading recombines three level-one values |
| G5 Dynamics and G18 Comparing growth laws | Capability gained, with an obstruction learned | A paid joint birth's product can enable the next; repeating it is not shown |

**STOP** on this construction. Settled: a level-two rule exists that no shared sequence gives, and a product of a jointly
allowed birth can enable the next permission once. Open: two such steps in a row, and levels that take in new
contributions. What would change the verdict: a run in which the products of two successive gates each enable the next
permission, with both names unpaid and the rival refusing.

**Next step:** Research directions — #1 recommended, not started (awaiting the coordinator)

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A chain of enabling products | 2/3 — Substantial | 3/3 — Ready | After a gate is paid, require the next gate to use a name of the six it issued and to lose permission under its rival with both names unpaid; repeat → two links in a row, or the declared search exhausted | Recommended · awaiting go-ahead |
| 2 | One rule, a new contribution per level | 2/3 — Substantial | 2/3 — Testable | Extend the referee's three-stage "and of three" tape one stage at a time, each history paying the proposals legal for it → a pair unpaid everywhere needing two paid joint births and three inputs, then a fourth stage; or none | Alternative · deferred |
| 3 | A chain of cuts with no rival | 2/3 — Substantial | 3/3 — Ready | After R, pay (38, 333) where legal and nothing elsewhere; read pairs unpaid everywhere → a pair that reads R positively, then a third link; or no pair parted | Alternative · deferred |
| 4 | What a mark costs under uniform name then partner | 1/3 — Incremental | 3/3 — Ready | Bound the chance that h marks survive in a row, by the first-touch argument of PRODUCTIVE-CHOICES → a bound | Alternative · another line's (survival) |
| 5 | A law in which a refusal leaves a record | 2/3 — Substantial | 1/3 — Exploratory | The smallest variant and its K1–K3 status | Alternative · another line's (law changes) |

These are the advisor's directions (Fable 5.2, extra-high effort, at this close), with its ratings; its first direction
(re-read with spent, apart and legal kept separate) is done in this close by the referee and dropped, and its "chain of
cuts" is #3. The referee proposed #1 in the sharper form given here, which I adopt. My checks:

1. The seed-120 case shows the step exists once; the referee's count (6 of 195 readings, never two in a row) shows the
   automatic rule does not find chains, so #1 needs a targeted search, not the same rule.
2. #2 is the only direction where organization can grow with information, which is the owner's north star; the
   advisor gives it about one chance in four.
3. #3 asks whether the law can make a "not" by itself, without our rival; it is cheap.
4. #4 and #5 belong to Codex's survival and law-change lines.

Where we differ: the advisor ranks the chain of cuts above the new-contribution direction and puts its re-reading first;
I put the referee's enabling-product chain first because it is the exact open step of the owner's question.

**Corrections:** Two, Not a block. After publication: the one enabling product is explained by the rival lying in
another part. Before: my progress note said the automatic recipe went six more levels on 6 of 8 seeds, each
gate reading the previous one; the counts are right for that rule, but most readings were not caused by the previous
payment, and read with names unpaid everywhere the chain stops after one to five levels
([log](../../docs/CORRECTIONS.md)). The referee's fixes (the reading rule, the tie rule, R's timing) were taken in.

**Goals:** G5 and G18 checkpoint (capability gained, obstruction learned); no goal change.

**Assumptions:** A603 records the paying rule, the rivals and the gate choice as this study's scaffolds.

**Scaffolds:** The gadgets, the paying rule (gate where legal, rival elsewhere), the rivals, the choice of each next gate
(by hand, then the automatic rule), the reading rule and the seeds. The rival decides which level-two rule appears (two
other rivals give "illegal everywhere" and "G2 alone"); the reading rule decided most of the apparent depth. The
existence of a non-monotone level-two rule and of one enabling product is about the law under a supplied paying rule;
nothing here says the law pays a gate selectively by itself.
