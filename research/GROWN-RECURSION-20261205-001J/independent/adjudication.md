# Independent adjudication of the two opportunity menus

All eight lower groups enrolled on their first assigned seed. The independent
lower replay checked 255 single-knot deletions and found every selected roster
typed-inequivalent to the 219 earlier rosters and all earlier selections in the
cohort. Across the eight upper histories, the independent proposer reproduced
2,068 raw offers, 690 accepted births, their exact payers and stage digests, all
refusals and repeats, and the random state at each of ten phase transitions. The first eligible
all-original reading formed in every group. [Enrollment](lower_replay.json.gz)
· [Combined receipt](adjudication.json.gz)

| Reached phase | Menus | Nonempty menus | Raw offers at nonempty menus | All raw offers | Actual qualifying offers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Formation after M | 470 | 177 | 542 | 1,499 | 2 |
| Reuse after R | 94 | 9 | 32 | 332 | 0 |

The fifth enrolled history first selected R at birth 68 on payer `(1,39)`
and third `44`, writing `(1,39,44)`. The sixth first selected R at birth
49 on payer `(7,38)` and third `22`, writing `(7,22,38)`. Their first
local anchors were `(0,10)` and `(0,4)`. For each sign, all 3 and all 17
original assignments, respectively, keep their opposite-holder sibling.
The literal and matched neutral R omissions independently restore exactly
those 3 and 17 original assignments per sign. Both the designated lower
omission and introducing-birth omission restore the corresponding signed
original reading in each case. Both sources use the baseline lower route.
The fifth history used the registered omit-M payer alias at birth 12.
[Fifth history](group-4.json.gz) · [Sixth history](group-5-source.json.gz)

The first paid downstream opportunity occurred before birth 70 in the fifth
history. Four qualified spellings had combined raw mass `18/48265`.
The first permitted spelling would write `(0,15,48)` on payer `(0,15)`, with third `48`. It would remove
`0011` and `1100` from `(39,48,9,19)`, using holder 48 from birth 69.
For each sign, the omission of R has three complete original assignments
with an intact mate that keeps 48 fixed and reverses 39. The lower and
introducing-birth omissions return through `1011` for `0011` and
`0100` for `1100`, with no other old sign or allowed old word witnessing
the return. The actual accepted offer there was `(15,19,49)` on
`(15,19)`. Nine menus before births 70 through 78 remained nonempty, and all
32 raw offers at those stages missed their qualified spellings.
[Independent menus before reuse](group-4.json.gz)

In the fifth history, the actual payer `(9,22)` at 78 was unavailable in
the designated lower omission. In the sixth, the actual payer `(22,38)`
at 56 was unavailable in both the literal and matched neutral R omissions.
Their remaining 37 and 40 menus stay empty because the required comparison
history had already failed to pay. The fifth history had two subsequent
16-to-14 losses at 79 and 104, each failing the complete signed conditions.
Before the payment failures, the fifth history had one empty menu and the
sixth had seven. Six other histories exhausted
the source window after reaching at least one nonempty formation menu. Five
first lost a required paid history. The other first lost both original signs
under the introducing-birth omission. [Path classifications](adjudication.json.gz)

The sum of raw opportunity masses on the reached draws was about 0.71484
for formation and 0.21365 for downstream reuse. These are path-specific
exposures under the registered held-pair proposer with nine-in-ten old-name
thirds. The numbers describe the sampled paths, including the irreversible
comparison losses that followed actual offers.

## Reproduction

The separate archived calibration agreed on all 16 paid spellings before
17 and their mass of `3/700`, the actual source at 58, and the two later
receiving controls at 107 and 114. It checked the empty receiving menu on
the stage where its source first enrolled. The two calibration parts took
53.3 and 34.6 seconds. The lower replay took 5.1 seconds. The longest
independent source-menu replay took 190.6 seconds. Each process had a 3 GiB
address-space cap. [Closed calibration](menu_calibration.json.gz)

`inputs400.py --lower-seal` replays the lower enrollment.
`replay400.py --lower-seal <seal> --upper-seal <seal> --group <index>` replays
one released upper history. The independent source-only receipt for group 4
uses `--source-only` at its earlier source release
`194de61c8294e063ef74b8040173c54dd98d680b`. Its complete replay uses
`--resume-source` at the full release. Group 5's additional original-state
receipt uses `--source-only --complete-controls` at the full release.
`collect400.py` checks the referenced bytes against the complete seal and
combines the receipts. The lower seal is
`da460c2d9ee8286ef9a3f38826939674cb9eb4f8` and the full upper seal is
`a60f12fef512fb645a2182d53ef657e3d030c4ff`. Group 0 was checked against
its earlier complete release `d5a59f875bba7331de80d6fc4d644a8a7aa6d322`
and its recorded inputs match the full release byte for byte.
