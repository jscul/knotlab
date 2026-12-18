[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $6.20 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

## A. Next directions

All of today's results come down to one argument, and the record already has it. BOND-WIDTH's height argument (`research/BOND-WIDTH-20261211-001/balls/proof.md` 21–29) needs two things:
- each birth stays linked to an earlier knot for good;
- no knot gets more than C/n of the chance of the next birth.

Both hold here:
- A newborn shares its first name with that name's origin from then on.
- The named draw takes the first name uniformly among the names with a partner (`bench/engine3.py` 393–401). Call their number N_p. Any one knot's chance is then at most 6/N_p.
- In FT, N_p is 5.53n, 5.50n and 5.50n at 400, 1,600 and 6,400 births (my sums from `bench/out/summary.json` 9053–9208).

So if N_p stays at least cn, every knot is within O(log n) holder steps of the seed almost surely, for all large n and not just at the sizes run. That rules out every fixed D, not only D ≤ 4. A fixed D needs N_p to grow no faster than about n^(1−1/D), which is n^(3/4) for the fourth-power benchmark. I worked this out by hand; it is unverified.

1. **Put the bound into the paper's section 7 as what closes the family** (Payoff 2, Concreteness 3; G1).
   - **First step:** state it alongside Lemma T1 and the narrowed increments. Read N_p from the stored columns for every named-draw and witness-draw arm; the witness draw picks its first name the same way. For FTpair and TFpair, compute n × the largest share of allowed pairs that touch one origin's names, at 400, 1,600 and 6,400 births.
   - **Stop:** that share stays bounded on every arm, and the family is closed under every draw tried. Or it grows on some arm. TFpair is the candidate, being the only arm whose increments rise (pooled β 0.061, `referee-R1/report.md` 298).
   - **My odds:** N_p stays linear on the named-draw arms 0.97; TFpair escapes the bound 0.1; a G1 positive at most 0.02.
   - **Count weights need no run.** On a complete menu the pair weights lie within ρ = (1−a)/(1−2a) of each other, and there are at least 8 + 4n available names, so one knot's chance is at most 12ρ/L.
2. **G19: close FOUR-RECEIVERS (B544)** (Payoff 2, Concreteness 3).
   - `turnover.md` 137–159 proves the restriction survives after all 24 receiving names are spent, and through any number of replacements (Corollary 7). That is a finite case of B508, with the schedules supplied by hand.
   - But the two registered histories are one history in two orders (line 9), so no choice is transferred.
   - **First step:** write `decision.md` saying both, then run the independent check still pending (lines 269, 351).
   - **Stop:** Theorem 5 is upheld, or the check finds a Block. My odds of it being upheld: 0.85.
3. **The paper: no second full referee** (Payoff 1, Concreteness 3). R1 already replayed everything. After the fixes and the new section 7, have a referee check only the changed text, then it goes to John. A human expert is the one review R1 can't stand in for.

**Not recommended:**
- **The ends hour** (Payoff 0). The bound excludes every fixed D whatever the ends turn out to be. The hyperbolic reading needs two knots at every co-knotted pair and a closed ring at every name (`ROUGH-JOINS-AND-CLOSINGS-20261206-001/intuition.md` 3), and three-holder hanks are not that. Its cell also holds the blind draw (`finding.md` 161–162).
- **Distance readings for six or more directions.** None works at these sizes: 25,600 sites fill an ℓ1 ball of Z^6 of radius only 7–8 (19,825 sites at radius 7, 40,081 at 8). The growth exponent of N_p replaces them: it is one count per birth and needs no control. FT's is 0.996 and 1.000 per doubling.
- **A run weighted by counts** (Payoff 0, settled by the bound).
- **G6** (Payoff 1). The number of checks follows Lemma T1's formula exactly, and that is folklore.

**Parking:** park the table-reading family for G1 once direction 1 is written. It reopens only for a menu or weighting that puts the next birth's chance on o(n) names while growth goes on. The only law on record that does this is the rough weave (its selvage holds about √n names), and that line has its own obstruction (SELVAGE-WALK).

## B. For John

Three-name flips, the last menu read from the table that we had, grow like a logarithm. An argument already proved in BOND-WIDTH, which I applied today by hand and which still needs checking, says every menu we tried does the same at every size: when the next knot can land on any of linearly many names, every knot stays within a logarithm of the seed. Space of a fixed dimension in this law would need births held to a vanishing share of names; none of these menus does that, and the rough weave, which does, has its own obstruction.

## C. Checks

- **`finding.md` 1 and 8:**
  - "grow logarithmically" claims more than the referee's label, "no D ≤ 4 at these sizes" (`referee-R1/report.md` 16–18), unless the bound is added.
  - "steps apart between knots" should be holder steps (glossary 8062; the paper referee's F10).
- **`finding.md` 10 and 66–67:** "D ≈ 10.6" and "a fixed D predicts β = 1/D" rest on the premise the referee broke; β ≈ 1/D holds only up to D = 4 (report 196–199).
- **`finding.md` 343:** G1 is not "balls like r^D".
  - Its first benchmark is one end, locally finite closed distinctions and fourth-power balls (`docs/RESEARCH_GOALS.md` 75), which is Angel's critical triangulation (`intuition.md` 3).
  - Eden on Z^4 is a stand-in with the same exponent (report 369–370); the bound makes the stand-in unnecessary.
- **`finding.md` 361:** "several ends would have excluded every fixed D" has no calibration at these sizes. `referee-R1/code/r_eden.py` computes no groups (I searched), and a Z^7 cluster that is still nearly a tree may read several groups too.
- **`finding.md` 235:** checked; 562,893 + 8 + 11,620 = 574,521. But the columns exist only at 400, 1,600 and 6,400 births (`bench/grow3.py` 217), so the bound's hypothesis is measured only to 6,400.
- **The paper:**
  - The referee's F4 (`referee-R1/report.md` 119–124) covers section 7 only. The abstract (tex 62), the summary table on the first page (84) and section 8 (753, 771–772) still call three-name flips open.
  - "Two refereed studies" (69–70) and "sections 4 to 6 rest on two studies" (97) should become three.
  - Section 8's "bounded, not closed" (767–768) and "what would be needed" (780–783) should take the bound and its condition.
  - Section 7's probe short shares (0.42–0.67, `replay.log` 39) and THREE-FLIP's (0.47–0.66, finding 252) come from different samples: the evidence tapes were drawn by rejection (`grow3.py` 133), not with the probe's random calls.
  - F7's list of scaffolds missing from the assumptions register grows by THREE-FLIP's proposed scaffolds (finding 458–462) and its referee's β = 1/D (report 367–368).

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified; nothing else was edited and nothing was run.


