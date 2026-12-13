# Physical checks of matched spending

We replay each trial by conjoining the eight-name knot on the paid and fresh names and forgetting the paid inputs. An independent check obtains the same entire projected relation by intersecting the two required backward orientations for each fresh parity. Every taken birth passes K1–K3. In each competing fork the refused rival still has both inputs available. The spending stages fix all common names, match the two private survivors as specified in advance, and match the different decision outputs by position. The checker extends this one map along every matched cleanup birth. [Spending proof](proof.md) · [Checker](check.py) · [Named results](results.json)

## Thirteen cleanup births and a contrasting use

The first seed birth gives two mixed sixes of opposite parities. Fixing the unchanged exterior `3–8` to `100000` or `110000` supplies the even or odd entrance on `9–14`. After either eight-birth decision round, the prescribed thirteen cleanup births spend all 26 available names of the acting part outside $V,W$. The acting part then contains 90 names in 15 groups of six. At both exteriors the projected parity support of $(V,W)$ agrees before and after cleanup. Every admitted row has the full product of the two mixed slices at each supporting exterior. [Pinned counts and full receipts](results.json)

| Cleanup | Choice | Even entrance | Odd entrance |
| --- | --- | --- | --- |
| Thirteen births | $X$ | `00` | `00,10` |
| Thirteen births | $Y$ | `00,01,10` | `00,01,10,11` |
| One alternate birth | $X$ or $Y$ | `00` | `00,10` |

The alternate cleanup legally pays $(H_6,M_1)$ after $X$ and its matched pair $(H_6,G_1)$ after $Y$. This single matched use erases the difference in the projected $(V,W)$ relation at both entrances. The thirteen-birth preservation is a property of the prescribed schedule. [Alternate cleanup results](results.json)

## Refreshing both marked sixes while spending the old ones

From the ordinary released even six `39–44`, after each of $X$ and $Y$ we run the full thirteen-birth cleanup, then refresh $W$ and then $V$. Each refresh spends the marked six by three doubles and takes one of the two read proposals. The next eight births consume the two remaining mixed fives and the read output, keeping the untouched six as the replacement. The $(V,W)$ projection retains the same parity rows and complete mixed slices after each refresh. The actual fresh-only trials give both groups a positive joint answer separately after $Y$. Requesting both pairs on both refreshed groups fails in either order after $Y$, and dropping any one of the four proposed births restores joint permission. [Literal refresh and collective trials](results.json)

## The shorter fork after every old name is spent

The shorter fork uses $(42,46)$ or $(43,51)$, followed by the same three births making $U,V,W$. We then replay the six matched cleanup births and the thirteen independent spare births. No name available before the fork remains live. After separating the verified independent spare factor, the entire named missing list of the active part equals the parity-and-mixing formula in the proof. [Short-fork proof](proof.md#the-shorter-fork-as-a-separate-control) · [Physical replay](results.json)

One identical assignment on 128 remaining names gives the specified fixed exterior for $(U_1,V_1,W_1,W_2)=(63,69,75,76)$. At this exterior $l=p=d_1=d_2=d_3=0$. After $X$ the four bits have all eight even missing words. After $Y$ there are six, with `1100` and `1111` absent. The projected $(u,v,w)$ rows are `000,011,101,110` after $X$ and `000,011,101` after $Y$. Each of $(63,75)$ and $(69,76)$ is offered on both branches, while the two are jointly offered only after $X$. Both orders of the physical trial give that result at the fixed exterior and with the exterior allowed to vary. [Named exterior and trial results](results.json)

## Reproduction

Run from the repository root with the predecessor checker’s dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/WHICH-CHOICE-20261212-001/spending
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```

The one-side pilot with thirteen cleanup births took 0.27 s and peaked at 47,672 KiB RSS. The full run took 4.46 s and peaked at 73,164 KiB RSS. The replay checks these finite schedules. The proof supplies the indefinite extension.
