# Checks on the recovery argument

The proof uses the exact missing-word update, including the requirement that **both** old completions are missing. [Physical rule](recovery/proof.md) · [Identity limits](contribution/proof.md) · [Independent review](review/main.md). The computer checks below test the proofs and their application to the actual knots.

- The project's knot check of the original eight-place relation reproduced its [recorded K1–K3 verdict](../EIGHT-MAKERS-20261211-001/seed/primitive.json). Each accepted birth in the replay directly conjoins that relation, forgets the spent names, checks nontriviality and checks freedom after forgetting any one remaining name.
- The [old preference](baseline/check.md) and its 52 compatible assignments were repeated byte for byte. Pilot 1.29 seconds. Full 9.14 seconds, 118,624 KiB peak. The three silent classes have 20, 20 and 16 possible extra pairs respectively. Silence is failure to choose, although the underlying law still permits 718 pairs on each record.
- The [new preference](replay/check.md) gave 51 paths through the choices of groups across the interruption classes. All 510 recoded observations matched the reference and the replay checked 8,763 transports of particular pairs. Pilot 6.17 seconds. The full repeat matched byte for byte in 30.28 seconds, 117,516 KiB peak.
- The [stricter choice](selection/control.md) identified the literal last two outputs in each comparison. Its recorded physical paths matched in 23.93 seconds, 133,724 KiB peak. One further supplied five-birth round restored the refusal in all 23 cases. The [review calculation](review/check.py) independently followed all 51 choices of groups with this reader and checked descent, in 0.36 seconds after a 0.04-second pilot.
- Repeating the [two hidden doubles](contribution/check.py) took 1.03 seconds at 92,292 KiB peak after a 0.22-second pilot. It checked the full projected relations before either candidate is used, after meeting them together and after meeting one with an opening. Counts agreed with the independent formulas in the review. The obstruction for arbitrary delays uses the proof.

## What is counted

Each row collects all interruption classes requiring the same number of further births under this preference. The choice of concrete names within any one pair of knots is immaterial by permutation. A class can give three paths when three fresh knots are eligible and any two can be selected first.

| Births until refusal | Births until meeting | Interruption classes | Extra pairs | Paths through the selected groups |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 8 | 2 | 84 | 2 |
| 4 | 9 | 11 | 336 | 19 |
| 5 | 10 | 10 | 156 | 30 |
| Total | | 23 | 576 | 51 |

The 15 pairs on the separate six and three pairs on the older triple are the two exceptions for use of the actual extra output. Thus contribution by that output under the common preference covers 558 named extra pairs. The count rises to 561 if the role is supplied. All 576 lead to the two comparisons. These are counts on a single preparation, with no draw or probability assigned to histories.

## Replay

From the repository root. Each linked check above includes its scope or commands. The two large outputs and the stricter control can also be compared directly.

~~~bash
set -eo pipefail
t=research/EIGHT-MAKERS-20261211-001/seed
r=research/RHYTHM-RECOVERY-20261212-001
prlimit --as=268435456 -- python3 -B "$t/primitive.py" | cmp - "$t/primitive.json"
for lane in replay baseline; do
  timeout 150s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$r/$lane/check.py" | cmp - "$r/$lane/results.json"
done
timeout 140s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$r/selection/control.py" | cmp - "$r/selection/results.json"
timeout 30s prlimit --as=402653184 -- .venv/bin/python -B "$r/contribution/check.py"
timeout 20s prlimit --as=268435456 -- python3 -B "$r/review/check.py"
~~~
