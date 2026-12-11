# The earlier arrival in three copies of the same record

The [registered test](../instrument.md) compares the
ordinary [physical writer](../../PRODUCT-HELPER-20261211-001/referee/replay.py)
in both starts. Each copy keeps the knots through H(34,0)
in the full check, including later knots beyond the
smaller readings. The [earlier hidden-product lists](../../PRODUCT-HELPER-20261211-001/hidden/proof.md)
supply the same observed names in each copy.

In the five-knot start the original meeting on 125 and 87
writes `(125,87,128)`. Copy B substitutes 85 in that
knot. Copy C also substitutes 85 for 87 in the first
knot of the product's first advance, `(129,87,156)`.
The six-knot start uses the corresponding names. The
unchanged law offers `125,87` at the meeting and
`129,87` at that advance in the five-knot start. The
reader refuses both substitutions on the corresponding
original prefixes. It verifies every noninitial write
of the original record, 1,084 and 1,085 respectively.

## Exact allowed words

The solver checks every observed word at fixed a with
the other starting name opposite. Complementing all
letters gives the result at the opposite sign. The
checker repeats the complete literal enumeration at
both signs through count 8. Equal starting letters can
only add starting constraints. Changing the other
starting letter to its opposite agrees with every
starting knot and leaves the rest untouched.

| Count | Names read | Allowed each fixed sign | Allowed with a hidden | K1–K3 |
| --- | --- | --- | --- | --- |
| 4 | 9 | 444 | 510 | All pass |
| 8 | 11 | 1,788 | 2,046 | All pass |
| 16 | 13 | 7,164 | 8,190 | All pass |
| 32 | 15 | 28,668 | 32,766 | All pass |

All three copies and both starts have the very same
words, including the fixed-sign words. The only missing
words with a hidden have a prefix of ones and the final
three letters `001`, or their complement. Every proper
projection is full. The canonical `knotlab check`
verifies the exact projected relation at every width.

## Physical omissions

The solver tests both excluded words under both signs
after each physical omission. All old allowed words
extend because the remaining knots are a subset of the
same copy's knots. There are 744 single-knot comparisons.
Each of the 216 cuts to a selected product's creation
and each of the 216 cuts to its H use releases both
words. Each of the 216 Q-use cuts keeps both forbidden.

| Either knot making the arrival or its predecessor | Copy A | Copy B | Copy C |
| --- | --- | --- | --- |
| Arrival, 87 or its counterpart | Releases all readings | Count 4 stays bound. Counts 8, 16 and 32 release | All stay bound |
| Predecessor, 85 or its counterpart | Releases all readings | Releases all readings | Releases all readings |

In A, 87 contributes to making the product and to its
first advance. B retains the latter use. Its count-4
reading can survive loss of 87, while the next guide
still needs the first advance. C replaces both uses.
The physical roster confirms that the substituted
arrival has no remaining later use in C. The comparisons
concern these fixed records and these observed lists.

The [recorded replay](results.json) gives the actual
names, altered knots, the original offers and every
single omission. The capped pilot took 0.270 seconds.
The full run took 21.058 seconds and peaked at 79,404
KiB resident memory under a 768 MiB address-space cap.
Run the [checker](check.py) from the repository root.

```sh
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/RIVAL-RETURNS-20261211-001/replay/check.py --pilot
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/RIVAL-RETURNS-20261211-001/replay/check.py
```
