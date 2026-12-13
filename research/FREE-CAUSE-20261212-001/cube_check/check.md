# Independent choices on a continuing six

Take the actual even six `39–44` in the full earlier-cross preparation. Use the eight specified preparations before each choice, and carry forward the actual six D from the second write. The comparison at each block uses that block's own C and D. All earlier C groups remain wholly available as the later blocks act. [Registered comparison](../more.md) · [Executable replay](check.py)

Both inputs X and L are individually legal and either payment refuses the other with its two inputs still available. The replay checks all 2, 4, 8, 16 and 32 words at lengths one through five. Just before either choice, there are 36 possible meetings between C and D. Every tested prefix made only of X loses the 36. Once any L is paid, the later prescribed choices still work and all 36 survive at each later block. At each finished block the physical missing words on D admit odd parity exactly when an L has already been paid. [Exact counts and physical trials](results.json)

The checker also pays a representative C–D pair in a separate control. It works jointly with L in either order. With X the joint test succeeds in either order exactly when the incoming six already admits odd parity. In the other case, either first payment refuses the second. Taking the D letter of the watched pair would also make the first fixed pair of the next block unavailable. The continuing calculation uses that D letter itself. After the first X, a name of its fresh output cannot meet a member of either C or D, and two names of that fresh output can meet. After the first L all three of these fresh trials work. [Joint and fresh-name controls](results.json)

## Literal changes and omissions

On the all-X history, withholding any one X keeps every other physical row through the final block. Its unused receipt labels stay absent. Changing that X to L uses the same fresh output labels at its slot and keeps the same later rows. In all 30 such interventions through length five the final count returns to 36. Withholding only the nondecision J of block one leaves the first two losses on the all-X history. Trying L with J withheld lacks its named `J1` input. [Matched row checks](results.json)

Every paid write is checked by adding the physical rule and forgetting its two inputs, with an independent two-orientation comparison. The first two blocks use literal across-group trials on all 36 pairs. At subsequent cuts the watched sixes are untouched and every permutation of either one preserves the raw knots. One literal trial then proves the count for all pairs. The replay supplies the order and the matching of physical names. [Checker](check.py)

## Reproduction

Run from the repository root with the predecessor's dependencies in `.venv`.

```sh
set -eo pipefail
part=research/FREE-CAUSE-20261212-001/cube_check
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 300s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```

The pilot took 0.72 seconds at 66,252 KiB peak RSS. The depth-five check took 36.12 seconds at 67,752 KiB under the same 512 MiB cap.
