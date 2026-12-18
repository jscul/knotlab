# Referee R1: OBSTRUCTION-PAPER-20261218-001 ("What Growth Reads of Its History", draft of 18 December 2026)

**Verdict: fixes needed (all minor). There is no Block.** Every theorem, lemma and proposition is correct as stated; I
found no counterexample with code of my own, inside or outside histories, including where a statement claims more than
histories. Lemma 5.7, the one new proof, is correct line by line and survives a wider random test than the draft's. Every
number marked "computed (replay)" matches: I ran the **full** replay (all checks passed in 739 s; its output equals the
author's `replay.log` line for line) and `--quick` (107 s). The scope matches the referees' narrowings, with one widening
that a proof supports (Theorem 6.3 at every cap of three or more, which I checked). The fixes are words, one hypothesis
in a proof, one theorem statement, one exploratory sentence in section 7, two roundings and a register gap.

| Claim | Verdict | Note |
| --- | --- | --- |
| Lemmas 2.1–2.3, Theorems 2.4, 2.5, 3.1, Corollary 3.2, Proposition 3.3, Theorem 3.4 | Upheld | Carried from the refereed LAW-NOTE; shortened proofs reread (Theorem 3.1's counting step, Theorem 3.4's case table by hand); numbers replayed |
| Proposition 3.5 (33/32) | Upheld | Proof checked; Z′ = 32Z + Z(x=y) by brute force on 40 random histories, caps 2–4 |
| Proposition 4.1 (L1 against L2) | Upheld | Proof checked; holds on 600 random old systems that are not histories (old knots of 3–7 places, random rules) |
| Separation (computed), section 4 | Upheld | 79/5 groups, 391,835,672 and 190,576,656 words replayed; five-birth counts are the referee's, correctly marked |
| Lemma 5.1 | Upheld | Proof checked; 2,000 random cap-3 histories |
| Lemma 5.2 (histories) | Upheld | History suffices (two shared names); remark "at most four shared" upheld on 240 systems (and complete at all 110 with five or six shared) |
| Lemma 5.3 (any system) | Upheld; wording | Proof's f_λ needs distinct names per knot (fix F2); 64 random systems meeting it, all complete |
| Proposition 5.4 (odd rule) | Upheld | History suffices at every cap, for any spent set; full row rank on 900 random histories, caps 2–7; L1 rule by brute force on 150 |
| Corollary 5.5 and the 16 samples | Upheld | Replayed pair for pair; 1,565 + 34 + 1 |
| Proposition 5.6 | Upheld | Identity and bounds checked; optional corollary F8 |
| Lemma 5.7 (new) | Upheld | Proof correct; 3,300 random systems (wider than the draft's), no violation, tight cases found; end-of-sample bound recomputed independently: 2^−22.153 |
| Count-weighting scope ("bounded, not closed") | Upheld | Matches CORRECTIONS 2026-12-18 (two entries) and the referees |
| Proposition 6.1 | Upheld | All 510 count rules by brute force: only O and E |
| Lemma 6.2 | Upheld | 11,342 flips on 400 random systems that are not histories, O and E |
| Theorem 6.3 (widened I2, every cap ≥ 3) | Upheld; statement fix F3 | Invariants checked case by case; F's own histories exhaustive through six births at caps 3–6; random deep tapes |
| Corollary 6.4, (iii) at every cap | Upheld | Forest and forest-to-blocks steps checked; (i)–(iv) at every state enumerated |
| Sketch 6.5, Remark 6.6 | Correctly labelled | — |
| Section 7 (probe) | Numbers upheld; wording fix F4 | Replayed; one interpretive sentence contradicts the next |
| Section 8 and abstract (scope for G1) | Upheld | Matches the narrowings; Theorem 6.3's every-cap claim exceeds "caps three to six" by a checked proof |
| Words | Fixes F1, F5, F6, F10 | Two leftover "reading"s; otherwise as the advisor's word pass left them |
| Prior work; publication hold | No duplicate; no hold | Optional credit F9 |

Code: `referee-R1/code/` (`eng.py`, a brute-force engine over all words and all spent assignments, imports nothing from
the draft's `replay.py` or `variant.py`). Outputs: `referee-R1/out/`. Every run was capped at 8 GB or less with
`systemd-run` and stopped within 20 minutes.

## 1. Theorems, line by line

**Lemma 5.7 (pressed first).** Every step holds.
- For v in N(u) the two pinning names carry different letters, so every completion gives v a row that is not constant,
  hence odd. Summed over a check λ ⊆ N(u), spent names cancel and f_λ(u) = |λ|.
- The checks inside N(u) are the checks of R intersected with one coordinate hyperplane per knot of R \ N(u), so their
  dimension is at least r(R) − |R \ N(u)| = m.
- The parity letter p_v has coefficient λ_v in f_λ, because p_v is held by v alone and once (the distinct-names
  hypothesis). So a basis of the checks inside N(u) gives affine equations in the parity letters with independent
  coefficient vectors, holding with chance exactly 2^−dim ≤ 2^−max(m,0).
- N(u) depends only on pinning letters, which are disjoint from parity letters and from other knots' pinning letters,
  so the events v ∉ N(u) are independent with chance 2^(2−o_v), and E 2^|R∖N(u)| = Π(1 + 2^(2−o_v)).
- o_v = 2 contributes a factor 2 against one check at most, so it is harmless; knots outside R and their rules enter
  only through r(R). Tight at the seed: 130/256.
- **Test** (`t_lemma57.py`, seeds 1–3): 3,300 random systems with knots of 3 to 8 places, R-knots with any row rule
  inside "odd rows and constant rows" (W0-like, O, one constant, random subsets of odd rows), knots outside R with
  arbitrary row or count rules (K2 or not), names held by one to four knots, any spent set, bound minimised over every
  R. The bound is below 1 at 509; no violation; equality at 23 nontrivial systems.
- **The application at 100 births** (`t_tapes_bound.py`): from the pairs THIRD-KNOT's referee recorded with its own
  engine (`grow_ref_cap3_pairs.json`), my own rank code gives a ≤ 2^−22.153 at the worst sample (sample 15), so the count
  weights there lie within 1 + 2.144·10^−7; spent names 36–49, full knots 19–42, c ≥ 52. All as stated.

**Proposition 5.6 and the count-weighting scope.** The identity 2^(L−1) − A + A_e/2 and both bounds are right for any
table. The scope is stated correctly: bounded at the samples' states, not closed; cap two excluded (a ≥ 1/2 there, by
Lemma 2.1 for every rule with K2, not only W0); the c = 2 growth argument is right (one name held twice and one held once
per birth keeps T and S − ρ, and a ≥ 2^−c = 1/4 gives no factor below 1.5). The joint-state and missing-word counts are
now in separate sentences, as the correction entry asks.

**Theorem 6.3 and Corollary 6.4.** I1 and I2 (with "nonzero syndrome") hold after each of the three legal kinds of
birth: two own names of v (new coordinate f; the pair gets e(v) + f, last coordinate 1, carried only by it); a taken pair
that stays available (cap four or more; s(x) + f); a taken pair that is spent (rank +1, c unchanged, e(k) = s(x), which
I2 makes nonzero and no knot's vector, and only x and y carried it). Facts (a) and (b), that no birth changes a syndrome
of a name it does not take, are right. Corollary 6.4: (ii) by counting; (iii) the forest argument (a knot is a later
member of at most one set; the latest knot on a cycle is a first member, whose set's other members are later) and the
forest-to-blocks step (a cycle through two sets maps to a closed walk without immediate reversal) are both right at every
cap; (iv) the newest knot's six own names. **Computed** (`t_flip.py`, F decided from its definition by spans, with exact
brute-force tables under O and E through two births): F's own histories number 1, 1, 3, 13, 77, 571, 5,078 (cap 3;
5,744, as the draft), 7,445 (cap 4, as the draft), 7,700 (cap 5) and 7,723 (cap 6) through six births; at every state
every F pair has equal holders and (i)–(iv) hold. Random deep tapes (`t_flip_fast.py`, uniform over F pairs, a weighting
different from the named process) at caps 3, 4, 5, 7 and 8 found no F pair with different holders (section 6).

**Whether "history" is enough for Proposition 5.4 and Lemma 5.2.** Yes. Proposition 5.4 uses only that a knot's fresh
names have no earlier holder, so a nonzero check's latest knot holds them once within the check and they cannot be spent;
this holds at every cap and for any spent set. Lemma 5.2 uses only that two knots of a history share at most the later
one's two taken names. Both fail outside histories exactly as the draft says (replayed systems).

**Propositions 3.5, 4.1, Lemma 5.1.** Proved correctly from the hand arguments. Proposition 4.1 needs no history: the
argument uses only the new knot.

**Lemma 5.3.** The statement survives every test, including 76 systems in which a knot holds a name at two places
(`t_lemma53_repeat.py`). But the proof's f_λ ("the ones held by an odd number of knots of λ") miscounts a name a knot
holds twice, and "use the third [own name] to make f_λ ≠ |λ|" fails if that name is doubled. Add the hypothesis
"each knot's places hold different names", as was done for Lemma 5.7 (fix F2).

## 2. Numbers and records

- Full replay run (739 s, 8 GB cap): every assertion passed; output identical to `replay.log`. Quick run: passed.
- Independent recomputations agree: F's own histories (caps 3, 4), Proposition 6.1 (510 rules), the end-of-sample
  bound, the 16 samples' spent names, full knots and c.
- Records checked against the draft's citations: THIRD-KNOT referee report (items 1–4, sections 2–6, `press.txt` lines
  3–4: 1.5491, 1.5974); FLIP-MENU referee report (items 1–6, sections 3, 5–7, including the probe's table and "caps three
  to six"); THIRD-HOLDER decision (purpose and "referee pending"); PRODUCTIVE-CHOICES `third/proof.md` (title and
  content); READ-THE-NEXT-SIX decision, item 2; ODD-EXCEPTIONS `messages/proof.md` ("Necessity", "Parity with arbitrary
  exceptions"); A688–A691; CORRECTIONS of 17 and 18 December. Each says what the draft says it says.

## 3. Scope for G1

The draft's account matches the referees': L1 at cap two (Theorem 3.1) and at caps three and four (the lemmas hold at
every cap of three or more; the draft claims the samples' caps only, which is narrower); the flip menu under the parity
rules (Theorem 6.3, proved at every cap of three or more and tested at caps three to six); every other count rule's flip
menu empty from the seed; three-name flips open; count weights bounded, not closed, since no growth weighted by counts
was run. The menu account under W0 is labelled computed, never used as a theorem.

## 4. Fixes

- **F1 (words).** Section 5's last sentence ("this reading of counts") and section 8 ("that reading of the table") use
  "reading" outside the glossary's sense; write "this weighting by counts" and "that weighting of the table".
- **F2 (proof).** Lemma 5.3: add "in which each knot's places hold different names" (section 1).
- **F3 (statement).** Theorem 6.3 and Corollary 6.4 say "under O"; the abstract and section 8 claim both parity rules.
  Add "(and so under E, by Lemma 6.2, since F is the same on histories)".
- **F4 (section 7).** "Its increments ... shrink, where a finite dimension would need them to grow. Four sizes cannot
  tell a logarithm from a fourth root." The second sentence contradicts the first (a fourth root makes increments grow),
  and three increments from four samples with no interval carry no interpretation. State the numbers only, and replace
  the interpretation with THREE-FLIP's frozen outcome when the placeholder is filled. (THREE-FLIP's draft finding, read at
  03:45 and not refereed, reports increments of 0.95 to 1.03 per doubling to 25,600 births, so the shrink seen at 25 to
  200 births did not persist there.)
- **F5 (rounding).** "a ≤ 2^−22.1, so ... within 1 + 2.2·10^−7": from 2^−22.1 the factor is 1 + 2.22·10^−7. The true
  values (2^−22.153; 1 + 2.144·10^−7) satisfy both, but the stated pair does not follow. Write "a ≤ 2^−22.15". Section 8's
  "by at most 2.2·10^−7" should read "within a factor 1 + 2.2·10^−7", matching "by up to 1.6" in the same sentence.
- **F6 (front matter).** "two refereed studies that changed the law's menu": THIRD-KNOT changed the cap, FLIP-MENU the
  menu.
- **F7 (register).** The draft names as scaffolds the hank data with three holders ("a scaffold of THIRD-KNOT"), L1, the
  named process and the short measure; `docs/ASSUMPTIONS.md` has entries only for A688–A691. Add entries, or say these are
  THIRD-KNOT's frozen measures without entries (the orchestrator's call).
- **F8 (optional).** Proposition 5.6's lower bound gives, by itself, that a < 1/2 makes every pair legal under L1 (more
  than half the words missing, so some u and u + e_x + e_y are both missing). One line would join the count bound to the
  menu filling, and Lemma 5.7 then certifies a complete menu too.
