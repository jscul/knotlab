# Production supervision

The frozen inputs were design `b764e6898af7cb8b72944b7f851c99dcced5ac5f` and code `302855e22f2bd07fb4302f42680576de656d3e0d`. The cohort started with six CPUs per guide. Each root ran the separately sealed family command and issued its own compressed receipt by an exclusive atomic link.

The lower generator's progress lines preceded the final JSON on the child console. After issuing the family receipts, the cohort supervisor attempted to decode the whole console as JSON at `runner.py:341` and raised `json.decoder.JSONDecodeError: Expecting value: line 1 column 3 (char 2)`. This affected supervision. The root processes had already written valid receipts. The original slot 9 continued to execute its first root while the other eleven slots resumed under the receipt-reading dispatcher.

The dispatcher used the exact approved family entry point, checked the existing compressed receipts against their frozen guide, family, independent seeds and authority, logged each compressed SHA-256, and skipped their execution. It resumed each missing family at its assigned CPU slot. Only after the original slot 9 process and supervisor exited did it resume slot 9, preserving the six-per-guide limit. The twelve first-wave roots were all reused. No completed root was rerun.

```sh
.venv/bin/python -B experiments/WEIGHTED-PASSING-20261205-001A/WEIGHTED-PASSING-20261205-001A-E001_sampling/runner.py family \
  --bias GUIDE --family INDEX \
  --design-seal b764e6898af7cb8b72944b7f851c99dcced5ac5f \
  --code-seal 302855e22f2bd07fb4302f42680576de656d3e0d
```

Recovery used `operations_dispatch.py` as `/tmp/weighted-passing-20261205/dispatch.py`, first with `--skip-slot 9` and then with `--only-slot 9`, passing the same two seals. The original console, the two dispatch logs and the family consoles are in `/tmp/weighted-passing-20261205/`.

The original supervisor log has SHA-256 `0e1b197960906de209943874cccfdceea02f7904f20160b1c94425799302b741`. The recovery dispatcher has SHA-256 `d045a9a712f090428199ff148a2e4345ea486fa071f99d5a9576e8cb648c82ce`. The final aggregate binds the individual compressed receipts by SHA-256 and includes the twelve recovered receipts.

All 256 roots completed between 2026-12-05 23:53:07 and 2026-12-06 00:13:32 Pacific time. The two recovery dispatchers exited successfully, with no missing families or nonzero worker status. All 256 lower layers enrolled. The maximum family process used 452,356 KiB of resident memory. The recorded families account for 102,995 modeled upper offers and 32,416 accepted upper births.

`runner.py aggregate` with the same design and code seals issued `summary.json`. Run `statistical_analysis.py` without `--write` to reproduce `comparisons.json` from the completed receipts. It records nominal intervals, independent guide comparisons and covariance-aware adjacent ratios.
