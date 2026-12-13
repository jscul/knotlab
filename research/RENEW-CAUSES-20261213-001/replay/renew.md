# Rebuilding the forty-name preparation after the second loss

The same 15-birth seed history supports an additional 13 paid births
with realized links `e → G' → e'`. Immediately before `e'` the new
active part has the same complete 40-name relation as the part before
`e`, up to the names. Immediately after `e'` it has the same complete
42-name relation as after `e`. The four receipts of `G`, `e`, `G'` and
`e'` are still wholly available. [Exact named replay](renew.json)

## Rebuild and omit

The first two new payments are `(82,87)` and `(83,88)`, shortening
`Z1=81–86` against `Z2=87–92`. Then `(84,85)` releases `Q=111–116`.
Its missing words form an independent mixed even six of size 30.
Withholding only `e` restores `81`. The missing words projected onto
`Q` then include all 62 mixed words. The trial `(86,111)` is refused
on the actual tape and offered with `e` withheld. The checker compares
complete named missing-state diagrams for these assertions.

Make two doubles on `Q`, then four more doubles on the latest six of
the first branch. Pay `G'=(123,147)`, then the two adjacent crosses
`(119,131)` and `(137,143)`. The resulting complete active part has
780 meetings. Pay `e'=(144,159)` to leave 861 internal meetings.

| Paid loss | Named witness | Actual result before → after | Single omission that restores the meeting | Restored survivor meetings at that loss |
| --- | --- | --- | --- | ---: |
| `G'` at birth 25 | `(115,148)` | offered → refused | `e` | 52 of 52 |
| `e'` at birth 28 | `(124,146)` | offered → refused | `G'` | 60 of 72 |

Every retained birth uses its original names and passes K1–K3. Every
earlier individual omission was also attempted through each of the two
marked losses. The omissions of `G` leave both losses intact. The
omission of `e` leaves the later `e'` loss intact, so the direct shortcut
fails even though `e` is necessary for `G'` on this comparison. Both
shortenings are required for the first loss on the actual tape.
Omitting either one keeps all 52 lost meetings of `G'` offered, and
each of those preparations itself loses zero survivor meetings.
Omitting only the second new adjacent cross preserves the `e'`
watch and 59 other lost meetings. That cross also loses zero survivor
meetings. Omitting the first new adjacent cross blocks `e'` on absent
`159`. Omitting the release of `Q` blocks the first new double on absent
`111,112`. The fresh trials `(153,171)` and `(124,171)` remain offered
after `e'`, while `(146,171)` is refused.

## Weighting and reproduction

The evidence prices all 28 specified payments at their physical menus,
with outside offers included. Conditional on the first 15 paid births,
these 13 particular further payments have probability about
`4.99 × 10⁻⁴⁰` under uniform first name then partner and
`3.04 × 10⁻⁴²` under uniform unordered pair. The exact fractions and the
menu before each payment are in the data. These are probabilities of
the named continuation. The finite replay leaves open the chance of
renewal under the full law, including waits and other legal work.

The pilot through the release of `Q` took 0.37 seconds at 46,136 KiB
peak resident memory. The complete check took 1.69 seconds at
53,912 KiB under the same 512 MiB cap. [Checker](renew.py)

```sh
set -o pipefail
part=research/RENEW-CAUSES-20261213-001/replay
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/renew.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/renew.py" | cmp - "$part/renew.json"
```
