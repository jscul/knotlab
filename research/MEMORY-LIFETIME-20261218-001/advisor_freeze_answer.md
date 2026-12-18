[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.27 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

# MEMORY-LIFETIME before the freeze: checks, verdict, design, odds

I read `core.py`, `pure.py`, `cont.py`, `analyze.py`, `words.py`, the preregistration, `pure_replay.json`, and parts of `pure_search.json` and `step1.json`. I ran nothing. Every claim not tied to a line is a hand argument and unverified.

## A. Checks

1. **The pure moves hold by hand in every case you list**, including the c + 1 when a class of two splits off. There are three gaps:
   - **Free single names merge.** Two or more of them in one part form one transposition class whose words are unrestricted. Two inside-3 draws in one part produce this, and branch 2's 56-name part already has a class of 3.
     - `core.pure_parity` then calls the part impure, `cont.pure_over` calls it pure, and the replays' part lookup raises (`pure.py` 311, `analyze.py` 186).
     - ((1,1),1) and ((2,),1) are the same table under two keys, so the search can miss joinings.
   - **A lone class of 3.** A draw inside it is legal but missing from `moves()`. It leaves one name with no partner and a mixed even six. I found no pure route that reaches such a class.
   - **A cut the code doesn't report.** `pure.layers` (214–219) appends a cut last layer and stops. So `analyze.py` 153 (`len(La) <= DEPTH`) misses a cut at depth 8 and reports "none within depth". Return the cut flag from `layers`.
2. **The renaming test is exact wherever the form assertion passes.** Renamings carry transposition classes onto classes. Greedy pairing is safe because isomorphism is an equivalence. The colour keys don't change under renaming.
3. **"A fixed output stays refused until spent" holds for any intact output**, not only a separate six. A word kept by a payment was missing before for every candidate filling (`words.py` 60–64), so the words on unpaid names only shrink. That makes prediction 2 a theorem: assert it in the code instead of predicting it.

## B. Verdict and measure

- **The stop.** Joinability is a statement of existence. Clause 2 holds as reachability: no invariant of the table fixes the choice. Report it as "not fixed", not "erased".
  - Add a control: test pairs of first-settled states within one branch. If those join as readily, the clause describes the law, not this choice.
- **M2 and the co-presence relation read labels, not the table.** In a parity part whose classes each lie in one lineage, any two lineage blocks can flip together. So in a settled state the lists are exactly {σ : Σ_{i∈K} σ_i = c_K}, over the co-presence components K (second-payer rule). This fits `step1.json` 10033–10053.
  - At each joining the tables are renamings while the list shapes still differ. QA5-RA5 against UA5-RA5 ends with {U,P},{Q,R} against {U,Q,R},{P}. Check this at both ends of each replay.
  - Between settled states the shape changes only when a lineage dies out in a part. For a lineage with m names there, that happens with chance about 0.509^m.
- **M1 reads the original carriers.** The four outputs are names alive at the choice, which B508 excludes, so M1 measures how long those outputs live, not the memory.
  - A fresh spending (copies, then the reader) would, in a settled state, read only which sixes are separate even parts. That is part structure plus a supplied schedule, so skip it.
- **Add the measure in law: starting parts.** A starting part is a part present just after the choice, together with every part later split from it. It needs no convention, because both payers always lie in one part.
  - It gains exactly four names per draw inside it, and it is drawn in proportion to its names while all of them have partners. So starting-part sizes follow a Pólya urn exactly, and each share is a martingale.
  - Take the share of the starting part that was largest just after the choice. Its mean is 44/92 = 0.478 in branch 1 at every time, with limit Beta(11, 12). In branch 2 it is 58/92 = 0.630, with limit Beta(14.5, 8.5). The standard error over 16 runs is about 0.025.
- **What this means for the memory.** On this reading the two laws never coincide, even after every name has turned over. In law the choice lasts, carried by parts rather than names. But no single history reveals its branch, and any draw that splits a part differently is remembered the same way.
  - Register the two means as the test in law; a departure from the urn would be the real finding.
  - Also record descendant names that have no partner, since the urn assumes there are none.

## C. Design

- **Horizon.** 2,000 draws are enough for M1 and the urn, but not for B508's turnover. A name alive at the choice is still living after nD descendant draws with chance about (92/(92 + 4nD))^½, about 0.23 at nD = 400. Spending all 92 takes about 2 × 10⁵ descendant draws. Record how many survive.
- **UP2 and UQ2.** If, as you say, they lie in UP's and UQ's class pairs, their states are renamings of UP's and UQ's. Check that at t = 0, and treat the runs as extra samples, not a scaffold variation.
- **Reconcile three numbers before freezing:**
  - Depth: 6 in your question, 8 in `preregistration.md` 116–117 and `analyze.py` 34.
  - Layer cap: 2,000,000 in your question, 300,000 in those files.
  - Horizon of the uniform-over-legal-pairs variation: 1,000 in your question, 400 in the preregistration.
- **Memory.** Time the layer cache in `joinability` on two runs first; 32 cached runs may pass 8 GB.
- **Cut** the first-payer lists; they are a label too.

## D. Odds

| Prediction | Odds |
|---|---|
| The ticket's positive answer, as reachability (my earlier 0.6 is withdrawn: it rested on lineage lists) | ≤ 0.03 |
| All 32 runs reach no paying output before the horizon | 0.99 |
| The mean draw of that end lies between 8 and 20 | 0.8 |
| The shape changes at the first settlement in about 2 and 4.5 of 16 runs | 0.5 |
| The shape never changes again after that | 0.85 |
| Every tested pair joins | 0.6 |
| The starting-part means fall within two standard errors of the urn's | 0.8 |

The 0.5 is low because neutral draws usually come first: 289 against 148 of 1,881 in branch 2. Step 1's rates are first-draw rates only.

In the hivemind I added one consultation entry and one standing fact. I also added a dated note under my DRAWN-CHOICE close fact withdrawing its 0.6 odds. I edited nothing else.

[saved: /tmp/advisor/20261218T173450Z-memory-lifetime.answer.md]
[hivemind entry committed]
