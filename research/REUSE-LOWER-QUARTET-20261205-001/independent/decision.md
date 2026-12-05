# Independent replay of the later use of the lower-dependent knot

| Scope | Verdict | Why |
| --- | --- | --- |
| Registered later-use test | **Status:** Successful | Rank 130 passed both exact omissions and the paid comparison |
| Fixed-parent offer order | Resolved through the registered stop | 21 lawful offers and 336 complete readings through rank 130 |
| Other parents and weightings | Not assessed | One saved parent and one fixed offer order |
| G18 Comparing growth laws | Capability gained | A later free reading became a knot using both exclusions of an earlier lower-dependent knot |

Birth 28 `(2,15,28)` changes `(5,10,28,19)` from all 16 words to 14, removing `0101` and `1010`. All four proper three-name readings remain free, and the literal `knotlab check` confirms K1–K3. Keeping birth 28, omitting birth 27 `(15,19,27)` or starting knot `(6,15,19)` separately restores both signed words. Every restoring state has the older `(5,10,15,19)` word `0111` or `1000`, respectively. Reimposing only these two exclusions rules out both restorations in each cut. Because the three retained original values identify the relevant missing old word, forcing the other value of the omitted original distinction gives the same exclusion. [Sealed replay](sealed_replay.json)

On `0101`, birth 24 `(5,22,28)` forces 22 to be 1. Starting knot `(2,10,22)` then forces 2 to be 0. Birth 28 demands 15 be 1 since 2 and 28 are 0. This would give old word `0111`, so the visible word disappears. Complementing every value proves the corresponding implication for `1010`. Births 11 `(8,15,28)` and 16 `(15,21,28)` already hold the pair `(15,28)` that pays birth 28.

Of the first 130 offers, 109 failed the whole-stage gate and 21 passed. Four complementary word pairs disappeared. Rank 54 restored a pair under both omissions but also had explicit restoring states with allowed old words in both cuts. The other two lost pairs at rank 130 restored under one or neither cut. MiniSat22 and Glucose4 independently replayed all decisions. Direct checks verified all 109 refusal proofs, all 21 gate banks, every issued reading, and 24 complete cut witnesses. [Physical replay](physical_replay.json)

The paid histories replay the original first 26 births on the starting layer with `(6,15,19)` omitted. Birth 3 uses the available pair `(8,15)`. Two arms then repay the omitted starting knot on `(15,19)`. Each arm adds the four fixed private sponsors on source `(15,7)` and uses genuine birth 27 or its neutral substitute as prescribed. The same `(15,28)` pays birth 28 in all three paid arms and the authentic history. The exact model banks verify 12 fixed paid gates and four applications of birth 28. All 192 signed raw and paid before/after cells and the four fixed signed actual restorations match. The constructive lift preserves each complete real assignment with the private values free. [Paid replay](sealed_replay.json)

Each missing word has exactly 84 supporting full original inputs before birth 28. All 168 across both signs survive with the three retained values fixed and the opposite value of 28. Every one of the 256 complete states that loses a word in these cohorts can change 28 alone and survive. Across the entire original-input domain, the count falls from 6,008 to 5,840. The 168 original inputs erased globally are outside the two measured cohorts. [Original-domain census](original_domains.json)

From the repository root, reproduce all checks and receipts with:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/REUSE-LOWER-QUARTET-20261205-001/independent/issued28.py
```

**Next step:** Research directions — No next action selected for this independent replay.

**STOP.** The first controlled later use and its same-input interpretation are settled for the registered parent and order. Eliminating distinction 15 in this context transfers the earlier exclusion to a reading of 28. The two separate omissions and the old-relation reimposition check that account on this roster.

**Corrections:** None.

**Goals:** G18 gains one finite, independently checked later use of a four-distinction knot that needs an individual starting knot.

**Assumptions:** The evidence is limited to the reached prefix of the 200-offer order on one saved parent.

**Scaffolds:** The offer order, four observed roles and private support were fixed in the registered test.
