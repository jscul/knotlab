# A four-origin loss with both receipts still together

Five seed births give the separate mixed-even `Q=33–38`. Double its
first and second pairs, reserving its original last pair `P=(37,38)`
for the watch. Take four successive doubles on the newest
six from the first branch. This leaves the four lists `R1=41–44`,
`R2=53–56`, `R3=59–62`, `R4=65–68` and tip `69–74`.
[Even-entrance construction](../../REBUILD-SPLITS-20261213-001/short/wide.md#one-terminal-before-the-cross)

| Slot | Inputs | Receipt |
| --- | --- | --- |
| 12, `G` | `(69,45)` | `D=75–80` |
| 13 | `(41,53)` | `Z1=81–86` |
| 14 | `(59,65)` | `Z2=87–92` |
| 15, `e` | `(66,81)` | `E=93–98` |

At `G`, `(37,70)` is offered before the cross and refused after it.
The two preparations then shorten each four once. At `e`, both
`(68,46)` and `(67,47)` are offered before the cross and refused
afterwards. Omitting only `G` keeps both meetings offered before and
after the same retained `e`. All other ordered rows keep their
physical names and pass K1–K3. [Exact verdicts](two_live.json)

The complete active factor grows from 40 names with 780 offers to
42 names with 861 offers. The checker verifies its entire missing
relation in both states. The lists of survivors are separately
mixed at even total. The new opposite pair `(67,68)` accounts for
72 lost offers on surviving old names. The 42-name part includes
all of `D` and `E`. Each of their 36 cross-pairs was tested directly.

At `e`, replacing the first watched name by the fresh `93` gives
the offer `(93,46)`. Replacing the second gives the refused
`(68,93)`. The old and new receipts are unavailable in their
respective omissions. Omitting the birth of `Z1` makes `81`
unavailable at `e`. Omitting the birth of `Z2` instead also restores
the two watches, and that preparatory birth removed zero offers
on surviving names. The observations concern this finite named tape.

## Reproduce

The pilot through slot 14 took 0.41 seconds at 44,896 KiB peak
resident memory. The full check took 0.74 seconds at 46,248 KiB
under the 512 MiB cap. [Checker](two_live.py)

```sh
set -o pipefail
part=research/REMEMBER-CAUSES-20261213-001/replay
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/two_live.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/two_live.py" | cmp - "$part/two_live.json"
```
