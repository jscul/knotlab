# Every patch read faithfully to three steps, weighted equally: four stays most common to 36 knots, six rises slowly, and the patches stay selvage

Epic `SIX-CHAIN-20261130-001`, under G1 Space from a law, at the owner's go-ahead ("Could you take on 1?") on direction
1 of the six-leads pilots. Design, frozen predictions, reviews and results: [README.md](README.md). Code:
[sixchain.py](sixchain.py) and [exact.py](exact.py). Outputs: [gates.json](gates.json), [summary.json](summary.json),
`results.json.gz`, [exact_target.json](exact_target.json), `exact12.json.gz` and `pilots/`. Referee pending (R1).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: how does the law's own equal weighting spread the closed distinctions' counts? | **Status:** Successful | Every gate holds and every size converged; P2 holds; P1 is inconclusive |
| Local direction: is six typical under this weighting? | Continue | Not to 36 knots: four's share falls (0.66, 0.58, 0.53) and six's rises (0.15, 0.18, 0.20), but the closed distinctions stay 3.5% of all at every size and almost none is surrounded |
| Broader exploration | Known alternatives | The literature's uniform random disc triangulations (Brown's enumeration), whose free boundary also dominates; Euler's mean count of six in the bulk |
| Long-term goal: G1 Space from a law | Obstruction learned | The equal weighting is selvage-bound at every size tried: about 96.5% of distinctions lie on the selvage, so it never reaches the bulk where six could be typical |

The chain samples, at 12, 24 and 36 knots, every patch the law reads faithfully to three steps, each with the same
weight. It matches the exact listing at 12 knots and was proved in detailed balance there. Four is the most common
count at every size, but its share falls as the patches grow and six's and seven's rise. The mean count moves from
4.66 to 5.14. What does not grow is the closed part: closed distinctions stay about 3.5% of the distinctions at every
size, and a surrounded one appeared once in 4,800 samples at 36 knots. Under this weighting the patches stay mostly
selvage, so the question of six in the bulk is not reached. The next weighting must reach it.

**Next step:** Continue — proposed: #1, put to the owner

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A weight per closed distinction: tilt the same chain toward patches with a closed part, and read the surrounded counts | 3/3 — Barrier | 3/3 — Ready | Chains at 24 and 36 knots with a weight of 2, 4 and 8 per closed distinction, faithful to three steps → which count leads among surrounded distinctions, or a stop when the chains no longer mix | Proposed |
| 2 | Larger sizes under the equal weighting (48 and 72 knots): does six keep rising, and does it meet four? | 2/3 — Theorem | 2/3 — Testable | A faster chain, then 16 chains at 48 knots → six's and four's shares by size, or a limit | Alternative · deferred |
| 3 | The equal weighting with no law: the same chain over all patches, checked against the literature's counts of disc triangulations | 1/3 — Incremental | 3/3 — Ready | Chains with faithfulness switched off → closed distinctions per knot against the literature's 0.12 | Alternative · deferred |
| 4 | The six-weight study's scoring, handed to another session | 2/3 — Theorem | 3/3 — Ready | `sixweight.py --summarise-only` → its frozen predictions scored | Pending (Codex) |

1. **Payoff 3/3.** The bulk is where Euler's count holds the mean at six, and where the checks refuse surrounded short
   and odd counts. If six leads there under a weighting that only favours a closed part, the law's own refusals pick
   six once the selvage stops absorbing the shortfall. If four or a mix of four and eight leads, that is the bulk's
   answer. **Concreteness 3/3:** one factor in the acceptance ratio, and the same code and gates.
2. **Payoff 2/3:** it decides whether the drift toward six runs to a limit below four's share. **Concreteness 2/3:**
   steps already took 50–70 ms at 36 knots under load, so the chain needs speeding up first.
3. **Payoff 1/3:** a check of the chain against the literature, and the law's effect on the closed density.
   **Concreteness 3/3.**
4. **Payoff 2/3:** the growth's weighting under the same checks, the comparison these results need. **Concreteness
   3/3:** its runs are finished.

