# Referee R1: PAPER-REVISION-20261218-001 (second draft of "What Growth Reads of Its History", changed text only)

**Verdict: fixes needed. There is no Block.** The inserted section is HEIGHT-BOUND's refereed `paper_section.tex`
(lines 8–138) word for word, apart from the one stated edit (the BOND-WIDTH sentence) and the added replay paragraph.
Lemma 7.2, Corollary 7.3 and Propositions 7.4 and 7.5 are correct, and every number in the section matches HEIGHT-BOUND's
`finding.md`, its `bench/out/summary.json` or its referee's report. The section's own scope matches the record. The fixes
are mostly on page one and in section 8, where a few condensed or new sentences say more than the record. The largest is
the new table row "Every menu, as size grows". The others are:
- one wrong description of BOND-WIDTH's rule, carried from the first draft;
- a missing source for the known result;
- two small gaps in the proofs as written;
- words.

Replays:
- `replay.py --quick` passes in 81 s. Its output is identical to the author's `replay_quick.log`, line for line.
- `--only height` at full census depth passes in 27 s. It asserts the paper's 2,112 and 1,500, which `--quick` does not
  reach.
- The **full replay** passes in 537 s. Its output equals the first draft's `replay.log` line for line, except the probe
  line reworded by the first referee's fix F10, the Lemma 7.1 line added after that log, and the two new `height` lines.

Every run was capped with `systemd-run --user --scope -p MemoryMax=8G` and finished within 20 minutes
(`out/quick.log`, `out/only_height.log`, `out/full.log`).

## Changed hunks and verdicts

| # | Hunk (new lines) | What changed | Verdict |
| --- | --- | --- | --- |
| 1 | 20, 37–38 | "Second draft" footer and top line; spacing | Upheld |
| 2 | 46–62, abstract | Condensed; the height bound and its scope added | **Fix** (F2, F3, F14). The new closure's scope is right, but two condensations change statements |
| 3 | 64–70 | The question condensed; "four refereed studies" | Upheld |
| 4 | 72–86, table | Row 7 narrowed; new row "Every menu, as size grows" | **Fix** (F1). The new row is unqualified |
| 5 | 90–101, authorship | Four studies; new text not refereed | **Fix** (F4). "An AI referee upheld the first draft" overstates |
| 6 | 150–152, §1 | Section 7 also bounds holder steps | Upheld |
| 7 | 737, §7 heading | "and the size growing"; "no fixed number of directions" | Upheld; a subtitle qualifier is optional (F14) |
| 8 | 748–749, 771 | "dimension" → "number D of directions" | Upheld |
| 9 | 781–782 | "directions"; "The bound below reaches beyond these sizes" | Upheld |
| 10 | 786–788 | As size grows, the obstruction rests on Lemma 7.2 and the measured count | Upheld; wording (F11) |
| 11 | 799–942 | The inserted section, the moved BOND-WIDTH sentence, the small-size replay paragraph | Proofs and numbers **upheld**; **fixes** F5–F10 and F14 |
| 12 | 957–996, §8 | Closure paragraph, scope, scaffolds, what would be needed | **Fix** (F10–F13) |
| 13 | 1032, 1062–1064 | Records and status tables | Upheld; one nuance (F14) |
| R1 | `replay.py` 1 | Docstring | Upheld |
| R2 | `replay.py` 2562–2670 | `first_held`, `charge_depth`, `check_height_bound` | **Upheld**. Exact charge constants, correct origins (`holders[x][0]`) and depths. The 2,112 and 1,500 are asserted only at full depth (F15) |
| R3 | `replay.py` 2673, 2707–2729 | Part `height` in `PARTS` and `main` | Upheld |

## 1. The inserted section against the refereed record

**Text.** I compared new lines 804–942 with `paper_section.tex` lines 8–138 using `diff`. There are three differences:
- the BOND-WIDTH sentence, joined with the first draft's sentence on bond balls (see F5);
- the `\computed` small-size paragraph after Proposition 7.5;
- one blank line.

