# Group 5, birth 56

Birth 56 added `(3,23,42)` using the held pair `(3,23)` from the starting
knot `(3,13,23)`. The drawn pair also paid for birth 56 in all three matched
comparison histories. Each written knot admits the six words with both
letters present.

At birth 1, the knot `(13,16,23)` and starting knot `(3,13,26)` together
excluded `0110` and `1001` on `Q = (3,16,23,26)`. For `0110`, the
starting knot demands `13=1` and the new knot demands `13=0`. The same
conflict with both values reversed excludes `1001`. Every other word on
`Q` permits at least one value of 13.

The two forbidden words on `Q`, together with birth 56, give the exact
four-name table on `(3,16,42,26)`. For `0100`, distinctions 3 and 42 are
both zero. Birth 56 requires `23=1`, which makes the forbidden source word
`0110`. The complemented target word `1011` similarly requires `23=0`
and gives `1001`. These are the only losses. When 3 and 42 differ, birth
56 permits either value of 23. When they agree, birth 56 requires the
opposite value of 23. In that case the only conflicts with `Q` are the
two just listed. Enumeration on the five names agrees with a SAT read
of the complete prefixes. All 16 target words occurred before birth 56
and precisely those two went missing. Removing birth 1 alone or
`(3,13,26)` alone brings back both words with birth 56 retained. Reimposing
just the two forbidden words on `Q` removes them again in each case.

## Two complete original inputs for `0100`

Each original input is written in name order 0 through 26. The hexadecimal
values encode full joint states, with bit `i` giving the value of name `i`.

| Original input | Before birth 56 | After birth 56 |
| --- | --- | --- |
| `111010111010011010100000000` | `0100` in full state `0x125a80565d7` | `0110` in full state `0x525a80565d7`. Only 42 changes. |
| `110000010110011111000100000` | `0100` in full state `0x3bb5823e683` | No full state with this original input. |

For the removed input, `4=12=0` forces `35=1` at birth 40 through
`(4,12,35)`. The same input has `7=1`, so birth 55, `(7,35,42)`, forces
`42=0`. Birth 56 requires `42=1` because that input fixes `3=23=0`.
That conflict persists over every choice of the other grown values.

On each sign, 282 of the 326 original inputs supporting the lost word
survive with the opposite value of 42 when all grown values may vary.
The other 44 have no completion, which makes this a partial repeat.
Requiring every other value to stay fixed gives the same 282 on each
sign. To see why, use
`0100` and its surviving sibling `0110`. Birth 55 was the only earlier
knot involving 42. If `7=0`, a before-state with `42=0` must have
`35=1`. If `7=1`, an after-state with `42=1` must have `35=0`.
Either choice makes 7 and 35 differ, so the same full assignment to
all the other names admits both values of 42 at birth 55. Birth 56
then retains the state with `42=1`. Reversing every letter gives the
other sign. The two-copy SAT comparison with only 42 changed independently
recovers the same count.

[Sealed accepted history](../../../artifacts/PROSPECTIVE-LOWER-REUSE-20261205-001/PROSPECTIVE-LOWER-REUSE-20261205-001-E001_fresh_growth/later/group-5.json)
[Sealed paid comparison](../../../artifacts/PROSPECTIVE-LOWER-REUSE-20261205-001/PROSPECTIVE-LOWER-REUSE-20261205-001-E001_fresh_growth/later-readings/group-5.json.gz)
[Replay script](verify.py) · [Receipt](receipt.json)
