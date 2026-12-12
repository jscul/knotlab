# What was checked

Both fixed preferences use the same [instrument](instrument.md). The second implements the shorter continuation suggested during [review](review/main.md). It stays within the original stop. No search past the first refusal and return entered the claim.

| Extra birth just before ordinary choice | Legal named choices on one prefix | Classes | Choices giving the ordinary next record | Further births if it looks ordinary, first rule | Same, shorter rule |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 496 | 16 | 72 | 14 | 9 |
| 2 | 450 | 22 | 25 | 13 | 8 |
| 3 | 576 | 23 | 48 | 12 | 7 |
| 4 | 718 | 37 | 15 | 11 | 6 |
| 5 | 796 | 31 | 1 | 10 | 5 |
| None | — | — | — | 15 | 10 |

There is one matching class per position. The 124 remaining classes give identical choices and reports under both rules. Seven take eight births, 115 take nine and two take ten. Each count starts at the extra birth in its own execution. When the third of three openings intervenes, for example, any opening can carry that role after renaming. Each was the extra birth at the time it intervened. Counting instead from the earliest label on a different ordering gives the more conservative control in the [main replay](replay/check.md), up to 13 for those relabelled cases. The 3,036 named choices are summed across five different prefixes. This is a census with no weighting.

- The [census](census/check.md) checks physical equivalence before and after forgetting the identity of the intervention. It also checks what the previous rule actually chooses.
- The [main replay](replay/check.py) constructs the projected binding at every step, checks the offers of the preference and its reported pairs on renamed inputs, and checks actual ancestry under the possible assignments of roles. It tests 243 paths and 17,496 cross pairs. It uses all choices of suppliers, one concrete write per class of names interchangeable on those suppliers, and permutations within those classes. The [seed audit](../EIGHT-MAKERS-20261211-001/seed/primitive.py) uses the canonical knot test. Its output again matched [the saved verdict](../EIGHT-MAKERS-20261211-001/seed/primitive.json).
- The [second replay](controls/shorter.py) uses the same scoring machinery on the shorter preference. It verifies equality of every path record in the other 124 classes. It independently performs the changed writes for both choices on the ordinary completion, checking both opening histories, all five possible times or no interruption, both final orders, all 36 pairs at both reports, and the binding at every step. All 2,307 decisions agree under renaming. [Results](controls/shorter.json)
- The [controls](controls/check.py) distinguish the two original partners on all 496 first choices in 21 classes. They also realize a meeting after using the two refused groups in either role, including a refusal where neither group is a separate factor by itself. The original seven-birth suggestion for a matching fifth works on both physical choices. [Results](controls/results.json) · [Proof of the 340 and 156 split](identity/proof.md)
- The [referee calculation](review/check.py) independently checks the six-birth construction on 42,336 terminal weight lists and the three-birth return on 5,145 lists with seven possible starting parity tables. The proofs allow arbitrary older settings.

## Reproduction

From the source checkout with the project environment, run each command first with `--pilot` and omit the comparison on that pass. Then run as shown. The calculations use one process each.

```bash
set -o pipefail
r=research/UNANNOUNCED-BIRTH-20261212-001
run_check() {
  timeout 180s prlimit --as=805306368 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$@"
}
for part in census replay controls; do
  run_check "$r/$part/check.py" | cmp - "$r/$part/results.json"
done
run_check "$r/controls/shorter.py" | cmp - "$r/controls/shorter.json"
run_check "$r/review/check.py"
prlimit --as=268435456 -- python3 -B research/EIGHT-MAKERS-20261211-001/seed/primitive.py |
  cmp - research/EIGHT-MAKERS-20261211-001/seed/primitive.json
```

| Calculation | Pilot seconds | Full seconds | Peak KiB in full run |
| --- | ---: | ---: | ---: |
| Census | 3.10 | 24.13 | 98,712 |
| Main replay | 1.64 | 16.42 | 65,188 |
| Controls | 0.71 | 2.08 | 90,456 |
| Shorter replay | 0.42 | 16.01 | 63,996 |
| Independent parity calculation | 0.01 | 0.07 | 19,744 |

The first two replays of the saved census and main results used a 512 MiB cap. The others used 768 MiB. Timings do not count toward the mathematical bound.
