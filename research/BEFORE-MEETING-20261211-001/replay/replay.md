# Comparing input pairs before the meeting

The [frozen test](../instrument.md) uses the ordinary
physical prefixes immediately before the selected product
claim at counts 4 and 8, in both starts. The [checker](check.py)
recovers a and S from the unordered knots. It tries every
unordered pair of distinct completed names without an
existing claim, including already used names and completed
members of S. The recorded writer's roles enter only in
building these prefixes and scoring their offers.

Each trial adds two hypothetical knots with fresh names.
Every assignment to the old names extends, by choosing
the private letter for the first knot and the output letter
for the finish. Since the output z has no later use, the
old arrows are preserved and z contributes no outgoing
arrow. An arrow from an old name w to z is possible exactly
when both trial inputs follow from S and w and every
single omission breaks that consequence. The checker also
checks the reverse condition under each omission with z
given. It then applies the single discard to the entire
arrow set and tests the unique w and its returned partner.

## Exact trial results

The two starting arrangements give the same counts.
Every actual offer with two completed inputs is scored,
including advances and meetings that make other kinds.

| Count | Completed names | Pairs before excluding claims | Existing claims excluded | Trials | z alone survives | Single w and completed partner | Same H and direct-use test | Actual completed-input offers | Actual offers with an arrow to z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 60 | 1,770 | 50 | 1,720 | 108 | 72 | 40 | 9 | 1 |
| 8 | 135 | 9,045 | 123 | 8,922 | 492 | 380 | 224 | 14 | 1 |

At 4, nine surviving z trials have several extra names,
21 have no maker step from their extra name, and six
return a name without a completed maker. The corresponding
counts at 8 are 24, 72 and 16. The sole legal pair with
an arrow to z is the actual meeting in each stage.
The first stage already has a refused rival passing
the remaining tests, which stops the proposed decision.
All four fixed stages were then compared as controls.

Holding the true V name fixed leaves two trials at 4
and four at 8 with the exact same answers on every
ordered comparison. Holding the true arriving name
instead leaves 20 and 56 trials returning the same H
and passing the direct-use test. Their extra name w
changes with the choice of V. The unused-only view
has three trials in each ordinary prefix, with the
true meeting as its sole valid answer. This is an
observation about those ordinary prefixes.

In the five-knot start at 4 the true pair is `87,125`.
Using the arriving predecessor gives the refused pair
`85,125`, with the same sole z, w equal to 125 and H
equal to 77. Both pass the direct-use test. At 8 the
corresponding pairs are `163,273` and `161,273`, with
w equal to 273 and H equal to 149. The output records
the answers and both original offer menus. The negative
trial on H(1,0) and H(2,0) admits both designated
missing words. After writing the real meeting, the old
reader selects its new output and the original offer
reader confirms the resulting H pair.

## Enlarging the reading

With V held as an input of the trial, replacing the
arrival by its predecessor preserves the exact allowed
words on a, S, any single old comparison name and z.
There are 58 such readings at 4 and 132 at 8 per start.
Reading V together with one more comparison name and z
separates the proposals exactly when that additional
name is the arrival or its predecessor. For example,
in the five-knot start at 4, `0000110` on the ordered
names a, S, V, arrival, z extends in the predecessor
trial. In the actual trial the two true inputs make
the last letter impossible at that sign. Forgetting z
leaves the old words available under either proposal.

The four comparisons cover 21,284 trial pairs.
The checker verified all 1,278 positive relations
directly on the physical knots, including both signs
and the canonical knot test, and ran 6,152 explicit
reverse checks. Renaming and shuffling preserve every
trial outcome and transport the original offer menu.
The [saved result](results.json) took 3.365 seconds
and peaked at 40,944 KiB under a 384 MiB address-space
cap. The first-stage pilot took 0.181 seconds. Run from
the repository root.

```sh
prlimit --as=402653184 -- env PYTHONPATH=tools .venv/bin/python -B research/BEFORE-MEETING-20261211-001/replay/check.py --pilot
prlimit --as=402653184 -- env PYTHONPATH=tools .venv/bin/python -B research/BEFORE-MEETING-20261211-001/replay/check.py
```
