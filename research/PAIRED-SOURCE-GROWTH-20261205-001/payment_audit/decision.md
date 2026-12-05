# Independent payment replay of the prospective paired-source test

The independent replay found no case meeting both the logical and payment conditions in the four opened 96-birth windows. All eight first-M and all eight first-K dispositions matched the sealed decisions. Four histories produced K. The closest case, group 1 at birth 51, met the entire logical condition. Its D comparison had already stopped at birth 41. [First-M receipts](sources_replay.json.gz) · [First-K receipts](repeats_replay.json.gz) · [Later receipts](later_replay.json.gz)

The replay used the accepted sequences and declared payers in the frozen records. It independently reconstructed the fixed M/D and J preparations, the as-grown payer schedule and the payment and whole-stage tests for the two K-skipped arms. The design is `28a624135df28ececc62a16b935475b630a71b5f`, production code `8b592a07d54615ba085e8ff3536ecbdb5beb626b`, donors `89ea3155a063b30952846670e4765a7aa3dd2ad2`, first sources `beb10acf04e50b442364660be9ece2a5e0d7a828`, repeats `581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b` and outcomes `55734fa180593362cf7ee8ef0c31ce4f3a72f5ad`. No additional physical offers were drawn.

| Group | M | First K | Last birth | First later loss of both old Q words in the paired omission | First private failures by arm |
| --- | ---: | ---: | ---: | --- | --- |
| 0 | 32 | Cap | 96 | No later window | None in repeat window |
| 1 | 22 | 30 | 126 | 75 | D b41 unpaid, J b69 gate, omit M and K b94 unpaid |
| 2 | 14 | 40 | 136 | 68 | D b25 unpaid, J b62 gate |
| 3 | 22 | Cap | 86 | No later window | J b77 unpaid |
| 4 | 3 | 35 | 131 | Still open | Omit M and its K-skipped twin b7 unpaid, J b20 unpaid, D b57 unpaid |
| 5 | 31 | Cap | 95 | No later window | None in repeat window |
| 6 | 11 | Cap | 75 | No later window | J b50 unpaid |
| 7 | 11 | 38 | 134 | 77 | Omit M and its K-skipped twin b23 unpaid, J b33 unpaid |

At **group 1 b51**, the physical knot `(7,19,32)` used `(7,19)`. The target `(0,3,32,15)` loses `0010` and `1101` in a 16-to-14 change, with 14 of 14 intact original inputs surviving on each sign when 32 flips. Each single M or K omission leaves both signs excluded. The joint omission, the D omission and the J omission separately restore both signs, which disappear in all three when Q is reimposed. Each restoration has 20 complete original inputs per sign. The joint and J counts agree in their raw and paid histories and have the same original-input digests. The two D sets have different digests. Five paid comparisons reached b51 and used the actually drawn `(7,19)`.

The first D failure was b41, where `(9,22,36)` introduces 36 on `(9,22)`. The omitted lower knot `D=(2,9,22)` was the only earlier physical knot holding `(9,22)`. The paid D prefix lacks that pair and has no alternative held payer. No whole-stage check is reached on that branch. The paid J and joint M,K omissions still produce complete signed states at b51. The literal D restoration has a raw certificate. [Birth-51 original-input census and exact first refusal](birth51_originals.json.gz)

At **group 7 b74**, holder 33 is in the new physical knot and all three raw restoring comparisons strictly pass through Q. Each sign keeps two of four original inputs, and omit M, its K-skipped twin and J had stopped before this write. The later J whole-stage refusals in groups 1 and 2 removed `010` and `101` on paid triples `(7,25,30)` and `(6,12,28)`, respectively. The actual payer was available in each J comparison immediately before its rejected write. Both previously allowed signs and exact refusals are in the receipts.

The archived b99 positive still meets every paired condition with all six actual payers. The archived direct b35 reading verifies the other important distinction: both J restorations survive Q reimposition, and none of the five intact original inputs on either sign supports the flipped holder. The source, repeat and later audits took about 2, 26 and 53 seconds, respectively. [Archived calibration command](audit374.py)

| Scope | Verdict | Why |
| --- | --- | --- |
| Independent audit | **Status:** Successful | All reached payment histories reconciled |
| Prospective full paid paired-source test | Bounded miss | Best logical case lost its D payer |
| Native growth exploration | Unresolved | Payment and restoration came apart |
| G18 Comparing growth laws | Obstruction learned | A needed lower law was the unique payer |

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Test the missing lower pair under a fixed comparison | 2/3 — focused | 3/3 — exact | Fix a source-only repair → check the saved b51 trajectory | Alternative · deferred |

For a fresh third name, the two old names are the only possible payer. Counting the earlier knots containing `(9,22)` gives exactly one. That count explains why erasing D removed every paying alias at b41 while preserving a literal restoration at b51.

**Corrections:** None.

**Goals:** G18 gains one isolated payment obstruction in the prospective paired-source sample. This also informs G6 Growth of emergent information.

**Assumptions:** The donor admission rule, the held-pair weighting and the three registered caps bound the result.

**Scaffolds:** The fixed paid histories, source-only K selection and replacement readings.
