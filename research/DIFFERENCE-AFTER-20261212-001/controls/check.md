# Which older settings give the later meetings?

Fix the 26 older available names just outside the supplied six. A setting counts here when at least one missing word has those values. All counts below are of distinct settings, with no probability attached. [Source calculation](../transmission/proof.md) · [Check](check.py) · [Results](results.json)

| Test on the original outside names | After two crosses | After two doubles |
| --- | ---: | ---: |
| Any missing word at the start | 21,449,520 | 36,961,920 |
| A missing word with odd count on the last six | 0 | 12,052,800 |
| A proposed meeting at the first report | 0 | 12,052,800 |
| A proposed meeting at the second report, continuing on V | 0 | 12,052,800 |
| The same test, continuing on W instead | 21,449,520 | 36,961,920 |

These checks compare the **sets** of settings, beyond counting them. The 21,449,520 settings in the first history are included in the second. At every shared setting the entire internal tables agree. Another 3,459,600 settings support even entrance parity only in the second preparation. They do not support the reported meetings either. Precisely the extra odd settings do.

The program projects both actual seven-knot preparations and checks them again by conjoining their physical knots in reverse order. It tests the two conditional six-name readings with the canonical knot checker. For every report, it intersects two missing-word conditions that differ at one specified name of each reported group. **Before** forgetting the other internal names it requires identical values on every one of them. It then forgets those names and compares the resulting function on the outside names with the original odd-entrance condition. Exchanges within each of the wholly available groups give the same conclusion on the other 35 pairs. The [independent physical replay](../replay/check.md) tests all pairs directly on the main rule.

There are 17 main paths here, counting an untouched path, all 15 cases of an extra birth and both choices after two early doubles. The same physical path is counted again for an interruption imitating each ordinary choice. The 18 alternatives include all three choices of a pair after three doubles. On these paths there is one additional report, four births after the required two. All reports give exactly the indicated set. Across all 35 paths, changing the continuing group after the first report from V to W makes the next meeting possible at **every** supporting setting in each preparation. The rule loses the contrast while preserving legality. [Why the choice matters](../limits/proof.md)

## Independent checks on arbitrary short histories

The [survival check](preservation.py) starts separately with the two actual six-name conditions at fixed even and odd entrance parity. It conjoins each new physical eight-name relation before forgetting the inputs. It tries every pair of supplying groups, keeping one literal example per choice since once-used names on one supplier can exchange. It retains the order of suppliers and does not identify histories by permuting entire groups.

The numbers with the even entrance still possible after zero through five writes are 1, 1, 3, 18, 155 and 1,890. All also keep the odd entrance possible. The two conditional missing sets are disjoint. This finite check is separate from the [unbounded proof](../limits/proof.md). [Counts](preservation.json)

The [construction check](probe.py) uses all 178 histories through four writes, including the empty history. It groups the new knots through their actual shared names after omitting the initial group and runs the proof's recursive choices. At the first proposed pair that would fail at the even entrance, it verifies that both groups are fresh, consecutive and born within the extension. It withholds that pair, uses the second six to make four more births, and checks the second proposed pair again in the two physical projections. All 178 pass. The longest chosen path needed 32 common births before its first differing trial. These are lengths of one construction, not minimum waits. Its length depends on the amount of earlier growth. This control tests the proof's continuation from arbitrary histories, outside the fifteen-birth test of the primary rule. [Path counts and longest example](probe.json)

## Reproduction

From the repository root, run each program first with `--pilot` and omit the comparison on that pass. The full commands are below.

```bash
set -o pipefail
r=research/DIFFERENCE-AFTER-20261212-001/controls
for program in check preservation probe; do
  target=$program
  if [ "$program" = check ]; then target=results; fi
  timeout 180s prlimit --as=805306368 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 \
    .venv/bin/python -B "$r/$program.py" | cmp - "$r/$target.json"
done
```

| Check | Pilot seconds | Full seconds | Peak KiB in full run |
| --- | ---: | ---: | ---: |
| Original settings and changing the continued group | 8.46 | 51.41 | 147,508 |
| Conditional support through five births | 0.03 | 2.34 | 15,164 |
| Recursive construction through four earlier births | 0.18 | 6.92 | 28,844 |
