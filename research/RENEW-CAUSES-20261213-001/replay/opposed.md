# Two causes can matter at the same next payment cut

From the eight-name seed, the longer preparation reaches a complete
72-name part. Paying `e` leaves a complete 74-name part with both old
receipts intact. The two proposed payments are distinct and both can
be made, in either order. Each needs a different earlier loss for its
watched refusal. [Preparation and prediction](../compete/opposed.md)

The first loss `G=(45,93)` removes `(37,94)`. The later loss
`e=(78,107)` removes `(46,79)`, and that same meeting remains offered
through `e` when only `G` is withheld. Both are actual losses. The
checker verifies the full independent active relations of sizes 72 and
74 by conjunction and forgetting on the original names.

| Payment | Watched meeting | Actual before → after | Omit only `G` | Omit only `e` |
| --- | --- | --- | --- | --- |
| `g=(90,117)` | `(46,91)` | offered → refused | offered → offered | offered → refused |
| `f=(108,129)` | `(46,109)` | offered → refused | offered → refused | offered → offered |

These same answers hold with either payment first. The first payment
loses exactly 140 survivor meetings. Its corresponding omission
restores 128, and the other omission restores zero. The second payment
loses 144 survivor meetings. Its corresponding omission restores 132,
and the other restores zero. The full projected tables coincide after
both orders on identical surviving names and fixed receipt names,
including on each omission tape. The complete active part now has 78
names. The fresh meetings `(46,147)` and `(46,153)` pass after their
respective payments. Withholding the producer of `117` or `129` instead
blocks the corresponding payment on that absent input. [Exact tables and verdicts](opposed.json)

The checker tests all 18 named first payments in each proposed family
separately. Each family gives the same restoration counts as its
representative. Conditional on service of the 74-name part, each
family has chance `18/2701` under both weightings. On the whole cut
there are 100 eligible names and 2,934 offers. Each family has global
chance `9/1825` under uniform first name then partner and `1/163`
under uniform unordered pair. Given a payment from these two families,
keeping only one of the earlier causes catches exactly half under
either weighting. This comparison covers the two proposed families.

After paying both, the six further named crosses in the prediction
also pass. The third use of the `Z3` remainder removes `(46,121)` and
the third use of the `U` remainder removes `(46,133)`. Withholding only
`g` restores the former and withholding only `f` restores the latter,
with all other payments retained. Only the named comparisons are
settled by this fixture. Survival under the full law remains open.

## Reproduce

Each retained birth passes K1–K3. The checker uses exact forward
conjunction and forgetting, a backward check of the resulting relation,
and direct trials of the displayed watches. The pilot timed one of the
two payments at 0.92 seconds and 57,576 KiB peak resident memory. The
complete check took 6.68 seconds at 56,668 KiB under a 512 MiB cap. The
JSON contains only deterministic evidence. [Checker](opposed.py)

```sh
set -o pipefail
part=research/RENEW-CAUSES-20261213-001/replay
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/opposed.py" --pilot >/dev/null
timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/opposed.py" | cmp - "$part/opposed.json"
```
