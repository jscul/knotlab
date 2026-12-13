# The first delayed use of a paid result

The raw choices `110` and `011` give paid reports `100` and `010`. Each history reaches a completed cut at 163 births beyond the seed, with 660 available names and no fourth choice paid. After the same fourth choice `0`, each pays the immediate result `0`. The extra calculation using the saved first report permits and pays opposite final results. [Specified connections](../delay/proof.md) · [Exact results](control.json)

| First three choices | First three reports | Paid intermediate | Sole final proposal paid | Other final proposal refused |
| --- | --- | --- | --- | --- |
| `110` | `100` | `0` | `1` on `(3252,3276)` | `0` on `(3246,3282)` |
| `011` | `010` | `0` | `0` on `(3246,3282)` | `1` on `(3252,3276)` |

At cut three the second cross for the first report, made from (I_2,Z_2), still has all six names `2112–2117`. Testing slots 3 and 4 of the old active sending six against the first two names of that cross succeeds both separately and jointly. The corresponding proposals from the other sending six fail individually. Its 30 mixed even words are exactly the missing words on its six names, and the full missing relation factors on these six and the rest. These tests leave the cut intact. [Cut-three trials](control.json)

The delayed calculation uses slots 1 and 2 of the intermediate sender and slots 3 and 4 of the saved sender. The intermediate (I_3,I_4) are `3026,3027` in both histories. The two actual old deliveries on `110` pay `(1820,3079)` and `(1821,3097)` and refuse `(1814,3085)` and `(1815,3091)`. The `011` history pays the latter two pairs and refuses the former two. Every refused pair has both inputs available when tested. The completed history has 259 births beyond the seed and 1,044 available names. Replacing the saved first report with the saved current report (r_3), using the same intermediate and connections to the receiving slots, gives final result `0` on both histories. [Payments and substitution control](control.json)

The checker uses literal conjunction and forgetting on the full named relations. It checks K1–K3 on each trial and independently compares the resulting missing relation with the calculation from the two possible spent-pair orientations for each output parity. The comparison covers the two displayed clean histories and their current-report substitutions. The chosen names follow the supplied producer and slot correspondence. The general results for permitted orders and predictive memory are in the proofs. [Checker](check.py) · [Order proof](../delay/proof.md) · [Memory proof](../delay/memory.md)

## Reproduction

Run from the repository root with the predecessor checker's dependencies in `.venv`.

```sh
set -eo pipefail
part=research/COMBINE-CHOICES-20261212-001/delayed_replay
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 240s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/control.json"
```

The pilot took 2.92 seconds at 54,704 KiB peak RSS. The full replay took 40.52 seconds at 78,552 KiB peak RSS. Both ran under the one GiB address-space cap.
