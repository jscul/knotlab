# Referee brief: ONE-HISTORY-DEPTH-20261207-001

You are the independent referee for this study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/ONE-HISTORY-DEPTH-20261207-001/referee-R1/ (your own code, results, logs and report.md with the verdict first:
confirmed / confirmed with fixes / refuted, then one section per claim). Do not edit any other file, do not commit, do not
stop other processes. Use the repository's .venv python (it has pysat, numpy). Cap every run with
`prlimit --as=8589934592` and keep any single run under 30 minutes; use two cores at most. Your own checks must not import
the author's modules (you may read the author's data files, and you may run the author's scripts only to compare outputs,
saying so). Treat everything the author wrote as claims to test.

Setting: one history under one law, its first W names read as originals. Law A: the A461 upper weighting (uniform distinct
held pair; 9/10 a uniform present name as third, 1/10 the next fresh name; refused offers spend the draw; whole-stage gate:
every written triple keeps its six mixed words, every other triple all eight) from the single knot (0,1,2). Law B: the
same upper on the stored A454 lowers of 47 and 139 names. The closing reader is direction 1's, snapshot
research/ONE-HISTORY-DEPTH-20261207-001/reader/closings_snapshot.py (read its docstring for the credit rule: a depth-d
credit needs both parts at depth d−1, a full panel before and exactly the word and its complement lost after, a prime word,
and 2^d separately necessary lower knots, 2^(d−1) per side). Read preregistration.md (frozen, with its deviation) and
decision.md first.

Claims to check, in priority order:

1. **The headline: depth stays at one.** On every case of runs/*.json.gz the greatest credited depth is as decision.md
   says. Pick at least four cases (two law A at W = 100 and 400, one law B, one growing) and, with your own SAT code on the
   literal stages (prefix lower plus the births up to the closing), recheck at least five credited closings each: the panel
   (axes) is full before, loses exactly the recorded word and its complement after, every proper projection survives, and
   each listed lower cause, omitted alone, returns the word. For the closings with nominal_depth 2, check that they really
   lack four separately necessary lower knots (two per side): find the parts' lower knots from the operands' derivations
   or argue from the causes recorded.
2. **Power and the diagnostic.** Count, per case, the old writes on three upper-born names (the only writes that can carry a
   depth-two credit) and check the finding's 1 to 24 per tape at width up to 2W and 1,049 (9 credited) on law A seed 2 at
   W = 47 read to the end. Rerun one row of the diagnostic table in finding.md with your own code: for well-formed pairs
   (each part's support carrying two lower knots), check that one part's own measured word has no state before the write in
   the stated share of cases.
3. **Is "depth stays at one" about the law or the reader?** Look for a depth-2 credit the reader misses on one stored tape
   (e.g. A seed 2 at W = 100, n/W ≤ 3): for each old write whose two names are each outputs of earlier credited depth-1
   closings with disjoint upper knots, test directly whether some panel gives a prime lost pair with four separately
   necessary lower knots, two per side. A bounded search is fine; say its bound. Also compare with the cap cases
   (cap 36, original supports of 6).
4. **Null count and thinning** (null_classes.py, null_classes.json, analysis.json): recount from the tapes with your own
   code the old writes with two prefix names per n/W bin on two tapes and check the credited-to-class ratios and P3–P5 as
   stated.
5. **Histories.** Regrow law A seed 2 to 300 births with your own generator and gate and compare the accepted triples with
   histories/A_s2_b3000.json.gz (same seed semantics: Python random.Random(seed), the draw in growth.py `Held.draw`). Check
   the stall claim: from (0,1,2), the probability that the four-name closure comes before a fifth name is 81/182, and the
   counted 98 of 200 (histories/stall_rate.json).
6. **Late writes** (late_writes.md): the bound P_t ≥ 2(n_t − n_0) and the stated rate.
7. **Overclaims.** Any statement in decision.md stronger than its evidence, any "typical/rare/likely" without a named
   weighting, any computed claim stated as proved, and whether the provisional status of the reader is carried through.

Report what you could not check and why. Keep the report plain.
