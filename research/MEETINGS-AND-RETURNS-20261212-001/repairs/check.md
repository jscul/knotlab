# Recovery after any of three draws

The six-knot preparation has root, side and tip markers `5,21,33`.
The local entering pair is fixed to `01`. Each marker pair makes
a legal seventh knot. Its missing exterior is computed by projecting
the effective six-place root followed by the actual eight-place rows.
The physical assignment separately satisfies the eight-place root
with the fixed entering pair and all subsequent eight-place rows.
Both readings use the named distinctions of the earlier preparation.
[Preparation and switch positions](../../RETURN-AND-REVISION-20261212-001/revision/proof.md)

One SAT query uses one common physical assignment before the draw,
then independent responses for the three pairs. Each response satisfies
all seven physical rows and the entering pins. At the draw the six new
letters are free to choose, and every changed earlier name counts once,
including the just-spent pair and names shared by two old knots. On
later steps all 44 local names count if changed. The last response must
be ready, meaning that its available word lies in the missing factor.
Every reported witness is replayed against the physical weights and
separately checked against the projection by a literal SAT query.

| Changes permitted per response | Minimum worst wait after the draw |
| ---: | --- |
| 0 | Infinite |
| 1 | Infinite |
| 2 | 1 outside birth |
| 3 | 1 outside birth |
| 4 | 0 outside births |

SAT rules out an immediate solution from a common start at allowances
two and three and gives a one-birth witness at both. If the draw is
known before choosing the initial state, each pair separately admits
an immediate solution even with zero changes.

## One explicit common start

Put ones only at `2,5,6,10,17,22,27,33,34`. The middle holder initially
has a single one, at spent name `10`. For draws `(5,21)` and `(21,33)`,
keep every old letter and use `110000` on the fresh six, immediately
recovering the missing factor. For `(5,33)`, use the same fresh word
and clear `10,33`. This is legal and temporarily makes the middle
holder all zero. At the next birth outside this part, set `13,21`
to one. All seven rows then have odd weight, and the local exterior
is ready. The fresh letters do not change during the wait.

A separate accounting check starts that hard draw with fresh word
`111111` and no earlier changes. Flipping its first fresh letter
later still satisfies all seven rows. The move is refused at allowance
zero and accepted at allowance one, since the name now already exists.
[Assignments, changes and raw results](results.json)

The hard response was also replayed in a full physical history. The
first double and four cross writes give separate pairs `(13,14)`
and `(7,8)`. The first launches the local preparation. After the
challenge, the second legally gives the next outside birth, with
fresh word `000001` on names `81–86` in this witness. The full record
has 12, 13 and 14 knots before the challenge, after the challenge and
after the outside birth respectively. Each full exterior passes
K1–K3. After the outside birth its missing relation is exactly the
product of the local missing factor and the updated older factor.

## Unlimited waits and the constant-free control

The bridge parity vectors before the draw are `00,01,11`. The three
draws retain respectively `01,11`, `00,11`, and `00,01`. At least one
draw therefore excludes the initial vector. SAT verifies that a ready
terminal state always restricts to a ready exterior on the old six
knots. Its old tip must then show both values among its six fresh
letters, just as it did at the start.

An exhaustive one-name move check on all 130 physical eight-place
words finds 112 singleton components and two components of size nine.
On each component all words with a mixed tip exterior have the same
tip bridge parity. The other bridge is frozen by the two opposite
entry pins, since every change to its root row would then require at
least two names. These are invariants between ready endpoints even
through unready intermediate states. They rule out recovery for
allowance one after any number of waits, and hence also for zero.

In the stricter control every physical row must stay odd while the
original odd-or-constant missing factor remains the target. Compare
all sets of up to three old names at the draw and all sets of up to
three existing names in each later roster. To preserve every row
parity, each selected set must touch each holder an even number of
times. Exact incidence enumeration finds no such move changing either
bridge parity. The worst wait is therefore infinite for allowances zero
through three under this restriction. Four changes still suffice
immediately from a common start in the literal solver.

## Replay

From the repository root with PySAT installed, run

```bash
set -o pipefail
/usr/bin/time -f 'pilot %e s %M KiB' timeout 30s prlimit --as=536870912 -- \
  .venv/bin/python -B research/MEETINGS-AND-RETURNS-20261212-001/repairs/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  .venv/bin/python -B research/MEETINGS-AND-RETURNS-20261212-001/repairs/check.py \
  | cmp - research/MEETINGS-AND-RETURNS-20261212-001/repairs/results.json
```

The pilot took 0.45 seconds and peaked at 29,284 KiB. The full run took
3.22 seconds and peaked at 46,600 KiB under the 512 MiB address-space
cap. The SAT checks test the stated preparation under the three supplied
draws. The unbounded waits follow from the exact local invariants.
The outside replay supplies one actual legal birth for the finite
wait. This comparison uses no probability on schedules.