The checks of HEIGHT-BOUND's advisor are all present. C2 is the drawn-grid front marked as an intuition (new 855–856). C3
is "7 to 25 names first held by 2 to 9 knots, mostly born after 0.8n". C4 is "escapes the bounded form". C7 names A454.
The referee's five narrowings are in.

**Proofs, as written in the paper.**
- **Lemma 7.2.** Step 1 is exact: E[S_{n+1}|F_n] = S_n(1+θR_n/(n+1)). The normalizer is known after n births, so Z is a
  martingale. It is integrable, since S_n ≤ Σ_{v≤n} θ^v. Its supremum is finite almost surely, θ^{h*} ≤ S_n, and the linear
  bound follows. R_n ≤ C_n ≤ n+1 holds.
  - With θ = e, the bounded-C clause gives eC·H_n ≤ eC ln n + eC.
  - Each failing birth costs log_θ(1+θR_j/(j+1)) ≤ ln(1+e). This uses the product form
    θ^{h*} ≤ sup Z·Π(1+θR_j/(j+1)). The proof implies that form but does not display it (optional).
  - The slow-growth clause follows from R_j ≤ C_j.
  - One gap is in F7.
- **Corollary 7.3.** Correct. Take n+1 > Ar^D at a radius r where the ball has at most Ar^D knots. Then h(u)+h*_n > r, so
  h*_n ≥ (n/A)^{1/D} − h(u) along a sequence. The exponential clause follows from h*_n ≤ eC ln n + K.
- **Proposition 7.4.**
  - Holders minus one sum to 2n, so at most 2n/(κ−1) names are spent, and L ≥ 8+6n−2n/(κ−1).
  - A knot originates at most eight names.
  - Under the named process, p(v) = |A(v)∩partnered|/N_p.
  - Under the blind process, 8(n+1)/(5n+8) < 8/5.
  - Under weights within ρ, a uniformly random end gives p(v) ≤ ρ|A(v)|(L−1)/(2·C(L,2)) = ρ|A(v)|/L.
  - Under the pair draw, p(v) = Σ deg x/(2M).

  All correct. That the witness process's first stage is the named one is a fact about `engine3.py` 381–405, which
  HEIGHT-BOUND's referee checked.
- **Proposition 7.5.**
  - **(i)** I1 and I2 of Theorem 6.3 (new 657–664) make the classes the own names of one knot and the taken pairs. I2
    gives each taken pair exactly two available names. Own-name counts change by 0 or 2. Complete.
  - **(ii)** The first half is correct: at least 4n+8 own names, at most n+1 knots with exactly one own name, and the
    syndrome-0 names removed. On the second half, see F8.
  - **(iii)** Proposition 5.4. Every history has c ≥ 1, and with one check the names fall into two parts. Correct.
  - **(iv)** Lemma 5.2's first clause, which the paper (new 488) says needs no history. Correct.

**Numbers.** Each was checked against `finding.md` and `summary.json`, and the referee's against its report:
- **The counts.** N_p/n is 5.497 and 5.458; on the scaffolds it is 5.0 to 5.9. The 16-tape mean N_p exponents are 0.999
  (FT), 0.9994 (TF), 0.9992 (FTcap4), 0.9988 (TFcap4), 0.9995 (FTn) and 0.9993 (TnF), so "within 0.002 of 1 on FT, TF and
  cap four" holds. FTw's exponent is 0.994 [0.992, 0.997], its closed names 0.20n → 0.29n, and its C 1.12 → 1.14.
- **The law's samples and Lemma 5.7.** Two full knots from birth 16 on, C ≤ 1.08, and a ≤ 2^−7367.
- **The pair draw.** C ~ n^0.38. C* runs 1.58 → 2.44 and 1.42 → 2.29, with exponents 0.096 [0.079, 0.114] and 0.115
  [0.102, 0.128]. The heavy class is 7–25 names held by 2–9 knots. R lies in 0.53–1.27. The holder steps are 12.9 and
  10.6, against 8.0 on the blind process and 16.4 on FT. Half the chance lies on 20–25 % of the names.
