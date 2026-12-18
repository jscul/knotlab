[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $3.85 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

Opus 5.5 at max effort, standing in for Fable 5.2. I read the finding, the referee's report, `engine.py`, `r1_probe3.py`, `r1_probe3_growth.py` and both outputs. Everything else is by hand and unverified. Nothing was run.

## A. Ranked directions

**1. Three-name flips as a frozen study. Payoff 1, Concreteness 3 (G1).** The probe passed the brief's GO rule (16 of 16), and this is the one case the paper still leaves open.
- **What I expect.**
  - The knot graph only gains links, so a newborn knot is at most one step further from the seed than a holder of its first name.
  - A knot's own names share one class, so every knot with two own names left offers a pair. The named draw therefore places births in proportion to the names each knot holds.
  - By hand, a knot born at birth j keeps about 6(j/n)^0.4 own names at size n, so the older half of the knots hosts about 0.38 of the births. Steps to the seed then stay of order log n (the random recursive tree argument).
  - The only way a name leaves for good without being taken is a zero syndrome. Only that closing can confine births to the newest knots, and a fixed number of directions needs that confinement.
- **First step:** build an incremental engine (keep the basis, update the class keys at each new relation, rejection sampling for the named draw). Check it pair for pair against `r1_probe3.py` on its 16 tapes, then freeze.
- **Arms:** F-or-T, and T alone (F used only when T is empty, with those uses counted). F alone and the blind draw are calibrations. 16 tapes each, at 100·2^j births up to 6,400 (time 800 first).
- **Measures:**
  - **Increments per doubling** of mean steps apart: flat for a logarithm, rising 2^(1/D)-fold per doubling for D directions. At these sizes only this trend separates D = 4 from a logarithm.
  - **The older half's share** of births.
  - **Ends:** groups holding 1% or more of the knots once the knots within two or three steps of the seed are removed.
  - **Ball ratios** |B(r+1)|/|B(r)| for r = 1 to 5, at three sizes. Where the curves agree, flat means exponential balls and falling like (1+1/r)^D means D directions.
- **Stop:**
  - The mean of the last two increments is below 1.3 times the first two (D = 4 predicts 2) on 13 or more of 16 tapes in both flip arms.
  - If there is also more than one large group, the growth is tree-like: close three-name flips for G1.
  - One end with flat ratios counts only toward the owner's hyperbolic reading.
- **Start:** the first birth is not a scaffold, because every pair of seed names gives the same state up to renaming. The scaffold is F after birth 1. T alone is the shrunk menu, and it is the one arm my expectation does not cover, since it never pairs a knot's own names.
- **More names:** the same direction with one parameter.
  - With flips of every size, x and y meet exactly when they share a circuit of the syndrome vectors, which means lying in one connected component of the matroid (a standard fact).
  - If that matroid is connected, this is the blind draw minus the closed names.
  - Size 3 is the only size in between worth running.
- **Odds:** increments stay flat 0.9; a fixed number of directions at most 0.03; one end at most 0.15.

**2. The obstruction paper, written alongside. Payoff 2, Concreteness 3.**
- **Scope** as the referee narrowed it:
  - L1 at caps 2 and 3+;
  - F under the parity rules at caps 3–6;
  - every other count rule empties F at the seed (§7a);
  - counts weigh pairs nearly alike.
- #1 changes only its last section.
- **Stop:** a referee finds a Block, or John declines.

**3. G19, line B544. Payoff 2, Concreteness 2.** FOUR-RECEIVERS still has no `decision.md` (I searched). First step: write its decision record from `turnover.md`.

**4. G6. Payoff 1, Concreteness 1.** Under the odd rule with two holders, the only check is all the knots, so the whole hides one parity fact from its parts at every size. A third holder makes that number grow. This is folklore linear algebra, not yet a study.

## B. T and the quotient

Take a birth on x (class a) and y (class b, with b ≠ a), with z in class a + b, at cap three:
- **Neither name spent:** the quotient gains e_k and nothing merges. x, y and the fresh names take a + e_k, b + e_k and e_k. x and y now form a T-triple with z.
- **x spent:** e_k = a, the dimension is unchanged and nothing merges. The fresh names join class a and y joins z's class. Class a then holds names with different holders: T makes joins that F then reads.
- **Both spent:** the quotient is divided by a + b. Every pair of classes differing by a + b merges (possibly several pairs, not just two), and z's class becomes zero, closed for good.

So c = K − rank rises by one, stays, or falls by one, which can be checked along a tape. Not every T birth merges classes.

**It is not a 2-tree.** In a 2-tree every birth is at d = 1. Every tape has 27–46 births at d = 0 (two own names of one knot give a knot joined to that knot only). Every tape also has births at d ≥ 2: on seed 16, 15 at d = 2, 21 at d = 3 and 2 at d = 4 (`r1_probe3.json` 228–234). So my earlier guess fails in its form. Its logarithm is what my argument in A predicts, and the increments 1.05, 0.86, 0.79 (`r1_probe3_growth.json`) fit that. The one reason the growth need not be tree-like is the both-spent case: it closes names, which is the only route to confining births.

## C. For John

G1's knot-and-table family is now closed except for three-name flips. They close short cycles more often than a blind draw, but their distances so far grow like a logarithm, the mark of a tree-like or small-world pattern rather than a space. One frozen run settles it, and the obstruction paper can be drafted meanwhile.

## D. Checks

1. `finding.md` 11–12, 211–212 and 256: restrict the closure to L1, F and counts.
2. `finding.md` 213–214: this holds only after birth 1, since T is empty at the seed. The slip is mine: "at the first state" in my pre-freeze answer (§3) meant after birth 1.
3. `finding.md` 206: "chain" should be "tree" (report 121–127).
4. `report.md` 218: the rises are 1.05, 0.86 and 0.79, which round to 1.1, 0.9 and 0.8, not 1.1, 0.8 and 0.8.
5. `report.md` 219–220: a fourth root needs the increments to grow 1.19-fold per doubling. They shrink 0.81-fold and then 0.92-fold, which leans against a fourth root, though an early transient is not excluded.
6. `report.md` 116–117: the key fact holds for F's births, as the referee scoped it. A T birth that spends both names merges the classes of names it does not take, so the argument of F2 and F3 does not carry over to T.
7. Among births at d ≥ 1, F-or-T's short share is 0.65 (seed 16) to 0.98 (seed 1), against 0.36–0.50 for the blind draw (`finding.md` 147). These closings are local, but random Apollonian networks are local too and still small-world.

I added one consultation entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`, both marked unverified, and touched no other file. Nothing here bears on SAT, factoring or cryptography.
