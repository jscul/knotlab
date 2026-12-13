# Overlapping complete replacements checked on physical menus

The largest bounds in the displayed cases are $6029/23205<13/50$ for a second internal double from an intact six, $517/1365<19/50$ for the first double of the child while retaining the parent's completion requirement, and $197/1365<29/200$ for the child's second double under that requirement. For the vector $(1,19/40)$ the matrix in the proof gives $(199/200,941/2000)$. The two margins against multiplication by $199/200$ are zero and $17/8000$. [Proof](../free/overlap.md) · [Exact arithmetic](control.json)

The calculation checks all the exterior-count cases, including the monotonicity numerator $16z^2+240z+328$. A coarser estimate for the case of two outside names gives $66/455$, which exceeds $29/200$ by $1/18200$. The proof's use of the immediate next local draw after the component grows supplies the tighter bound in that case. [Arithmetic checker](check.py)

## Reachable checks

Replay from the seed to the independent mixed-even six at names `39–44`, and also use the fresh six `9–14` after the seed's first double, when six other names share its part. Read every available pair from the full physical missing relation. The two input weightings give uniform probabilities within the marked part conditional on its acting, and uniform probabilities over its touching pairs conditional on a touch. The following counts distinguish the next local draw from the first draw that touches one of the marked names. [Physical menus](control.json)

| Starting six | Part after the first double | Safe next local pairs there | Safe after original four acts first | Safe after child acts first |
| --- | ---: | ---: | ---: | ---: |
| Independent mixed-even six | 10 | 21 of 45 | 31 of 91 | 27 of 91 |
| Six with six other names in its part | 16 | 36 of 120 | 82 of 190 | 78 of 190 |

Here safe means the pair does not take exactly one name from a group whose completion is still required. In the independent case, the marked part reaches fourteen names when the child doubles. Try all 45 local draws there that avoid the original four. All leave the four in an eighteen-name part, where exactly 56 of 153 pairs would spoil it at the next local draw. The 45 comprise 6 internal doubles on the child's four, 15 on the newest six, and 24 crosses between them. When the original four doubles instead, actually paying a surviving parent name with a letter of the untouched first child verifies that they still share a part. [Counts and trial](control.json)

In the attached case, two successive births use only outside names in the marked part. The part grows from 16 to 20 and then 24. The number of pairs touching the original ten grows from 105 to 145 and then 185, with 21 internal to one of the two marked groups in each case. At all three stages the entire mixed sector is present for either combined parity of the marked groups. A draw in another part of the independent example preserves its marked ten's counts. These finite checks cover the stated reachable parts and all 45 local draws. The uniform estimates at arbitrary cuts and the infinite conclusion use the proof. [Waiting controls](control.json)

## Reproduction

```sh
set -eo pipefail
part=research/MOVE-CHOICES-20261212-001/overlap_check
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/control.json"
```

The pilot took 0.17 seconds at 43,860 KiB peak RSS. The full run took 0.31 seconds at 44,124 KiB peak RSS. The cap was 512 MiB in both.