- **Depth and steps.** The medians of h*/ln n at the last size run from 2.02 to 2.28 over all twelve arms. Holder steps
  per doubling run from 0.1 to 2.3.
- **Eden.** The exponents 0.474, 0.287, 0.175, 0.110, 0.069 and 0.026 round as printed.

**Scope.** The section and its closing paragraph state the record's scope: as the size grows, almost surely, in holder
steps, with four arms proved. W0 holds under the measured full knot, and the rest rest on the measured count. The witness
draws are nearly linear. Missing-word weights were never grown, and the pair draw is open for the method. Nothing is
settled at a fixed size, and bond distance is not compared.

## 2. Fixes

- **F1 (table, new 85; Narrowing).** "Every menu, as size grows & --- & No fixed number of directions (7.3)" carries no
  qualifier: no "tried", no "in holder steps, almost surely", no split into proved and measured arms, and no open pair
  draw. Corollary 7.3 is conditional, and the uniform draw over allowed pairs is a weighting the table's first column
  covers. The README's row already has the scope.
  - Write, for example: "Menus tried, as size grows & --- & No fixed number of directions in holder steps, a.s.: four
    proved, the rest on measured counts; pair draw open & 7".
- **F2 (abstract, new 55–56; Narrowing).** "Weighting pairs by counts is nearly uniform at the states reached" puts the two
  counts back in one sentence. The 2026-12-18 correction ("Growth weighted by counts is bounded at the states sampled")
  warns against exactly that: "Keep each count to its own sentence". The sentence also drops the 1.6 spread of
  missing-word counts at the four-birth states, which the table still shows, so "nearly uniform at the states reached" is
  false there.
  - Restore the two counts: joint states within 33/32 at every state; missing words up to 1.6 early but within
    1 + 2.2·10^−7 at the samples' states after 100 births.
  - "Closed" now has two senses. The first draft's "bounded, not closed" (abstract, new 615, 962–963) means "not shown to
    grow as blind growth does". The new "the family closes" (new 965) means no fixed number of directions, and
    joint-state weights are one of its four proved arms. A reader meets "not closed" and "proved" for the same weighting.
    Keep one meaning: say "not shown blind; no growth weighted by counts was run", or avoid "closes" in §8 (see F12).
- **F3 (abstract, new 52–53; Narrowing).** "The law's menu fills and growth follows the blind process" drops the first
  draft's "in a history" and its sufficient conditions (two full knots, or two independent checks on rich knots). That
  turns a conditional statement into an unconditional one. Lemma 5.2 needs histories outside its first clause, and the
  menu account under W0 is computed through four births only. Restore a short condition, such as "fills in histories once
  two knots keep all their names".
- **F4 (authorship, new 96–99; README status; Narrowing).** "An AI referee upheld the first draft" drops the first draft's
  "before section 7 was filled in". Its README says "Section 7 was filled in after that review", and its referee's brief
  calls three-name flips open with section 7 a placeholder. So section 7's THREE-FLIP text (old 741–806) has not been
  refereed in the paper; THREE-FLIP's referee upheld only the record.
  - Restore "before its section 7 was filled in".
  - Add §7's changed sentences and heading and §1's sentence to "the text new in this draft".
  - Separately, the status table's "Lemma 5.7 & New here; read by the advisor, not yet refereed" (new 1055, unchanged) was
    already stale in the first draft, whose referee upheld Lemma 5.7. It now contradicts the box. This was not caused by
    the revision.
- **F5 (BOND-WIDTH sentence, new 806–810; Not a block; a correction candidate).** The paper says "under the six- and
  eight-place odd rules". BOND-WIDTH's rules allow odd totals **and both constants** (`balls/proof.md`, "Standard
  statement"; `decision.md`). That is the law's kind of rule (W0 at eight places), not the paper's odd rule O (new 118).
  - The error is carried from the first draft (old 802). HEIGHT-BOUND's finding has it too ("at six and eight places under
    the odd rule").
  - The merge also replaced the first draft's "for named and uniform-pair growth" with "for growth with two holders". That
    widens BOND-WIDTH's scope, since BOND-WIDTH's own "Growth from younger knots" shows a draw of linear depth.
  - Write: "under the six- and eight-place rules allowing odd counts and constant words, for uniform first names and
    uniform pairs".
  - The first draft is committed, so this should go in `docs/CORRECTIONS.md`. The verdict is Not a block: no statement of
    the paper rests on BOND-WIDTH's rule.
