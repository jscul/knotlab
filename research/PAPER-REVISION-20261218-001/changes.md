# Changes from the first draft: PAPER-REVISION-20261218-001, second draft of "What Growth Reads of Its History"

The first draft is `research/OBSTRUCTION-PAPER-20261218-001/` (committed in 6fc6512000, bound by its manifest, not
edited). Its `what_growth_reads.tex`, `README.md`, `CITATION.cff`, `replay.py` and `variant.py` were copied here and
changed as listed. Everything not listed is the first draft as refereed. "Old" line numbers are the first draft's `.tex`,
"new" are this folder's. A referee can check only the text below.

## `diff -u` statistics (first draft → second draft)

| File | Lines added | Lines removed | Hunks |
| --- | --- | --- | --- |
| `what_growth_reads.tex` (925 → 1,078 lines at the first submission; 1,102 now, see the last sections) | 218 | 65 | 12 |
| `replay.py` | 115 | 3 | 4 |
| `README.md` | 21 | 8 | 6 |
| `CITATION.cff` | 4 | 4 | 2 |
| `variant.py` | 0 | 0 | 0 |

Most of the lines added to the `.tex` are HEIGHT-BOUND's `paper_section.tex` (its lines 8–138, its comment lines 1–6
dropped), at new lines 804–942; the rest are the edits listed here.

## The new section (§7, "As the size grows: a bound on holder steps", new lines 804–942)

- **Inserted** after Lemma 7.1 and its replay sentence (old lines 804–806, new 799–801): `research/HEIGHT-BOUND-20261218-001/
  paper_section.tex` lines 8–138, as revised to its referee: Lemma 7.2 (Lemma H), Corollary 7.3, Proposition 7.4
  (Proposition C), Proposition 7.5 (Proposition N), and the computed paragraph. The numbering (7.2 to 7.5) is the
  fragment's own; no other statement is renumbered.
- **Checks of HEIGHT-BOUND's advisor** (`advisor_close_answer.md` section C, lines 25–37) as they bear on the section,
  confirmed present in the inserted text: C2, the front of drawn grids labelled an intuition (fragment line 57); C3,
  "at its birth" replaced by what was measured (line 120: "7 to 25 names first held by 2 to 9 knots, mostly born after
  0.8n"); C4, "escapes the bounded form" (line 114); C7, the equal-slot weighting A454 named (lines 120–121). C1, C5, C6
  and C8 concern the finding and the goals page, not the paper. The referee's five narrowings (`finding.md` 663–684) are
  in the fragment: "as the size grows, almost surely, in holder steps"; the pair draw open for the method with no
  concentration shown; the witness draws' N_p not linear (exponent 0.994); missing-word weights never grown; "TF" in
  Proposition 7.5 (ii), and "depth" for the one quantity.
- **One edit inside the fragment** (new lines 804–811): its first paragraph now carries the paper's only citation of
  BOND-WIDTH-20261211-001 (the brief: cite once). It joins the fragment's sentence (fragment lines 9–12, the height
  argument, `BOND-WIDTH-20261211-001/balls/proof.md` 21, "Paying for the height of a prefix") with the first draft's
  sentence on exponential bond balls and a logarithmic covering radius (old lines 801–804, from THREE-FLIP `finding.md`
  493–495). The first draft's sentence is removed from its old place (old 801–804; new 799 keeps only "Computed (replay).
  Lemma 7.1 ...").
- **A replay sentence added** after Proposition 7.5's proof (new lines 894–897): the cheap checks below, with their
  numbers.
- **"Dimension" kept once**, marked as the literature's word, in the fragment's last paragraph (new line 934).

## Sentences of the first draft that the new section makes wrong, fixed

