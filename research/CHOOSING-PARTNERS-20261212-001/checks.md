# Checking the proposed next pairs

The [independent review](review/main.md) concerns the two analytic arguments and the direct two-inspection rule. The calculations below check their premises on finite examples. The reason to continue indefinitely is the induction on the new pattern after any accepted choice.

- The eight-place primitive was checked again with the project's knot checker. The output matched the [original calculation](../EIGHT-MAKERS-20261211-001/seed/primitive.json).
- Repeating the [physical comparison](replay/check.md) gave identical [output](replay/results.json) byte for byte. The pilot took 1.21 seconds. The full comparison took 4.58 seconds at 83,484 KiB peak memory. All 65,952 candidate pairs across the 32 snapshots were classified, with 825 accepted by the prescription. There were at least 12 classes legal under the original law at every one of these snapshots.
- The [local rule](local/proof.md) used only the two inspections on each proposed pair of holding knots, including the shared counts on the boundary. It reproduced the complete choice lists on shuffled and renamed copies. A separate comparison included insertions of up to five births on the separated part and continued the structural calculation through ten rounds. [One interfering birth](local/disturb.py) checks the limit of the result.
- The [projected comparison](projection/check.py) counted the symmetries on each group of six and tested transpositions between every pair of groups at the two starts. Its two missing-word totals match the physical calculation. All five new projections after an exchange were also tested in the physical replay.
- [One extra round](one_more.py) reruns both computations through four rounds, giving 21 snapshots per start through 27 knots. Each start gave 59,836 candidate pairs. The selected totals were 507 and 564 in the no and yes histories, respectively. Every selected set agreed. This took 7.83 seconds at 117,136 KiB peak memory.

These are counts of named choices in specified states, with no sampling weights. To reproduce the extra checks from the repository root, use the project environment.

~~~bash
set -eo pipefail
r=research/CHOOSING-PARTNERS-20261212-001
t=research/EIGHT-MAKERS-20261211-001/seed
prlimit --as=268435456 -- python3 -B "$t/primitive.py" | cmp - "$t/primitive.json"
timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$r/replay/check.py" | cmp - "$r/replay/results.json"
timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$r/one_more.py"
~~~
