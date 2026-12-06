# How the six-birth witness works

The source is the actual observed birth 58, `(6,15,44)`, on the independently grown 34-knot lower roster. The six later writes are legal offers found by exact enumeration. All six have `drawn=false` and no raw-draw index. They form three introductions and three subsequent reuses, with 47 replacing the last original distinction in the final reading `(45,47,44,46)`. This is source 109, introduction 16, in seal `9dcec69ca7c06da7056d8542fc7c4105355b9df0`. [Source and four-write prefix](../../artifacts/GROWN-RECURSION-20261205-001D/GROWN-RECURSION-20261205-001D-E001_shortest/six/prefix-109/source.json) · [Sealed six-write witness](../../artifacts/GROWN-RECURSION-20261205-001D/GROWN-RECURSION-20261205-001D-E001_shortest/six/prefix-109/stages.jsonl)

| Birth | Write | Exact payer | Role |
| ---: | --- | --- | --- |
| 59 | `(3,26,45)` | `(3,26)` | Introduces 45 using lower knot `(3,14,26)` |
| 60 | `(3,44,45)` | `(3,45)` | Reuses 45 from 59 with grown 44 |
| 61 | `(26,45,46)` | `(26,45)` | Introduces 46 using 59 |
| 62 | `(25,45,46)` | `(45,46)` | Reuses 46 from 61 with original 25 |
| 63 | `(1,19,47)` | `(1,19)` | Introduces 47 on a pair held by the lower roster and actual birth 15 |
| 64 | `(4,26,47)` | `(4,26)` | Reuses 47 as third on two originals held by actual birth 7 |

For the missing word `0100`, births 60, 61 and 62 force `3=1`, `26=1` and `25=1` respectively. The birth-58 reading on `(3,4,44,25)` already forbids `1001`, so `4=1`. Birth 64 then forces `47=0`, excluding `0100`. Complementation gives `1011`. The read uses only grown distinctions. Original distinctions still supply its forcing values and its final payer, even the very distinction 4 that leaves the reading. [Signed witness](../../artifacts/GROWN-RECURSION-20261205-001D/GROWN-RECURSION-20261205-001D-E001_shortest/six/prefix-109/stages.jsonl)

Each lost word had 26 supporting complete original assignments before 64. All 26 still admit the sibling with 47 reversed, giving `0000` and `1111` respectively. Each of the five separate omissions returns its designated sign only through its aligned ancestral word. The counts hold separately for each sign. The representative complete original assignments below are for `0100`. [Original cohorts and paid projections](../../artifacts/GROWN-RECURSION-20261205-001D/GROWN-RECURSION-20261205-001D-E001_shortest/six/prefix-109/stages.jsonl)

| Omission | Aligned ancestral words | Originals per sign | Fixed-original check |
| --- | --- | ---: | --- |
| Birth 62, `(25,45,46)` | `0000`, `1111` | 21 | All 21 keep 47 and admit the opposite 46 in the intact roster. `0x5403bcb` gives intact `0101`. |
| Birth 60, `(3,44,45)` | `0001`, `1110` | 85 | All 85 keep 47 and admit the opposite 45. `0x6bcd084` gives intact `1100`. |
| Birth 58, `(6,15,44)` | `1001`, `0110` | 8 | All 8 keep 47 and admit the opposite 44. `0x7ff000c` gives intact `0110`. |
| Lower knot D, `(4,13,21)` | `1001`, `0110` | 1 | The paid omission keeps `0x7401fcd` and its complement. The intact roster admits zero states on either fixed input. |
| Introducing birth J, `(14,23,28)` | `1001`, `0110` | 1 | The paid omission keeps `0x76011cf` and its complement. The intact roster admits zero states on either fixed input. |

For D and J I checked all 16 final words with each singleton's 27 original values held fixed. The paid omission records contain exactly the same original assignments as the literal omissions.

The certified path has exact consecutive-raw probability `9/45000696802181120000000` under the registered weighting. Conditional on reaching its stage just before 64, the one qualifying spelling has raw probability `1/9920`. These are probabilities at the stated raw clocks. The earlier target-blind trial already measured 49 actual offers on reached stages with a qualifying first transfer available and observed zero hits. A similarly sized wait for three transfers would give little leverage on whether other legal opportunities arise. [Raw weighting and stop](../../artifacts/GROWN-RECURSION-20261205-001D/GROWN-RECURSION-20261205-001D-E001_shortest/six/stop.json) · [Prospective trial](../GROWN-RECURSION-20261205-001B/decision.md)

The newly used 47 can immediately pay only with 1, 19, 4 or 26, all originals. Omitting 64 removes `(4,47)` and `(26,47)` because only 64 holds them. The remaining two pairs come from 63. A test of a fourth transfer would be genuinely distinct if the next reading retains 47 and two other grown distinctions and requires 47 in a chronological payer. First check whether 64 admits the matched true and neutral preparation. Then exhaust the eligible next pairs of writes and replacement places on that fixed source, including payers `(1,47)` and `(19,47)`. A direct test of whether 47 can supply a successor has 3/3 payoff and 2/3 concreteness pending the preparation check. A complete negative would rule out that shortest successor on this witness under the declared controls. A target-blind sampling negative would need predeclared, measurable exposure to qualifying offers. [Predecessor controls and shortest-window rule](preregistration.md)
