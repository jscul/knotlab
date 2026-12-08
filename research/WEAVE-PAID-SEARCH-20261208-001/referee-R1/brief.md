# Referee brief R1: WEAVE-PAID-SEARCH-20261208-001

You are the independent referee of the study in `research/WEAVE-PAID-SEARCH-20261208-001/` (read `decision.md`,
`finding.md`, `preregistration.md` first). Work from the repository root `/home/jscul/p-vs-np-contact-first`. Write only
inside `research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/`; edit nothing else and commit nothing. Cap every run with
`prlimit --as=8589934592`, use at most four cores, keep each run under 30 minutes, and use `.venv/bin/python`.
Write your own code for every check; you may run the author's code only as a black box to produce data you then check
with your own, and say where you did.

## Claims to check

1. **Necessity.** Each of the five conditions (A four-to-three, B fixed operands, C' a returning cut at any earlier knot,
   D separate readings, E' prime separate readings; `exact.py` `conditions2`, `separate.py`) is necessary for a close that
   `search.py`'s `grade_candidate` would grade paid, in any legal order of the births, for any reader of the form of
   `research/ONE-HISTORY-DEPTH-20261207-001/reader/closings_snapshot.py` (sound one-step supports recording their upper
   knots; line 207's separate, non-nested readings; prime words; upper-born free name). Find a counterexample (a close
   paid in some order that fails a condition) or give the argument for each, and say which reader properties it uses.
2. **Correctness of the exact computation.** With your own not-all-equal evaluation (not `exact.py`), recompute the
   conditions on a sample: stretch 0 and stretch 11 of sample 0 up to eight births (all closes), and every one of the 32
   rows meeting D and E' (`separate2.json`, `passes_de`). The pattern method needs that upper knots name only stretch
   names and new names: check it on the stored continuations.
3. **Completeness of the search.** Every legal A454 continuation inside a stretch up to the bound is visited up to
   renaming (`search.py` `moves`, `canonical`; `search_exact2.py`); find a legal continuation never visited or argue none.
   Recount the stages for one stretch to eight births by your own enumeration.
4. **Counts.** Reproduce the table in `finding.md` for one stretch of sample 0 to ten births and one of sample 1 to nine,
   and the totals in `analysis.json` from the stored files (`exact2/*.json`).
5. **Controls.** The archived paid joins (47 and 139 originals, birth 10) meet all five with their own free name and the
   planted reader credits fail A (`exact_control2.json`, `separate_control.json`): reproduce with your own code.
6. **The reader's verdict on the 32** (`graded_separate2.json`): spot-check two survivors in a few orders, and say whether
   the reader's refusal comes from a condition the exact test does not capture or from its book.
7. **The intuition.** The identity "states = twice the choices of one agreeing pair per knot, a twice-held pair agreeing
   for both knots or neither" on A454 stages (`finding.md`): test it on a few stages larger than 18 names, or find where
   it fails.
8. **Overclaims** in `decision.md`, `finding.md` and the corrections entry ("none within this reach", "free of the
   reader's order and support book", "necessary", counts, "first at nine/ten births"), and any word from a space of two
   or three dimensions used for the program's own objects.

## Report

Write `referee-R1/report.md`: a verdict (confirmed, confirmed with fixes, or refuted), one section per claim with what
you ran and found, the fixes, and what you did not check.
