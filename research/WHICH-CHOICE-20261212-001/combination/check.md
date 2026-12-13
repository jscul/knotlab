# Replay of separately readable decisions

We ran every string of actual choices $X,Y$ of lengths one, two and three. One physical start uses the independent mixed-even six `39–44`, released by six births from the eight-name seed. The other uses the first fresh six `9–14` after paying `(1,2)`. Its unchanged exterior `3–8` can be set to `100000` or `110000`, giving an even or odd entrance respectively. Each run keeps the same old names and the same common writes to $V$ and $W$. The fresh outputs of $X$ and $Y$ have distinct names and are unused by these writes. [Frozen test](question.md) · [Construction](../carry/archive.md) · [Replay data](replay.json)

Every full physical trial conjoins the eight-name knot and forgets the paid inputs. We independently obtain the resulting missing list by intersecting the two inverse orientations for each possible paid parity and multiplying by its mixed fresh slice. The entire projected relations agree in the written and refused cases. Every prescribed birth passes K1–K3. Each competing choice is offered, and the rival is refused after the selected choice while its inputs remain available. Moving the chosen birth after the two common writes gives the identical whole named relation at all 28 round endings. [Checker](replay.py)

## Joint parity support

Put $s=p(V)$ and $w_i=p(W_i)$ in choice order. At each of the three tested entrances the physical parity rows agree exactly with the predicted gate. The rows have $w_i=0$ at every $X$ and satisfy $s\prod_{i:\,Y}w_i\le q$, where $q$ is the entrance parity. In each admitted row and at every supporting exterior, the designated groups independently admit their whole mixed slices of the indicated parities. We check this by comparing each physical row to the product of its exterior projection and those mixed slices. Different rows can have different supporting exteriors. [Sector derivation](../carry/archive.md#exact-record-after-any-sequence)

| Two choices | Rows on $(V,W_1,W_2)$ at $q=0$ | Additional rows at $q=1$ |
| --- | --- | --- |
| $XX$ | `000` | `100` |
| $XY$ | `000,001,100` | `101` |
| $YX$ | `000,010,100` | `110` |
| $YY$ | `000,001,010,011,100,101,110` | `111` |

With both choices withheld in the first round, the physical rows on $(V,W)$ are `00,01,10` at the even entrance and all four at the odd entrance. Either earlier choice can still be taken at that cut and gives its same full relation as taking it immediately. [Pinned and withheld controls](replay.json)

## Fresh-only trials on one or several marked groups

For each marked six, three disjoint doubles spend all of its names and produce $A,B,C$. The two reported proposals are $(A_1,C_1)$ and $(B_1,C_2)$. Each is individually permitted at all 144 tested choices of entrance, history and marked group. Both orders of the two actual writes give joint permission exactly when the sector of interest can be odd. In the fixed-exterior controls we test both actual orders and check their projected missing lists at the indicated exterior. [Readout derivation](../carry/archive.md#reading-only-fresh-descendants-and-refreshing-records)

On separate copies we prepare every marked group before making any report and check all 504 collective demand profiles. A profile requests both proposals on the groups with demand one and the first proposal on the others. The resulting whole-list permission agrees with the same gate on the demand bits. At the even entrance after $YYY$, every group separately permits both of its proposals. The family of all eight proposals refuses its last birth in either order, and omitting any one proposal gives joint permission. The same eight proposals succeed in both orders at the odd entrance. The complete lists of tested inputs, physical K1–K3 results and exact row masses are saved. The physical replay covers three rounds, and the induction supplies the statement for longer prescribed sequences. [Replay data](replay.json) · [Induction](../carry/archive.md#exact-record-after-any-sequence)

## Reproduction

Run from the repository root with the predecessor checker’s dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/WHICH-CHOICE-20261212-001/combination
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/replay.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/replay.py" | cmp - "$part/replay.json"
```

The one-round pilot took 0.63 s and peaked at 47,084 KiB RSS. The full run took 38.17 s and peaked at 135,268 KiB RSS under the 512 MiB address-space cap.
