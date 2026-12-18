# Draft notes: OBSTRUCTION-PAPER-20261218-001, "What Growth Reads of Its History"

Files in this folder: `what_growth_reads.tex` and `.pdf` (16 pages, no LaTeX warnings), `README.md`, `CITATION.cff`,
`replay.py` (standard library), `variant.py` (THIRD-KNOT's engine, copied; the only change is `set_rule` in place of the
environment variable `KNOT_W`), `replay.log` (the final full run), this file and the brief. Nothing was committed,
nothing under `publication/` was touched, and `research/LAW-NOTE-20261218-001/` was only read (its `replay.py` was copied
here and extended). Links in the PDF point to knotlab at commit `a16ba349b528ca8e4465c136e31e9928e084babe` (the local
knotlab HEAD), which holds every record linked; LAW-NOTE's draft and LINK-COUNT are not public, so the draft names them
without a link (it links LAW-NOTE's referee report, which is public).

## What each section rests on

| Draft | Statement | Source (file and line) | Status here |
| --- | --- | --- | --- |
| 01 | Definitions; cap three; L1, L2; the named and blind processes; d, short, linked; the 13-of-16 test | LAW-NOTE `what_the_law_can_see.tex` 98–107; THIRD-KNOT `finding.md` 15–40; its `preregistration.md` (frozen stop) | definitions |
| 02 | Lemma 2.1 (filling) | LAW-NOTE tex 109–116; ODD-EXCEPTIONS `messages/proof.md` 25 | proved |
| 02 | Lemma 2.2 (meeting) | LAW-NOTE tex 118–125 | proved |
| 02 | Lemma 2.3 (one exception) | LAW-NOTE tex 140–163; ODD-EXCEPTIONS `messages/proof.md` 74–96 | proved (shortened) |
| 02 | Theorem 2.4 (local tables) | LAW-NOTE tex 165–179; BEYOND-EIGHT `reduction/proof.md` 12–35 | proved |
| 02 | Theorem 2.5 (free fermions) | LAW-NOTE tex 198–296 (Theorem 2, Lemma 3); LAW-NOTE `referee-R1/report.md` §3, §6; SHARING-LINKS `freefermion.md` | **cited**, outline only (a precise citation to refereed records) |
| 03 | Theorem 3.1 (every knot rule) | LAW-NOTE tex 324–350; ODD-EXCEPTIONS `messages/proof.md` 7–43 | proved |
| 03 | Corollary 3.2 | LAW-NOTE tex 300–303, 357–366; LAW-NOTE referee §1 | proved |
| 03 | Exact scope; ring of a hank | LAW-NOTE tex 368–402 | computed (replay) |
| 03 | Proposition 3.3; histories A, B; growth of one-sided rules | LAW-NOTE tex 409–464 | proved; computed |
| 03 | Theorem 3.4 (menu by propagation) | LAW-NOTE tex 467–531, with its referee's fix (referee §5) | proved; the case table is prose, with the definitions of forcing, propagation and support restored |
| 03 | Joint states; Proposition 3.5 | LAW-NOTE tex 534–570, 589–597; THIRD-KNOT `advisor_close_answer.md` 63 (C3) | proved here |
| 04 | Variant; prior work | THIRD-KNOT `finding.md` 17–23; referee `report.md` 23–25, 232–243; PRODUCTIVE-CHOICES `third/proof.md` 1–5; THIRD-HOLDER `decision.md` 16–25, 42 | cited |
| 04 | Proposition 4.1 (two legalities) | THIRD-KNOT referee `report.md` 112–117; `finding.md` 149–164 | **proved here** in full |
| 04 | Coarse and fine hank data | THIRD-KNOT `finding.md` 27–32; referee `report.md` 9–14, 77–98 | definitions |
| 04 | Separation | THIRD-KNOT `finding.md` 114–147; referee `report.md` 59–98 | computed (replay through four births; five births not replayed) |
| 05 | Lemma 5.1 (holder counts) | THIRD-KNOT `advisor_close_answer.md` 50–55 (C1), 68–70 (C6) | **proved here** |
| 05 | Lemma 5.2 (Lemma A, histories) | THIRD-KNOT `finding.md` 44–54; referee `report.md` 122–139 | proved; restricted to histories, with two shared names |
| 05 | Lemma 5.3 (Lemma B) | THIRD-KNOT `finding.md` 56–66; referee `report.md` 141–150 | proved |
| 05 | Proposition 5.4 (odd rule) | THIRD-KNOT `advisor_close_answer.md` 32–34 (item 4, "a few lines", not written there); FLIP-MENU `preregistration.md` 42–46, 53–59 | **proved here**, at any cap |
| 05 | W0 account, computed; failures outside histories | THIRD-KNOT `finding.md` 166–187; referee `report.md` 15–19, 152–168 | computed (replay); the 9 one-check systems not replayed |
| 05 | Corollary 5.5 and the 16 samples | THIRD-KNOT `finding.md` 74–75, 189–210; referee `report.md` 170–212 | computed (replay, pair for pair) |
| 05 | Proposition 5.6 (count weights) | THIRD-KNOT `advisor_close_answer.md` 57–61 (C2); referee `out/press.txt` 3–4 | **proved here**, checked against `press.txt` |
| 05 | Lemma 5.7 (few allowed words) | none: new here | **new**, proved here; tested on 2,112 histories and 2,000 random systems |
| 06 | Flip menu; prior work | FLIP-MENU `finding.md` 30–32; referee `report.md` 264–270 (READ-THE-NEXT-SIX) | definition |
| 06 | Proposition 6.1 (seed) | FLIP-MENU referee `report.md` 188–197 | proved; computed on the 88 knot rules |
| 06 | Lemma 6.2 (F1) | FLIP-MENU `preregistration.md` 53–59; referee `report.md` 80–97 | proved |
| 06 | Theorem 6.3 (F2) | FLIP-MENU `preregistration.md` 61–80; referee `report.md` 99–117 | proved, with the referee's implicit step, the key fact, and I2 widened to "nonzero syndrome" |
| 06 | Corollary 6.4 | FLIP-MENU `preregistration.md` 82–87; referee `report.md` 118–127 ((iii)) | proved; (iii) at every cap, with the step from the forest to the blocks |
| 06 | Computed: F = S, joins, own histories, samples | FLIP-MENU `finding.md` 88–165; referee `report.md` 129–166 | computed (replay) |
| 06 | Sketch 6.5 (F3) | FLIP-MENU `preregistration.md` 89–98; referee `report.md` 168–184 | sketch, labelled; the 2,023-start test not replayed |
| 06 | Remark 6.6 (quotient) | FLIP-MENU `finding.md` 228–243 | intuition, labelled |
| 07 | Three-name flips | FLIP-MENU referee `report.md` 199–231; `finding.md` 351–377; THREE-FLIP `brief.md` | exploratory (replayed); placeholder for THREE-FLIP |
| 08 | G1 | sections 3–7; `docs/CORRECTIONS.md` 242–371 (entries of 2026-12-17 and 18) | interpretation, scoped |

## What I proved that was only sketched or stated before

- **Proposition 4.1** (THIRD-KNOT referee `report.md` 112–117 had the hand argument in three bullets): written out, with
  the fresh count chosen so that w + a + b is 3 or 5.
- **Lemma 5.1** (C1 of the closing advice, `advisor_close_answer.md` 51–55; "checked by counting" in THIRD-KNOT
  `decision.md` 26–27): T + 2S = 2(K − 1) and c = 1 + T/2 + (S − ρ), with C6's reading of "two or more checks".
- **Proposition 5.4** (the menu account under the odd rule; `advisor_close_answer.md` 32–34 said "a few lines"): the
  coset argument, with FLIP-MENU's latest-born-knot argument for consistency and full rank, at any cap.
- **Proposition 5.6** (C2, `advisor_close_answer.md` 57–61): the identity 2^(L−1) − A + A_e/2 and the bound
  (1 − a)/(1 − 2a), checked against the referee's recorded spreads (1.5491 ≤ 1.5877, 1.5974 ≤ 1.6907).
- **Proposition 3.5** (C3, `advisor_close_answer.md` 63, and LAW-NOTE's identity 2Z' = 64Z + Z + C): any cap.
- **Lemma 5.7 (new).** C2 drew "the count draw is blind" from "a ≈ 2^−c" and "c ≥ 52 at 100 births"
  (`advisor_close_answer.md` 59, 61). Lemma 5.7 bounds the allowed share from above by the parity checks on knots with
  own names, through a pinning argument; it is tight at the seed, holds at all 2,112 histories through four births and on
  2,000 random systems that are not histories, and gives a ≤ 2^−22.15 at the end of all sixteen samples, so the count
  weights there lie within 1 + 2.15·10⁻⁷ (stated as 1 + 2.2·10⁻⁷). Not refereed.
- **Corollary 6.4 (iii)** at every cap, with "exactly cap knots and two spent names per hank" and the step from the
  forest of sets to the blocks; **(i)** with the invariant that no available name has syndrome 0.
- **Theorem 6.3**: the referee's implicit step (I2 for the old pairs after a birth) and the key fact (no birth changes
  the syndrome of a name it does not take) are written into the proof as facts (a) and (b).

