# Untouched sixes in exact common draws

The detector keeps both complete physical preparations. It uses the [published exact menu updates](../../RANDOM-DIFFERENCES-20261212-001/draw/menus.py), restricted to Q and its descendants for the draw. It records each fresh six by its birth number and drops it from the intact list as soon as one of its names is spent. Q is the supply at birth zero.

The two inputs come from one pre-cross menu. Every other pre-cross menu is an unchanged factor of the missing set. Among intact sixes in the acting menu, exclude the input suppliers and group the remaining sixes by their post-double menu. Two sixes within such a group give a loss exactly when their post-cross menus differ. This checks all 36 names at once because the menus are complete and the cross-history menus refine the double-history menus. Old menus never rejoin, so a given pair of intact sixes can register only once. The repetition check compares different loss births and requires four distinct groups. [Exact product and menu proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

## Literal controls

Start with `(39,40)`, `(41,42)`, `(45,46)`. B denotes birth 2's `51–56` and D denotes birth 3's `57–62`. The test independently adds the physical row, forgets the spent names and enumerates all offered pairs in both whole exteriors. At every cut the literal pair sets agree with the complete fast menus. A scan of all surviving old sixes in the literal exteriors agrees with the detector's event lists.

| Control | Before, crosses and doubles | After, crosses and doubles | Counted loss |
| --- | --- | --- | --- |
| `(43,47)` using residual Q and birth 1 | `36,36` | `0,36` | Groups `(2,3)` at birth 4 |
| `(43,44)` at the same prefix | `36,36` | `36,36` | None |
| `(47,51)` and the original named meeting `43,57` | `1,1` | `0,1` | None. Q no longer has six available names. |
| `(63,64)` after the directed loss, measuring B and D again | `0,36` | `0,36` | None at birth 5 |
| Repeat on B, measuring groups `(6,7)` | `36,36` | `0,36` | Groups `(6,7)` at birth 8 |

The repeated case adds `(51,52)`, `(53,54)`, `(69,70)`, `(55,71)` after the directed loss. Its two lost pairs have four distinct groups. In a separate case, make five additional doubles after the first two doubles on Q, using the last pair of Q, two pairs of birth 1 and two pairs of birth 3 in that order. The cross `(49,51)` at birth 8 then separates groups `4,5` from `6,7`. That case has four affected pairs and one loss-causing birth, even though two of those pairs use four distinct groups.

The tests cover 77,020 individual literal pair checks across the two preparations and all cuts, including repeated cuts shared by multiple controls. They also try a physical write on the designated comparison pair immediately before and after each tested birth. The positive loss changes its cross-history verdict from passing K1–K3 to failing K1. [Raw controls](controls.json)

Run from the repository root. The pilot took 0.71 seconds at 66,688 KiB peak RSS. All controls took 6.06 seconds at 92,480 KiB under the same 512 MiB address-space cap.

```sh
set -o pipefail
draw=research/UNTOUCHED-GROUPS-20261212-001/draw
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$draw/check.py" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$draw/check.py" | cmp - "$draw/controls.json"
```

## Timing and optional bounded comparison

Two separate 256-birth rehearsals used seeds `4399901` for uniform first names and `4399902` for uniform pairs. Both took 0.13 seconds, with peak RSS of 15,044 and 15,096 KiB respectively. The command prints completion only and these two histories enter no comparison. Their combined rate estimates about 17 seconds of single-process execution for 128 histories before runner overhead, with variation across paths untested.

```sh
draw=research/UNTOUCHED-GROUPS-20261212-001/draw
for weighting in uniform_names uniform_pairs; do
  /usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
    python3 -B "$draw/losses.py" --rehearsal "$weighting"
done
```

If the study separately freezes and needs the bounded comparison, the job has 64 cases per weighting, starting at `4320000` for names and `4321000` for pairs. Every case stops after 256 births. Freeze the job, the detector and the imported menu source together. The coordinating thread supplies the authorized runner directory and registration. The command allows two workers, a 15-second case limit and 512 MiB per case. [Shared-runner job](job.py) · [Detector](losses.py)

```sh
python3 -B scripts/longrun.py launch "$draw/job.py" --out "$run_dir" \
  --unit untouched-groups-b432 --workers 2 --case-timeout 15 --case-mem 512M \
  --mem-max 2G --runtime-max 10min
```

Each result contains the weighting, seed, birth limit, all chronological input pairs and, under uniform first names, the actual name drawn first. Each draw's denominators are the eligible cross-history names, legal partners of the selected name, all legal cross-history pairs and all legal double-history pairs, in that order. The three count fields report the number of loss-causing births, number of affected group pairs and whether a second loss occurred. Each loss lists its causal birth and input pair, the affected maker-ID pairs and their physical group names. `disjoint_repeat` is the first chronological witness with four distinct groups or `null` if none is present.

For postprocessing, use `load_results(run_dir)` from `scripts/longrun.py` to read the latest record for each case and compare its keys to the complete case list from `job.py`. Report completed, failed and missing counts for each weighting. Among the complete cases, tabulate the loss-birth and affected-pair counts, the number of histories with any loss, the number with a second loss and the number with a four-group witness. Keep a raw replay for each witnessed condition. Those summaries apply to the finite sample at 256 births. No registered history has been run here.
