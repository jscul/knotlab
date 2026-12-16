# Exact local replay

The pilot through one meeting ran in 0.01 seconds with a peak of 11,756 KiB. Going from 10 to 14 names increases the word table by a factor of 16 and the number of paired queries by a factor of about 4.14. Allowing for three 14-name templates gave a budget under five seconds. The first pass through the three templates took 0.06 seconds and 13,932 KiB. The retained replay also checks the explicit predicates at every word and adds the two unchanged remainders. It used 0.08 seconds and 15,024 KiB. The memory limit for each run was 1 GiB.

Run from the repository root.

~~~sh
(ulimit -v 1048576 && /usr/bin/time -f 'elapsed %e s, peak %M KiB' python3 -B research/COUNT-DEPENDENCE-20261215-001/balance/check.py --pilot)
(ulimit -v 1048576 && /usr/bin/time -f 'elapsed %e s, peak %M KiB' python3 -B research/COUNT-DEPENDENCE-20261215-001/balance/check.py)
~~~

The check uses the six living names in order at the released part. It pays positions 4 and 5 counting from zero. The four survivors keep their relative order and the fresh six follow. At the second meeting it uses positions (0, 1), (0, 4) or (4, 5). Every allowed order within an initial or fresh group gives the same corresponding template by permutation symmetry. The [proof](proof.md) supplies the common single-start preparation and the exact unchanged-factor formulas.

~~~text
local  names  missing  S  overlap  disjoint  I
released 6 30 15 60 45 105
first 10 432 45 360 537 897
AA 14 5640 91 1056 2352 3408
AB 14 5580 91 822 2250 3072
BB 14 6432 91 1092 2397 3489
part  S  overlap  disjoint  I
initial remainder 276 3480 20160 23640
repeated remainder 231 2676 13977 16653
L targets 12649 146784 326928 473712
L whole 44572 516876 2261937 2778813
R targets 12649 144498 329214 473712
R whole 44572 514590 2264223 2778813
~~~

This is an exhaustive local calculation for two meetings and exact arithmetic for the stated two whole histories. The construction reached its registered stop at local rank two.