- **F6 (known mathematics, new 839–840).** "The standard device for the largest depth of random trees" and "e ln n, the
  asymptotic largest depth of the literature's random recursive tree" are stated without a source. The references (new
  1071–1077) lack them.
  - Cite once the sources HEIGHT-BOUND's finding names: L. Devroye, *Branching processes in the analysis of the heights
    of trees*, Acta Inform. 24 (1987); B. Pittel, *Note on the heights of random recursive trees and random m-ary search
    trees*, Random Structures Algorithms 5 (1994).
  - The line on what this adds is already there ("Compared with BOND-WIDTH's version ...").
- **F7 (Lemma 7.2 as written, new 820, 835–836).** p_n(v) is "the chance, given the first n births", and F_n is used but
  never defined. When the charge uses independent randomness (a uniformly random end), h(v) and S_n are known only if F_n
  includes the earlier charges. HEIGHT-BOUND's referee (A, step 1) notes the study defines it so. Write "given the first n
  births and their charges (F_n)".
- **F8 (Proposition 7.5 (ii), new 875–890).** "For arbitrarily large n" rests on an outline and checks up to 2,005 births.
  The step that makes the outline work for every n is in HEIGHT-BOUND's referee's report (G): each moving birth spends the
  name held twice and moves its partner, keeping three classes. Add that sentence. Note also that "for arbitrarily large
  n" means n = R + 5 for every R ≥ 3.
- **F9 (new 899; precision).** "So Lemma 7.2 holds with C<2, at every state, for ... joint-state weights" is not right at
  cap two. Proposition 7.4's bound there is 8·(33/32)(n+1)/(4n+8), which tends to 2.06. The record says "C < 2 at every
  cap of three or more" (`finding.md` 13). Add that qualifier, and write "its hypothesis holds" rather than "Lemma 7.2
  holds".
- **F10 (new 921, 938, 972–973; Narrowing).** "No charge rule keeps C_n bounded there" and "no charge rule keeps its
  constant bounded" turn a measurement to 25,600 births into an asymptotic statement. The referee wrote "no rule keeps C
  bounded **at these sizes**", and the section itself says the rise could be a logarithm. Write "under every charge rule
  C_n still rises to 25,600 births".
- **F11 (new 787–788, 978).** "The measured count of Proposition 7.5" and "Proposition 7.5's measured count": the
  proposition states a bound and a history, not a measurement. The count is measured in the Computed paragraph after it
  (A703). Write "the count of names with a partner measured after Proposition 7.5".
- **F12 (§8, new 965, 991; Narrowing).** "The family closes in one statement" goes against the logged lesson "a family is
  closed only when its untested members are" (2026-12-18, the flip menu's stop), while the pair draw is open and
  missing-word weights were never grown. Write "one statement covers the family". "None of these menus does that" is
  proved for four arms and measured for the rest at the sizes reached; say so.
- **F13 (§8, new 991–993; a first-draft sentence the new section makes wrong).** "Another way out is a next step that reads
  something the table forgets, such as joint-state counts, without an amplification set by hand" has two problems:
  - joint-state weights are now a proved arm (Proposition 7.4: C < 1.65 at cap three);
  - Lemma 7.2 holds for every process, so such a next step is not a way out of the charge condition but another way to
    meet it.

  Reword: "a next step that reads something the table forgets in a way that makes the charge favour the deepest knots;
  joint-state counts used as weights do not (Proposition 7.4)".
