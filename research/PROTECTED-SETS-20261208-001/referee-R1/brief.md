# Referee brief R1: PROTECTED-SETS-20261208-001

You are the independent referee of the study in `research/PROTECTED-SETS-20261208-001/` (read `finding.md`,
`decision.md`, `contract.md` first). Work from the repository root `/home/jscul/p-vs-np-contact-first`. Write only inside
`research/PROTECTED-SETS-20261208-001/referee-R1/`; edit nothing else and commit nothing. Cap every run with
`prlimit --as=8589934592`, use at most four cores, keep each run under 30 minutes, use `.venv/bin/python`. Write your own
code; run the author's code only as a black box, and say where.

## Claims to check

1. **The count.** With your own code, recount protected sets (sets of names, not the largest part, cut off from the rest
   by the two names of one held pair) on the stored histories listed in `contract.md` (walk law in
   `research/SELF-LAYER-LAW-20261208-001/histories/` and this study's `histories/`; law A in
   `research/ONE-LAW-CHANCE-20261208-001/histories/`), at the births of names 250 and 500, and compare with
   `counts/*.json` and `analysis.json`: per-history set counts by size class, the largest, the histories holding a set of
   eight or more names, old writes inside.
2. **The definition.** Is "cut off by one held pair" read correctly (every knot touching the set has its other names in it
   or the pair)? Would sets cut off by two names sharing no knot change any conclusion? Count them on a few histories.
3. **The density control and yardstick.** Check knots per name per arm, and the advisor's yardstick formula against the
   b = 0 fringe law n/(m(m+1)) (grow a few walk-law histories at a tiny b with `SELF-LAYER-LAW-20261208-001/grow_walk.py`
   as a black box, or your own sampler).
4. **The predictions** in `contract.md` (P1–P4) and the claim rule.
5. **Overclaims** in `finding.md`, `decision.md`, the corrections entry and the goals entry; words from a space of two or
   three dimensions for the program's own objects.

## Report

Write `referee-R1/report.md` (verdict: confirmed, confirmed with fixes, or refuted; one section per claim; fixes; not
checked). If the harness refuses the write, return the report as text in your reply.
