[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.21 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

# DRAWN-CHOICE and PAPER-REVISION at their close: next directions and checks

I read the DRAWN-CHOICE finding, preregistration, my pre-freeze answer, the referee's report and nine classes in `referee-R1/out/erase.json`. I read the paper's `changes.md` and its referee report, and the parts of the `.tex` cited below, plus G19, B508–B510 and B545. Nothing was run. "Checked" means I read it in the record; everything else is by hand and unverified.

## A. Ranked directions

**What I found.** Just after the choice, some draws erase the difference and others fix it. A fixing draw fixes R's output (or R's companions) even and leaves the lineage lists unchanged; after it, no erasing pair is legal.
- **Branch 2:** an R companion or R output name paired with a U or Q companion or with Z. That is 792 pairs against 96 erasing ones, each at 1/11,286. Seven of these classes are checked in `erase.json` 1776–1864, 2202–2284 and 3075–3287: the parts become 56, 16 and four sixes, or 46, 16, 16 and three sixes.
- **Branch 1:** Q companions with R companions, 256 pairs (checked at 861–880 and 1150–1163), plus Q outputs with R outputs, 36 pairs (not checked). That is 292 against 384 erasing pairs.

So the first draw that changes anything erases with chance about 0.11 in branch 2 and 0.57 in branch 1. Lists only shrink. After a fixing draw, branch 2's lists keep P fixed and branch 1's keep no lineage fixed. At the lineage level the two can then meet only if both shrink further, and I found nothing that shrinks branch 2's lists.

**A caveat for every test under free draws.** A part takes the next draw in proportion to its size, grows by four names, and never joins another. So part shares behave like the literature's Pólya urn, and their laws never coincide between branches whose parts differ (the referee's 31/152 against 81/304 is one such share). "The two laws differ" therefore comes cheap. Memory has to be judged on a paid reading or on the lineage relation.

| # | Direction (goal) | Payoff | Concreteness | First step → stop when | Odds of a positive answer |
|---|---|---|---|---|---|
| 1 | The memory's lifetime under free draws (B508, B510) | 3 | 3 | Label every class of the next draw (66 in branch 1, 75 in branch 2) as erasing, fixing or neutral. Test at the group level whether fixed states of the two branches can ever be renamings. Then run 16 free continuations per branch, exterior included. → a fixed pair that no renaming joins, with its chance; or every fixed pair still joinable. Some outcomes leave the group-vector form (`erase.json` 160 and 1636), so those need the check by names. | 0.6 |
| 2 | Combination inside one part (B509) | 3 | 3 | Search pairs of drawn classes at S for a joint effect on a paid reading. By hand there is none at the lineage level: two crossings a, b compose as S∩(S+a)∩(S+b)∩(S+a+b). The two missing lists, 1100 and 1111, differ by 0011, so any two legal crossings either act independently or make the second illegal. → a group-level joint effect, or this reason. If it is the reason, use a preparation with seven lists: there, UP then QR removes 0000, which neither crossing removes alone. | 0.3 at S; 0.6 with seven lists |
| 3 | Remove the supplied state (B508) | 3 | 2 | Run #1's classifier at states sampled from the seed under the frozen weighting. Any list set that is not a coset gives outcomes no renaming joins; three lineages with one even list missing already do. → the chance of a fixing choice, under that weighting. | 0.4 |
| 4 | The paper to John (G1) | 1 | 3 | Recheck the text changed after its referee (see C) → hand it over. | — |
| 5 | B545 as a design note only (G1) | 3 | 1 | As recorded in the goals file. | ≤ 0.05 |

**Pause?** No general pause. The drafts go to John, and G1 waits for his decision, apart from #5 as a note. G19 should take the next effort: #1 and #2 are cheap and independent, so run them in parallel.

## B. For John

G19: a choice the law itself draws can outlast every name that took part in it. So far this holds on one supplied state and spending. By hand, free growth more often fixes that difference for good than erases it; that is the next test. G1 is parked: no menu tried grows a fixed number of directions as the size grows, and the one route left (births that gather on the newest knots) has low odds.

## C. Checks

**DRAWN-CHOICE `finding.md`:**
- **Lines 3 and 190:** "no independent check has been run" is out of date; the referee upheld the study (`referee-R1/report.md` 3).
- **Line 3:** "Two hand claims of the advisor failed" should be three: lines 29, 33 and 103. Line 32 was narrowed.
- **Line 161:** "The law can choose" — line 129 says "can draw", and the owner's "Nothing chooses" is at `INTUITIONS.md` 2609.
- **Line 139:** branch 1's 384 erasing pairs fall in 12 classes, and 192 of them change no list (`report.md` 132–134). So `preregistration.md` 153's "keep only σ_R = 1" is not the test for erasing.
- **Lines 163–169:** add the fixing draws as the open prediction.

**The paper:**
- **tex 101–103:** "upheld this draft's changed text with fixes, applied here". The referee's verdict was "fixes needed" (`report.md` 3). `changes.md` 120–121 counts 87 lines added and 68 removed after its reading, and no recheck is recorded, though the referee's own stop asks for one (`report.md` 302). Either recheck, or write "fixes applied, not re-read".
- **tex 959:** the section 8 heading "The menus closed" is carried over unchanged from the first draft. It sits beside "open for the method" at 986–988, so the referee's fix F12 applies to it too.
- **tex 61–62, 876–877, 911–912:** the joint-state arm weights "all pairs of available names", and Proposition 3.5 (374–377) gives a positive count even to pairs the law refuses. So that arm is one of two things; the paper should say which:
  - a weighted process that ignores legality, like the blind process; or
  - on the law's menu, the uniform pair draw within 33/32, which is proved only where the menu is complete.
- **`changes.md` 12:** "925 → 1,078 lines" is out of date; the file now has 1,097.

**Hivemind:** I added one consultation entry and one standing fact. I also added dated notes marking two of my earlier claims overturned in part, both settled by the referee: my FOUR-RECEIVERS counts and my pre-freeze claim about the UU/QQ word counts. Please don't add those notes again.


