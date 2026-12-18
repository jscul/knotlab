[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $4.29 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

## A. Ranked next directions

**1. B508 for a choice the law draws.** Payoff 2, Concreteness 3; goal G19.
- **What would count.** Two histories that differ in a payment, not just in order. The commutation proof (`review/internal.md` 94–97) makes every exchange of payments with disjoint payers a renaming. The simplest real contrast is two different legal pairs paid at one state.
- **The record already has one.**
  - Just after the transfer, the 88 descendants form one complete part (`draw.md` 70). Every pair costs 1/17,052 under the frozen weighting (`turnover.md` 203).
  - A pair inside one lineage keeps the six lists on the totals (Lemma 3, `turnover.md` 122–124).
  - A pair across lineages i and j keeps only the lists σ for which σ + e_i + e_j is also a list. This is proved for companion pairs (`turnover.md` 205). I derived it by hand when one payer is an output name.
- **The 3,828 pairs of the part, by hand:**
  - 924 inside a lineage, plus 484 across Q and R, keep all six lists.
  - 484 across U and P keep four: 0101, 0110, 1001, 1010.
  - 1,936 across U or P with Q or R force σ_P = 0 or σ_U = 0.
  - The only symmetries of the state exchange U with P and Q with R (`turnover.md` 174, `collection.md` 185). The recorded parts also differ (6, 6, 36, 44 against 6, 6, 6, 16, 58), so no renaming joins these outcomes.
  - The first free draw changes the lists with chance 2,420/17,052.
- **First step.** Take the U–P and U–Q companion pairs. In each branch, spend every name alive at the choice: the across copy of each output, then doubles inside every other group. Then run the four-payment reader on each newest output.
- **Prediction.** The totals keep each branch's lists (Lemma 3). Q's newest output reads odd after U–P and is refused after U–Q. The outputs allow 0000, 0001, 0010 in the first branch and only 0000, 0001 in the second (`turnover.md` 205), and the across copy keeps a lower set.
- **Stop.** Either a paid verdict still differs after renaming (B508 met for a drawn choice), or the two branches coincide.
- **My odds: 0.8.** A referee would press first that the preparation and the copies are still supplied.

**2. Free continuation for B510, replacing the supplied schedules.** Payoff 3, Concreteness 1.
- **Lists only shrink.** On the totals, every payment either keeps the lists or removes some (direction 1's two rules, by hand). Old restrictions can only be used up, so anything new has to form among new lineages.
- **The preparation can't be sampled.** Its named price is 4.0 × 10⁻²⁶⁴ (`draw.md` 82).
- **Complete turnover by free draws is out of reach.** An old name in a complete part of c names survives T draws inside it with chance about (c/(c+4T))^½. Spending all 92 names alive at the choice would take on the order of 10⁵ to 10⁶ draws (by hand).
- **First step.** From the state after the transfer, run a few hundred draws under the frozen weighting. Track the lists with the two rules, using the engine only for legality. Count restrictions among issues born after the transfer that no exchange of issues preserves.
- **Stop.** Either new restrictions of that kind keep forming, or none forms within the horizon.
- **My odds: 0.3.**

**3. The count's stop beyond six names.** Payoff 1, Concreteness 3. This is a leftover, and closer to G16 than to G19.
- **First case:** two odd pairs times every even word on four names (`minimum.md` 400). Walk whether that four-name piece always locks.
- **My odds that the two conditions suffice on eight names: 0.5.**

**4. A note on Combination (B509).** Parts never join (`review/internal.md` 92). So restrictions held in separate parts can never be combined by any payment, and B509 has to look inside one part.

**Should G19 pause?** Not before direction 1, which is a short ticket and mostly proof. After it, G19's only Payoff-3 item is direction 2, at Concreteness 1.
- At that point, park G19's work on supplied schedules and keep direction 2 as G19's single open test.
- If direction 1's two branches coincide, pause G19 outright.

## B. For John

In the four-receivers study, a restriction set among lineages stays in their totals however completely their names are replaced (proved). I also derived, unchecked, that later payments can only remove possibilities, never restore them. What G19 still lacks is any of this without a hand-written schedule: whether free growth makes new restrictions as fast as it uses old ones up is the open question.

## C. Checks against decision.md and close_notes.md

- **`decision.md` 30–31,** "the one fed by the two doubles of U's parent issue": `collection.md` 204 withdrew this wording. In `collection.md` 202, two issues are fed by V's doubles and the third is the one excluded. Narrow the sentence to schedules where the doubles feed only one issue.
- **`decision.md` 20,** "11 stop almost surely": for four of the 11 this rests on the check's configuration test, which the author did not rerun (`minimum.md` 381, 449).
- **`decision.md` 45–46 and 300,** "a weighting uniform over legal pairs would keep them equal… argued, not run": this is a simple count. Each output has 15 legal pairs inside it, out of 4,776 in all (`draw.md` 18–20, 27), so each is designated with chance 15/4,776.
- **`decision.md` 35** matches `turnover.md` 124 (c_j + 1 per payment). **Line 101's** 43/5 equals (1/68) ÷ (5/2924).
- **`close_notes.md` 147,** the checkpoint row, matches `decision.md` 5–21 and 51–53.

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified: the record was read at the cited lines, the counts are by hand, and nothing was run. No other file was touched.