| Old line | New line | Was | Now | Why |
| --- | --- | --- | --- | --- |
| 62–65 (abstract) | 46–62 | "Flips of three names close short cycles, but ... no fixed dimension of four or less at these sizes (five or less over all eight doublings), though six or more cannot be told from a logarithm there, and whether the growth has several ends is open." | Holder steps grow like a logarithm to 25,600 births; "A height bound reaches beyond the sizes run: as the size grows, almost surely and in holder steps, no fixed number of directions forms." Then the arms, as the advisor worded the closure (proved for four, measured condition for the law under W0, measured count for FT, TF, cap four, no minimality; uniform pair draw open; nothing at a fixed size; bond distance not compared). | Corollary 7.3; HEIGHT-BOUND `decision.md` 4–14; `advisor_close_answer.md` 10 |
| 73–75 | 66–70 | "three refereed studies: one changed the holder cap, one the menu, and one grew a menu of three-name flips" | "four refereed studies: ... and one bounded holder steps as the size grows" | HEIGHT-BOUND, refereed (`decision.md` 3, 14) |
| 88 (table) | 84–85 | "Flips of three names & --- & Logarithmic; no D ≤ 4; ends open" | "Logarithmic to 25,600 births", and a new row "Every menu, as size grows & --- & No fixed number of directions (7.3)" | Corollary 7.3 |
| 100–103 (authorship) | 93–101 | "sections 4 to 7 rest on three studies ... before section 7 was filled in" | four studies; the text new in this draft is not yet refereed in the paper; source path `PAPER-REVISION-20261218-001` | this draft |
| 156 (§1) | 150–152 | "section 7 tries flips of three names" | "... and bounds holder steps as the size grows" | §7 |
| 741 (§7 heading) | 737 | "FLIPS OF THREE NAMES / Logarithmic growth: no dimension of four or less at these sizes" | "FLIPS OF THREE NAMES, AND THE SIZE GROWING / Logarithmic growth, and no fixed number of directions" | §7's new content |
| 785 (§7) | 781–782 | "six or more dimensions cannot be told from a logarithm at them." | "... six or more directions ... The bound below reaches beyond these sizes." | Lemma 7.2 |
| 788–790 (§7, ends) | 784–788 | "the obstruction to a fixed D rests on the increments alone, and so on their reach" | "rests, at the sizes reached, on the increments alone ...; as the size grows it rests on Lemma 7.2 and the measured count of Proposition 7.5" | Lemma 7.2, Proposition 7.5 |
| 823–824 (§8) | 957–959 | "no fixed dimension of four or less at these sizes, and no more than that can be read from them (section 7)" | "which excludes four or fewer directions at the sizes reached (section 7)", followed by a new paragraph | the new paragraph says what more is read |
| — (§8, new paragraph) | 965–974 | — | "As the size grows, the family closes in one statement (Lemma 7.2 and Corollary 7.3): no fixed number of directions forms, almost surely, in holder steps." Proved for four arms; measured condition for the law's menu under W0 (a full knot, from birth 16 on); measured count for FT, TF, cap four, the menus without minimality, nearly linear for the witness draws; missing-word weights never grown; the uniform pair draw (A454) open for the method; nothing at a fixed size; bond distance not compared. | fragment lines 96–99, 130–138; HEIGHT-BOUND `decision.md` 4–14; `advisor_close_answer.md` 10 |
| 830–833 (§8, scope) | 976–979 | "For flips of three names the exclusion reaches D ≤ 4 ... not six or more dimensions ...; G1's first benchmark ... excluded at the sizes reached, not at every size." | At the sizes reached D ≤ 4 (D ≤ 5 over eight doublings), ends open; "beyond those sizes the exclusion rests on Proposition 7.5's measured count, which no argument from the menu alone can prove, since a legal history can leave 18 names with a partner" | Proposition 7.5 (ii) |
| 837–840 (§8, scaffolds) | 984–988 | "(assumptions A689 to A695), and the three-name menu with its minimality (THREE-FLIP's scaffold)" | "the three-name menu and the reading of growth by its increments and ends (assumptions A689 to A697), and the charge rule (A702); the bound's premises are A703 ... and A704 ..." | `docs/ASSUMPTIONS.md` 754–762 (A696, A697, A702–A704 added since the first draft) |
| 842–847 (§8, last) | 989–996 | "One candidate for what would be needed is a menu whose births keep merging classes ...; Another ...; For G1 this is an obstruction learned for the menus tested, at the sizes reached, ..." | "Lemma 7.2 says what would be needed: a fixed number of directions requires Σ R_j/(j+1) to grow like a power of n, so the charge must favour the deepest knots, as in a law whose births gather on its newest knots. None of these menus does that." The quotient's classes kept as not deciding it; "as the size grows and in holder steps" | fragment lines 54–60; HEIGHT-BOUND `decision.md` 24–25 |
| records table | 1032 | — | row "HEIGHT-BOUND-20261218-001 & a bound on holder steps as the size grows (refereed; not yet public)" | — |
| status table | 1062–1064 | — | rows for Lemma 7.2 and Corollary 7.3, Propositions 7.4 and 7.5, and the charge measurements | HEIGHT-BOUND `decision.md` 4–14 |

## Words ("directions", not "dimension")

"Dimension" for the program's growth is replaced by "directions" at old lines 64, 741, 752, 775, 785, 823 and 831 (new
46–62, 737, 748–749, 771, 781, 958, 976–977). It is kept once, marked "the literature's dimension", in the fragment
(new line 934). "Codimension" at old lines 521 and 582 is the linear-algebra word for a coset of a subspace and is
unchanged.

