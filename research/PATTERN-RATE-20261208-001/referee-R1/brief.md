# Referee brief R1: PATTERN-RATE-20261208-001

You are the independent referee of the study in `research/PATTERN-RATE-20261208-001/` (read `finding.md`, `proof.md`,
`decision.md` first, then `research/SELF-LAYER-LAW-20261208-001/proof.md` and its `referee-R1/report.md`, which this proof
builds on). Work from the repository root `/home/jscul/p-vs-np-contact-first`. Write only inside
`research/PATTERN-RATE-20261208-001/referee-R1/`; edit nothing else and commit nothing. Cap every run with
`prlimit --as=8589934592`, at most four cores, each run under 30 minutes, `.venv/bin/python`. Write your own code; run the
author's code only as a black box, and say where.

## Claims to check

1. **The proof**, step by step: section 1 (exact thinning: m_end a function of the stage, q constant per race, races end
   almost surely, overlapping attempts); section 2 (the martingale over draws, the 3K bound, K ≤ 2^N − 1 by birth pairs,
   conditioning at name 4's birth); section 3 (Chebyshev along squares, monotone interpolation, S_n ≥ T_n). Find a
   counterexample if one exists.
2. **The law-A remark** (proof, "What the theorem does not say"): check or refute the three-line argument for share zero
   of patterns with an old write.
3. **The census** (`census.py`, `census.json`): recount the race shares with your own code on the stored histories it
   names; run its `size_1` control (launches still open at name W against the names in exactly one knot then, from
   `research/PROTECTED-SETS-20261208-001/counts/*.json`); if time allows, compute m_T/m_end exactly for the first races of
   a few attempts on stored stages and check it is at least q.
4. **Overclaims** in `finding.md`, `decision.md`, the corrections entry and the goals entry; words from a space of two or
   three dimensions for the program's own objects.

## Report

Write `referee-R1/report.md` (verdict: confirmed, confirmed with fixes, or refuted; one section per claim; fixes; not
checked). If the harness refuses the write, return the report as text in your reply.