- **F14 (small wording).**
  - New 805, "exclude four or fewer directions at the sizes reached, and no more": section 7 says D ≤ 5 over all eight
    doublings (new 779–780). Add "(five or fewer over all eight doublings)".
  - New 926–927, "Its depth in the charge tree and its holder steps from the seed (12.9 and 10.6 at 25,600)": 12.9 and
    10.6 are the holder steps from the seed on FTpair and TFpair. The depths are 20.8 and 20.6.
  - New 919–920: the pair draws' C* is labelled "(FT)" and "(TF)", but FT and TF name the named-process arms (new 745).
    Write FTpair and TFpair, or "on both pair arms".
  - New 910–912: the witness numbers are FTw's. TFw's are 0.996 [0.990, 1.003] and 0.27n → 0.34n. Say "on FTw".
  - New 909, "C_n stays between 1.07 and 1.42": these are the per-arm largest values, and single tapes go lower (FTcap4 to
    1.024). Write "is at most 1.42".
  - New 856–858: the Eden exponents carry no mark. Mark them "(HEIGHT-BOUND; not replayed)", as section 9 requires of
    record numbers.
  - The abstract names neither the four arms nor what count is measured ("of names with a partner"). "A height bound"
    uses "height" unmarked outside its one marked use (new 821). HEIGHT-BOUND's referee (J) asked for "depth in the charge
    tree" elsewhere, so write "A bound on depth in the charge tree".
  - Optional: add "as the size grows" to §7's subtitle.
  - New 933–934, "the menus read from the table ... under ... the blind process": the blind process reads no table.
  - Status table, new 1063: "checked by the replay at small sizes" holds except (ii)'s 18-name history, which is not
    replayed.