## Found wrong or imprecise in the sources (for the orchestrator to log)

1. **"Weighting by counts is within a few percent of uniform" is wider than its support.**
   - Where: THIRD-KNOT `decision.md` 8, and the report as sent at 37 ("Weighting the draw by counts cannot help either,
     since every pair's weight lies within a few percent of every other"); FLIP-MENU `finding.md` 215–216 ("gives nearly
     the same weight to every pair") and 218–220 (lists "draws weighted by counts" among the readings closed); the
     CORRECTIONS entry of 2026-12-18 on the flip menu's stop ("The evidence closes ... draws weighted by counts").
   - What is true: joint-state counts are within 33/32 at every state (Proposition 3.5). Missing-word-pair counts spread
     by 1.55 to 1.60 at the four-birth states the referee computed (`press.txt` 3–7: 1.5491, 1.5974, and 1.0769, 1.1821,
     1.5327 on samples 1, 2 and 10 after three or four births), and lie within 1 + 2.2·10⁻⁷ at the end of the sixteen
     cap-three samples (Lemma 5.7, proved here). No growth weighted by counts was run, and it need not reach those states:
     a growth that takes one name held twice and one held once at every birth keeps c fixed (C1), and at c = 2 under W0
     the allowed share is at least 1/4, where Proposition 5.6 gives no factor below 1.5. At cap two the allowed share is
     at least 1/2 at every state, so Proposition 5.6 never applies there.
   - So the count reading is bounded at the samples' states, not closed. Suggested verdict: **Narrowing** (Overreading).
     The draft states the scoped version.
2. **C2's reason was an estimate in the wrong direction.** `advisor_close_answer.md` 59 ("a = A/2^L ≈ 2^−c") and 61
   ("c ≥ 52 ... the count draw is blind"), repeated in THIRD-KNOT `finding.md` 360–362. On W0 histories 2^−c is a
   **lower** bound on a (the words whose odd system is solvable form a coset of codimension c), not an upper bound: at
   both of the referee's equal-hank pairs c = 2 while a = 0.270 and 0.290. The conclusion at 100 births stands by Lemma
   5.7. Suggested verdict: **Not a block** (Wrong step: a right conclusion at those states for an unproved reason).
3. **Minor, already handled by the records' referees** (no new entry needed): THIRD-KNOT `finding.md` 44 ("any holder
   cap") and 49 ("at most four" shared names; two in a history), both fixed by its referee and by Lemma 5.2 here.

I found no error in FLIP-MENU's F1 and F2, in THIRD-KNOT's Lemma B, or in the parts of LAW-NOTE carried over. Every
number replayed matches its record to the unit.

## Words

- "Draw" and "reading": the glossary (`publication/knotlab/INTUITIONS.md`, "Sample" 7560 and "Reading" 7135) keeps
  "draw" out and gives "reading" a fixed meaning. The records' frozen "named draw" and "blind draw" are written as the
  **named process** and **blind process**, whose chances are their weightings, with the records' name given once; a
  "tape" is a **sample**; "readings" of the table are **menus**; THIRD-KNOT's two hank readings are **coarse** and
  **fine hank data**. "Hank" is the glossary's word (A688); with three holders the draft says **hanks of the incidence
  graph** and notes the re-encoding at two holders.
- "Steps apart" is the glossary's count between distinctions; the draft counts **holder steps** (glossary) between knots.
- **Joint state** (glossary) replaces "full state", so "full" means only a full knot. "Link" is no longer the draft's
  word for a spent name (the glossary's link is classical ropes); "linked" and "doubled link" stay as THIRD-KNOT's
  frozen measures, glossed. "Check" means only a parity check; verifications are "tests".
- Records' words kept, each defined at first use: full knot, own name (with a note that the glossary's "loose" is the
  same idea in growth by the joining rule), rich knot, check, taken pair (FLIP-MENU's replacement for "twin"). New here:
  **cut name** (after the glossary's cut knot). "Chord", "forest", "syndrome" and "cokernel" are marked once each as the
  literature's.
- The three-name menu is written F₃ (the referee's T), since T counts names held twice. The number of a knot's hanks in
  Theorem 3.4 is g, since d is the holder-step count. "Dimension" is used only in the glossary's sense (how fast balls
  grow), in section 7.

## What a referee should press first

1. **The count bounds**: Lemma 5.7 (the only new proof: conditioning on non-parity letters, independence of the pinning
   events, the case with more unpinned knots than parity checks, the distinct-names hypothesis) and what the text claims
   beyond it (bounded at the samples' states, not closed; cap two; a count-weighted growth that keeps c = 2).
2. **Theorem 6.3 and Corollary 6.4** as rewritten: the widened I2, the invariants under every legal birth at caps three
   and up, and the forest-to-blocks step of (iii). Section 8's flip-menu sentence must keep "on its own histories".
3. **Proposition 5.4 and Lemma 5.2**: that "history" suffices (latest-born knot; at most two shared names), and that the
   W0 account, computed and not proved, is never used as a theorem.
4. The scope sentences of section 8 and the abstract against the referees' narrowings, and the placeholder in section 7.

## Advisor consultation (once, on the finished draft)

Asked through `/tmp/advisor/ask_opus.sh` (Opus 5.5 at max effort, standing in for Fable 5.2; ticket
`20261218T103506Z-obstruction-paper`; answer saved at `/tmp/advisor/20261218T103506Z-obstruction-paper.answer.md`). It
found **no counterexample** to any statement as written, and listed proof gaps, scope sentences and words. Adopted (each
checked by hand or by the replay):

- **Lemma 5.7**: added the hypothesis that each knot's places hold different names; "chance at most 2^−max(m,0)";
  knots outside R may have any rule (free strengthening, true by the proof). Its other suspected hypotheses are harmless,
  as it said.
- **Proposition 5.4** holds at every cap; the seed's eight names count as its fresh names. Stated so, with the
  two-identical-knots example outside histories.
- **Lemma 5.2**: noted that its first clause needs no history and its second only at most four shared names.
- **Corollary 6.4**: I2 now includes "nonzero syndrome" (needed for (i)); (iii) has the step from the forest of sets to
  the blocks, "hank" means a block holding a spent name, and the cap is no longer called m.
- **Propositions 3.5 and 5.6**: a ≥ 1/2 at every cap-two state, so Proposition 5.6 never applies at cap two; on W0
  histories a ≥ 2^−c, so C2's estimate is a lower bound; the ring-history factor is "at most 1 + 7.17·10⁻⁶" (the replay
  now asserts the maximum over all pairs, 2,146 against 66; 7.11 was one pair).
- **Shortening of sections 2–3**: Lemma 2.2's last step restored; Theorem 3.4's definitions (forces, propagation,
  supported, a hank's parity forcing its last bit) restored; Corollary 3.2's definition of "same labelled hank tree"
  restored; the letter clashes (d, T, H, F) removed. Sketch 6.5 now names its extra case.
- **Scope**: "every other count rule on eight places" (not "every other rule that passes the knot test"); counts
  "bounded, not closed", with the c = 2 growth and cap-two remarks; "a ≤ 2^−22.1" and "1 + 2.2·10⁻⁷" rounded toward the
  weaker value (the replay asserts −22.16 < log₂ a < −22.15); "the samples' states" instead of "the law's own growth";
  §8's flip-menu sentence says "on its own histories from the seed"; "two refereed studies" (not three) and "with
  proofs" (not "full proofs"); "what would be needed" became "one candidate", with "merging alone is not enough"; the
  THIRD-HOLDER sentence gives that record's purpose and status; the smallest systems are marked "not histories".
- **Words**: all of the "Words" section above, and the subtitle (now "Missing tables, menus, and the joins growth cannot
  use", since the flip menu grows less than blind growth and the cap-two law is not blind).

Not adopted: renaming "own name" to "loose name" (the glossary defines loose for the joining rule; the draft notes the
overlap instead).

## Replay record

Final full run (`python3 replay.py` under an 8 GB cap, final code): every assertion passed in 1,023 s on a loaded host;
its output is `replay.log`. The quick run (`--quick`) passed in 103 s. An earlier full run passed in 503 s before the
last additions (Lemma 5.7 on random systems, the ring maximum, the rounding asserts). Every sample reproduces its record pair for pair: THIRD-KNOT's
16 variant and blind samples at caps three and four, FLIP-MENU's 16 flip samples at both caps, and the referee's 16 probe
samples and its holder-step means.

## Changes after the referee and THREE-FLIP (the coordinator's message)

The draft's referee (`referee-R1/report.md`) found no Block and asked for fixes F1 to F10. Applied in
`what_growth_reads.tex` (now 17 pages, no LaTeX warnings), `README.md` and `replay.py`:

- **F1.** "Reading" in the glossary's sense only: section 5's last sentence says "this weighting by counts", section 8
  "that weighting of the table"; a leftover "the other readings" in section 7 became "when the newest holder, or an own
  name's one holder, is counted".
- **F2.** Lemma 5.3 now states "in which each knot's places hold different names".
- **F3.** Theorem 6.3 and Corollary 6.4 say "under O (and so under E, by Lemma 6.2, since F is the same on histories)".
- **F4.** Section 7's interpretive sentences on the probe are gone; the probe is kept as background (one sentence).
- **F5.** "a ≤ 2^−22.15"; section 8 says "within a factor 1 + 2.2·10⁻⁷" (as does the abstract).
- **F6.** Front matter: "three refereed studies: one changed the holder cap, one the menu, and one grew a menu of
  three-name flips"; the authorship box says sections 4 to 7 rest on three studies, and that the referee upheld every
  statement of the draft before section 7 was filled in.
- **F7.** The register now has A692 to A695 (the named draw, the short measure, L1, the hank data with three holders);
  section 8 cites A689 to A695 and names the three-name menu as THREE-FLIP's scaffold.
- **F8 (optional, adopted).** After Proposition 5.6: a < 1/2 makes the menu complete, so the count bound and the filling
  of the menu are one fact, and Lemma 5.7 certifies a complete menu wherever it gives a < 1/2.
- **F9 (optional, adopted).** After Lemma 5.3: the pinning step appears earlier as PRODUCTIVE-CHOICES's "mixed tails"
  (`third/proof.md` 39; the record is cited once, in section 4).
- **F10.** `replay.py` prints "Mean holder steps"; "subspace" is marked once as the literature's.

**Section 7 filled with THREE-FLIP-20261218-001** (refereed, no Block; `finding.md` "After the referee" read first and
followed where it differs; `referee-R1/report.md` items 1 to 5):
- Lemma 7.1 (THREE-FLIP's T1) with its proof (`preregistration.md` 36–53): only a three-name birth spending both names
  merges classes of the quotient, and it closes its witness's class; 0 violations in 1,638,400 births (`finding.md`
  72–97).
- Growth to 25,600 births, 16 samples per arm (`finding.md` 141–178): holder steps add 0.95 to 1.03 (FT) and 0.85 to 0.90
  (TF) per doubling; flat by the frozen slope rule (14 and 16 of 16 to 6,400; 16 of 16 over eight doublings; pooled β
  0.021 and 0.010).
- Reach as the referee calibrated it (report item 1; finding 473–481): D ≤ 4 excluded in the frozen window, D ≤ 5 over
  all eight doublings; Eden growth on Z^5 reads flat on 9 of 16 at 6,400 and on Z^6 to Z^8 flat or falling to 25,600;
  fourth-power growth excluded at these sizes; six or more dimensions cannot be told from a logarithm.
- Ends undecided (12 and 6 of 16; 13 needed), so the obstruction to a fixed D rests on the increments alone (report item
  2); births at all ages (0.48 and 0.50 with the oldest holder; 0.41 to 0.43 with the others, report item 3); scaffolds
  (report item 4); BOND-WIDTH-20261211-001 cited once for the mechanism (report item 5), linked to knotlab.
- Labelled "computed, refereed; not replayed at these sizes". THREE-FLIP's tapes use a faster draw of the same weighting,
  so this replay cannot reproduce them cheaply; it now checks Lemma 7.1 at every birth of its own 32 samples of 100 births
  (FT and TF): c rose at 2,048, stayed at 1,037 and fell at 115 births, classes merged exactly at the 115 F₃ births that
  spent both names, and TF fell back to F once per sample, at the first birth (asserted).

**Abstract, cover table and section 8**: three-name flips are no longer "open" but bounded as above, with the ends
question open; section 8 states the reach (D ≤ 4, D ≤ 5 over eight doublings, not six or more) and that the benchmark
is excluded at the sizes reached, not at every size. The records and status tables add THREE-FLIP (refereed),
BOND-WIDTH and Lemma 7.1.

**Replay**: `python3 replay.py --quick` passed in 69 s with the final code (`replay_quick.log`). The full run was not
repeated after these changes; the last full run (`replay.log`, 1,023 s) predates only the Lemma 7.1 check and the
"holder steps" wording.
