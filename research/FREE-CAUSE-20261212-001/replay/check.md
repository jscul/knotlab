# The eight-birth witness with one unrestricted interruption

Replay the two actual preparations from the eight-name seed. XY has the earlier crosses and XX the earlier doubles. The local writes at slots 1–4 are `(39,40)`, `(41,42)`, `(45,46)`, `(43,47)`. The fixed suffix at slots 5–8 is `(51,52)`, `(53,54)`, `(69,70)`, `(55,71)`. The two watched readings are all 36 pairs between `51–56` and `57–62`, and between `75–80` and `81–86`. Omission leaves the corresponding six output labels unused. An inserted birth has its own slots `101–106`. [Frozen comparison](../instrument.md) · [Predecessor witness](../../LOSS-DEPENDENCE-20261212-001/replay/check.md)

## The named omissions

Every entry counts the offered pairs in XY and XX, in that order. The omitted-slot columns give the state at the same position of the retained list of writes.

| History | Before 4 | At slot 4 | Before 8 | At slot 8 |
| --- | --- | --- | --- | --- |
| All eight written | 36, 36 | 0, 36 | 36, 36 | 0, 36 |
| Omit 4 | 36, 36 | 36, 36 | 36, 36 | 36, 36 |
| Omit 8 | 36, 36 | 0, 36 | 36, 36 | 36, 36 |
| Omit 4 and 8 | 36, 36 | 36, 36 | 36, 36 | 36, 36 |
| Exchange 42 and 47 in two earlier input pairs | 36, 36 | 36, 36 | 36, 36 | 36, 36 |

Omitting 4 preserves every later input of the original suffix and restores the late meeting in XY. Omitting 8 checks the immediate loss. Exchanging two earlier inputs also prevents both losses, but changes which names made B. Both fixed-parent double orders keep B's own producing pair `(41,42)` and give 36 across the watched groups. They use a further birth and are distinct from the literal omissions. [Named comparisons](results.json) · [Fixed-parent alternatives](../../FIXED-PARENTS-20261212-001/replay/check.md)

After birth 4, replacing `51` in the refused XY proposal `(51,57)` by new name `63` gives a legal pair. Replacing `57` by `63` leaves the refusal. After birth 8, replacing `75` in `(75,81)` by new name `87` gives a legal pair, and replacing `81` by `87` leaves the refusal. All four altered pairs are legal in XX. [Fresh-pair trials](results.json)

## Every pair on the full history after birth 4

Each preparation has 48 available names at this cut. The literal checker attempts all 1,128 two-name pairs in each, with every outside name retained. The resulting menus are 460 in XY and 1,128 in XX. The XY parts have sizes 26, 16 and 6, and the XX menu is complete. All 460 XY offers are common. [Exact insertion census](results.json)

Of those 460 insertions, 75 spend a name of the output of 4, `63–68`. They cannot be written on the same names under omission. The legal insertion `(63,64)` exercises this case. A further 15 consume an input of the actual suffix. The first unavailable input is at slot 5 in nine of these continuations, at slot 6 in five, and at slot 8 in one. Every other insertion admits all four suffix rows on the actual and omitted tapes, in both preparations. Before the eighth write, every such tape offers all 36 late meetings. [Per-pair continuation and unavailable-input records](results.json)

| Late reading with 4 | Late reading with 4 omitted | All matched | B and C both still whole after the insertion |
| --- | --- | ---: | ---: |
| 0, 36 | 36, 36 | 241 | 208 |
| 0, 0 | 36, 36 | 120 | 120 |
| 0, 36 | 0, 36 | 9 | 3 |

The nine last-row insertions pair `44` with `48–50` or with one of `57–62`. The first three keep both older sixes intact. Thus after `(44,48)` the early omission still ends with the late loss, even though it keeps the entire original suffix on its actual names. The insertion `(49,50)` instead preserves restoration under omission. The 120 middle-row interruptions pair a name of the original preparation's `21–26` with one of its other 20 exterior names. These interruptions erase the late XX offer on the actual tape. [Controls and cases](results.json)

## Scope of the paired draws

The earlier restricted comparison uses the 22 available names of Q and its descendants, with 135 pairs at this XY cut. On the full actual XY history an eligible-name draw followed by a uniform partner stays entirely in those descendants with probability `11/24`. A uniform legal-pair draw stays there with probability `27/92`. The interruption census uses the full menus. Its matching and its suffix are fixed comparisons of the chosen interruption, its omissions and the available named inputs. [Exact cut weights](results.json) · [Earlier restricted comparison](../../UNTOUCHED-GROUPS-20261212-001/early/check.md)

## Reproduction

Run from the repository root with the prior checker's dependencies in `.venv`.

```sh
set -eo pipefail
part=research/FREE-CAUSE-20261212-001/replay
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 360s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```

The five-interruption pilot took 1.14 seconds at 66,452 KiB peak RSS. The full run took 132.44 seconds at 66,540 KiB under the same 512 MiB cap. For each named write the checker conjoins the physical rule and forgets the spent names, tests K1–K3, and compares with the independent two-orientation projection. The main named controls also replay the unordered physical knots and test each of the 36 across-group pairs literally. In the census an untouched six is interchangeable within itself, so one literal pair certifies the 36. [Executable checker](check.py)
