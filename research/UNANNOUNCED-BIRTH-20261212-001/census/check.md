# One extra birth before any ordinary choice

The census starts at the affirmative seven knots. It checks the
unchanged two-inspection reader against the full symmetry class of
each of its five ordinary choices. For every proposed extra birth,
it checks the exact missing-word completion test. Each input class
is expanded to all of its labeled pairs by explicit name
bijections of the old physical knots. One representative is
physically written and reprojected from the unordered enlarged
record. The first decision of the unchanged reader is read on that
record and checked against the whole legal menu. [Unchanged reader](../../CHOOSING-PARTNERS-20261212-001/local/read.py)

A second classification erases the extra birth's identity and
compares the enlarged records by exact isomorphism. To recover the
compatible roles, the checker tries every fresh H whose removal
leaves an isomorphic ordinary prefix. It retains all images of A, F
and G and both orders of the openings and of the later two crosses
whenever those writes have occurred. Histories are counted up to
earlier preparation order and permutations of equivalent individual
names. It replays at least one history for each possible H and all
marked orders at an overlap with uninterrupted holdings.

| Before ordinary choice | Available names | Legal pairs | Extra pair classes | Distinct enlarged holdings | Concrete pairs giving the ordinary next holdings |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 32 | 496 of 496 | 16 | 16 | 72 |
| 2 | 36 | 450 of 630 | 22 | 22 | 25 |
| 3 | 40 | 576 of 780 | 23 | 23 | 48 |
| 4 | 44 | 718 of 946 | 37 | 37 | 15 |
| 5 | 48 | 796 of 1,128 | 31 | 31 | 1 |

Each overlap is exactly the orbit the old reader chooses on the
ordinary prefix. The 129 interrupted records have 320 marked
interpretations, of which 147 were physically replayed. Ten records
admit more than one identity for H. These include the extra double
on Y, where the earlier double on Y can be the extra instead, and a
third F–G cross, where any of the three outputs can be H. Before the
first choice either of the initially interchangeable doubles on S
can be assigned G.

| Before ordinary choice | One legal class afterward | Multiple legal classes, all legal | Silent | Some illegal offers |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 9 | 2 | 2 | 3 |
| 2 | 13 | 3 | 6 | 0 |
| 3 | 16 | 4 | 3 | 0 |
| 4 | 20 | 9 | 8 | 0 |
| 5 | 13 | 18 | 0 | 0 |

The three illegal cases represent 168 labeled extra pairs, all
before the first ordinary choice. After extra pair `(16,21)`,
the reader returns exactly 36 pairs, all illegal. Conjoining its
choice `(33,39)` and projecting gives the full allowed relation,
so it fails K1. Extras `(12,21)` and `(21,27)` yield the same illegal
36 pairs alongside legal ones. [Class-by-class records](results.json)

## What the old rule reports

An extra birth that uses the ordinary fourth pair gives exactly the
same unordered record as the end of the ordinary fourth write. An
extra birth using the ordinary fifth pair gives exactly the end of
the ordinary first round. The old choices agree on these identical
records. Its first scheduled refusal compares the fourth and fifth
outputs, with the third and fourth outputs physically exchangeable.
The age requirement fails for either representative when H is the
fourth or fifth write.

Along the unchanged choices, the scheduled comparisons at birth
numbers 5, 10, 15 and 20 from the seven-knot start are respectively
refusal, meeting, refusal and meeting. In the indistinguishable
fourth-write case, the next eligible pair of scheduled reports takes
11 and 16 further births. In the fifth-write case it takes 10 and
15. For the uninterrupted case, waiting for those same reports
takes 15 and 20 from the start. The scheduled times describe the
old comparison convention. Other physically observed comparisons
on one selected path are checked separately.

With the fourth birth interpreted as H, one such path has a refusal
two births later and a meeting after five. In absolute birth numbers,
it compares groups 5 and 6 at birth 6, then groups 8 and 9 at birth 9.
Group 5 cannot be reported under the compatible interpretation in
which it is H. With the fifth birth interpreted as H, one observed
alternative takes 10 and 14 further births. These are single-path
checks with the stated timing. If the first opening output is H and
the old rule subsequently takes it as its active provider, the genuine
second opening output stays unused on the checked path, past the
fifteen-birth bound. No comparison there meets the actual-opening
ancestry requirement.

## Two physical controls

Before the first ordinary choice, take an extra cross `(21,39)`
between the interchangeably held groups A and G. The two shortened
groups and their fresh H lie in a separate missing factor from F.
The exact cross counts from F to the shortened A, the shortened G
and H are zero of 30, zero of 30 and zero of 36. By comparison, the
ordinary F–G opening leaves all 25 crosses between the surviving
F and G names legal. After A–G the old reader accepts 25 further
A–G crosses. It is silent after taking `(22,40)` from that set.
Permanent separation of missing factors prevents a later knot from
joining those old groups to F through their descendants.
[Separate factors](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

With three F names still available before the fourth ordinary
choice, take the extra double `(36,37)`. It leaves just name `38`
on F and produces a separate mixed-even missing factor on the six
new names. There are 660 legal next pairs. The old rule is silent.
This extra does not yield ordinary fourth-write holdings.

## Replay

From the repository root with the prior tools installed, run

```bash
set -o pipefail
/usr/bin/time -f 'pilot %e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/UNANNOUNCED-BIRTH-20261212-001/census/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 120s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/UNANNOUNCED-BIRTH-20261212-001/census/check.py \
  | cmp - research/UNANNOUNCED-BIRTH-20261212-001/census/results.json
```

The pilot took 3.16 seconds at 71,296 KiB peak resident memory.
The full run took 24.26 seconds at 98,004 KiB under the 512 MiB
address-space cap. [Exact class and replay records](results.json)
