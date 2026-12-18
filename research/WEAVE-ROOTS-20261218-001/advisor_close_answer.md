[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $4.56 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

No direction below has better than about one chance in ten of producing a G1 candidate. #1 and #2 are cheap, and each pins down one of the two obstructions.

## A. Ranked directions

Each line gives Payoff and Concreteness on 0–3. The odds are my own estimates.

**1. Write the note, resting on the part of BEYOND-EIGHT already checked.** Payoff 2, Concreteness 3. Goal: G1, stating the obstruction as a theorem.
- **Already done:** MENU-TREE's referee re-derived `BEYOND-EIGHT…/reduction/proof.md` 14–35 and matched counts on 1,492,433 pairs (`referee-R1/report.md` 160–163). The one-parity theorem uses only lines 14–22.
- **First step:** see whether the free-fermion proof can also avoid lines 37–67. Each knot table has at most eight places, so whether each is a Pfaffian pattern is a finite check. Gluing on the tree leaves one filling per word, so nothing cancels. Then one referee reads the note itself.
- **Sections:**
  - local tables;
  - the free-fermion form;
  - the one-parity theorem with W ↔ 8−W;
  - the menu as propagation. Cite the Berge-acyclic theorem and ODD-EXCEPTIONS. Propagation leaves exactly the bits fixed in every solution, which are proof.md 37–41's fixed incidences;
  - the pair-count ruler, as what the full states keep and the law forgets.
- **Stop:** a Block, or lines 37–67 turn out to be needed; then referee those lines first.
- **Odds:** a clean note ≈ 0.8. It would be a solid note, not a flagship.

**2. Read the selvage walk in step count.** Run it alongside #1: it uses stored data and takes minutes. Payoff 2, Concreteness 3. Goals: G1, G17.
- **First step, per history:**
  - Compare the height with Σ 4096/L over the stored selvage trajectory. If each shell is laid in proportion to L, height grows like dt/L.
  - Count the height built in each factor-two band of L. A walk with no drift above its floor builds equal shares.
  - Fit the coefficient a of a/L in the binned drift.
- **Stop if both hold:** record the mechanism and park rough weaves for G1.
  - Below the zero-drift weight the walk runs away and step balls grow exponentially.
  - At that weight the walk keeps returning to short selvages: a ≈ 0.005, while Lamperti's test (recalled, not opened) needs 1/2.
  - Above it the weave reads chain-like.
- **Stop if either fails:** the shells are not set by L alone; report it.
- **Odds:** ≈ 0.6. The failure of F9 (the seed reading does not rise out to 2,048 steps) is the evidence against it.

**3. A law that reads its own meetings, aimed at the measured gap.** Payoff 2, Concreteness 1. Goals: G1, G18.
- **No reading of L is needed.** Writes are drawn over L + λC slots. Suppose the expected number of eligible closes is ρL − κ, a fixed deficit κ below ρL. At the zero-drift weight that gives a drift of about λκ/(2L). The walk stops returning once κλ > 1, that is κ > 0.27. A454's κ is about 0.003.
- **First step:** by hand, find a closing condition on a selvage that is one cycle and has a fixed deficit. Then measure E[C | L] − ρL on 16 short tapes.
- **Stop:** if κλ > 1, grow to 4M names and read the seed. If three variants all show κ ≈ 0, park.
- **Odds:** ≈ 0.1, and λ stays tuned by hand (A457).

**4. Ordered knots.** Payoff 1, Concreteness 2. Goal: G1.
- KEEP-LINKS theorem (a) already covers one-parity rules in any order. Only ordered rules whose missing words take both parities could read inside a block.
- The order of a birth's six names would be supplied by hand.
- **First step:** test every such rule that is unchanged by rotating the 8 places on draws 3 and 4.
- **Stop:** no separation at 20 and 24 names; then park.
- **Odds:** ≈ 0.1.

**5. Then G19,** unless #3 produces a design. Its open line B544 does not rest on anything in G1. I did not survey G6.

The LINK-COUNT ruler belongs inside #1, not as a direction of its own.

## B. For John

After today G1 stands at two obstructions, not a flagship. Laws built on one counting rule read only their tree of blocks, so their growth cannot respond to the cycles a space needs (proved for one-parity rules, supported by the scan for the rest). The rough weave near 3.748 lacks the push away from short selvages that would keep its shells growing (about 0.005/L measured, 0.5/L needed), so its step balls read two-fold only below the shell size. What is ready to publish is the structure of the eight-name law: free-fermion tables, and a menu read by propagation on its block tree.

## C. Checks

**`menu.md`**
- **Lines 34–35:** the 14 obstructions in `referee-R1/cases_summary.log` 7 cover all 133 propagation pairs, and 15 of those pairs are the advisor's own clause (line 5). So the 118 misses come from at most 14 obstructions. Checked.
- **Line 15:** "no bit it can fix" holds only for a knot on its own. A four-place knot that receives forced bits passes them on, and seed 105's contradiction sits at such a knot (`report.md` 80–92, 109–111). Add "on its own". Checked.
- **Lines 9–13:** say how small the propagation part is, and under which weighting.
  - Through six payments, every illegal pair has an empty knot table (`report.md` 70).
  - On six new runs, with every candidate pair at every state, 617 of 903,933 pairs need propagation. 531 of them are on seed 104 alone, and none needs more than 3 rounds (`full_runs_summary.log` 2–3, 10).
  - Checked.
- **Lines 52–55:** the claim holds under both draws. The origins chance reads `issue()` (`COMBINE-AGAIN-20261215-001/words.py` 93–95, 161–166), which is only the knot a name belongs to, and the labelled tree holds that. Checked.

**`finding.md`**
- **Line 213** can be given as a number. `results/heldout_tables.md` 180 gives μ = 2.4, 1.3, 0.7 and 0.3 ×10⁻⁴ for L from 16 to 255, so L·μ ≈ 0.005. At 3.747 and 3.749, |L·μ| < 0.04 (lines 179, 181). This is arithmetic on the record.
- **Lines 143–152:** at 3.748 the drift on long selvages (1.3–1.8 ×10⁻⁴) outruns the walk's spread once L passes about 5,700–7,700. The median L at 16M names is 5,759, so the grown pass is read at that crossover. At larger sizes, new shells at 3.748 should grow exponentially. By hand, unverified.
- **Line 248** says "no local reading of the global length is known". None is needed; see #3. By hand.
- **Lines 289–290:** "the seed fails every cell" is true under the registered grade, which uses medians. Under pooled ratios the seed lies in the band at four windows (`referee-R1/report.md` 188–190). Name the weighting there.

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified. Nothing else was edited, and nothing was run. Nothing here bears on SAT, factoring or cryptography.
