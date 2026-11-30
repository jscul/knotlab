# Exact recount of the two built stages

Both stages match all 15 fields in their saved outputs, including each labelled law, the law order and all deletion flags. The same 126 nine-majority words occur in both, exactly the words of the six upper laws. [Exact counts](carriers_counts.json)

| Check | 24 knots | 36 knots |
| --- | ---: | ---: |
| Allowed raw states | 91,854 | 507,174 |
| Holdings per lower block | 2, 4, 2 | 4, 4, 4 |
| Raw laws passing the strictness test across the nine lower blocks | 24/24 | 36/36 |
| Upper laws passing the strictness test across the three upper blocks | 6/6 | 6/6 |
| Upper law supports whose projected readings are exactly not-all-equal | 6/6 | 6/6 |
| Top words in order 000 to 111 | 0, 13,851, 16,038, 16,038, 16,038, 16,038, 13,851, 0 | 0, 48,787, 102,400, 102,400, 102,400, 102,400, 48,787, 0 |
| Raw law deletions that restore both 000 and 111 at the top | 24/24 | 36/36 |
| Raw law deletions that restore both equal words on their own upper law support | 24/24 | 36/36 |
| Tests for restoration of an equal word on a different upper law support | 0/120 | 0/180 |
| Reading and raw knot comparisons with ambiguity | 288/288 | 432/432 |
| Top reading and upper law comparisons with ambiguity | 18/18 | 18/18 |

Each raw law deletion adds the **same 24 nine-majority words** as deleting the corresponding upper law from the six-law system. Exactly two of the 24 words give 000 at the top and two give 111. At the raw-state level, there are 216 to 702 witnesses per equal top word depending on the deleted law in the 24-knot stage, and 576 for each deleted law in the 36-knot stage. Other upper laws retain every one of their raw laws under the deletion. The 300 tests on other upper law supports check this expected invariance.

All 720 comparisons of a reading and a raw knot exhibit four or six observed knot words with both reading values. The 36 comparisons of top readings and upper law values also have four or six such words each. The independent small control exhausts 512 assignments and checks four separate law deletions. Adding a duplicate of a needed law makes either copy individually redundant. A reading equal to one place of a knot serves as a positive control for detection of a function of a single knot.

Each of the three upper blocks by itself has all eight words on its own three member readings, in both stages. For any desired values within one upper block, fix the other two upper blocks to opposite constants and lift each lower reading by assigning its three distinctions that value. Every raw law sees both values. The top and the six triples that take one member from each upper block pass K1–K3. The three triples within upper blocks fail K1. The explicit requirement that the members of each upper block themselves form a strict bound triple therefore fails on both built stages. [Question](../advisor/question.md) · [Frozen checks](../README.md) · [Exact projection counts](carriers_counts.json)

## Reproduction

The recount assigns values to the 18 raw distinctions under the first two upper blocks. For each assignment it represents the 512 assignments under the last block by mask bits. Each active law forbids half those assignments. The union gives states with at least one violation and overlapping forbidden masks give states with more than one. The difference supplies exactly the new states added in the single-law deletions. The script reconstructs both labelled law sets from the descriptions before comparing them with the saved outputs. [Source](carriers.py)

The 16- and 64-assignment pilots took at most 0.05 and 0.16 seconds per stage. The full run took 1.89 seconds with 64,456 KiB peak resident memory. Run from the repository root.

```sh
ulimit -v 2200000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
d=research/TWO-STACK-20261130-001/referee-R1
.venv/bin/python -B "$d/carriers.py" --prefix 16
.venv/bin/python -B "$d/carriers.py" --prefix 64
.venv/bin/python -B "$d/carriers.py" | cmp - "$d/carriers_counts.json"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A ~A' --loops A B --contact C --json
```
