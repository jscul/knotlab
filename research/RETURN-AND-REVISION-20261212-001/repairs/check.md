# Exact first-use repairs and two challenges along a chain

At a released six with its two entering letters fixed to `01`, a physical
row has even weight on the six fresh names. The missing factor consists of
the 30 mixed even words. For the next write, compute the new missing factor
directly. For each word on the four retained and six fresh names, try all
four assignments to the two consumed names against the old allowed
six-place table and the new eight-place table. This gives 432 missing
words on the ten names. Both groups must be mixed and their total weight
must be odd.

For each of the 30 starting words and 15 input pairs, try every revised
even old word and every compatible fresh choice. The exact minimum is
zero in 420 cases and two in 30. No case has minimum one. Those requiring
two are precisely the uses of both minority names. Starting from `110000`
and spending its first two names, one minimizing repair is `011000` on
the old six and `000011` on the fresh six. The first old name is spent at
the write. Omitting both consumed names from the cost would incorrectly
give minimum one in all 30 cases. [Exact counts](results.json)

## Physical chain

Each middle holder uses two names of the preceding holder, supplies two
to the following holder and spends its other four on three connected
knots. The first takes two of the four. The other two each take one of
the remaining two and a different fresh name from the first. The two
tested draws each take one loose name from the second knot in each of
two consecutive side parts. One draw uses the first two side parts and
the other the last two.

The reading used to find a missing exterior starts with the effective
six-place odd-or-constant table and uses the actual eight-place rule
elsewhere. Decision diagrams eliminate all shared names from these
tables. All chronological prefixes and trial writes pass K1–K3 on that
reading. In a separate physical test the first row is the eight-place
rule with the two entering names fixed to `01`. The other physical rows
are written directly as clauses for their allowed weights. A physical
assignment is ready when its exterior belongs to the projected missing
factor.

The solver tests every bridge parity vector and obtains exactly
`0…01…1` among ready physical assignments. It also compares two
physical assignments at the same fixed exterior and finds no pair
whose bridge parity vectors differ. With the missing-exterior
requirement removed, every bridge vector is physically possible.
A legal write taking two fresh names from one side holder instead of
crossing two sides preserves all the old ready parity vectors.

Let the switch be the number of initial zero parities. For both extreme
draws, the exact new lists give these switches, with every listed switch
physically attainable.

| Middle holders | Old effective knots | First challenge | Last challenge | Guaranteed old-name changes for some challenge |
| ---: | ---: | --- | --- | ---: |
| 2 | 10 | 1 or 2 | Same draw | 0 |
| 4 | 18 | 1 or 2 | 3 or 4 | 5 |
| 6 | 26 | 1 or 2 | 5 or 6 | 6 |

To check the cost, require the old and new physical assignments to be
ready in two copies of the constraints. Count each old name on which
they disagree once, even if it occurs in two knots or was used at the
draw. An exact cardinality bound gives the minimum in every old switch
class for each challenge. For any possible current assignment, the
larger of its two class minima is a lower bound on what one draw demands.
The table takes the minimum of this bound over the old switch classes.
The minimizing assignments for different draws can differ.

For a named witness of every allowed new switch, the effective old record
accepts neither of the two input assignments compatible with the fresh
word when the other old names are pinned. The pinned-entry physical
table can realize both exterior assignments. Their unique old bridge
parities differ only at the bridge between the two selected sections
in the consecutive-side challenges. The saved witnesses give the
physical names and both completions. [Named replays](results.json)

With one middle holder, a smaller additional test uses one marked
name each in the root, the side part and the tip. All three draws
among the marked names are legal. Each leaves exactly the two switch
values corresponding to its two sections. Every current switch is
excluded by some draw with exact class minimum four old changes.

The one-middle example is also embedded in a full eight-place history.
A seed, a double and four cross writes release the pair before the
local root is made. Exact global projection verifies the product of
the unchanged older missing factor and the computed local factor at
launch, at the end of the chain and after a challenge. A single fixed
older physical assignment with entering pair `01` admits a ready local
solution through the challenge.

## Replay

From the repository root, using the checked Python environment with
PySAT installed, run

```bash
set -o pipefail
/usr/bin/time -f 'pilot %e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  .venv/bin/python -B research/RETURN-AND-REVISION-20261212-001/repairs/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  .venv/bin/python -B research/RETURN-AND-REVISION-20261212-001/repairs/check.py \
  | cmp - research/RETURN-AND-REVISION-20261212-001/repairs/results.json
```

The pilot took 0.61 seconds and peaked at 44,304 KiB. The full run
took 7.90 seconds and peaked at 199,420 KiB under the 512 MiB cap.
These controls exhaust the finite exterior and parity conditions stated
above and optimize the cost across physically feasible assignments.
The finite range of chain checks is one, two, four and six middle holders.
Claims for larger chains or under a weighting of draws use the separate
proof.