**STOP** on the equal weighting at these sizes: every gate held and the answer is clear (four is most common, six
rising). **GO** on direction 1, put to the owner, who has chosen each step in this line.

**Corrections:** none from this study.

**Goals:** G1 gets an "Obstruction learned" checkpoint row and a line under "Stands on". No goal changed.

**Assumptions:** A330 (the weighting) and A331 (the swap chain), scaffolds entered at the freeze. Their history lines
are added at close.

**Scaffolds:**
- A330 and A331.
- The checks: faithfulness to three steps (A323), and the four-step check on samples (A325).
- The 300-state pools.
- P1's margin of 0.03.

None was varied here. Direction 1 varies A330's weighting.

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3) still leads this line's tracker group. It was not taken, since it
belongs to the entanglement line.

**Advisor:** Fable 5.2 answered before the freeze, on the design and on the word "admissible". Both answers were
checked: the starts share one class at 12 knots (`exact_target.json`), and 7,528 of the 11,750 patches there have no
closed distinction, as it reckoned. Its Blocks were adopted with the reviewer's (README, "Review before the freeze").

## What was found

- **Gates: all seven hold.** (i) 144 of 144; (ii) 3,950 and 119; (iii) 14,985 pairs; (iv) the 12-knot match, and
  15.6 standard errors from the chain without its acceptance step; (v); (vi) exact balance at every size to 12; (vii)
  320 of 320 refusals.
- **Convergence: every size.** Split R-hat was at most 1.014, and the effective samples at least 2,234.
- **P1 is inconclusive.** Six's share moved from 0.183 ± 0.008 at 24 knots to 0.203 ± 0.006 at 36. The difference is
  0.019 (95% interval −0.001 to 0.040).
- **P2 holds.** Four is strictly first and six holds under a third, at 24 and at 36 knots.
- **P3, measured.**

  | Knots | Four | Five | Six | Seven | Mean count | Closed per patch | Patches with none | Closed share |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | 12 | 0.656 | 0.126 | 0.151 | 0.044 | 4.66 | 0.47 | 64% | 0.035 |
  | 24 | 0.581 | 0.102 | 0.183 | 0.075 | 4.95 | 0.88 | 44% | 0.035 |
  | 36 | 0.531 | 0.095 | 0.203 | 0.096 | 5.14 | 1.26 | 30% | 0.034 |

  - Surrounded distinctions: none at 12 and 24 knots, and one at 36, a four.
  - The four-step check refuses mostly through sevens. Among patches faithful to four steps seven's share halves, and
    six's rises a little (0.229 to 0.239 at 36 knots).

## Intuitions (exact links, not evidence)

- **Euler's count in the bulk, against the selvage.**
  - On a patch the closed counts satisfy Σ_off(6 − k) + Σ_on(3 − k) = 6 (the even-count proof's Lemma B, the
    literature's Gauss–Bonnet). With 96.5% of the distinctions on the selvage, the selvage terms carry the
    shortfall. That is why four can lead while the mean rises.
  - In the bulk of a large closed part the same count fixes the mean at six. The checks refuse short counts there when
    surrounded (the kept-ruler study) and sevens at four steps (here and the six-weight pilots). Even counts of six or
    more are never refused (the even-count theorem).
  - So in the bulk the law's own refusals and Euler's count together leave six, with pairs such as four and eight,
    as what can stand.
  - The cheapest test is direction 1.
- **The equal weighting is the literature's free-boundary disc.** Uniform random triangulations of a disc with a free
  boundary keep a fixed fraction of their vertices inside, about 0.12 per triangle with no law (the reviewer's
  computation from Brown's enumeration). Here the law cuts that to about 0.035 per knot. It refuses every closing at
  three and most at five, so fewer distinctions close. The cheapest test is direction 3.
- **The drift of the mean count.**
  - The closed fraction stays fixed while the mean count rises (4.66, 4.95, 5.14). The closed distinctions sit
    further from the selvage in larger patches, and their counts approach the bulk's.
  - The literature's local limits of random triangulations have mean six in the bulk.
  - The cheapest test is direction 2.