- **F9 (optional credit).** The pinning step of Lemmas 5.3 and 5.7 (two letters of a knot kept different force an odd
  row; one more free letter breaks the total) appears earlier in PRODUCTIVE-CHOICES `third/proof.md` ("mixed tails", line
  39 and "Ordinary control on whole births"); THIRD-KNOT's referee asked for a line crediting it.
- **F10 (cosmetic).** `replay.py` prints "Mean steps apart between knots" for what the draft rightly calls holder steps
  (the glossary's steps apart count co-knotted pairs between distinctions). "Subspace" in Proposition 5.4 could be marked
  once as the literature's. "Own name" overlaps the glossary's "loose" (the draft notes it; John's or the advisor's call).

## 5. Words, prior work, publication hold

- **Words.** "Hank" is used in the glossary's sense at two holders, and "hanks of the incidence graph" is defined for
  three, with the re-encoding at two holders noted. "Named process" and "blind process" fit the glossary's process and
  weighting, with "named draw" given once. "Coarse" and "fine" hank data are defined at first use and clash with nothing
  in the glossary. "Holder steps" is the glossary's word and is used as defined. "Joint states" is the glossary's word.
  "Cut name" was put to the advisor and parallels "cut knot". No words from a space of two or three dimensions are used
  for the program's objects; "edges", "chord", "forest", "syndrome", "cokernel" and "Fano matroid" are marked as the
  literature's; "balls" appears only in the glossary's own definition of dimension. Known results (Feder; Kazda,
  Kolmogorov and Rolínek; Bravyi; Bouchet; Freuder; Beeri et al.) are cited once with what the paper adds.
- **Prior work.** `track.py objects` to 2026-12-18, excluding this record, for "allowed share", "share of allowed words",
  "pinning", "parity check", "count weights", "missing-word pairs", "pairs of missing words", "fraction of missing words",
  "syndrome", "flip menu", "full knot", "two full knots", "holder counts", "odd rule coset", "constant row", "odd rows
  forced", "independent checks", "near uniform weight", "blind draw", "doubled link", "quotient of the knots", "names with
  the same holders": no record states Lemma 5.7, Proposition 5.6 or the holder identity. Nearest: READ-THE-NEXT-SIX,
  OLD-MEETS-NEW, COMMON-SETTING and PAIR-FORECAST count missing words per pair at cap two, where Proposition 5.6 never
  applies; PRODUCTIVE-CHOICES for the pinning step (F9). THIRD-KNOT and FLIP-MENU are the sources, cited.
- **Publication hold.** The paper decides tables of small states exactly, the odd rule by linear algebra over the
  two-element field, and bounds a share by counting. Nothing amounts to an efficient general method for SAT, factoring or
  cryptography. Agreed.

## 6. Runs

| Run | Result |
| --- | --- |
| `replay.py` (full) | all checks passed, 739 s; output identical to `replay.log` (`out/replay_full.log`) |
| `replay.py --quick` | passed, 107 s (`out/replay_quick.log`) |
| `t_lemma57.py` seeds 1–3 | 3,300 systems, 509 with a bound below 1, no violation, tight at 23 |
| `t_tapes_bound.py` | worst end-of-sample bound 2^−22.153, factor 1 + 2.144·10^−7 |
| `t_misc.py` 41, 53, 52, 54, 35, 51, 56 | Propositions 4.1, 5.4, 5.6, 3.5 and Lemmas 5.1, 5.3, 5.2's remark: no failure |
| `t_lemma53_repeat.py` | Lemma 5.3 with doubled names: 76 systems meeting it, all complete |
| `t_lemma62.py` | 11,342 flips on 400 non-history systems agree with the syndrome rule |
| `t_prop61` | of 510 count rules only O and E have a nonempty flip menu at the seed |
| `t_flip.py enum`, caps 3–6 | F's own histories through six births: 5,744 / 7,445 / 7,700 / 7,723 states, Theorem 6.3 and (i)–(iv) at every one |
| `t_flip_fast.py`, `t_flip_fast78.py` | random deep tapes, uniform over F pairs: 6 tapes of 150 births at caps 3, 4 and 5, 4 tapes of 100 births at caps 7 and 8; every F pair has equal holders at every state, (i)–(iv) at every checked state (hanks of 3 and 4 knots at caps 3 and 4; no name spent at caps 5, 7, 8 on these tapes, so (iii) is vacuous there) |
| Not run | cap 6 deep tapes (cut by the 1,100 s limit during cap 6; cap 6 is covered by the exhaustive enumeration); a first, slower tape run (`t_flip.py tapes`) was cut by its limit with no output and is superseded |

**Corrections:** none found against a claim that has left its session. The author's two candidates (count weighting
closed; "a ≈ 2^−c") are already logged in `docs/CORRECTIONS.md` (2026-12-18), and the draft states the corrected scope.
**Goals:** none moved by the referee. The draft's G1 account is supported as scoped.
**Assumptions:** none added. Fix F7 asks for register entries for the scaffolds the draft names without one.
**Scaffolds:** my test systems, their weightings and the uniform weighting over F pairs on the deep tapes are mine and
test only the statements; no verdict above depends on them beyond "no counterexample found".
