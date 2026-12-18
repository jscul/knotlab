[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $4.42 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

The advisor's view on LAW-NOTE and SELVAGE-WALK at their close. It is my reasoning, done by hand; nothing was run, and every claim below is unverified until you check it.

## A. Ranked directions (the odds are mine)

**1. Fix the note, then send it to John for a publication decision.** Payoff 2, Concreteness 3 · G1.
- **First step:** the referee's fixes, plus two of mine for section 06 (`what_the_law_can_see.tex` 539–558).
  - **Name the third exit.** Section 06 builds "every spent name lies in two knots" into its "law of this kind". It then names only two exits: full-state counts and rules without K2. Theorem 4 has a third hypothesis, two holders per name. That is the subject of the Feder paper the referee cites, "Fanout limitations" (`referee-R1/report.md` 67–70). Name it as an exit.
  - **Drop the counts sentence.** "A growth that weighed pairs by them would read inside a block" fails in its natural form.
    - Under W0 a birth on (i, j) gives each full state 32 + [xᵢ = xⱼ] completions, so it leaves 32.5Z + C/2 full states. At one payment that gives 32·130 + 66 = 4,226.
    - At the ring state (tex 516) a linked pair therefore outweighs an unlinked one by only 1 + 7×10⁻⁶.
    - Only a hand-set amplification of about 10⁵ would read the links.
- **Stop:** a check of the fixes finds a Block, or John declines.
- **Odds:** a clean note ≈ 0.85. It is not a flagship.

**2. A third holder.** Payoff 3, Concreteness 2 · G1, G17.
- **The idea.** This is what "reading more than the table" can mean under the program's rules. Keep "some completion exists", but let a name stay available until it has a third holder.
- **Why it escapes.** Lemma 0 needs two holders per name, and both Lemma 1 and Theorem 4 use it.
- **By hand, Theorem 4 fails at once for parity.** Take four odd-parity knots, each with two places in one block.
  - Names held by knots {1,2,3} and {2,3,4}, plus a link 1–4: the available names of knots 2 and 3 must have even parity together.
  - Names held by {1,2,4} and {1,3,4}, plus a link 2–3: the same holds for knots 1 and 4 instead.
  - The labelled blocks are equal and the tables differ. These are systems, not checked as histories of growth.
- THIRD-HOLDER already found that ordinary growth never takes a name again (`decision.md` 22–25).
- **First step (minutes):**
  - Run the same search under W0 on three to six knots.
  - Check whether missing words can now differ in one letter. If they can, "may meet" and "leaves a nonempty table" come apart; freeze one of them as the law.
  - Then grow 16 tapes to 100 births, against a draw that ignores the table.
- **Stop:** no separation under W0 up to six knots, or growth closes short cycles more often than the blind draw on fewer than 13 of 16 tapes.
- **Caveats:**
  - Deciding a word becomes a general constraint problem, as hard as unrestricted ones (recalled, not opened). Runs must stay small.
  - The cap of three holders is a scaffold.
- **Odds:** a separation ≈ 0.8; a G1 candidate 0.05–0.1.

**3. Rough weave: test the cancellation before designing a closing rule.** Payoff 2, Concreteness 1 · G1.
- **The two terms.** Expand μ = (L − λC)/(L + λC) at λC = L. This gives a = λ²s/4 − λκ′/2, where Var(C | L) = sL and κ′ is how far E[C | L] exceeds L/λ.
  - With s = 0.18 the first term is 0.63/L, which is the finding's 0.62/L (`finding.md` 115–116).
- **Targets for a > ½:** s ≥ 0.32 at today's excess of 0.34, or κ′ ≤ 0.07 at today's s.
- **First step (stored data):** does κ′ = λs/2 hold band by band at every weight? If it does, the cancellation is structural: park the family. The referee's a = 0.09 [0.02, 0.20] at 3.700 suggests it does not.
- **A check on the finding's G1 reading.** G1's benchmark asks for balls compatible with fourth-power growth (`docs/RESEARCH_GOALS.md` 75). With shells laid in proportion to L (I-2) and steps of ±1:
  - at b = 0 the walk scales with L proportional to step count, so balls grow at most as the square;
  - at b > 0 they grow exponentially, and at b < 0 the weave is a chain;
  - so no weight of this family gives fourth-power balls.
- **Odds:** ≈ 0.05, and λ stays set by hand (A457).

**4. G19, line B544 (four issues through turnover),** if John pauses G1. Payoff 2, Concreteness 2. I did not survey G6.

**5. Not worth doing:** growth weighted by counts (see 1), and further rule scans under two holders. Theorem 4 settles every knot rule there.

## B. The word

- **Use "hank" for graph theory's block.** "Block" stays lesson 4.8's block of addresses.
  - "Link block" was rejected because the guide's "link" already means classical ropes (`INTUITIONS.md` 2466).
  - "Cycle class" is a term in homology, and "unsplit set" gives no usable noun.
  - No `.md` file in the repository uses "hank" (searched).
- **Glossary entry:** **Hank.** In a history where each spent name has two holders: a largest set of spent names any two of which lie on one cycle of knots, each knot sharing a spent name with the next. A spent name on no cycle is a hank alone. Equivalently, no one knot's removal splits it, and a knot in two or more hanks is a cut knot. The literature's block (biconnected component); knots and hanks form its block–cut tree.
- **Add a row under "One word, one meaning":** block | lesson 4.8's block of addresses | graph theory's sense: hank.
- **Stop using "junction" for that table.** The glossary gives "junction" one sense, a knot of a growing structure, with "(no other sense)" (8026).
  - Call the table where a hank's branches meet the **hank table**. Its incidence bits sum to the hank's number of knots minus one.
  - Avoid "parity site": the guide lists "site" as the literature's name for a distinction (7973, 8000).
- **"Link" clashes too.** Mark it once as "a spent name, joining its two holders (the literature's edge)", or give it a row.

## C. For John

Under the eight-name law and every rule like it, it is now a theorem that growth which reads only what can still happen sees which knots are tied together through cycles, but never which of them are joined to which. The other route, the rough weave, has far too little push away from short selvages at every weight we measured. The note that proves the first is ready once the referee's fixes are in. The one way out that keeps knots, and keeps growth reading only what can still happen, is to let a name be taken by a third knot.

---

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified; nothing else was edited. Nothing here bears on SAT, factoring or cryptography: the caveat in item 2 is about hardness, not a method.
