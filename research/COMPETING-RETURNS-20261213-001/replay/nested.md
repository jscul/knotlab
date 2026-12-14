# A second prepared split after a leaf loss

Continue the two-leaf replay with the single exterior payment `(116,124)`.
Stop just after the first leaf loss `g1` at birth 46. Its preparatory
double produced `B=273…278` and its first cross produced `Z=279…284`.
Pay `(Z2,B2)=(280,274)` for `X`, `(Z3,B3)=(281,275)` for `Y`, then
double `(Z4,Z5)=(282,283)` for `V′=303…308`. The last of these payments
releases a separate mixed-even six. Its odd entrance becomes possible on
omitting `g1` alone. The earlier `f` omission leaves the entrance even.
[First replay](outer.md)

Repeat the same two-leaf preparation inside `V′` from its initial double
through the common `f′=(313,327)`. Before making a new leaf loss, pay
`(Z6,X1)=(284,291)` at birth 69. The literal comparisons are below. Each
entry gives whether the same meeting was offered immediately before and
after its designated loss. All three omissions are defined through their
later test cuts, with the other named rows retained.

| Birth and watch | Actual | `f` omitted | `g1` omitted | `f′` omitted |
| --- | --- | --- | --- | --- |
| Birth 46, `g1` on `(217,274)` | Offered → refused | Offered → offered | | |
| Birth 68, `f′` on `(369,375)` | Offered → refused | Offered → refused | Offered → offered | |
| Birth 72, new `g1` on `(379,430)` | Offered → refused | Offered → refused | Offered → refused | Offered → offered |

The 68-birth pilot took 4.29 seconds. The 72-birth replay took 6.39
seconds at 109,944 KiB peak resident memory under a 512 MiB address-space
cap. The checker verifies the physical rows and K1–K3 at each retained
payment and tries the named meetings directly. This finite control tests
one further prepared split, one of its two terminal sixes, and the listed
single omissions. [Checker](nested.py)

```sh
part=research/COMPETING-RETURNS-20261213-001/replay
timeout 35s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/nested.py" --pilot >/dev/null
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/nested.py"
```
