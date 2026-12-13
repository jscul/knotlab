# Reading the recorded choices after every physical birth

We start with the seven-birth opening to two independent even sixes and one 24-name part. In each round we expand the parts in descending order of their old sizes, then use a six in the largest part for the 21-birth replacement. On each reference branch the common write producing $W$ precedes the write producing $V$, and the independent $K$ pair is spent last. The checker tests the legality of every written pair. At each of the seven encountered forks both named alternatives are offered. After either is taken the rival is refused with both its inputs still live. [Frozen reference](question.md) · [Decision-phase proof](fork.md) · [Named cuts](control.json)

The component calculation uses exact incidence-tree support for two-letter flips. It uses one representative per supplying knot and reads the complete meeting parts. On 1,077 control holder pairs, its offer verdicts agree with the full integer exchange calculation. The decoder receives only the multiset of part sizes and derives the cut within its round from their sum. It recovers the previous checkpoint by removing the changes from the current expansion or replacement. At regular checkpoints the passive multiplicities and the repeated residues of the largest size give the same word. [Incidence transfer](../../TWO-COUNTS-20261212-001/tree/check.md#complete-history-cover) · [Present-state proof](proof.md)

The recorded word is read correctly at all 1,797 cuts including the seed, sharing identical prefixes. At local birth six the two size multisets agree and both yield the previous word. Precisely the $Y$ history has a five-name zero-exchange class, on $M_{2:6}$, so this additional observation reads the new bit immediately. From local birth seven the sizes alone again give the whole word. The largest live cut has 2,064 names. [Per-birth readings](control.json)

| Completed decisions | Physically checked with either choice allowed | Words complying with the continuous preference |
| --- | --- | --- |
| 1 | `X`, `Y` | `X`, `Y` |
| 2 | `XX`, `XY`, `YX`, `YY` | `XY`, `YX` |
| 3 | all eight words | `XYX`, `YXY` |

## Legal reorders that fail the intermediate test

At birth seven of the first decision phase, we move a later disjoint birth immediately after the choice. We check the changed relation by direct conjoining and forgetting, then perform the rest of the writes. Both variants give the identical full named relation at the registered endpoint. Their seventh-birth signatures differ from the required ones. [Physical reorder controls](control.json)

| Earlier choice | Moved birth | Required sizes at seven | Changed sizes at seven | Size reader at changed cut |
| --- | --- | --- | --- | --- |
| $X$ | Double on $N$ | `92,18,18,6,2` | `98,18,18,2` | `Y` |
| $Y$ | Spend the $K$ pair | `98,18,18,2` | `94,18,18,6` | rejects |

Immediately before the last write of either reference branch, the surviving two-name part is exactly the required pair. At the first round's 188-name cut the chance of drawing it is $1/94$ under uniform first name followed by uniform legal partner. Under the uniform legal-pair weighting it is $1/10618$ after $X$ and $1/11482$ after $Y$. The checker counts the legal pairs from the complete part sizes at each tested last step. [Last-step counts](control.json)

## Recurrence-only comparisons

Changing only free decision 7 changes positions 7, 20 and 21 through length 21. Swapping the free bits at 7 and 10 gives equal counts through position 19 and the same last nine choices there. Those two histories prescribe opposite decisions at 20 and opposite decisions at 21. These calculations apply the same complement-and-copy recurrence on both words. The physical checks above cover the shorter prescribed schedules. [Recurrence rule](proof.md#one-preference-with-free-decisions-and-forced-feedback) · [Two pairs of words](control.json)

## Reproduction

Run from the repository root with the predecessor checker's dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/WHICH-CHOICE-20261212-001/every
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --depth 1 >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --depth 3 | cmp - "$part/control.json"
```

The one-round pilot took 0.25 s at 44,888 KiB peak RSS. The check through two rounds took 2.65 s. The check through three rounds took 39.95 s at 55,920 KiB peak RSS under the 512 MiB address-space cap. The proof addresses indefinite execution and preservation under all ties admitted by the preference.