## Changes for the first page only (wording and layout; no statement changed)

The new closure did not fit page one, so:
- The abstract (new 46–62) was condensed outside the new sentences: "(ODD-EXCEPTIONS's theorem, rewritten)" dropped
  (the credit stays at Theorem 3.1); the third-holder, flip-menu and counts sentences shortened to "the law's menu fills
  and growth follows the blind process", "reads joins under the odd rule but grows only doubled links, and it is empty
  from the seed under every other count rule on eight places", "Weighting pairs by counts is nearly uniform at the states
  reached: bounded, not closed". Each is stated in full in sections 5 and 6 as before.
- "The question behind the paper" (new 64–70): the question in one sentence; "Capitalised labels name study records
  (last page)".
- The table is set in footnote size; the authorship box in footnote size, its source line joined to its paragraph; the
  title's vertical spacing reduced (new line 38).
- The footer and the top line read "Second draft, not published" (new lines 20, 37).

## `replay.py`

- **New** (lines 2562–2670): `first_held`, `charge_depth` and `check_height_bound`, the part `height`, run by `main`
  after `probe` (line 2729) and in `--quick`. Cheap checks of Propositions 7.4 and 7.5 at 100 births:
  - 7.4: on 16 blind samples at caps three and four, L ≥ 8 + 6n − 2n/(cap − 1), every knot first holds at most eight
    available names, and the blind process's charge constant (first holder of the first name) is at most 8(n+1)/L,
    below 8/5 at cap three (largest 1.391); the largest charge-tree depth at 100 births is reported (7 to 10).
  - 7.5 (i): on 16 samples of the flip menu's own growth at caps three and four, every available name has a partner at
    every state; the named process's charge constant is at most 8(n+1)/N_p (largest 1.444).
  - 7.5 (ii): on 16 samples of "F or F3", N_p ≥ 3n + 7 − Z_n at every state (least slack 1).
  - 7.5 (iii) and (iv): at all 2,112 of THIRD-KNOT's histories through four births, N_p ≥ L − 2 under the odd rule (exact
    menu, rebuilt under O), and N_p = L under W0 at the 1,500 with a full knot and L ≥ 10.
- **Not replayed** (taken from the refereed record, `HEIGHT-BOUND-20261218-001/finding.md` and its referee): every number
  of the section's "Computed (HEIGHT-BOUND and its referee ...)" paragraph (N_p/n 5.50 and 5.46 at 25,600; exponents;
  C_n ranges; the law's samples from birth 16; a ≤ 2^−7,367; the pair draw's C_n ~ n^0.38 and max-flow C*; R_n; depths
  2.0 to 2.3 ln n), and the Eden charge exponents of the paragraph after Corollary 7.3. They are at sizes to 25,600
  births, beyond a replay of seconds to minutes. The 18-name history of Proposition 7.5 (ii) is the advisor's and was
  checked by HEIGHT-BOUND and its referee, not here.
- Docstring: "Replay for the second draft". `python3 replay.py --quick` passed in 74 s (`replay_quick.log`). The full
  run was not repeated; the new part adds about 20 s to it.

## `README.md` and `CITATION.cff`

- README: "Second draft, not published", 20 pages; a row and a result (6) for the bound; "directions" for "dimensions" in
  result 5; the replay part `height` and its checks; the status paragraph (HEIGHT-BOUND upheld by its referee; the new
  text not refereed in the paper).
- CITATION.cff: "Second draft, not published"; version "second draft".

## Compilation

`pdflatex -no-shell-escape what_growth_reads.tex` twice: 20 pages, no warnings of any kind in the log.

## Fixes after the changed-text referee (`referee-R1/report.md`, no Block)

Line numbers are this folder's `.tex` after the fixes. Since the referee's reading, the `.tex` changed by 87 lines added
and 68 removed in 17 hunks; against the first draft it is now 246 added and 74 removed in 14 hunks (`replay.py` +115 −3,
`README.md` +23 −8, `CITATION.cff` +4 −4).

