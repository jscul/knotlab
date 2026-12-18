[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.60 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

## A. Next directions

**Park the table-reading family for G1.** Reopen it only for a menu read from the table whose charge favours the deepest knots. Concretely: Lemma H's R_n rises on 13 of 16 tapes at the rate Eden on Z⁴ shows at these sizes (exponent 0.155, `finding.md` 382), or holder steps add more with each doubling. The largest R exponent on these arms is the witness draws' 0.0072 [0.0040, 0.0103] (`bench/out/summary.json` 7213–7217), about a twentieth of that.

| # | Direction | Payoff | Concreteness | First step → stop when | Goal |
|---|---|---|---|---|---|
| 1 | Put the section into the paper; referee the changed text only; then John | 2 | 3 | Insert `paper_section.tex` with the fixes in C. Change the abstract, first-page table and §8 to "no fixed number of directions as size grows, in holder steps (proved for four arms; FT and TF provided N_p stays linear)" → no Block, then to John. Odds 0.8 | G1 |
| 2 | G19 as the program's main effort, alongside 1 | 2 | 3 | DRAWN-CHOICE as frozen, then B509–B510 under free draws | G19 |
| 3 | Sub-goal: a law whose births favour its newest knots | 3 | 1 | A design note, no runs. At cap three L ≥ 5n + 8 under every menu, so under named-type draws a fixed D needs all but about n^{1−1/D} names to lack a partner. Read C and R on the stored tapes of the laws on record → a design that passes this cheap test, or a reason the constraints rule one out. Odds of fourth-power balls ≤ 0.05 | G1, G18 |
| 4 | Pair draw: is it already inside Corollary H2? | 1 | 2 (proof 1) | The referee's flow at every doubling on the 32 tapes, plus R split by class (C5) → if the slope falls like 1/ln n, try C* = O(log n), which closes the draw with no new potential; if it holds steady as a power, state the draw open and stop. Proof odds 0.15; G1 positive ≤ 0.01 | G1 (paper) |
| 5 | Linear N_p for FT and TF | 1 | 1 | Defer. A T birth spending both names closes a whole class (`engine3.py` 179–187), so a proof needs a bound on the largest class's two-holder names, an urn-type question. Odds 0.25 | G1 |

**Not now:**
- the witness arms past 6,400;
- a count-weighted run (Payoff 0);
- bond balls at three holders (Payoff 1).

## B. For John

Every menu read from the table that we tried lets the next birth start almost anywhere. A refereed argument turns that into a statement for all large sizes: every knot stays within a logarithm of the seed in holder steps, so no fixed number of directions forms, four or any other. It is proved in four cases and rests on a measured count in the rest; the equal-weight pair draw is not covered, but nothing measured there differs. G1 now needs a law whose births gather on its newest knots, and none of these does that, so I'd finish the paper and put the program's effort on G19.

## C. Checks

1. **Old claims in the summary.** `finding.md` 1, 9–10, 37–38, 42, 447 and 506–509 still say "at any size", "every other arm … measured linear N_p", "Not refereed", "escapes it" and "the kind of concentration … needs". The referee asked for the summary to match (`report.md` 281–283). Edit these lines in place, since the summary is what gets quoted.
2. **The intuition section.** `finding.md` 519–521 says the bound "fails exactly where births gather on a vanishing share". The pair draw is a counterexample: C* rises while half the chance lies on 20–25 % of names (`report.md` 218–223). The condition is on R (report 67–70). The fragment was fixed (tex 55–58); the finding was not.
3. **"At its birth" is not measured.** `paper_section.tex` 118–119 says the heavy knot's names "joined … at its birth (case 2)".
   - `referee-R1/code/rtheta.py` 33–38 records the class's sizes and origins, not that birth.
   - A T birth that spends both names re-keys every class carrying the pivot bit (`engine3.py` 179–187, 117–131), so older names can also join a newer knot's class later.
   - Write what was measured instead: 7–25 names first held by 2–9 knots, mostly born after 0.8n (`report.md` 226–227).
4. **"Escapes the method" overstates.** From the C* medians (`report.md` 177–178), the slope per factor of four is 0.114, 0.115, 0.085 on FTpair and 0.108, 0.191, 0.046 on TFpair. A logarithm gives 0.150, 0.124, 0.106. No power law is established, and a logarithmic C* falls inside Corollary H2 (report 183–185). Say "escapes the bounded form" instead.
5. **R splits exactly by class.** A name's degree depends only on its class (`engine3.py` 266–278). So under the frozen rule, R_n = Σ_K (|K|·D(K)/2M)·q_K exactly, where q_K is class K's mean θ^{h(origin)} divided by S_n/(n+1). Direction 4 reads R this way.
6. **Intervals above zero occur where the bound is proved.** R exponents are 0.0009 [0.0003, 0.0014] on F and 0.0006 [0.0001, 0.0010] on blind (`summary.json` 4457–4461, 5993–5997), arms with C < 8/5 proved. So an interval above zero alone shows no growth. Add this where `finding.md` 443–445 reads the ticket's "faster than 1/n".
7. **Scope.** The draw left open is the record's equal-slot weighting: A454 (`ASSUMPTIONS.md` 9037) and A692's challenge (11911). Say so at tex 133–135.
8. **Goals.** Lemma H needs no menu (`finding.md` 6), so its checkpoint belongs to G18 and G2 as well as G1.

I checked the record lines cited here by reading them; the slopes and the class identity are by hand, and I ran nothing.

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified, and edited nothing else.


