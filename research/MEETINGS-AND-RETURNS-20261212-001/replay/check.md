# The same offers can change differently after a write

Two legal histories spend the same four old names and have the same 276 offers immediately afterwards. Two further matched writes produce two fresh groups. All 36 crosses between those groups are available after the two doubles, and none are available after the two crosses. A later four-write block repeats the difference entirely inside the newer six. The replay also takes the differing offer where it is available and verifies an inversion twice.

## The matched start and first difference

From one eight-place odd-or-constant knot, spend `1,2` and then cross `3,9`. This leaves `X=(4,…,8)`, `Y=(10,…,14)` and `Z=(15,…,20)`. Both histories spend `4,5,10,11` in the next two writes and use the same fresh names by birth index. One uses `4,10` then `5,11`. The other uses `4,5` then `10,11`.

The checker multiplies in the new physical eight-place relation and forgets the two spent names. It verifies the full allowed-state K1–K3 conditions at every prefix. It repeats that physical operation for all 276 possible pairs on the 24 available names after the changed writes, in both histories. The equal offer lists coexist with 4,289,904 versus 5,785,344 missing words, a difference that any renaming or bit flip preserves. Exchanging the first two `Y` inputs of the crossed matching gives the same projected reading as the displayed crossed matching.

Both histories next spend `6,15` to make `C` and `7,8` to make `D`. These writes are legal in both histories. The offers between `C` and `D` are 0 versus 36. In both arms all 64 words on `D` occur in unconditional physical solutions. Among the globally missing words, the projection on `D` permits only the 30 mixed even words after the crosses and all 62 mixed words after the doubles.

## A later division using only the newest six

Use two names of `D` to make `E`. Cross twice from the survivors of `D` to distinct names of `E`, and spend the last pair of `D`. All four writes are legal in both histories. Let `W` be the output of the second cross and `V` the output from the last pair. The internal menus are computed on the remaining names of `D` and all names made inside it.

| Stage | Live internal names | Offers after the original crosses | Offers after the original doubles |
| --- | ---: | ---: | ---: |
| Before the new block | 6 | 15 | 15 |
| After its double | 10 | 45 | 45 |
| After its first cross | 14 | 91 | 91 |
| After its second cross | 18 | 121 | 153 |
| After its last pair is spent | 22 | 135 | 231 |

The first three **lists** coincide exactly. For example, a reserved survivor of `D` can meet the surviving names of `E` in either history just before the second cross. After it the remaining `D` pair can cross with `W` only on the double arm. After the final write, `W,V` are two entirely fresh groups with 0 versus 36 across-group offers. Literal conjoining on one proposed cross gives a full reading on the crossed arm and K1–K3 on the double arm. Running the same block once more with inputs restricted to `V` and its successors reproduces the table and the fresh-pair difference.

The pinned comparison measures the inherited parity. Over all $2^{26}$ contexts outside `D`, a nonempty missing slice consists of exactly the mixed words of one parity. The cross arm has 21,449,520 even slices and no odd slices. The double arm has 24,909,120 even slices and 12,052,800 odd slices. A shared exterior context with ones at `14,20,26,32,37,38` selects the even slice in both histories. Raw literal SAT and `knotlab` independently check the conditional six-name tables. With the common context held fixed, the permitted local physical relations stay equal throughout the four writes and both refuse the final `W,V` test. A different context on the double arm selects the odd slice and permits that same final pair. Thus an outside parity can affect the newly divided internal names even when the block uses no outside input.

## Matched follow-up controls

- **Two more outer writes.** After `C,D`, cross `12,33` from `Y,C`, then spend `13,14` from `Y`. The cross is offered in both histories before the second division. The two outputs have 0 versus 36 mutual offers. If the earlier double on `7,8` is replaced by a double on `16,17` in `Z`, the first output comparison has 36 versus 36. The same two `Y` writes still give 0 versus 36. Hence the second measured difference can occur with the first output test tied.
- **Take the differing offer using matched availability.** Where `C,D` can meet, cross them twice. Where they cannot, use one double in each group on the same four names. The next two crosses from residual `C` to the first output and the final surviving pair of `C` are legal in both histories. These writes invert the offer counts to 36 versus 0. Apply the same choice and the same three common writes to the two new output groups. The counts invert again to 0 versus 36, with 17 physical knots in each history. Throughout, the user-supplied rule chooses two crosses when available and two doubles otherwise.
- **Always double.** Use two doubles on the same four names in both histories even when the across-group pair is offered. The same three common writes produce 36 versus 36. In the arm where `C,D` are separate the attempted cross itself frees the whole projection, so taking that exact pair in both histories would violate K1.

## Reproduction

From the repository root, run with PySAT installed and a 512 MiB address-space cap. The small pilot took 0.84 seconds and 44,388 KiB peak RSS. The full replay took 4.90 seconds and 189,088 KiB peak RSS.

```bash
/usr/bin/time -f 'pilot %e s %M KiB' timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/MEETINGS-AND-RETURNS-20261212-001/replay/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/MEETINGS-AND-RETURNS-20261212-001/replay/check.py
```

[Exact menus, pinned cases and physical rosters](results.json)