| Fix | Line(s) | Change | Rests on |
| --- | --- | --- | --- |
| F1 | 88–92 | Table row "Menus tried, as size grows ... No fixed number of directions*", with a note: in holder steps, almost surely (Corollary 7.3); four arms proved, the rest on measured counts; the uniform pair draw open | Corollary 7.3; §7's closing paragraph |
| F2 | 55–57 (abstract), 618–620 (§5), 976–978 (§8) | The two counts in separate clauses again (joint states within 33/32 at every state; missing words up to 1.6 early, within 1 + 2.2·10⁻⁷ at the samples' states after 100 births). "Bounded, not closed" replaced: missing-word weighting is "bounded at the samples' states but not shown to grow as blind growth does"; §5 adds that joint-state counts meet the hypothesis of section 7's bound at every state (Proposition 7.4) | the 2026-12-18 correction on count weighting; Proposition 7.4 |
| F3 | 52–54 (abstract) | "in a history the law's menu fills once two knots keep all their names" | Lemma 5.2 |
| F4 | 99–104 (authorship), README status | "An AI referee upheld the first draft before its section 7 was filled in, and another upheld this draft's changed text with fixes, applied here; section 7's account of three-name flips, added between the two, is refereed only as THREE-FLIP's record." Status table, Lemma 5.7: "upheld by the first draft's referee" (line 1072; was stale) | first draft's README and referee brief |
| F5 | 810–817 | BOND-WIDTH's rule and processes stated as its own record states them: knots of six or eight places allowing odd counts and the two constant words (the law's W₀ and its six-place analogue), two holders, the named process (uniform eligible first names, uniform partners) and uniform legal pairs; "Standard statement" cited beside "Paying for the height of a prefix" | `BOND-WIDTH-20261211-001/balls/proof.md` line 3 ("Standard statement"); its `decision.md` line 9 |
| F6 | 847–849; references | "the literature's standard device ... (Devroye, 1987)" and "random recursive tree (Pittel, 1994)"; both added to the references | HEIGHT-BOUND `finding.md` 159, 539, 546 |
| F7 | 827–828 | p_n(v) is the chance "given the first n births and their charges (F_n)" | HEIGHT-BOUND referee, section A |
| F8 | 898–900 | "Each moving birth spends the name held twice and moves its partner, keeping three classes, so the construction runs for every number R ≥ 3 of moving births and ends a legal history of n = R + 5 births (HEIGHT-BOUND's referee rebuilt it at R up to 1,000)" | HEIGHT-BOUND referee report 237–250 |
| F9 | 911–913 | "So the hypothesis of Lemma 7.2 holds with C < 2, at every state and every cap of three or more, ..." | HEIGHT-BOUND `finding.md` 13 |
| F10 | 935–936, 953–954, 987–988 | "No charge rule keeps C_n bounded" → "under every charge rule C_n still rises to 25,600 births" (three places) | HEIGHT-BOUND referee, the max-flow at sizes run |
| F11 | 792–793, 993–994 | "the count of names with a partner measured after Proposition 7.5" (and "(A703)" in §8) | A703 |
| F12 | 980, 1006–1007 | "one statement covers the family"; "None of these menus does that: it is proved for four arms, and for the rest measured at the sizes reached" | the 2026-12-18 lesson "a family is closed only when its untested members are" |
| F13 | 1007–1010 | "A next step that reads something the table forgets is no way around the lemma, which holds for every process; it would have to make the charge favour the deepest knots, and joint-state counts used as weights do not (Proposition 7.4)" | Lemma 7.2; Proposition 7.4 |
| F14 | 810 | "(five or fewer over all eight doublings)" | §7, ends bullet |
| F14 | 941–943 | Pair draw: largest depth 20.8 (FTpair) and 20.6 (TFpair); largest holder steps 12.9 and 10.6 | HEIGHT-BOUND `finding.md` 333–338 (FT 23.0 and 16.4, TF 23.5 and 13.7: "no larger" holds) |
| F14 | 934 | C* labelled FTpair and TFpair | HEIGHT-BOUND referee |
| F14 | 922–926 | "C_n is at most 1.42"; witness numbers "on FTw", and TFw's 0.996 [0.990, 1.003], 0.27n → 0.34n added | HEIGHT-BOUND referee, R1 report section 1 |
| F14 | 864–866 | "front (the literature's word)"; Eden exponents marked "(HEIGHT-BOUND; not replayed)" | §9's rule for record numbers |
| F14 | 52–64 (abstract) | "A bound on depth in the charge tree" (not "height"); the four arms named; "a measured count of names with a partner" | HEIGHT-BOUND referee (J) |
| F14 | 742 | §7 subtitle "... no fixed number of directions as the size grows" (optional, taken) | — |
| F14 | 948–949 | "growth admits no fixed number of directions" (the blind process reads no table) | — |
| F14 | 1080 | Status: "checked by the replay at small sizes, except (ii)'s 18-name history" | — |
| F15 | README, this file | `--quick` checks Propositions 7.4 and 7.5 (iii) and (iv) on the 89 histories through three births (66 with a full knot); the paper's 2,112 and 1,500 are asserted by the full run and by `--only height` | `replay_quick.log`, `replay_height.log` |
| words | 984–986 | "the measure of growth by its increments and ends" (not "reading", the glossary's word) | glossary, "Reading" |

**Page one.** To keep the restored statements on page one, the abstract is set one size smaller and the authorship box
is condensed (the same facts, fewer words); the first page still ends with the box.

**The three page-one condensations that changed statements** (the referee's section 4) are reversed: the two counts are
separate again (F2), the law's menu fills "in a history ... once two knots keep all their names" (F3), and the first
draft's review is said to precede its section 7 (F4).

**F5, for the corrections log.** BOND-WIDTH-20261211-001's rule is "one knot of arity r = 6 or 8, allowing odd totals
and the two constants" (`balls/proof.md` line 3; `decision.md` line 9), the law's kind of rule, not the odd rule O; its
processes are uniform eligible first names with uniform partners, and uniform legal pairs, at two holders. The wrong
statement "the six- and eight-place odd rules" (or "under the odd rule") stands in:
- `research/OBSTRUCTION-PAPER-20261218-001/what_growth_reads.tex` lines 801–802 (the first draft, committed);
- `research/THREE-FLIP-20261218-001/finding.md` lines 493–494 ("After the referee", prior work);
- `research/THREE-FLIP-20261218-001/referee-R1/report.md` lines 35 (item 5) and 324 (section 8, prior work);
- `research/HEIGHT-BOUND-20261218-001/finding.md` line 126 ("at six and eight places under the odd rule").
No statement of any of these records rests on the rule; suggested verdict Not a block (Wrong citation). The second
draft's own earlier wording "for growth with two holders" (which widened BOND-WIDTH's processes) is fixed here and never
left this folder.

**Replays after the fixes.** `python3 replay.py --quick` passed in 73 s (`replay_quick.log`); `python3 replay.py --only
height` passed in 20 s at census depth four, asserting 2,112 and 1,500 (`replay_height.log`). The `.tex` compiles to 20
pages with no warnings.

## Fixes after the advisor's closing checks (`/tmp/advisor/20261218T163753Z-two-close2.answer.md`, section C)

Line numbers are this folder's `.tex` now (1,102 lines). Against the first draft the `.tex` is now 252 lines added and
75 removed in 14 hunks; `README.md` 23 added and 8 removed.

| Check | Line(s) | Change | Rests on |
| --- | --- | --- | --- |
| (1) | 102 | The authorship box said the second referee "upheld this draft's changed text with fixes, applied here"; its verdict was "fixes needed". Now: "another read this draft's changed text (fixes needed, applied; re-read by the referee)". README status likewise | `referee-R1/report.md` line 3 |
| (2) | 963 | Section 8's heading "The menus closed, and their scope" (carried from the first draft) becomes "What one statement covers, and its scope", as F12 asked of the text below it | F12; the 2026-12-18 lesson "a family is closed only when its untested members are" |
| (3) | 62, 620, 877–880, 915, 954, 986–987, 1014; README row | The joint-state arm is named exactly as HEIGHT-BOUND proved it: a process that weights all pairs of available names, legal or not, by joint-state counts, charged at a uniformly random end; like the blind process it ignores the menu. Proposition 7.4's bullet says so, notes that Proposition 3.5's counts include pairs the law refuses, and that restricted to the pairs the law allows the same bound holds only where the menu is complete. The abstract, §5's last sentence, the sentence after Proposition 7.5, §7's closing paragraph and §8 say "over all pairs (legal or not)" | HEIGHT-BOUND `finding.md` 182–186 (Proposition C (d): "Pairs weighted within a factor ρ, over all pairs of available names ... Joint-state counts ... every pair within ρ = 33/32 at every state. Proved: C_n < 1.65"); this paper's Proposition 3.5 (lines 374–377) |
| (4) | `changes.md` line 12 | The `.tex` line count is given as at the first submission and as now | `wc -l` |

`python3 replay.py --quick` and `python3 replay.py --only height` were re-run after these changes (the replay is
unchanged; see the logs), and the `.tex` compiles to 20 pages with no warnings.

## After the referee's re-read

The referee's re-read ("ready for John, after two one-line wording fixes; no Block"; `referee-R1/report.md`, "Re-read after
the fixes") asked for two sentences, applied by the orchestrating thread:
- §7, the joint-state arm restricted to the law's allowed pairs: "the same bound holds only where the menu is complete"
  now reads "is proved only where".
- §7, the pair draw: its largest depths (20.8, 20.6) are now stated as below the other arms' 22.2 to 23.5; its holder steps
  stay within the other arms' range.