- **F15 (replay; Not a block).** `--quick` builds the census through three births, so it checks (iii) and (iv) at 89 and
  66 histories, not 2,112 and 1,500 (the author's `replay_quick.log` shows this). The paper's two numbers are asserted only
  by the full run, which `changes.md` says was not repeated. I ran it: they pass. Say in `changes.md` or the README that
  `--quick` checks these at three births.

## 3. The sentences `changes.md` says the new section made wrong

`changes.md` lists twelve places of the first draft, not six, plus three additions.

| Old place | Was it wrong? | Is the fix right? |
| --- | --- | --- |
| 62–65, abstract | Superseded, not false: true at the sizes run | Yes in substance; see F2, F3, F14 |
| 73–75, "three refereed studies" | Wrong: there are four | Yes |
| 88, table row | Superseded | Narrowed row yes; the new row needs F1 |
| 100–103, authorship | "Three studies" wrong | Partly; F4 |
| 156, §1 | Incomplete | Yes |
| 741, §7 heading | Superseded ("dimension") | Yes |
| 785 | Word only | Yes |
| 788–790, "rests on the increments alone" | Became wrong as size grows | Yes; wording F11 |
| 823–824, "no more than that can be read" | Misleading now | Yes |
| 830–833, "not at every size" | Became wrong | Yes; wording F11 |
| 837–840, scaffolds | Register incomplete | Yes: A696, A697, A702, A703 and A704 exist (`docs/ASSUMPTIONS.md` 11951–12093) and say what the paper says |
| 842–847, "one candidate" | Superseded by Lemma 7.2's necessary condition | Yes, except F12 and F13 |

Sentences made wrong or ambiguous and left unchanged:
- "bounded, not closed" in the abstract, at new 615 and at new 962–963 now clashes with the proved joint-state arm (F2);
- the joint-state example at new 991–993, inside a changed hunk but kept (F13);
- the BOND-WIDTH rule, moved but kept (F5).

No other sentence of the first draft became wrong. I checked every use of "these sizes", "logarithm", "fixed", "ends",
"closed", "open", "BOND-WIDTH", "uniform draw" and "obstruction".

## 4. The page-one condensation

`changes.md` says it changed no statement. Three statements did change:
- the two count weightings merged into "nearly uniform at the states reached" (F2);
- the law's menu filling made unconditional (F3);
- the first draft's review described as covering all of it (F4).

The other cuts are faithful: the credit "(ODD-EXCEPTIONS's theorem, rewritten)" kept at Theorem 3.1, and "from the seed"
before "grows only doubled links", which Theorem 6.3 still carries. Dropping "wrote out its proofs from the records
credited at each statement" and the advisor's reading from the box loses disclosure but states nothing false. The PDF
(20 pages) fits page one.

## 5. Words

- "Directions" is used throughout for the program's growth. "Dimension" occurs once, marked as the literature's (new
  934). "Codimension" (new 517, 578) is the linear-algebra word, unchanged.
- No word from a space of two or three dimensions names a program object. "Front" and "drawn grids" are said of Eden
  growth on the literature's grids; "front" could be marked as the literature's.
- "Height" is marked once. "Depth" is qualified "in the charge tree", which keeps it apart from the glossary's Depth
  (lesson 5.2).
- "Draw" ("the uniform draw over allowed pairs", "the draw weighted by witnesses") differs from the glossary's note that
  the guide does not say "draw". The first draft already used it. Optional: "the process weighting allowed pairs equally".
- "Almost surely" refers to each process's own weighting, which the text names arm by arm.
- No "typical", "rare" or "likely" appears.

## 6. Replay

The new part is sound:
- the blind charge is exact, since the first name is uniform over L;
- the named charge on F is exact, |A(v) ∩ partnered|/N_p;
- origins are `holders[x][0]`;
- `charge_depth` indexes births correctly;
- (iii) rebuilds the exact L1 menu under O, and (iv) uses the census's W0 menus.

The asserted values (1.391, 1.444, least slack 1; 2,112 and 1,500 at full depth) all hold. The charge-tree depth is
printed only. Every large-size number of the Computed paragraph, the Eden exponents and the 18-name history are taken
from the record and not replayed, as `changes.md` says. I checked them against the record (section 1).

## 7. Publication hold

Nothing here bears on SAT, factoring or cryptography. The work is a martingale bound on a random recursive process, linear
algebra over the two-element field, and counts on stored samples. The draft is outside `publication/` and nothing under
`publication/` changed. The first draft's folder and HEIGHT-BOUND's folder are unmodified since their commits (6fc6512000,
3c7bbaad2d).

## Files and runs

- `out/quick.log`: `--quick`, 81 s, identical to `replay_quick.log`.
- `out/only_height.log`: `--only height` at census depth four, 27 s.
- `out/full.log`: the full replay, 537 s.

Each run was under `systemd-run --user --scope -q -p MemoryMax=8G` with a 20-minute timeout. I wrote nothing outside this
folder.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: refereeing the second draft's changed text | **Status:** Successful | Proofs and numbers upheld; full replay passes; 15 fixes, none a Block |
| Local direction: the G1 paper | Ready after fixes | F1–F5 and F10–F13 change what page one and section 8 claim; the rest is wording |
| Broader exploration: laws whose births favour the deepest knots | Unmapped | Unchanged by this review |
| Long-term goal: G1 Space from a law | Obstruction learned | As the size grows, in holder steps, for the menus tried; bond distance not compared |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Apply F1–F15 and recompile | 1/3 Incremental | 3/3 Ready | Edit the lines named above → a recheck of those lines finds no overstatement; then John's decision | Selected · awaiting go-ahead |
| 2 | Log F5 (BOND-WIDTH's rule misnamed in the first draft and HEIGHT-BOUND's finding) | 1/3 Incremental | 3/3 Ready | One `docs/CORRECTIONS.md` entry, Not a block | Alternative · for the author |

These ratings are mine. The standing rule has the advisor rank directions at a close.

**Corrections:** none logged by me (I write only in this folder). One candidate: F5, Not a block.
**Goals:** none changed. **Assumptions:** none added. A703 names three-name flips, cap four and the menus without
minimality, but not the witness draws, whose premise (a decline slower than every power) the paper states. The author may
widen A703.
**Scaffolds:** none added by this review. The paper's scaffold list (A689–A697, A702–A704) matches the register.

## Re-read after the fixes

**Verdict: ready for John**, after two one-line wording fixes. They need no further read. There is no Block.

**Method.** I rebuilt the text I reviewed by applying my saved `diff -u` (first draft → reviewed text) to the first draft.
Then I diffed that against the current `.tex` (1,102 lines). There are 18 hunks, 98 lines added and 74 removed. I read
every hunk against `changes.md`'s two fix tables, the advisor's section C
(`/tmp/advisor/20261218T163753Z-two-close2.answer.md`) and the records.

**Each fix landed.**
- **F1.** The row reads "Menus tried, as size grows", with a footnote: in holder steps, almost surely; four arms proved;
  the pair draw open.
- **F2.** The two counts are in separate clauses again. "Bounded, not closed" is gone from the abstract, §5 and §8.
- **F3.** "In a history ... once two knots keep all their names".
- **F4.** The box and the README say the first referee read the draft before section 7 was filled in. Section 7's
  three-name account is refereed only as THREE-FLIP's record. The Lemma 5.7 status is corrected.
- **F5.** The BOND-WIDTH rule is odd counts plus the two constant words (W0 and its six-place analogue), at two holders,
  under the named process and uniform legal pairs. This matches its "Standard statement" and the decision record.
- **F6.** Devroye (1987) and Pittel (1994) are cited and listed.
- **F7.** F_n now includes the earlier charges.
- **F8.** The inductive step is added; n = R + 5 for every R ≥ 3.
- **F9.** "At every cap of three or more" is added.
- **F10.** "Still rises to 25,600 births", in three places.
- **F11.** "Measured after Proposition 7.5 (A703)".
- **F12.** "One statement covers the family". The proved and measured arms are split.
- **F13.** It now says "No way around the lemma". Joint-state weights are covered by Proposition 7.4.
- **F14.** All items landed. The TFw numbers (0.996 [0.990, 1.003]; 0.27n → 0.34n) match `finding.md`.
- **F15.** The README states what `--quick` covers.

**The advisor's checks.**
- **(1) The box.** "Fixes needed, applied; re-read by the referee" is accurate now that this re-read exists.
- **(2) The §8 heading.** "What one statement covers, and its scope" no longer claims closure.
- **(3) The joint-state arm.** HEIGHT-BOUND's Proposition C (d) (`finding.md` 182–186) weights pairs "over all pairs of
  available names", and this paper's Proposition 3.5 gives every pair 32Z to 33Z, legal or not. So "over all pairs,
  legal or not", and "ignores the menu, as the blind process does", state the proved arm exactly. The wording is
  consistent in the abstract (62), §5 (620), Proposition 7.4 (877–880), after Proposition 7.5 (912–913), §7's close (950)
  and §8 (986–987).
- **(4)** `changes.md` 12 now gives both line counts.

**No new error.** Two sentences say slightly more than the record:
- **Line 880.** "Restricted to the pairs the law allows, the same bound holds only where the menu is complete" claims the
  bound fails elsewhere, which is not shown. Write "is proved only where the menu is complete", as §8 (987) already reads.
- **Lines 941–944.** The pair draw's depths, 20.8 (FTpair) and 20.6 (TFpair), are no larger than FT's 23.0 and TF's 23.5.
  But they sit **below** the other arms' 22.2 to 23.5 at 25,600 (`finding.md` 333–338), not within their range. The
  parenthetical "(8.0 ..., 16.4 ...)" gives the range for holder steps only. Write "its holder steps lie within the range
  of the other arms (8.0 ..., 16.4 ...), and its depth is below theirs".

**Optional.**
- The table footnote's "the rest on measured counts" could read "on measured counts or conditions", since W0 rests on a
  measured full knot.
- README row 27 still says "Every menu above", and README line 65 lacks "over all pairs".
- Devroye and Pittel sit mid-list in the references.

**Checks.**
- **Replay.** `replay.py --quick` passes in 73 s (`out/quick_reread.log`). Its output is identical to my earlier quick
  run, and `replay.py` itself is unchanged since my first reading.
- **PDF.** It has 20 pages, and page one still ends with the authorship box.
- **Publication hold.** Unchanged: nothing bears on SAT, factoring or cryptography.
